"""Execute all648 q-only controls through source, parity, resource and money gates."""
from __future__ import annotations
import argparse
from datetime import datetime,timezone
import gc
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import traceback
import numpy as np
import pandas as pd
import pyarrow as pa

from ..hybrid_screen_v02.data import Data
from ..hybrid_screen_v02.engine import Engine as Original, Lane
from ..hybrid_screen_v02.fixtures import verify as source_fixtures
from ..hybrid_screen_v02.report import financial_verify, MONEY
from .common import ROOT,PRIOR,CODE,ARMS,VALID,freeze,verify_sources,budget,write_json,peak_rss
from .risk import Provider
from .engine import Engine
from .storage import Sink,verify_file
from .report import Reports
from .state import digest as state_digest


def gates(run: Path,qa: dict) -> None:
    lines=['# Actual gates and reference parity','', '|Gate|Actual status|','|---|---|']
    lines += [f'|{k}|{qa.get(k,"NOT_REACHED")}| ' for k in ('G0','G1','G2','G3','G4')]
    lines += ['', 'Original216 S2-C references, frozen native signals, physical money/stop kernel and neural C exit ranks remain unchanged. Only current input q is replaced inside a context restored after each arm. Three classical source-only ticker reviews remain held; no exact four-arm causal claim is made for mismatched inputs. Held historical IDs are not zero-return books.',
        '', 'Bounded S2-C parity compares stored daily money and stored pilot order digest plus the authenticated unmodified original-kernel stop-state replay. The archived receipt did not persist a bounded stop-state snapshot; the source-verified old-kernel replay supplies that additional witness, not a falsely claimed saved stop digest.',
        '', 'Exact source/financial/restart/test/resource details in RESOURCE_AND_INTEGRITY.json and CONTROL_SOURCE_QA.json. Any local hypothetical C locked-level counter is withheld; allocation-bound fresh240m exposure/per-lot/bin net remains unavailable. No Stage6/NBBO/locate certification.']
    if 'blocker' in qa:lines+=['','## Blocker',json.dumps(qa['blocker'],indent=2)]
    (run/'GATES_AND_PARITY.md').write_text('\n'.join(lines)+'\n')


def compare_rows(a: list[dict],b: list[dict]) -> dict:
    from decimal import Decimal
    assert len(a)==len(b)
    maximum=Decimal(0)
    for old,new in zip(a,b):
        assert old['account_id']==new['account_id'] and old['date']==new['date']
        for field in MONEY:
            if field in old:
                maximum=max(maximum,abs(Decimal(str(old[field]))-Decimal(str(new[field]))))
    assert maximum<Decimal('1e-7')
    return {'rows':len(a),'maximum_Decimal_difference_USD':str(maximum)}


def parity(data: Data,p: Provider,run: Path) -> dict:
    lanes=[Lane(s,c,m) for s in ('BN-M02','R07') for c in ('F4','W1','W2') for m in ('B','C')]
    new=Engine(data,lanes,p,'S2C_RISK');new_receipt=new.run_days(list(range(20)))
    old=Original(data,lanes);old_receipt=old.run_days(list(range(20)))
    assert new_receipt['order_digest']==old_receipt['order_digest']
    old_saved=json.loads((PRIOR/'RESOURCE_AND_INTEGRITY.json').read_text())
    assert new_receipt['order_digest']==old_saved['pilot_uninterrupted']['order_digest']
    assert new.state_bytes()==old.state_bytes(),'BOUNDED_ORIGINAL_STOP_STATE_HOLD'
    original=pd.read_parquet(PRIOR/'DAILY_NAV.parquet',filters=[('account_id','in',[b.account_id for b in new.books]),('date','<=',data.dates[19])])
    saved=original.sort_values(['date','account_id']).to_dict('records')
    actual=sorted(new.days,key=lambda r:(r['date'],r['account_id']))
    daily=compare_rows(saved,actual)
    pd.DataFrame([{'source':'ADAPTER',**r} for r in new.samples]+[{'source':'AUTHENTICATED_ORIGINAL_KERNEL',**r} for r in old.samples]).to_parquet(run/'TECHNICAL_PARITY_TRACES.parquet',index=False,compression='zstd')
    return {'status':'PASS','stored_original_daily':daily,'original_saved_pilot_order_digest':new_receipt['order_digest'],
        'unchanged_kernel_stop_state_SHA256':hashlib.sha256(old.state_bytes()).hexdigest(),'adapter_state_exact_equal':True,
        'stored_bounded_stop_snapshot':'NOT_SAVED; identical authenticated original code used as replay witness','new':new_receipt,'old':old_receipt}


def pilot(data: Data,p: Provider,run: Path) -> dict:
    start=time.perf_counter()
    first=0
    if not any(data.candidates[i]['M04'] for i in range(20)):
        hits=[i for i in range(1005) if data.candidates[i]['M04']]
        assert hits,'M04_SOURCE_PILOT_HOLD'
        first=max(0,hits[0]-10)
    indices=list(range(first,first+20))
    lanes=[Lane(s,c,m) for s in ('BN-M02','M04') for c in ('F4','W1','W2') for m in ('B','C')]
    sink=Sink(run/'PILOT_BASELINE_ACCOUNTS.parquet',[data.dates[i] for i in indices])
    rows=[];digests=[]
    for arm in ARMS:
        resumed=Engine(data,lanes,p,arm);receipt=resumed.run_days(indices,restart_check=True)
        plain=Engine(data,lanes,p,arm);other=plain.run_days(indices)
        assert resumed.days==plain.days and receipt['order_digest']==other['order_digest']
        assert state_digest(resumed.state_bytes())==state_digest(plain.state_bytes()),'BASELINE_RESTART_VALUE_STATE_HOLD'
        sink.arm=arm;sink.write_table(pa.Table.from_pylist(resumed.days));rows.append(receipt)
        digests.append(state_digest(plain.state_bytes()))
    store=sink.finalize()
    # Independent inherited fixtures already exercise actual partial source fill/actions.
    # Additional baseline state continuity crosses a real year/fold boundary.
    boundary=[i for i,d in enumerate(data.dates) if '2021-12-20'<=d<='2022-01-18']
    for arm in ('EQUAL','EWMA_RISK'):
        aa=Engine(data,[Lane('BN-M02','F4',m) for m in ('B','C')],p,arm)
        bb=Engine(data,[Lane('BN-M02','F4',m) for m in ('B','C')],p,arm)
        ra=aa.run_days(boundary,restart_check=True);rb=bb.run_days(boundary)
        assert aa.days==bb.days and ra['order_digest']==rb['order_digest'] and state_digest(aa.state_bytes())==state_digest(bb.state_bytes())
    projected=store['bytes']*1005/20*648/36
    result={'status':'PASS','accounts':36,'sessions':20,'dates':[data.dates[i] for i in indices],
        'native_M04_candidate_names':sum(len(data.candidates[i]['M04']) for i in indices),
        'arms':rows,'restart_and_uninterrupted_exact':True,'end_state_digests':digests,'store':store,
        'seconds':time.perf_counter()-start,'peak_RSS_bytes':peak_rss(),'full_daily_bytes_linear_ESTIMATE':projected,
        'year_boundary':{'dates':[data.dates[i] for i in boundary],'arms':['EQUAL','EWMA_RISK'],'methods':['B','C'],'exact_restart':'PASS'},
        'not_full_period_financial_results':True}
    if projected+15000000>100000000:
        raise RuntimeError('HOLD_RESOURCE_PILOT_STORAGE_PROJECTION '+str(projected))
    return result


def seal(run: Path,qa: dict,start: float) -> None:
    qa['source_integrity']=verify_sources(run)
    qa['total_pipeline_wall_seconds']=time.perf_counter()-start
    qa['peak_RSS_bytes']=peak_rss()
    qa['code_at_end_SHA256']={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in CODE.glob('*.py')}
    qa['new_model_fits']=qa['new_model_forward_passes']=qa['new_market_downloads']=0
    qa['artifact_SHA256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in run.iterdir() if p.is_file() and p.name!='RESOURCE_AND_INTEGRITY.json'}
    for _ in range(5):
        write_json(run/'RESOURCE_AND_INTEGRITY.json',qa)
        n=budget(run)
        if qa.get('new_result_bytes')==n:break
        qa['new_result_bytes']=n


def execute(run: Path) -> int:
    start=time.perf_counter();freeze(run)
    qa: dict={'G0':'PASS_FROZEN_ORIGINAL_AND_CONTROL_CONTRACT','G1':'NOT_REACHED','G2':'NOT_REACHED','G3':'NOT_REACHED','G4':'NOT_REACHED'}
    gates(run,qa)
    try:
        command=[sys.executable,'-m','pytest','tests/hybrid_sizing_v01','tests/hybrid_screen_v02','tests/track2_high_exposure_v1','tests/stage_b_60pct_source_repair_v1','tests/incremental_s2c_screen_v1','-q']
        tested=subprocess.run(command,capture_output=True,text=True,check=False)
        qa['tests']={'command':command,'returncode':tested.returncode,'stdout':tested.stdout,'stderr':tested.stderr}
        assert tested.returncode==0,'G1_UNIT_HOLD'
        with tempfile.TemporaryDirectory(prefix='hf20-hybrid-sizing-') as scratch:
            scratch_path=Path(scratch);data=Data(scratch_path);qa['source_preparation']=data.prepare()
            qa['scratch_peak_bytes']=sum(p.stat().st_size for p in scratch_path.iterdir() if p.is_file())
            assert qa['scratch_peak_bytes']<=350000000
            provider=Provider(data);qa['control_math']=provider.verify_original_math();qa['source_readiness']=provider.readiness(data,run)
            qa['source_fixtures']=source_fixtures(data)
            qa['S2C_bounded_parity']=parity(data,provider,run)
            qa['G1']='PASS_UNITS_SOURCE_CONTROL_AND_ARCHIVED_S2C_PARITY'
            gates(run,qa)
            qa['G2_pilot']=pilot(data,provider,run);qa['G2']='PASS_36_PATH_SOURCE_PILOT_RESOURCE_RESTART'
            gates(run,qa);write_json(run/'RESOURCE_AND_INTEGRITY.json',qa)
            print('G2_PASS',json.dumps({'pilot_seconds':qa['G2_pilot']['seconds'],'projected_daily_bytes_ESTIMATE':qa['G2_pilot']['full_daily_bytes_linear_ESTIMATE'],'RSS':peak_rss()}),flush=True)
            sink=Sink(run/'DAILY_BASELINE_ACCOUNTS.parquet',data.dates);reports=Reports(run,sink)
            lanes=[Lane(s,c,m) for s in VALID for c in ('F4','W1','W2') for m in ('B','C')]
            qa['G3']='RUNNING_FULL_648';qa['full_arm_runs']=[]
            for arm in ARMS:
                e=Engine(data,lanes,provider,arm,sink)
                receipt=e.run_days(list(range(1005)))
                reports.arm(e)
                qa['full_arm_runs'].append(receipt)
                print('FULL_ARM_COMPLETE',arm,json.dumps(receipt),flush=True)
                write_json(run/'RESOURCE_AND_INTEGRITY.json',qa)
                del e;gc.collect();budget(run)
            qa['daily_storage']=sink.finalize();qa['G3']='COMPLETE_PENDING_SAVED_RECONCILIATION'
            qa['saved_financial_reconciliation']=verify_file(run/'DAILY_BASELINE_ACCOUNTS.parquet')
            assert qa['saved_financial_reconciliation']['accounts']==648
            qa['G3']='PASS_648_CONTINUOUS_RECONCILED'
            qa['results']=reports.finish();qa['G4']='COMPLETE_EXPLORATORY_WITH_SOURCE_MISMATCH_QUALIFICATIONS'
            write_json(run/'LOSSLESS_STORAGE_REPACK.json',{'status':'PASS_INLINE_LOSSLESS_ENCODING','separate_repack_required':False,
                'rows':sink.rows,'schema_money_map':'original money -> encoded__ exact reversible residuals precision100; money_unpack restores every original numeric value',
                'nonmoney_arrow_column_equality':True,'input_numeric_money_SHA256':sink.money_input_digest.hexdigest(),
                'encoded_numeric_money_SHA256':sink.money_encoded_digest.hexdigest(),'no_precision_or_rows_removed':True})
            del reports,sink,provider,data;gc.collect()
        qa['scratch_removed']=not scratch_path.exists()
        gates(run,qa);seal(run,qa,start)
        print('COMPLETE',json.dumps(qa['results']),flush=True)
        return 0
    except Exception as error:
        qa['blocker']={'type':type(error).__name__,'message':str(error),'traceback':traceback.format_exc()}
        qa['status']='HOLD_DEPENDENT_GATES_NOT_BYPASSED'
        qa['scratch_removed']=True
        gates(run,qa);seal(run,qa,start)
        print(json.dumps(qa['blocker'],indent=2),flush=True)
        return 2


def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=('all','verify'))
    parser.add_argument('--run-id',default='hf20_hybrid_36x6_3classical_weight_controls_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
    args=parser.parse_args();assert Path(args.run_id).name==args.run_id
    run=ROOT/'reports/experiments'/args.run_id
    if args.command=='all':return execute(run)
    sources=verify_sources(run)
    finance=verify_file(run/'DAILY_BASELINE_ACCOUNTS.parquet')
    statuses=pd.read_csv(run/'SIZING_LANE_STATUS.csv');assert len(statuses)==960
    assert not statuses.duplicated(['algorithm_id','lane','sizing']).any()
    print(json.dumps({'source':sources,'financial':finance,'status_counts':statuses.status.value_counts().to_dict(),'bytes':budget(run)},indent=2))
    return 0


if __name__=='__main__':
    raise SystemExit(main())
