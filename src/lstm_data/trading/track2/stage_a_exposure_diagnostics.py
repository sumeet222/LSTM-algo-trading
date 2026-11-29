"""Read-only source feasibility. Never imports or runs an account/order engine."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import resource
import time
from typing import NamedTuple

import numpy as np
import pandas as pd

from .final_directional_slate.risk_inputs import RiskInputs
from .high_exposure_v1.policy import momentum, residual60
from .rapid_v1.sources import RawMarket
from .stage012.model_registry import SYMBOLS

ROOT=Path(__file__).resolve().parents[4]
R4=Path('trading/track2/high_exposure_v1/runs/he-20261111-r4')
CACHE=Path('trading/track2/stage35/completion_v2/audits/cache')


class Event(NamedTuple):
    event_id: str
    strategy: str
    date: str
    origin: int
    decision: int
    selected: str
    reasons: str
    nominal_slot: str
    status: str
    signal_latest_complete: int


def epoch(value: object) -> int:
    parsed=pd.Timestamp(str(value))
    if not isinstance(parsed,pd.Timestamp) or parsed.tzinfo is None:
        raise ValueError('MISSING_OR_NAIVE_SOURCE_TIMESTAMP')
    return int(parsed.timestamp()//60)


def sha(p: Path) -> str:
    h=hashlib.sha256()
    with p.open('rb') as stream:
        for b in iter(lambda:stream.read(2**20),b''):h.update(b)
    return h.hexdigest()


def stamp(t: int) -> str:
    return datetime.fromtimestamp(t*60,timezone.utc).isoformat()


def selected(text: str) -> dict[int,int]:
    return {SYMBOLS.index(x.split(':')[0]):int(x.split(':')[1]) for x in text.split('|') if x}


def forecast_mask(risk: RiskInputs, origin: int, decision: int) -> np.ndarray:
    i=risk.index.get(origin)
    if i is None:return np.zeros(20,dtype=bool)
    return np.isfinite(risk.data['magnitude'][i]) & (risk.data['available'][i]<=decision)


def capacity(scores: np.ndarray, eligible: np.ndarray, k: int) -> bool:
    """Symmetric top/bottom re-ranking is a proposed membership change, not a fill."""
    return int((np.isfinite(scores)&eligible).sum())>=2*k


def write_csv(out: Path, name: str, rows) -> None:
    pd.DataFrame(rows).to_csv(out/name,index=False,float_format='%.10g')


def run(out: Path) -> dict:
    start=time.perf_counter();out.mkdir(parents=True,exist_ok=False)
    # Seal all r4 artifacts, original code, normative documents and actual read sources.
    paths=[p for p in R4.rglob('*') if p.is_file() and not p.is_symlink()]
    paths+=list(Path('src/lstm_data/trading/track2/high_exposure_v1').glob('*.py'))
    paths+=[Path(__file__),Path('src/lstm_data/trading/track2/final_directional_slate/risk_inputs.py'),
            Path('src/lstm_data/trading/track2/stage35/completion_v2/cache.py')]
    documents=['HF20_High_Exposure_LongShort_Micro_and_Multiday_Strategy_Design_v1_2026-11-11.md',
        'HF20_Track2_High_Exposure_Two_Strategies_Fast_Implementation_and_Diagnostics_Codex_Prompt_2026-11-11.md',
        'HF20_Track2_Twenty_LongShort_Strategy_Design_60pct_Lull_Focused_v3_2026-11-11.md']
    paths += [Path(p) for p in documents if Path(p).exists()]
    original=json.loads((R4/'SOURCE_MANIFEST.json').read_text())['files']
    for p in [Path('trading/track2/final_directional_slate_v1/SIGN_INDEPENDENT_RISK_INPUTS.npz'),CACHE/'movement_geometry.parquet',CACHE/'matured_source_moves.npy']:
        paths.append(p)
    before={str(p):{'sha256':sha(p),'mtime_ns':p.stat().st_mtime_ns,'bytes':p.stat().st_size} for p in set(paths)}
    risk=RiskInputs();market=RawMarket()
    events=pd.read_parquet(R4/'COMMON_OPPORTUNITIES.parquet').sort_values(['origin','strategy']).reset_index(drop=True)
    assert len(events)==3001 and not events.duplicated(['strategy','origin']).any()
    orders=pd.read_parquet(R4/'PHYSICAL_ORDER_SUMMARIES.parquet')
    alloc=pd.read_parquet(R4/'OPPORTUNITY_AND_ALLOCATION.parquet')
    # Only historical inventory counts, never read NAV/returns/outcome/P&L columns.
    daily=pd.read_parquet(R4/'DAILY_NAV_EXPOSURE.parquet',columns=['account_id','date','invested_minutes','physical_names'])
    events['event_id']=[f'{s}:{t}' for s,t in zip(events.strategy,events.origin)]
    per_day={str(d):g for d,g in events.groupby('date')}
    calendar=list(map(lambda x:str(x)[:10],market.clock.calendar.loc['2020-01-01':'2024-12-31'].index))
    sessions={d:i for i,d in enumerate(calendar)}
    # Read only genuine prediction metadata/magnitude; never auxiliary signed columns.
    wanted=set(map(int,events.origin));archive={};coverage=json.loads(Path('trading/track2/stage35/completion_v2/FULL_SIGNAL_COVERAGE_REPORT.json').read_text())
    for part in coverage['partitions']:
        p=Path(part['path']);d=pd.read_parquet(p,columns=['origin','ticker','fold','input_eligible','issued_at','feature_ready','source_latest_completed'])
        for row in d.to_dict('records'):
            t=epoch(row['origin'])
            if t in wanted:
                key=(t,SYMBOLS.index(str(row['ticker'])));assert key not in archive
                archive[key]=(str(row['fold']),bool(row['input_eligible']),epoch(row['issued_at']),epoch(row['feature_ready']),epoch(row['source_latest_completed']))
    print('prediction identities read',len(archive),flush=True)
    facts=json.loads(Path('configs/hf1m_p019_verified_event_facts_v1.json').read_text())['events']
    splits={}
    for f in facts:
        if f['kind']=='SPLIT':splits.setdefault(f['date'],[]).append((SYMBOLS.index(f['ticker']),float(f['factor_denominator'])))
    history=[];factor=np.ones(20);weekly_score=np.full(20,np.nan);seen_weeks=set()
    event_rows=[];ticker_rows=[];wait_rows=[];probe_rows=[];first_failure=Counter();flags=Counter()
    long_signal_origin=None;last_admitted_signal=None;long_established=False
    # This is one raw source pass for signal/readiness only: no account or order state.
    for day in market.days():
        for j,f in splits.get(day.date,[]):factor[j]*=f
        if day.date<'2021-01-01':
            history.append(np.where(day.valid[-1],day.closes[-1]*factor,np.nan));continue
        dayevents=per_day.get(day.date)
        opened=int(day.starts[0]);end=int(day.starts[-1])+1
        week=datetime.fromtimestamp(opened*60,timezone.utc).date().isocalendar()[:2]
        is_weekly=len(day.starts)==390 and week not in seen_weeks
        if is_weekly:weekly_score=momentum(history);seen_weeks.add(week)
        if dayevents is not None:
            for record in dayevents.to_dict('records'):
                saved=Event(str(record['event_id']),str(record['strategy']),str(record['date']),int(str(record['origin'])),int(str(record['decision'])),str(record['selected']),str(record['reasons']),str(record['nominal_slot']),str(record['status']),int(str(record['signal_latest_complete'])))
                origin=int(saved.origin);decision=int(saved.decision);i=risk.index[origin];jsides=selected(saved.selected);js=list(jsides)
                micro=saved.strategy=='MICRO-CROSS';offset=origin-opened
                scores=residual60(day.opens,day.closes,day.valid,offset) if micro else weekly_score
                rankable=np.isfinite(scores);g=risk.values(origin,decision)
                model=forecast_mask(risk,origin,decision)
                classic=np.isfinite(g[:,1:3]).all(axis=1)
                refs=np.isfinite(risk.data['b'][i])&np.isfinite(risk.data['floor'][i])
                relaxed=(risk.data['control_count'][i]>=40)&refs
                original_flags=[x for x in str(saved.reasons).split('|') if x]
                if not micro:
                    if not long_established:
                        if long_signal_origin is None and js:long_signal_origin=origin
                        sig_origin=long_signal_origin
                    else:sig_origin=origin if is_weekly else last_admitted_signal
                    if saved.status=='READY':
                        long_established=True;last_admitted_signal=sig_origin
                else:sig_origin=origin
                signal_date=datetime.fromtimestamp(int(sig_origin)*60,timezone.utc).date().isoformat() if sig_origin is not None else day.date
                cutoff=origin if micro else epoch(market.clock.calendar.iloc[sessions[signal_date]-1]['close'])
                signal_available=cutoff+2
                raw_ready=[];fill_times=[];receipt_times=[];name_info=[]
                for j in range(20):
                    prior=np.flatnonzero(day.valid[:offset,j])
                    last=int(prior[-1]) if len(prior) else -1
                    received=opened+last+3 if last>=0 else -1
                    mark_good=last>=0 and decision-received<=5
                    cap=int(day.volumes[last,j]*.01) if last>=0 else 0
                    potential=np.flatnonzero(day.valid[:,j]&(day.starts>decision)&(day.starts<=decision+10)&(day.starts<end-15))
                    first=int(day.starts[potential[0]]) if len(potential) and cap>0 else -1
                    good=mark_good and first>=0
                    raw_ready.append(good);fill_times.append(first);receipt_times.append(received)
                    a=archive.get((origin,j))
                    m=bool(model[j]);c=bool(classic[j])
                    reason='READY' if m and c else ('CONTROL_WINDOW_CONTAINS_MISSING' if not c else 'ARCHIVED_INPUT_INELIGIBLE_OR_MAGNITUDE_ABSENT')
                    if j in js and reason!='READY':flags[(saved.strategy,'SOURCE_'+reason)]+=1
                    ticker_rows.append({'event_id':saved.event_id,'strategy':saved.strategy,'date':day.date,'year':int(day.date[:4]),'slot':saved.nominal_slot,
                        'ticker':SYMBOLS[j],'selected':j in js,'side':jsides.get(j,0),'rankable_current_valid_signal':bool(rankable[j]),
                        'exact_archive_key_exists':a is not None,'fold':a[0] if a else 'NOT_AVAILABLE','input_eligible':a[1] if a else False,
                        'issued_at':a[2] if a else -1,'feature_ready':a[3] if a else -1,'source_latest_completed':a[4] if a else -1,
                        'magnitude_finite':bool(np.isfinite(risk.data['magnitude'][i,j])),'model_available':int(risk.data['available'][i,j]),
                        'model_on_time':m,'reference_ready':bool(refs[j]),'rolling_ready':bool(np.isfinite(g[j,1])),'ewma_ready':bool(np.isfinite(g[j,2])),
                        'control_count':int(risk.data['control_count'][i,j]),'control_window':int(risk.data['control_window'][i]),
                        'control_latest':int(risk.data['control_latest'][i]),'at_least_40_count':bool(relaxed[j]),
                        'last_raw_bar_receipt_assumed':received,'prior_volume_cap_shares':cap,'first_conditional_raw_open':first,
                        'prior_print_capacity_USD_one_bar':cap*float(day.closes[last,j]) if last>=0 else 0.,
                        'raw_submission_feasible_assumed':good,'primary_source_component':reason})
                    name_info.append(reason)
                raw=np.asarray(raw_ready,dtype=bool);basket_exists=bool(js)
                model_all=basket_exists and bool(model[js].all());classic_all=basket_exists and bool(classic[js].all())
                q_all=basket_exists and bool(np.isfinite(g[js]).all());raw_all=basket_exists and bool(raw[js].all())
                if saved.status=='READY':primary='ACCEPTED'
                elif original_flags:
                    f=original_flags[0];primary=f.split(':')[0]
                    if primary=='MISSING_OR_UNAVAILABLE_Q':
                        j=SYMBOLS.index(f.split(':')[1]);primary+=':CLASSICAL' if not classic[j] else ':S2C'
                else:primary='UNKNOWN_NOT_LOGGED'
                first_failure[(saved.strategy,primary)]+=1
                for f in original_flags:flags[(saved.strategy,'ORIGINAL_'+f.split(':')[0])]+=1
                matched_orders=orders.loc[orders.strategy.eq(saved.strategy)&orders.origin.eq(origin)&orders.kind.isin(['MEMBERSHIP','WEIGHT'])]
                filled=matched_orders.loc[matched_orders.filled_shares.gt(0)]
                dayfunded=daily.loc[daily.account_id.eq(saved.strategy+'_S2C_RISK')&daily.date.eq(day.date),'invested_minutes'].iloc[0]>0
                source_age=sessions[day.date]-sessions[datetime.fromtimestamp(int(sig_origin)*60,timezone.utc).date().isoformat()] if sig_origin is not None else -1
                row={'event_id':saved.event_id,'strategy':saved.strategy,'date':day.date,'year':int(day.date[:4]),'month':day.date[:7],'slot':saved.nominal_slot,
                    'event_type':'MICRO_REVIEW' if micro else 'LONG_WEEKLY' if is_weekly else 'LONG_DAILY_SIZE',
                    'origin':origin,'decision':decision,'origin_UTC':stamp(origin),'decision_UTC':stamp(decision),
                    'decision_ET':pd.Timestamp(decision*60,unit='s',tz='UTC').tz_convert('America/New_York').isoformat(),
                    'source_signal_origin':sig_origin,'signal_age_sessions':source_age,'completed_signal_cutoff':cutoff,
                    'signal_available_assumed':signal_available,'r4_signal_latest_complete_logged':int(saved.signal_latest_complete),
                    'r4_status':saved.status,'all_original_flags':'|'.join(original_flags),'primary_first_failure':primary,
                    'rankable_names':int(rankable.sum()),'selected_names':len(js),'model_ready_names':int(model.sum()),'classical_ready_names':int(classic.sum()),
                    'joint_ready_names':int((model&classic).sum()),'raw_capable_names':int(raw.sum()),
                    'selected_model_ready':model_all,'selected_classic_ready':classic_all,'selected_all_arm_q_ready':q_all,'selected_raw_ready':raw_all,
                    'selected_at_least40_ready':basket_exists and bool(relaxed[js].all()),'orders_submitted_all_arms':len(matched_orders),
                    'orders_with_fills_all_arms':len(filled),'first_actual_fill':int(filled.first_fill.min()) if len(filled) else -1,
                    'any_S2C_inventory_in_session':bool(dayfunded),'observed_inflight_hold':any('IN_FLIGHT' in f for f in original_flags),
                    'action_borrow_gate':'NOT_SEPARATE_REFRESH_GATE; conditional shorts; action state not logged per event',
                    'capital_before_rejected_event':'UNOBSERVABLE_FROM_SAVED_FIELDS','raw_receipt_evidence':'ASSUMED_BAR_COMPLETION_PLUS_2_NOT_PROVIDER_ARRIVAL'}
                event_rows.append(row)
                for anchor,base in [('GENERATION',origin),('R4_DECISION',decision)]:
                    for wait in [0,5,10,15,30,60]:
                        candidate=base+wait;known=candidate>=signal_available
                        msk=forecast_mask(risk,origin,candidate)
                        qready=basket_exists and bool(msk[js].all()) and classic_all
                        rawok=[]
                        for j in js:
                            observed=np.flatnonzero(day.valid[:,j]&(day.starts+3<=candidate))
                            last=int(observed[-1]) if len(observed) else -1
                            future=np.flatnonzero(day.valid[:,j]&(day.starts>candidate)&(day.starts<=candidate+10)&(day.starts<end-15))
                            rawok.append(last>=0 and candidate-(opened+last+3)<=5 and int(day.volumes[last,j]*.01)>0 and len(future)>0)
                        raw_pass=basket_exists and all(rawok)
                        wait_rows.append({'event_id':saved.event_id,'strategy':saved.strategy,'year':int(day.date[:4]),'slot':saved.nominal_slot,'anchor':anchor,'wait_minutes':wait,
                            'signal_known':known,'same_origin_model_all':basket_exists and bool(msk[js].all()),'classical_all':classic_all,
                            'all_arm_source_ready':known and qready,'raw_conditional_window_ready':raw_pass,
                            'joint_conditional_ready':known and qready and raw_pass,'r4_accepted':saved.status=='READY',
                            'within_original_order_expiry':candidate+1<=decision+10,
                            'signal_age_policy':'ORIGINAL_SCHEDULE' if wait==0 and anchor=='R4_DECISION' else 'VALIDITY_NOT_SPECIFIED_REQUIRES_NEW_WAIT_RULE',
                            'status':'NONEXECUTED_SOURCE_FEASIBILITY; BAR_RECEIPT_ASSUMPTION_ONLY'})
                probes={'P1_EQUAL_DIRECTION_ONLY':basket_exists and raw_all,
                    'P1_CLASSICAL_WITHOUT_S2C':basket_exists and classic_all and raw_all,
                    'P1_S2C_WITHOUT_CLASSICAL':basket_exists and model_all and raw_all,
                    'P2_ORIGINAL_CONTROLS_RERANK_K5':capacity(scores,model&classic&raw,5),
                    'P2_ORIGINAL_CONTROLS_RERANK_K4':capacity(scores,model&classic&raw,4),
                    'P3_WEEKLY_SIGNAL_DIRECTION_ONLY':capacity(scores,raw,5),
                    'P3_WEEKLY_SIGNAL_ORIGINAL_ALL_ARM_K5':capacity(scores,model&classic&raw,5),
                    'P4_40_VALID_OF_ORIGINAL60_FIXED_BASKET':basket_exists and model_all and bool(relaxed[js].all()) and raw_all,
                    'P5_ORIGINAL_GATE_PLUS_RAW':q_all and raw_all,
                    'BUNDLE_40_VALID_WEEKLY_PERSIST_SYMMETRIC_K5_WAIT5':capacity(scores,model&relaxed&raw,5)}
                for name,ok in probes.items():probe_rows.append({'event_id':saved.event_id,'strategy':saved.strategy,'date':day.date,'year':int(day.date[:4]),'slot':saved.nominal_slot,'probe':name,'source_feasible':ok,'status':'NONEXECUTED_SOURCE_FEASIBILITY; NO_WEIGHTS_OR_ORDERS'})
        history.append(np.where(day.valid[-1],day.closes[-1]*factor,np.nan))
    panel=pd.DataFrame(event_rows);names=pd.DataFrame(ticker_rows);waits=pd.DataFrame(wait_rows);probes=pd.DataFrame(probe_rows)
    panel.to_parquet(out/'DECISION_PANEL.parquet',index=False,compression='zstd');names.to_parquet(out/'TICKER_SOURCE_PANEL.parquet',index=False,compression='zstd')
    write_csv(out,'FIRST_FAILURE_AND_OVERLAP.csv',[{'strategy':s,'kind':'DISJOINT_PRIMARY','reason':reason,'count':n} for (s,reason),n in first_failure.items()]+[{'strategy':s,'kind':'OVERLAPPING_FLAGS_OR_NAMES','reason':reason,'count':n} for (s,reason),n in flags.items()])
    funnel=[]
    for key,grp in panel.groupby(['strategy','year','slot','event_type']):
        for stage,mask in {'scheduled':np.ones(len(grp),bool),'rankable_10_names':grp.rankable_names.ge(10),'direction_selected':grp.selected_names.gt(0),
            'selected_model_ready':grp.selected_model_ready,'selected_classic_ready':grp.selected_classic_ready,'all_arm_q_ready':grp.selected_all_arm_q_ready,
            'r4_accepted':grp.r4_status.eq('READY'),'any_order_submitted':grp.orders_submitted_all_arms.gt(0),'any_order_filled':grp.orders_with_fills_all_arms.gt(0),
            'S2C_inventory_same_session_NOT_EVENT_CAUSATION':grp.any_S2C_inventory_in_session}.items():
            funnel.append({'strategy':str(key[0]),'year':str(key[1]),'slot':str(key[2]),'event_type':str(key[3]),'stage':stage,'count':int(np.sum(mask)),'denominator':len(grp)})
    write_csv(out,'EVENT_FUNNEL.csv',funnel)
    coverage=names.groupby(['strategy','year','slot']).agg(expected_stock_event_keys=('ticker','size'),archive_keys_present=('exact_archive_key_exists','sum'),
        model_available_on_time=('model_on_time','sum'),classical_ready=('rolling_ready','sum'),rankable=('rankable_current_valid_signal','sum'),raw_conditional_capable=('raw_submission_feasible_assumed','sum'),selected_stock_events=('selected','sum')).reset_index()
    write_csv(out,'SOURCE_COVERAGE_BY_YEAR_SLOT.csv',coverage)
    write_csv(out,'SOURCE_COVERAGE_BY_MONTH.csv',panel.groupby(['strategy','month','slot']).agg(events=('event_id','size'),allq=('selected_all_arm_q_ready','sum'),model=('selected_model_ready','sum'),classical=('selected_classic_ready','sum')).reset_index())
    write_csv(out,'SOURCE_FAILURES_BY_TICKER.csv',names.loc[names.selected].groupby(['strategy','year','slot','ticker']).agg(selected_events=('event_id','size'),model_ready=('model_on_time','sum'),control_ready=('rolling_ready','sum'),mean_control_count=('control_count','mean'),min_control_count=('control_count','min')).reset_index())
    write_csv(out,'WAIT_WINDOW_FEASIBILITY.csv',waits.groupby(['strategy','year','slot','anchor','wait_minutes']).agg(events=('event_id','size'),signal_known=('signal_known','sum'),same_origin_model_ready=('same_origin_model_all','sum'),classical_ready=('classical_all','sum'),all_arm_source_ready=('all_arm_source_ready','sum'),joint_conditional_ready=('joint_conditional_ready','sum'),within_original_expiry=('within_original_order_expiry','sum'),original_accepted=('r4_accepted','sum')).reset_index().assign(status='NONEXECUTED_SOURCE_FEASIBILITY; INPUT_ARRIVAL_ASSUMPTION; NO_EXPOSURE_ESTIMATE'))
    write_csv(out,'GATE_PROBE_SUMMARY.csv',probes.groupby(['strategy','year','slot','probe']).agg(events=('event_id','size'),source_feasible=('source_feasible','sum')).reset_index().assign(status='NONEXECUTED_SOURCE_FEASIBILITY; RECIPE_OR_MEMBERSHIP_CHANGES_NOT_IMPLEMENTED'))
    # Order deficits are projections of saved r4 records; never evaluate a new order.
    deficits=[]
    for (strategy,arm,kind),g in orders.groupby(['strategy','arm','kind']):
        deficits.append({'strategy':str(strategy),'arm':str(arm),'kind':str(kind),'orders':len(g),'with_fills':int(g.filled_shares.gt(0).sum()),'portions':int(g.portions.sum()),
            'requested_shares':int(abs(g.requested_shares).sum()),'unfilled_shares':int(abs(g.unfilled_shares).sum()),'zero_fill':int(g.filled_shares.eq(0).sum()),'expired':int(g.status.str.contains('EXPIRED').sum())})
    write_csv(out,'OBSERVED_EXECUTION_DEFICITS.csv',deficits)
    write_csv(out,'OBSERVED_FAILURE_COUNTS.csv',json.loads((R4/'FAILURE_COUNTS.json').read_text()))
    # Same-slot control maturity cannot advance between these endpoints during waits.
    geo=pd.read_parquet(CACHE/'movement_geometry.parquet');ends=pd.DatetimeIndex(geo.exit_end_utc).to_numpy(dtype='datetime64[ns]').astype(np.int64)//60000000000+2
    new_maturities=sum(bool(((geo.slot.to_numpy(str)==str(r['slot']))&(ends>int(str(r['decision'])))&(ends<=int(str(r['origin']))+60)).any()) for r in panel.to_dict('records'))
    longorders=orders.loc[orders.strategy.eq('LONG-HORIZON-CROSS')&orders.filled_shares.gt(0)]
    first_long=stamp(int(longorders.first_fill.min()))
    assert first_long.startswith('2024-08-22')
    assert {(s,len(g),int(g.r4_status.eq('READY').sum())) for s,g in panel.groupby('strategy')}=={('MICRO-CROSS',2003,196),('LONG-HORIZON-CROSS',998,3)}
    assert len(archive)==len(wanted)*20 and names.exact_archive_key_exists.all()
    assert int(panel.primary_first_failure.ne('ACCEPTED').sum())==2802
    assert not ((names.model_on_time)&(names.model_available>names.event_id.map(dict(zip(panel.event_id,panel.decision))))).any()
    for p,rec in before.items():assert sha(Path(p))==rec['sha256'] and Path(p).stat().st_mtime_ns==rec['mtime_ns']
    for p,rec in original.items():assert sha(Path(p))==rec['sha256'] and Path(p).stat().st_mtime_ns==rec['mtime_ns']
    qa={'status':'PARTIAL_SOURCE_GAPS','count_parity':'PASS','events':len(panel),'ticker_events':len(names),'exact_archive_identities':'PASS_NO_SYNTHETIC_ORIGIN',
        'original_r4_and_code_hashes_unchanged':'PASS','original_source_audit_files':len(original),'first_long_fill_UTC':first_long,
        'same_slot_new_control_maturities_within60min':new_maturities,'no_account_engine_import_or_execution':True,'no_model_inference':True,
        'signal_lifetime_after_rescheduled_decision':'NOT_DEFINED_IN_R4','provider_actual_arrival_times':'NOT_AVAILABLE; inherited 2-minute bar receipt assumption',
        'capital_per_rejected_event':'UNOBSERVABLE_FROM_SAVED_FIELDS','model_ineligible_feature_cause':'NOT_RECONSTRUCTED_NO_NEURAL_FEATURE_REBUILD',
        'elapsed_seconds':time.perf_counter()-start,'peak_RSS_native':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'documents':{p:'READ' if Path(p).exists() else 'NOT_AVAILABLE' for p in documents}}
    (out/'SOURCE_AND_R4_HASH_AUDIT.json').write_text(json.dumps(before,indent=2)+'\n')
    (out/'DIAGNOSTIC_QA.json').write_text(json.dumps(qa,indent=2)+'\n')
    print(json.dumps(qa),flush=True)
    return qa


if __name__=='__main__':
    import os
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args();os.chdir(ROOT);run(args.out)
