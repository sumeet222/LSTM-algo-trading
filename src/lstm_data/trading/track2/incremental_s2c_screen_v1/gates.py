"""Source and fixed-fixture gates, before any twenty-policy economic screen."""
from __future__ import annotations
from pathlib import Path
import time

import numpy as np
import pandas as pd

from ..high_exposure_v1.book import D
from ..stage_b_60pct_source_repair_v1.engine import Engine as OldEngine
from ..stage_b_60pct_source_repair_v1.inputs import Inputs
from ..final_directional_slate.risk_inputs import RiskInputs
from .common import STAGE_B,POLICIES,ARMS,contract,digest,publish,verify_sources
from .engine import Engine

ECONOMIC=('nav','cash','claims','physical_value','special_value','price_pnl','action_pnl','commission','spread','impact','borrow','funding','restricted','long_value','short_value','LONG_price_PnL','LONG_action_PnL','LONG_cost','SHORT_price_PnL','SHORT_action_PnL','SHORT_cost')
FIXTURES={
 'early2021':{'2021-01-04','2021-01-05','2021-01-06','2021-01-07','2021-01-08'},
 'action2021':{'2021-06-01','2021-06-02','2021-06-03','2021-06-04','2021-06-07'},
 'DST2021':{'2021-03-11','2021-03-12','2021-03-15','2021-03-16','2021-03-17'},
 'earlyclose2022':{'2022-11-18','2022-11-21','2022-11-22','2022-11-23','2022-11-25'},
 'boundary2024':{'2024-12-24','2024-12-26','2024-12-27','2024-12-30','2024-12-31'}}


def compare(old: list[dict], new: list[dict]) -> float:
    assert len(old)==len(new);maximum=D(0)
    for a,b in zip(old,new):
        assert a['account_id']==b['account_id'] and a['date']==b['date']
        for field in ECONOMIC:
            difference=abs(D(str(a[field]))-D(str(b[field])));maximum=max(maximum,difference)
            assert difference<D('1e-7'),('ECONOMIC_INVARIANCE_HOLD',field,a['account_id'],a['date'],difference)
    return float(maximum)


def bin_bridge(engine: Engine) -> list[dict]:
    rows=[]
    for n,b in enumerate(engine.books):
        last=next(r for r in reversed(engine.days) if r['account_id']==b.account_id)
        totals=engine.bin_components[n].sum(axis=0)
        source=[float(last[k]) for k in ['price_pnl','action_pnl','commission','spread','impact','borrow']]
        residual=np.asarray(source)-totals
        assert abs(residual).max()<1e-6,('BIN_COMPONENT_BRIDGE_HOLD',b.account_id,residual)
        rows.append({'account_id':b.account_id,'source_net':float(D(last['nav'])-100000),'bin_net':float(totals[0]+totals[1]-totals[2:].sum()),'maximum_component_residual':float(abs(residual).max()),'specials':'UNKNOWN_BIN_NOT_MODEL_ASSOCIATED','status':'PASS'})
    return rows


def stage1_and_2(run: Path) -> dict:
    started=time.perf_counter();contract(run);verify_sources(run)
    saved=pd.read_parquet(STAGE_B/'COMMON_OPPORTUNITIES.parquet');daily=pd.read_parquet(STAGE_B/'DAILY_NAV_EXPOSURE.parquet')
    counts={}
    for policy,den,num in [('MICRO-CROSS-60',2003,1900),('LONG-HORIZON-CROSS-60',998,901)]:
        x=saved.loc[saved.strategy.eq(policy)];assert len(x)==den and x.status.eq('READY').sum()==num
        counts[policy]={'scheduled':den,'accepted':num}
    for _,x in daily.groupby('account_id'):assert x.loc[x.invested_minutes.gt(0),'date'].min()=='2021-01-04'
    risk=Inputs(STAGE_B);original=RiskInputs()
    for field in ['magnitude','b','floor','available']:
        assert np.array_equal(risk.data[field],original.data[field],equal_nan=True)
    assert np.array_equal(risk.data['g'][:,:,3],original.data['g'][:,:,3],equal_nan=True)
    coverage=pd.read_parquet(STAGE_B/'CONTROL_AND_FORECAST_COVERAGE.parquet');assert (coverage.loc[coverage.new_classic_ready,'valid_count']>=40).all()
    receipts=[];bridges=[]
    for label,dates in FIXTURES.items():
        print('G1/G2 fixture',label,flush=True)
        base=run/'gates'/label/'original';new=run/'gates'/label/'diagnostic';base.mkdir(parents=True);new.mkdir(parents=True)
        archived=OldEngine(base,STAGE_B,dates);old_receipt=archived.run_all()
        candidate=Engine(new,run,('MICRO-CROSS-60','LONG-HORIZON-CROSS-60'),dates,keep_rows=True);new_receipt=candidate.run_all()
        maximum=compare(archived.days,candidate.days)
        assert archived.orders==candidate.full_order_rows,'ORDER_IDENTITY_INVARIANCE_HOLD'
        for a,b in zip(archived.books,candidate.books):assert np.array_equal(a.quantity,b.quantity) and a.claims==b.claims
        bridge=bin_bridge(candidate);bridges.extend([{'fixture':label,**r} for r in bridge])
        # Store only bounded daily financial witnesses, not another full old economics run.
        pd.DataFrame(candidate.days).to_parquet(new/'FIXTURE_DAILY.parquet',index=False,compression='zstd')
        receipts.append({'fixture':label,'dates':sorted(dates),'maximum_financial_difference':maximum,'orders_identical':True,'old':old_receipt,'new':new_receipt,'bin_components':'PASS'})
    # An independent diagnostic-disabled branch on an overnight/action fixture proves
    # no financial flush/cash/order change from the attribution instrumentation itself.
    off=run/'gates/attribution_disabled';off.mkdir(parents=True)
    no_diag=Engine(off,run,('MICRO-CROSS-60','LONG-HORIZON-CROSS-60'),FIXTURES['action2021'],diagnostics=False,keep_rows=True);no_diag.run_all()
    reference=pd.read_parquet(run/'gates/action2021/diagnostic/FIXTURE_DAILY.parquet').to_dict('records')
    assert compare(reference,no_diag.days)<1e-7
    pd.DataFrame(bridges).to_csv(run/'BIN_ATTRIBUTION_BRIDGE.csv',index=False,float_format='%.14g')
    frozen={str(p):digest(p) for p in Path('src/lstm_data/trading/track2/incremental_s2c_screen_v1').glob('*.py') if p.name in ('common.py','signals.py','engine.py')}
    result={'G1':'PASS','G2':'PASS_ACCOUNT_INVARIANCE_AND_BORROW_TIMING','bin_net_status':'BIN_NET_DIAGNOSTIC_HOLD',
        'bin_net_reason':'Received-mark boundary classification is diagnostic decision state, not an exact physical lot/price economic association; special-action value is UNKNOWN. No per-bin NET claim or shortlist input.',
        'stage_b_saved_source_count_parity':counts,'original_forecast_reference_identity':'PASS','supplement_candidates':'PIT_HOLD_UNCHANGED','bin20':'ORIGINAL_LULL_BIN20_UNAVAILABLE; ORIGINAL_MEDIAN_ONLY','fixture_receipts':receipts,'tested_economic_code':frozen,'seconds':time.perf_counter()-started,'source_audit':verify_sources(run),'stage6':'HOLD_UNCHANGED'}
    publish(run/'G1_G2_RECEIPT.json',result)
    if not (run/'BIN_FIX_QA.json').exists():publish(run/'BIN_FIX_QA.json',{'G2_core':'PASS','borrow_timing':'PASS','net_bin_status':'BIN_NET_DIAGNOSTIC_HOLD','reason':result['bin_net_reason'],'old_stage_b':'UNCHANGED_NOT_RELABELED'})
    for name,text in [
        ('STAGE1_SOURCE_AND_OCCUPANCY_PREFLIGHT.md','# G1 PASS\n\nExact original forecasts/b/floor and finite40-of-last60 controls; PIT_HOLD candidates unpromoted. SOURCE_SIGNAL_COVERAGE enumerates all20 policies before economic results. Saved Stage B admissions1900/2003 and901/998, Jan4 funding and five bounded financial/order comparisons verified. Original two signals match; all required clocks, funding, signed actions and common5+5 mechanics remain.45%/54% occupancy references are descriptive, not automatic system failures. See RUN_CONTRACT/G1_G2_RECEIPT for actual code hashes and witnesses. Conditional raw-print/source/short assumptions and Stage6 HOLD remain.\n'),
        ('STAGE2_BIN_ACCOUNTING_FIX.md','# G2 core PASS; BIN_NET_DIAGNOSTIC_HOLD\n\nPending borrow interval support is attributed under the old state before any new bin can relabel it, without moving the original financial flush. Five original/native fixtures and a diagnostic-disabled branch have identical cash/NAV/orders/cost/actions. Band-suppressed source reviews retain binding state; newly created source orders use current original forecast identities. Exact per-bin economic price/lot and special-action association remain unidentifiable, so net/price-bin findings and shortlist inputs are suppressed. Validated borrow-only rows and original-median q/weights/counts remain available. No original20/80 thresholds or original Stage B bin relabeling. BIN_ATTRIBUTION_BRIDGE gives total-component witnesses, not a causal bin certificate.\n')]:
        if not (run/name).exists():(run/name).write_text(text)
    return result


def smoke20(run: Path, label: str='smoke20') -> dict:
    gate=__import__('json').loads((run/'G1_G2_RECEIPT.json').read_text());assert gate['G1']=='PASS' and str(gate['G2']).startswith('PASS')
    # Fixed before results: 15 consecutive XNYS sessions across the MRK/OGN event,
    # ordinary overnight boundaries and weekly reviews (no profit-driven sampling).
    raw=__import__('lstm_data.trading.track2.rapid_v1.sources',fromlist=['RawMarket']).RawMarket()
    dates={str(x)[:10] for x in raw.clock.calendar.loc['2021-05-24':'2021-06-14'].index};assert len(dates)==15
    out=run/label;out.mkdir();e=Engine(out,run,POLICIES,dates,keep_rows=True);receipt=e.run_all()
    assert len(e.days)==15*80 and len(e.books)==80
    for r in e.days:
        cost=sum((D(str(r[k])) for k in ['commission','spread','impact','borrow','funding']),D(0))
        assert abs(D(str(r['nav']))-100000-D(str(r['price_pnl']))-D(str(r['action_pnl']))+cost)<D('1e-7')
    bridges=bin_bridge(e);pd.DataFrame(e.days).to_parquet(out/'FIXTURE_DAILY.parquet',index=False,compression='zstd')
    current={str(p):digest(p) for p in Path('src/lstm_data/trading/track2/incremental_s2c_screen_v1').glob('*.py') if p.name in ('common.py','signals.py','engine.py')}
    row={'status':'PASS','execution':receipt,'bin_bridges':bridges,'bytes':sum(p.stat().st_size for p in out.rglob('*') if p.is_file()),'source_audit':verify_sources(run),'tested_economic_code':current}
    publish(run/(label.upper()+'_RECEIPT.json'),row);return row
