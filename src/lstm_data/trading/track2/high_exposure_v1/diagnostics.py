"""Additional compact, report-only projections; no engine or trading inputs change."""
from __future__ import annotations

from pathlib import Path
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from ..final_directional_slate.risk_inputs import RiskInputs
from ..rapid_v1.sources import RawMarket
from ..stage012.model_registry import SYMBOLS
from .io import ARMS, STRATEGIES, digest, load, publish
from .report import col, csv, number


def real_prefix_check(run: Path, allocation: pd.DataFrame) -> None:
    """Check saved weekly scores against independently streamed prior daily closes."""
    weekly=allocation.loc[allocation.strategy.eq('LONG-HORIZON-CROSS')&allocation.arm.eq('EQUAL')&allocation.score.notna()].copy()
    weekly['year']=pd.to_datetime(col(weekly,'origin')*60,unit='s',utc=True).dt.year
    origins=set()
    for _,g in weekly.groupby('year'):
        origins.update([int(g.origin.min()),int(g.origin.max())])
    targets={datetime.fromtimestamp(t*60,timezone.utc).date().isoformat():t for t in origins}
    factors=np.ones(20);history=[];rows=[];splits={}
    for event in load(Path('configs/hf1m_p019_verified_event_facts_v1.json'))['events']:
        if event['kind']=='SPLIT':splits.setdefault(event['date'],[]).append((SYMBOLS.index(event['ticker']),float(event['factor_denominator'])))
    market=RawMarket()
    for day in market.days():
        if not targets or day.date>max(targets):break
        for j,ratio in splits.get(day.date,[]):factors[j]*=ratio
        if day.date in targets:
            chosen=weekly.loc[weekly.origin.eq(targets[day.date])]
            for r in chosen.to_dict('records'):
                j=int(r['ticker'])
                expected=float(np.log(history[-22][j]/history[-126][j]))
                assert np.isfinite(expected) and np.isclose(expected,r['score'],rtol=0,atol=1e-14)
                rows.append({'date':day.date,'ticker':SYMBOLS[j],'origin':int(r['origin']),
                    'prior_close_observations':len(history),'expected_score':expected,'saved_score':r['score'],'status':'PASS'})
        history.append(np.where(day.valid[-1],day.closes[-1]*factors,np.nan))
    publish(run/'REAL_PREFIX_SIGNAL_QA.json',{'status':'PASS' if rows else 'NO_ACCEPTED_SCORED_WEEKLY_TRACE',
        'checked_stock_scores':len(rows),'origins':len(origins),'rows':rows,
        'scope':'FIRST_AND_LAST_ACCEPTED_WEEKLY_REVIEW_PER_YEAR; OBSERVED_RAW_CLOSES_PLUS_ORIGINAL_SIGNAL_SPLIT_FACTORS'})


def supplement(run: Path) -> None:
    """Project saved events, exposure, duration and common forecast bins without replay."""
    daily=pd.read_parquet(run/'DAILY_NAV_EXPOSURE.parquet')
    orders=pd.read_parquet(run/'PHYSICAL_ORDER_SUMMARIES.parquet')
    opportunities=pd.read_parquet(run/'COMMON_OPPORTUNITIES.parquet')
    allocation=pd.read_parquet(run/'OPPORTUNITY_AND_ALLOCATION.parquet')
    durations=pd.DataFrame(load(run/'HOLDING_DURATIONS.json'))
    bins=pd.DataFrame(load(run/'FORECAST_BIN_PNL.json'))
    opportunities['year']=opportunities.date.str[:4]
    coverage=[]
    for key,g in opportunities.groupby(['strategy','year','nominal_slot']):
        coverage.append({'strategy':str(key[0]),'year':str(key[1]),'slot_ET':str(key[2]),
            'scheduled_events':len(g),'accepted_events':int(g.status.eq('READY').sum()),
            'deferred_events':int(g.status.ne('READY').sum()),
            'with_missing_q':int(g.reasons.str.contains('MISSING_OR_UNAVAILABLE_Q').sum()),
            'with_stale_price':int(g.reasons.str.contains('STALE_PRICE').sum()),
            'with_direction_capacity_failure':int(g.reasons.str.contains('DIRECTION_OR_CAPACITY_FAILURE').sum()),
            'inflight_holds':int(g.reasons.str.contains('COMMON_IN_FLIGHT_ORDER_HOLD').sum()),
            'missing_selected_notional_status':'NOT_IDENTIFIABLE_FROM_SAVED_FIELDS; directional identities and missing ticker reasons retained'})
    csv(run,'COMMON_GATE_BY_YEAR_AND_SLOT.csv',coverage)
    risk=RiskInputs();rows=[]
    times=pd.to_datetime(risk.data['origin']*60,unit='s',utc=True).tz_convert('America/New_York')
    slots=times.hour*60+times.minute
    for year in range(2021,2025):
        for slot in sorted(set(slots)):
            mask=(times.year==year)&(slots==slot)
            values=risk.data['g'][mask]
            rows.append({'year':year,'slot_ET':f'{slot//60:02d}:{slot%60:02d}','source_origins':int(mask.sum()),'stock_origins':int(mask.sum()*20),
                'original_magnitudes':int(np.isfinite(risk.data['magnitude'][mask]).sum()),
                'all_four_finite_q_before_receipt_gate':int(np.isfinite(values).all(axis=2).sum()),
                'scope':'ALL_ORIGINAL_SAVED_OPPORTUNITIES; ACTUAL_DECISION_AVAILABILITY_GATE_IN_COMMON_LEDGER'})
    csv(run,'ORIGINAL_FORECAST_COVERAGE_BY_YEAR_SLOT.csv',rows)
    local=pd.to_datetime(col(orders,'decision')*60,unit='s',utc=True).dt.tz_convert('America/New_York')
    orders['year']=local.dt.year
    orders['decision_hour_ET']=local.dt.hour
    orders['notional']=pd.to_numeric(col(orders,'executed_notional'))
    grouped=orders.groupby(['account_id','year','decision_hour_ET','kind','status']).agg(
        orders=('order_id','size'),orders_filled=('filled_shares',lambda x:int((x>0).sum())),
        fill_portions=('portions','sum'),shares=('filled_shares','sum'),notional_USD=('notional','sum'))
    csv(run,'EXECUTION_COUNTS_BY_TIME_AND_KIND.csv',grouped.reset_index())
    holding=[];mark=[];weights=[]
    for strategy in STRATEGIES:
        for arm in ARMS:
            account=strategy+'_'+arm
            d=daily.loc[daily.account_id.eq(account)]
            h=durations.loc[durations.account_id.eq(account)].copy()
            h['completed_sessions']=h.exit_session-h.entry_session
            closed=h.loc[h.exit_session.notna()]
            planned=h.loc[h.reason.eq('MEMBERSHIP')&h.exit_session.notna()]
            holding.append({'account_id':account,'closed_inventory_spells':len(closed),'censored_inventory_spells':int(h.exit_session.isna().sum()),
                'mean_closed_sessions':number(closed.completed_sessions.mean()),'median_closed_sessions':number(closed.completed_sessions.median()),
                'p90_closed_sessions':number(closed.completed_sessions.quantile(.9)),'longest_closed_sessions':number(closed.completed_sessions.max()),
                'normal_membership_closes_before_10':int(planned.completed_sessions.lt(10).sum()) if strategy=='LONG-HORIZON-CROSS' else None,
                'scope':'PHYSICAL_NONZERO_INVENTORY_SPELL; HARD_RISK_CLOSES_SEPARATE_FROM_NORMAL_MEMBERSHIP'})
            nav=pd.to_numeric(col(d,'nav'));long=pd.to_numeric(col(d,'long_value'));short=pd.to_numeric(col(d,'short_value'))
            mark.append({'account_id':account,'sessions':len(d),'mean_close_gross':number(((long+short+abs(pd.to_numeric(col(d,'special_value'))))/nav).mean()),
                'mean_close_net':number(((long-short+pd.to_numeric(col(d,'special_value')))/nav).mean()),
                'mean_close_borrow_notional':number(short.mean()),'mean_close_borrow_fraction':number((short/nav).mean()),
                'mean_close_cash':number(pd.to_numeric(col(d,'cash')).mean()),'source_missing_stock_minutes':int(d.source_missing_minutes.sum()),
                'scope':'CLOSE_MARK_DIAGNOSTIC; NOT_RTH_TIME_WEIGHTED_EXPOSURE'})
            a=allocation.loc[allocation.account_id.eq(account)]
            weights.append({'account_id':account,'accepted_stock_decisions':len(a),'threshold_suppressed_decisions':int((~a.order_created).sum()),
                'weight_cap_bindings':int((abs(a.pre_waterfill_target_USD)>abs(a.target_USD)+1e-7).sum()),
                'mean_abs_target_fraction':number((abs(a.target_USD)/a.nav).mean()),
                'mean_abs_deviation_fraction':number((abs(a.deviation_USD)/a.nav).mean())})
    csv(run,'HOLDING_SURVIVAL.csv',holding);csv(run,'DAILY_MARK_DIAGNOSTICS.csv',mark);csv(run,'WEIGHT_AND_BAND_DIAGNOSTICS.csv',weights)
    pairs=[]
    for strategy in STRATEGIES:
        for arm in ARMS[:3]:
            for label in sorted(set(bins.bin)):
                s=bins.loc[bins.account_id.eq(strategy+'_S2C_RISK')&bins.bin.eq(label)]
                c=bins.loc[bins.account_id.eq(strategy+'_'+arm)&bins.bin.eq(label)]
                pairs.append({'strategy':strategy,'control':arm,'last_accepted_predicted_bin':label,
                    'S2C_net_PnL':number(s.net_PnL_USD.iloc[0]),'control_net_PnL':number(c.net_PnL_USD.iloc[0]),
                    'delta_net_PnL':number(s.net_PnL_USD.iloc[0]-c.net_PnL_USD.iloc[0]),
                    'scope':'ADDITIVE_ACTUAL_MARKED_PNL_BIN; NOT_REALIZED_240M_LABEL_OR_FUNDED_COUNTERFACTUAL'})
    csv(run,'LULL_PAIRED_INCREMENTAL_PNL.csv',pairs)
    real_prefix_check(run,allocation)
    (run/'DIAGNOSTIC_LIMITATIONS.md').write_text('''These are post-execution projections of the unchanged eight books.

Time-of-day order/filled-volume counts are available. Intraday marked price/action
P&L by clock slot is NOT_IDENTIFIABLE_FROM_SAVED_FIELDS: compact daily stock
attribution does not retain an intraday wealth journal. Do not assign all holding
P&L to its order hour. Intended notional at rejected common refreshes is likewise
not retained; selected identities and individual ticker failure reasons are saved.

Physical inventory survival is not virtual lot attribution. Mandatory hard-cap
reductions may close before ten sessions; normal membership closes may not. End
positions are censored. Daily close exposure is separate from exact received-mark
RTH integrals. Missing-source marks are carried accounting marks and counted as
stale, never manufactured observations. Bin P&L attaches to last accepted causal
forecast state until replacement, not the forecast's 240-minute endpoint. Original
prefix twentieth percentile is unavailable. No new causal threshold is fitted.

No independent Stage 6 audit, broker locates, historical NBBO or action-receipt
certification. Conservative 150% short collateral and conditionally available
twenty-name borrow can constrain deployment. Optional controls remain unexecuted.
''')
    publish(run/'REPORT_ONLY_CODE.json',{'files':{str(p):digest(p) for p in [Path(__file__),Path(__file__).with_name('report.py')]},
        'role':'POST_EXECUTION_ONLY; execution code hashes separately sealed in EXECUTED_CODE.json'})
