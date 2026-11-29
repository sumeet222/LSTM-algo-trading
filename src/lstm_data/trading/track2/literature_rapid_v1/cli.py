"""Sequential locked preflight, small witnesses, one shared-source rapid run."""
from __future__ import annotations
import argparse
from collections import Counter
import itertools
import json
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
import time
import numpy as np
import pandas as pd

from ..incremental_s2c_screen_v1.engine import Engine as Original
from ..incremental_s2c_screen_v1.common import ARMS,POLICIES
from ..incremental_s2c_screen_v1.gates import compare
from ..rapid_v1.sources import RawMarket
from .common import ROOT,CODE,PRIOR,ANCHORS,CONFIG,freeze,write_json,source_audit,size,digest
from .risk import Risk,prefix_sources
from .engine import Arm,Engine,MemoryMarket
from .supervision import Collector
from .models import NAMES,fit,diagnostics,rank_correlation


def arms_for(t4: bool) -> list[Arm]:
    arms=[Arm(anchor,'T1-'+state+'-HOLD','T1',state) for anchor in ANCHORS[:2] for state in ['S2C','ROLL','EWMA']]
    arms += [Arm(anchor,'T5-SIDE-ADVERSE-EWMA','T5') for anchor in ANCHORS]
    if t4:arms += [Arm('BN-M02','T4-CLASSICAL-GROSS','T4','CLASSICAL',0),Arm('BN-M02','T4-S2C-PROXY-GROSS','T4','S2C',3),Arm('BN-M02','T4-S2C-PROXY-EQUAL','T4','S2C',0)]
    return arms


def load_prefix(run: Path,risk: Risk) -> tuple[dict,list[dict],np.ndarray,np.ndarray]:
    cards_path=run/'SMALL_MODEL_CARDS.json';risk.prepare_controls()
    if cards_path.exists():
        cards=json.loads(cards_path.read_text());refs=cards['risk_references'];assert np.allclose(np.asarray(refs['reference_values'],float),risk.refs,equal_nan=True,rtol=0,atol=0)
        risk.prefix['T4']=refs['T4'];return cards,cards['warmup_feature_history_last20'],np.asarray(cards['warmup_raw_marks'],float),np.asarray(cards['warmup_mark_receipts'],np.int64)
    t4,hist,marks,at=prefix_sources(risk);risk.prefix['T4']=t4
    cards={'risk_references':risk.prefix,'warmup_feature_history_last20':hist,'warmup_raw_marks':marks,'warmup_mark_receipts':at,'classifier_cards':[],'no_neural_fits':True}
    write_json(cards_path,cards);return cards,hist,marks,at


def smoke(run: Path,risk: Risk,arms: list[Arm],days: list,marks: np.ndarray,at: np.ndarray,clock) -> dict:
    started=time.perf_counter();receipts=[];cleanup={}
    # Only fifteen old-control sessions; no full80-account rerun.
    with tempfile.TemporaryDirectory(prefix='hf20_lit_smoke_') as folder:
        olddir=Path(folder)/'old';olddir.mkdir()
        old=Original(olddir,PRIOR,ANCHORS,keep_rows=True,diagnostics=False);old.market=MemoryMarket(clock,days);old.marks=marks.copy();old.mark_at=at.copy();old.run_all()
        basearms=[Arm(anchor,arm,'BASE',qarm=k) for anchor in ANCHORS for k,arm in enumerate(ARMS)]
        check=Engine(run,risk,basearms,marks,at);check.market=MemoryMarket(clock,days);check.run_days(days)
        maximum=compare(old.days,check.days)
        assert len(old.full_order_rows)==check.order_count and old.order_hash.hexdigest()==check.order_hash.hexdigest(),'CONTROL_ORDER_IDENTITY_HOLD'
        first2=[x for x in old.days if x['date'] in {days[0].date,days[1].date}];new2=[x for x in check.days if x['date'] in {days[0].date,days[1].date}];assert compare(first2,new2)==0
        receipts.append({'case':'first2_and15_native_control','books':12,'dates':[days[0].date,days[-1].date],'financial_max_difference':maximum,'all_order_digest_identical':True,'days':len(days)})
        candidate=Engine(run,risk,arms,marks,at);candidate.market=MemoryMarket(clock,days);r=candidate.run_days(days)
        receipts.append({'case':'all_new_arms15sessions','execution':r,'daily_reconciliation':'PASS_NATIVE_DECIMAL'})
        # Synthetic state on genuine source prices tests permission vs mandatory exit.
        state_method=risk.state;risk.state=lambda origin,js,kind:1. if risk.slot_index[origin]==0 else .5
        try:
            forced=Engine(run,risk,[Arm('BN-M02','FORCED_TEST','T1','S2C')],marks,at);forced.market=MemoryMarket(clock,days[:2]);forced.run_days(days[:2])
            assert any(z['status']=='DEFERRED_DISCRETIONARY' for z in forced.ledger)
            assert any(kind=='SCHEDULED_FLAT' and agg['orders']>0 for (_,_,kind,_),agg in forced.order_agg.items())
            assert not forced.Q.any(),'FORCED_CLOSE_DID_NOT_OVERRIDE_HOLD'
            receipts.append({'case':'synthetic_afternoonLOW_actual2sessions','HOLD_preserves_inventory_until_native_close':True,'forced_close_orders':True})
        finally:risk.state=state_method
        cleanup={'created_only':folder,'files':sum(p.is_file() for p in Path(folder).rglob('*')),'bytes':sum(p.stat().st_size for p in Path(folder).rglob('*') if p.is_file()),'purpose':'bounded native control witnesses; original sources untouched'}
        per_session=r['seconds']/len(days);projected=per_session*1005
        if projected>1800:raise RuntimeError('RESOURCE_HOLD_PROJECTED_CORE_OVER30MIN '+str(projected))
    cleanup['cleanup_verified']=not Path(folder).exists()
    return {'status':'PASS','seconds':time.perf_counter()-started,'tests':receipts,'projected_core_seconds':projected,'temporary_scratch':cleanup}


def training_mask(data: dict,year: int) -> np.ndarray:
    cutoff=int(pd.Timestamp(f'{year}-01-01',tz='UTC').timestamp()//60)
    return (data['years']<year)&(data['years']>=2021)&np.isfinite(data['returns'])&(data['available']<cutoff)&(data['available']>=0)


def classifiers(data: dict,cards: dict) -> tuple[dict,list[dict],dict]:
    predictions={};rows=[];failures={};attempts=0;started=time.perf_counter()
    for year in [2022,2023,2024]:
        train=training_mask(data,year);evaluation=data['years']==year;scorable=evaluation&np.isfinite(data['returns']);cutoff=int(pd.Timestamp(f'{year}-01-01',tz='UTC').timestamp()//60)
        assert (data['available'][train]<cutoff).all() and (data['years'][train]<year).all()
        for name,k,cols in [('SIGN-ONLY',2,[0,1,2,3]),('SIGN+MAG',2,[0,1,2,3,4]),('FOUR-CLASS',4,[0,1,2,3,4])]:
            attempts+=1;card={'year':year,'name':name,'training_years':sorted(set(map(int,data['years'][train]))),'latest_train_label_available_UTC':str(pd.Timestamp(int(data['available'][train].max())*60,unit='s',tz='UTC')) if train.any() else None,'scoring_year':year,'source':'genuine F21..Fprev original archived forecasts, no new inference','training_label':'raw executable UNIT first eligible open to raw14:30open; differs C3 nominalclose14:29','supervised_train_rows':int(train.sum())}
            try:estimated=fit(data['features'][train],data['returns'][train],cols,k,card)
            except ValueError as error:
                failures[name,year]=str(error);cards['classifier_cards'].append({**card,'status':'HOLD','reason':str(error)});continue
            cards['classifier_cards'].append({**estimated.card,'status':'COMPLETE_EXPLORATORY'})
            scores=estimated.score(data['features'][evaluation]);origins=data['origins'][evaluation];tickers=data['tickers'][evaluation]
            for t,j,score in zip(origins,tickers,scores):predictions.setdefault((name,int(t)),np.full(20,np.nan))[int(j)]=float(score)
            if scorable.any():rows.extend(diagnostics(estimated,data['features'][scorable],data['returns'][scorable],data['origins'][scorable],year,name,data['mhat'][scorable]))
            rows.append({'year':year,'model':name,'scope':'CAUSAL_COVERAGE','feature_eligible':int(evaluation.sum()),'scorable':int(scorable.sum()),'unscorable':int((evaluation&~scorable).sum()),'future_endpoint_filter_in_trading':False,'training_rows':int(train.sum())})
    # Raw opening score has no calibrated probability; compare retrieval only.
    for year in [2022,2023,2024]:
        mask=(data['years']==year)&np.isfinite(data['returns']);ix_all=np.flatnonzero(mask);ics=[];longs=[];shorts=[]
        for origin in np.unique(data['origins'][mask]):
            ix=ix_all[data['origins'][ix_all]==origin]
            if len(ix)<10:continue
            score=data['features'][ix,3];ret=data['returns'][ix]
            if np.ptp(score)>0 and np.ptp(ret)>0:ics.append(rank_correlation(score,ret))
            order=np.argsort(-score,kind='stable');longs.extend(ret[order[:5]]);shorts.extend(ret[order[-5:]])
        rows.append({'year':year,'model':'ORIGINAL_BN_M02_OPENING_SCORE','scope':'RETRIEVAL_ONLY_NO_NEW_TRADE_ACCOUNT','rows':int(mask.sum()),'mean_rank_IC':float(np.mean(ics)) if ics else None,'top5_raw_markout':float(np.mean(longs)) if longs else None,'bottom5_raw_markout':float(np.mean(shorts)) if shorts else None,'proper_probability_score':'UNAVAILABLE_UNCALIBRATED_HEURISTIC'})
    assert attempts==9
    return predictions,rows,{'attempted':attempts,'successful':sum(c.get('status')=='COMPLETE_EXPLORATORY' for c in cards['classifier_cards']),'neural_fits':0,'seconds':time.perf_counter()-started,'failed_folds':[{'model':k[0],'year':k[1],'reason':v} for k,v in failures.items()]}


def run_all(run: Path) -> None:
    started=time.perf_counter();qa_path=run/'QA_AND_RESOURCE.json';qa=json.loads(qa_path.read_text()) if qa_path.exists() else {}
    if qa.get('economic_started'):raise FileExistsError('NO_REPEATED_FULL_RUN_WITHOUT_VERIFIED_TECHNICAL_FAULT')
    source_audit(run)
    test_started=time.perf_counter();test=subprocess.run([sys.executable,'-m','pytest','-q','tests/literature_rapid_v1','tests/incremental_s2c_screen_v1','tests/stage_b_60pct_source_repair_v1','tests/track2_high_exposure_v1'],text=True,capture_output=True)
    qa['unit_tests']={'exit':test.returncode,'stdout':test.stdout,'stderr':test.stderr,'seconds':time.perf_counter()-test_started};write_json(qa_path,qa)
    if test.returncode:raise RuntimeError('G_CAUSAL_POLICY_UNIT_HOLD '+test.stdout[-3000:])
    risk=Risk();cards,hist,marks,at=load_prefix(run,risk);arms=arms_for(risk.prefix['T4']['status']=='PASS')
    qa['T4_gate']=risk.prefix['T4'];qa['original_classic_and_signed_history']=risk.prefix
    market=RawMarket(first='2021-01-01');stream=market.days();first=list(itertools.islice(stream,15));assert len(first)==15
    qa['smoke']=smoke(run,risk,arms,first,marks,at,market.clock);qa['G_SOURCE']=source_audit(run);qa['G_CAUSAL']='PASS';qa['G_POLICY']='PASS';qa['G_ECON']='PASS_SMOKE'
    qa['economic_started']=True;qa['status']='RUNNING_LOCKED_CORE';qa['code_before_full']={str(p):digest(p) for p in CODE.glob('*.py')};qa['lock_SHA256']=digest(run/'LOCKED_CONFIG.json');write_json(qa_path,qa)
    e=Engine(run,risk,arms,marks,at);e.market=market;collector=Collector(risk.inputs,e.scores,hist,np.asarray(risk.prefix['T4']['factor_end_2020']))
    retained=[];full=e.run_days(itertools.chain(first,stream),collector,retained);assert full['sessions']==1005
    # A serialization-only technical replay must retain every original money row.
    for failed in qa.get('failed_technical_attempts',[]):
        if 'exact_daily_economic_SHA256' not in failed:continue
        import hashlib
        records=pd.DataFrame(e.days).sort_values(['account_id','date'])[failed['financial_columns']].to_dict('records')
        exact=hashlib.sha256(json.dumps(records,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        assert exact==failed['exact_daily_economic_SHA256'],'TECHNICAL_REPLAY_ECONOMIC_IDENTITY_HOLD'
        qa['serialization_replay_exact_daily_economic_parity']='PASS_ALL12060_ROWS'
    qa['core_execution']=full;qa['core_code_unchanged']=all(digest(Path(n))==h for n,h in qa['code_before_full'].items());assert qa['core_code_unchanged']
    pd.DataFrame(e.days).to_parquet(run/'DAILY_NAV.parquet',index=False,compression='zstd')
    qa['core_accounting_checkpoint']={'orders':e.order_count,'order_SHA256':e.order_hash.hexdigest(),'sessions':full['sessions'],'state':'CORE_COMPLETE_MODELS_PENDING','ending_inventory':[{'account_id':b.account_id,'shares':b.quantity,'cash':str(b.cash),'claims':b.claims,'max_residual':str(b.max_residual)} for b in e.books]};write_json(qa_path,qa)
    data=collector.arrays();pred,model_rows,fit_receipt=classifiers(data,cards);qa['classifiers']=fit_receipt;write_json(run/'SMALL_MODEL_CARDS.json',cards)
    # Reuse retained read-only original2022-24 day arrays; zero second disk scan.
    model_arms=[Arm('BN-M02',name,'MODEL',qarm=0) for name in NAMES if any(k[0]==name for k in pred)]
    model_engine=None
    if model_arms:
        if len(retained)!=len(market.clock.calendar.loc['2022-01-01':'2024-12-31']):raise AssertionError('2022_24_CALENDAR_MISMATCH '+str(len(retained)))
        model_engine=Engine(run,risk,model_arms,marks,at,pred,start='2022-01-03');model_engine.market=MemoryMarket(market.clock,retained);qa['model_execution']=model_engine.run_days(retained)
    qa['raw_source_passes']={'2020_prefix':1,'2021_2024':1,'models_reused_RAM_arrays':True,'retained2022_24_days':len(retained),'new_price_files':0,'source_reads':market.reads}
    from .report import report
    report(run,e,model_engine,data,model_rows,qa)
    qa['wall_seconds_including_gates_fits_and_reports']=time.perf_counter()-started;rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss;qa['peak_RSS_bytes']=rss if sys.platform=='darwin' else rss*1024
    qa['source_after']=source_audit(run);qa['lock_unchanged']=qa['lock_SHA256']==digest(run/'LOCKED_CONFIG.json');assert qa['lock_unchanged']
    qa['final_code_SHA256']={str(p):digest(p) for p in CODE.glob('*.py')};qa['status']='COMPLETE_EXPLORATORY_WITH_EXPLICIT_BRANCH_HOLDS';qa['BIN_NET']='HOLD_NO_NET_BIN_CLAIMS';qa['stage6']='HOLD_UNCHANGED';qa['scratch_new_files_after_cleanup']=0
    write_json(qa_path,qa)
    for _ in range(3):qa['new_output_bytes_including_QA']=size(run);write_json(qa_path,qa)
    print({'run':str(run),'new_books':len(e.books)+(len(model_engine.books) if model_engine else 0),'bytes':size(run),'wall_seconds':qa['wall_seconds_including_gates_fits_and_reports'],'fits':fit_receipt},flush=True)


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('command',choices=['lock','all','verify']);parser.add_argument('--run',type=Path);a=parser.parse_args();__import__('os').chdir(ROOT)
    if a.command=='verify' and a.run is None:parser.error('verify requires --run; it never creates an experiment')
    run=a.run or freeze()
    if a.command=='verify':
        from .report import verify_saved
        from .common import clean
        print(json.dumps(clean(verify_saved(run)),indent=2));return
    if a.command=='all':run_all(run)
    else:print(run)


if __name__=='__main__':main()
