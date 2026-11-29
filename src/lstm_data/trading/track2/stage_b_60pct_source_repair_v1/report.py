"""Independent compact-ledger QA and descriptive Stage B decision matrix."""
from __future__ import annotations

from pathlib import Path
import gzip
import hashlib
import json

import numpy as np
import pandas as pd

from ..high_exposure_v1.book import D
from ..high_exposure_v1.report import col,display,number
from ..final3_risk_attribution.metrics import performance
from ..stage012.model_registry import SYMBOLS
from .common import ARMS,STRATEGIES,CACHE,HOME,load,publish,verify_sources,epoch
from .inputs import Inputs


def csv(run: Path, name: str, rows) -> None:
    path=run/name
    if path.exists():raise FileExistsError(path)
    pd.DataFrame(rows).to_csv(path,index=False,float_format='%.12g')


def pack_holdings(run: Path) -> None:
    """Losslessly pack this run's known generated inventory spells after QA."""
    if not run.resolve().is_relative_to(HOME.resolve()):raise ValueError('ONLY_NEW_STAGE_B_OUTPUT_MAY_BE_PACKED')
    source=run/'HOLDING_DURATIONS.json';target=run/'HOLDING_DURATIONS.json.gz'
    original=source.read_bytes()
    packed=gzip.compress(original,compresslevel=9,mtime=0)
    with target.open('xb') as stream:stream.write(packed)
    assert gzip.decompress(target.read_bytes())==original
    publish(run/'HOLDING_ARCHIVE_RECEIPT.json',{'status':'LOSSLESS_BYTE_PARITY_PASS','original_name':source.name,
        'archive':target.name,'original_bytes':len(original),'archive_bytes':len(packed),
        'decompressed_SHA256':hashlib.sha256(original).hexdigest(),'rows':len(json.loads(original)),
        'scope':'ONLY_OWN_GENERATED_STAGE_B_SPELLS; ORIGINAL_SOURCE_AND_RUN_FILES_UNTOUCHED'})
    source.unlink()


def source_window_bounds(run: Path, daily: pd.DataFrame, events: pd.DataFrame) -> list[dict]:
    """No-carry nominal60% time bound; no assumed prices, NAV or feasible fills."""
    rows=[];micro=events.loc[events.strategy.eq(STRATEGIES[0])]
    calendar=daily.drop_duplicates('date').sort_values('date')
    for r in calendar.to_dict('records'):
        e=micro.loc[micro.date.eq(r['date'])].sort_values('origin');minutes=int(r['rth_minutes'])
        row={'date':r['date'],'year':str(r['date'])[:4],'RTH_minutes':minutes,'clock_window_minutes':minutes-80}
        for name,mask in [('capacity',e.common_eligible.ge(10)),('admitted',e.status.eq('READY'))]:
            z=e.loc[mask];window=0
            if len(z):
                first=z.iloc[0];opened=int(first.origin)-(60 if first.nominal_slot=='10:30' else 240)
                window=opened+minutes-14-(int(first.decision)+1)
            row[name+'_window_minutes']=window
        rows.append(row)
    frame=pd.DataFrame(rows);out=[]
    for year,g in [(str(y),v) for y,v in frame.groupby('year')]+[('ALL',frame)]:
        den=number(g.RTH_minutes.sum())
        out.append({'year':year,'sessions':len(g),'RTH_minutes':int(den),
            **{k+'_gross_ceiling':.6*number(g[k+'_window_minutes'].sum())/den for k in ['clock','capacity','admitted']},
            'status':'NONEXECUTED_NO_CARRY_NOMINAL60_TIME_BOUND; PERFECT_FULL_FILL_NOT_ASSUMED_ACTUAL',
            'limitations':'NO_MARK_DRIFT; NO_PRICE_OR_VOLUME_CAPACITY_PROOF; UNPLANNED_CARRY_EXCLUDED'})
    csv(run,'MICRO_SOURCE_WINDOW_BOUNDS.csv',out);return out


def funded_sizing_audit(run: Path, allocations: pd.DataFrame, orders: pd.DataFrame) -> None:
    """Separate source-ready sizing evaluations from filled and band-held exposure."""
    normal=orders.loc[orders.kind.isin(['MEMBERSHIP','WEIGHT'])]
    lookup={tuple(r[k] for k in ['account_id','origin','ticker']):r for r in allocations.to_dict('records')}
    order_lookup={tuple(r[k] for k in ['account_id','origin','ticker']):r for r in normal.to_dict('records')}
    filled=set(tuple(r[k] for k in ['account_id','origin','ticker']) for r in normal.loc[normal.filled_shares.gt(0)].to_dict('records'))
    coverage=[];differences=[]
    x=allocations.copy();x['year']=[pd.Timestamp(int(t)*60,unit='s',tz='UTC').strftime('%Y') for t in x.origin]
    x['actual_source_fill']=[(r['account_id'],r['origin'],r['ticker']) in filled for r in x.to_dict('records')]
    x['existing_inventory_evaluated']=x.current_USD.ne(0)
    for (account,year),g in x.groupby(['account_id','year']):
        coverage.append({'account_id':account,'year':year,'source_accepted_events':g.origin.nunique(),'selected_stock_decisions':len(g),
            'events_with_actual_source_fill':g.loc[g.actual_source_fill,'origin'].nunique(),
            'stock_decisions_with_source_fill':int(g.actual_source_fill.sum()),
            'events_evaluating_preexisting_inventory':g.loc[g.existing_inventory_evaluated,'origin'].nunique(),
            'funded_stock_sizing_evaluations':int((g.actual_source_fill|g.existing_inventory_evaluated).sum()),
            'definition':'GENUINE_EXACT_FORECAST; ACTUAL_FILL_OR_PREEXISTING_INVENTORY; NOT_FULL_HOLD_VARIANCE'})
    for strategy in STRATEGIES:
        for arm in ARMS[:3]:
            saccount=strategy+'_S2C_RISK';caccount=strategy+'_'+arm
            sk={(t,j) for account,t,j in filled if account==saccount};ck={(t,j) for account,t,j in filled if account==caccount}
            for label,keys,other in [('S2C_ONLY_SOURCE_FILL',sk-ck,caccount),('CONTROL_ONLY_SOURCE_FILL',ck-sk,saccount)]:
                counts={}
                for t,j in keys:
                    key=(other,t,j);otherorder=order_lookup.get(key);otherallocation=lookup.get(key)
                    if otherorder is not None:
                        reason='OTHER_ARM_ORDER_ZERO_FILLED:'+str(otherorder['last_constraint'])
                    elif otherallocation is not None:
                        reason='OTHER_ARM_BAND:'+str(otherallocation['band_status']) if otherallocation['band_status']!='ALLOWED' else 'OTHER_ARM_ZERO_INTEGER_DELTA' if otherallocation['requested_shares']==otherallocation['executed_shares_at_decision'] else 'UNEXPLAINED_MISSING_EXPECTED_ORDER'
                    else:reason='OTHER_ARM_NONMEMBER_NO_CLOSE_ORDER_DIFFERENT_PRIOR_PHYSICAL_INVENTORY'
                    counts[reason]=counts.get(reason,0)+1
                for reason,count in sorted(counts.items()):differences.append({'strategy':strategy,'control':arm,'direction':label,'reason':reason,'count':count,
                    'scope':'LOGICAL_ORIGIN_TICKER_KEYS; QUANTITIES_AND_BAND_DECISIONS_ARE_ARM_SPECIFIC'})
    csv(run,'FUNDED_SIZING_COVERAGE.csv',coverage);csv(run,'PHYSICAL_DIFFERENCE_EXPLANATIONS.csv',differences)


def detail_tables(run: Path, events: pd.DataFrame, orders: pd.DataFrame,
                  allocations: pd.DataFrame, years: list[dict], bins: pd.DataFrame) -> None:
    """Source funnels and physical path diagnostics; never changes any funded path."""
    failure=[];selection=[];paths=[];yearpairs=[];lullpairs=[];traces=[];capacity=[]
    for (strategy,year),g in events.groupby(['strategy','year']):
        rejected=int(g.status.ne('READY').sum());primary=g.primary_failure.value_counts()
        assert int(primary.drop('ACCEPTED',errors='ignore').sum())==rejected
        for reason,count in primary.items():
            failure.append({'strategy':strategy,'year':year,'grain':'EXCLUSIVE_PRIMARY','reason':reason,'count':int(count),'scheduled':len(g),'rejected':rejected})
        flags=g.loc[g.reasons.ne(''),'reasons'].str.split('|').explode().value_counts()
        for reason,count in flags.items():
            failure.append({'strategy':strategy,'year':year,'grain':'OVERLAPPING_FLAGS_DO_NOT_SUM','reason':reason,'count':int(count),'scheduled':len(g),'rejected':rejected})
        ready=g.loc[g.status.eq('READY')]
        selection.append({'strategy':strategy,'year':year,'scheduled':len(g),'accepted':len(ready),
            'mean_eligible_names':number(g.common_eligible.mean()),'accepted_with_displacement':int(ready.selection_displaced_names.gt(0).sum()),
            'mean_new_names_vs_signal_only_ten':number(ready.selection_displaced_names.mean()) if len(ready) else None,
            'startup_daily_retries':int(g.weekly_startup_retry.sum()),'weekly_reviews':int(g.membership_review.sum()),
            'effect':'AVAILABILITY_CONDITIONED_UNIVERSE; NOT_ALPHA_EVIDENCE'})
        for slot,z in g.groupby('nominal_slot'):
            counts={'full_common_capacity':0,'without_classical_capacity_bound':0,'without_model_capacity_bound':0,'without_market_capacity_bound':0}
            for r in z.to_dict('records'):
                signal=int(r['signal_mask']);model=int(r['model_mask']);classical=int(r['rolling_mask'])&int(r['ewma_mask']);market=int(r['market_mask'])
                for name,mask in [('full_common_capacity',signal&model&classical&market),('without_classical_capacity_bound',signal&model&market),
                                  ('without_model_capacity_bound',signal&classical&market),('without_market_capacity_bound',signal&model&classical)]:
                    counts[name]+=int(mask.bit_count()>=10)
            capacity.append({'strategy':strategy,'year':year,'slot':slot,'scheduled':len(z),**counts,
                'scope':'NONEXECUTED_SOURCE_CAPACITY_BOUNDS_ONLY; NOT_RELAXED_POLICY_OR_FUNDING; CONDITIONAL_SHORTS'})
    for strategy in STRATEGIES:
        so=orders.loc[orders.strategy.eq(strategy)&orders.kind.isin(['MEMBERSHIP','WEIGHT'])]
        for arm in ARMS[:3]:
            sets=[]
            for label in ['S2C_RISK',arm]:
                z=so.loc[so.arm.eq(label)&so.filled_shares.gt(0)]
                sets.append(set(zip(z.origin,z.decision,z.ticker,z.kind)))
            paths.append({'strategy':strategy,'control':arm,'S2C_filled_stock_order_keys':len(sets[0]),'control_filled_stock_order_keys':len(sets[1]),
                'both_filled_keys':len(sets[0]&sets[1]),'only_S2C_filled_keys':len(sets[0]-sets[1]),'only_control_filled_keys':len(sets[1]-sets[0]),
                'meaning':'PHYSICAL_TARGET_AND_BAND_PATHS_DIFFER_BY_SIZE; NOT_UNMATCHED_DIRECTION_ADMISSION'})
            for year in ['2021','2022','2023','2024']:
                s=next(r for r in years if r['strategy']==strategy and r['arm']=='S2C_RISK' and r['year']==year)
                c=next(r for r in years if r['strategy']==strategy and r['arm']==arm and r['year']==year)
                row: dict={'strategy':strategy,'control':arm,'year':year}
                for k in ['net_PnL_USD','Sharpe','drawdown_severity','ES95_loss','mean_RTH_gross','forecast_covered_gross']:
                    row['delta_'+k]=s[k]-c[k] if s[k] is not None and c[k] is not None else None
                yearpairs.append(row)
            for label in bins.bin.unique():
                s=bins.loc[bins.account_id.eq(strategy+'_S2C_RISK')&bins.bin.eq(label),'net_PnL_USD']
                c=bins.loc[bins.account_id.eq(strategy+'_'+arm)&bins.bin.eq(label),'net_PnL_USD']
                lullpairs.append({'strategy':strategy,'control':arm,'bin':label,'delta_actual_marked_PnL_USD':number(s.iloc[0]-c.iloc[0]),
                    'scope':'ACCOUNTING_BUCKET_ONLY; BORROW_CAN_REBIND_AT_FLUSH; BIN20_UNAVAILABLE',
                    'per_bin_net_status':'HOLD_PENDING_BORROW_BIN_REBIND; TOTAL_ACCOUNT_NET_EXACT; NO_BIN_NET_CLAIM'})
    for strategy in STRATEGIES:
        e=events.loc[events.strategy.eq(strategy)].sort_values('origin')
        for label,z in [('FIRST_ACCEPTED',e.loc[e.status.eq('READY')]),('FIRST_DEFERRED',e.loc[e.status.ne('READY')]),
                        ('FIRST_WEEKLY_REFRESH',e.loc[e.membership_review]),('FIRST_DISPLACED',e.loc[e.selection_displaced_names.gt(0)&e.status.eq('READY')])]:
            if len(z):traces.append({'type':label,**z.iloc[0].to_dict()})
    for label,z in [('SOURCE_ORDER_ZERO_FILL',orders.loc[orders.filled_shares.eq(0)&orders.kind.isin(['MEMBERSHIP','WEIGHT'])]),
                    ('PARTIAL_ORDER',orders.loc[orders.filled_shares.gt(0)&orders.unfilled_shares.ne(0)])]:
        if len(z):traces.append({'type':label,**z.sort_values('decision').iloc[0].to_dict()})
    for strategy in STRATEGIES:
        z=allocations.loc[allocations.strategy.eq(strategy)].sort_values(['origin','ticker','arm'])
        if len(z):
            t=int(z.origin.iloc[0]);j=int(z.ticker.iloc[0])
            for r in z.loc[z.origin.eq(t)&z.ticker.eq(j)].to_dict('records'):traces.append({'type':'PAIRED_SAME_ORIGIN_SIZE_CONTEXT',**r})
    constraints=[]
    for (account,kind,reason),g in orders.groupby(['account_id','kind','last_constraint']):
        constraints.append({'account_id':account,'kind':kind,'last_observed_constraint':reason,'orders':len(g),
            'zero_fill_orders':int(g.filled_shares.eq(0).sum()),'partly_filled_orders':int((g.filled_shares.gt(0)&g.unfilled_shares.ne(0)).sum()),
            **{name:int(g[name].sum()) for name in ['liquidity_failed_attempts','capital_failed_attempts','tenure_failed_attempts','size_reduced_attempts']},
            'interpretation':'ATTEMPT_FLAGS_OVERLAP; LAST_CONSTRAINT_IS_NOT_A_UNIQUE_COUNTERFACTUAL_CAUSE'})
    spells_path=run/'HOLDING_DURATIONS.json'
    spells=pd.DataFrame(load(spells_path) if spells_path.exists() else json.loads(gzip.decompress((run/'HOLDING_DURATIONS.json.gz').read_bytes())));holding=[]
    for account,g in spells.groupby('account_id'):
        closed=g.loc[g.exit_session.notna()]
        length=closed.exit_session-closed.entry_session
        holding.append({'account_id':account,'closed_physical_inventory_spells':len(closed),'open_censored_spells':int(g.exit_session.isna().sum()),
            'median_closed_sessions':number(length.median()) if len(length) else None,'maximum_closed_sessions':number(length.max()) if len(length) else None,
            'scope':'PHYSICAL_NONZERO_INVENTORY_SPELLS_NOT_VIRTUAL_LOTS; MICRO_CAN_BE_SAME_SESSION'})
    csv(run,'FIRST_FAILURE_AND_OVERLAP.csv',failure);csv(run,'SELECTION_DISPLACEMENT.csv',selection)
    csv(run,'PHYSICAL_PATH_DIVERGENCE.csv',paths);csv(run,'YEARLY_S2C_DELTAS.csv',yearpairs)
    csv(run,'LULL_PAIRED_DIFFERENCES.csv',lullpairs);publish(run/'BOUNDED_AUDIT_EXAMPLES.json',traces)
    csv(run,'ORDER_CONSTRAINT_CONTEXT.csv',constraints);csv(run,'PHYSICAL_HOLDING_SUMMARY.csv',holding)
    csv(run,'SOURCE_CAPACITY_ISOLATION.csv',capacity)


def verify(run: Path, inputs_run: Path, sessions: int=1005) -> dict:
    daily=pd.read_parquet(run/'DAILY_NAV_EXPOSURE.parquet');a=pd.read_parquet(run/'OPPORTUNITY_AND_ALLOCATION.parquet')
    o=pd.read_parquet(run/'PHYSICAL_ORDER_SUMMARIES.parquet');events=pd.read_parquet(run/'COMMON_OPPORTUNITIES.parquet')
    assert set(daily.account_id)=={s+'_'+arm for s in STRATEGIES for arm in ARMS}
    assert len(daily)==sessions*8;cal=None;checks=[]
    for account,g in daily.groupby('account_id'):
        dates=list(g.date);assert len(dates)==sessions and dates==sorted(set(dates))
        if cal is None:cal=dates
        assert dates==cal;maximum=0.
        for row in g.to_dict('records'):
            nav=D(row['nav']);assert nav>0 and row['status']=='OBSERVED'
            expenses=sum((D(row[x]) for x in ['commission','spread','impact','borrow','funding']),D(0))
            residual=nav-D(100000)-D(row['price_pnl'])-D(row['action_pnl'])+expenses
            balance=nav-D(row['cash'])-D(row['claims'])-D(row['physical_value'])-D(row['special_value'])
            side=sum((D(row[x+'_price_PnL'])+D(row[x+'_action_PnL'])-D(row[x+'_cost']) for x in ['LONG','SHORT']),D(0))
            assert max(abs(residual),abs(balance),abs(side-(nav-D(100000))))<D('1e-7')
            maximum=max(maximum,abs(float(residual)),abs(float(balance)))
            assert row['measurable_minutes']<=row['rth_minutes']
            assert row['forecast_covered_gross_fraction_minutes']<=row['gross_fraction_minutes']+1e-8
        checks.append({'account_id':str(account),'sessions':sessions,'maximum_residual_USD':maximum,'status':'PASS'})
    risk=Inputs(inputs_run)
    if len(a):
        i=np.asarray([risk.index[int(t)] for t in a.origin],dtype=np.int64);j=col(a,'ticker').to_numpy(int);arms=np.asarray([ARMS.index(str(x)) for x in a.arm])
        assert np.allclose(col(a,'q').to_numpy(float),risk.data['g'][i,j,arms],atol=1e-14,rtol=0)
        assert (a.forecast_available<=a.decision).all() and (a.control_latest<a.decision).all()
        assert a.q.between(.5,1.5).all()
        for _,g in a.groupby(['strategy','origin']):
            assert len(g)==40 and g.arm.nunique()==4
            keys=[set(zip(q.ticker,q.side)) for _,q in g.groupby('arm')];assert all(s==keys[0] for s in keys)
        for _,g in a.groupby(['account_id','origin']):
            assert len(g)==10 and len(set(g.ticker))==10
            for side in [1,-1]:
                v=g.loc[g.side.eq(side)];assert len(v)==5
                assert np.isclose(abs(col(v,'target_USD')).sum(),.3*number(v.nav.iloc[0]),atol=1e-7)
                assert (abs(v.target_USD)<=.09*v.nav+1e-7).all()
    assert not events.duplicated(['strategy','origin']).any()
    assert (events.decision==events.origin+5).all() and (events.signal_available<=events.decision).all()
    assert (events.signal_origin<=events.origin).all()
    # Weekly source ages must remain within the current scheduled week, never914sessions.
    long=events.loc[events.strategy.eq(STRATEGIES[1])]
    assert ((long.origin-long.signal_origin)<=7*1440).all()
    if len(o):
        filled=o.loc[o.filled_shares.gt(0)]
        assert (filled.first_fill>filled.decision).all() and (filled.last_fill<=filled.expiry).all()
        assert (o.filled_shares+abs(o.unfilled_shares)==abs(o.requested_shares)).all()
        facts=load(Path('configs/hf1m_p019_verified_event_facts_v1.json'))['events']
        end=epoch(str(daily.date.max())+'T23:59:00+00:00')
        for book in load(run/'ENDING_INVENTORY.json'):
            q=np.zeros(20,np.int64)
            for r in filled.loc[filled.account_id.eq(book['account_id'])].to_dict('records'):
                j=int(r['ticker']);amount=int(r['signed_filled_shares'])
                assert np.sign(amount)==np.sign(r['requested_shares'])
                for f in facts:
                    if f['kind']=='SPLIT' and f['ticker']==SYMBOLS[j] and int(r['last_fill'])<epoch(f['date']+'T00:00:00+00:00')<=end:
                        amount*=int(f['factor_denominator'])
                q[j]+=amount
            assert np.array_equal(q,np.asarray(book['quantity'],np.int64))
    for r in load(run/'SAMPLED_EXECUTIONS.json'):
        if r.get('special'):continue
        assert r['origin']<=r['parent_decision']<=r['decision']<r['effective']
        assert r['posted']==r['effective']+3 and r['volume_available']<=r['decision']
        assert abs(r['quantity'])<=r['volume_cap'] and D(r['raw'])>0
    bins=pd.DataFrame(load(run/'FORECAST_BIN_PNL.json'));binres=0.
    for account,g in bins.groupby('account_id'):
        nav=number(daily.loc[daily.account_id.eq(account)].iloc[-1].nav)
        binres=max(binres,abs(number(g.net_PnL_USD.sum())-(nav-100000)))
    assert binres<1e-5
    return {'status':'PASS','cases':8,'sessions_per_book':sessions,'accounts':checks,'exact_forecast_control_and_membership':'PASS',
        'side_budget_30_30_namecap9':'PASS_TARGETS; OBSERVED_MARK_DRIFT_REPORTED','weekly_startup_source_age':'PASS_MAX7CALENDAR_DAYS',
        'all_normal_order_chronology_and_inventory':'PASS','bounded_child_volume_receipt_samples':'PASS',
        'forecast_bin_residual_USD':binres,'source_audit':verify_sources(inputs_run)}


def report(run: Path) -> None:
    qa=verify(run,run)
    d=pd.read_parquet(run/'DAILY_NAV_EXPOSURE.parquet');orders=pd.read_parquet(run/'PHYSICAL_ORDER_SUMMARIES.parquet')
    a=pd.read_parquet(run/'OPPORTUNITY_AND_ALLOCATION.parquet');events=pd.read_parquet(run/'COMMON_OPPORTUNITIES.parquet')
    attr=pd.read_parquet(run/'DAILY_STOCK_ATTRIBUTION.parquet')
    exact={str(k):str(g.iloc[-1].nav) for k,g in d.groupby('account_id')}
    for k in ['nav','cash','claims','restricted','physical_value','special_value','price_pnl','action_pnl','commission','spread','impact','borrow','funding']:
        d[k]=pd.to_numeric(col(d,k))
    for k in ['executed_notional','raw_notional','commission','spread','impact']:orders[k]=pd.to_numeric(col(orders,k))
    samples=load(run/'SAMPLED_EXECUTIONS.json');special=[x for x in samples if x.get('special')]
    publish(run/'SPECIAL_EXECUTIONS.json',special)
    results=[];years=[];funnel=[];cost=[];stress=[]
    for account,g in d.groupby('account_id',sort=True):
        last=g.iloc[-1];strategy=str(last.strategy);arm=str(last.arm);minutes=number(g.measurable_minutes.sum())
        nav=col(g,'nav').to_numpy(float);m,_=performance(nav,list(g.date));gross=number(g.gross_fraction_minutes.sum())/minutes
        o=orders.loc[orders.account_id.eq(account)];ev=events.loc[events.strategy.eq(strategy)]
        active=number(g.active_measured_minutes.sum());cover=number(g.forecast_covered_gross_fraction_minutes.sum())/minutes
        totalcost=sum(number(last[k]) for k in ['commission','spread','impact','borrow','funding'])
        specialrows=[x for x in special if x['account_id']==account]
        specialnotional=sum(abs(number(x['quantity']))*number(x['raw'])+np.sign(number(x['quantity']))*(number(x['spread'])+number(x['impact'])) for x in specialrows)
        turnover=number(o.executed_notional.sum())+specialnotional
        threshold=.45 if strategy==STRATEGIES[0] else .54;nonzero=number(g.invested_minutes.gt(0).mean())
        passed=gross>=threshold and (strategy==STRATEGIES[0] or nonzero>=.9)
        first=o.loc[o.filled_shares.gt(0),'first_fill'];firstsource=ev.loc[ev.status.eq('READY'),'decision']
        stats={'account_id':str(account),'strategy':strategy,'arm':arm,'net_USD_exact':str(D(exact[str(account)])-D(100000)),
            'terminal_NAV_exact':exact[str(account)],'mean_RTH_gross':gross,'mean_RTH_long':number(g.long_fraction_minutes.sum())/minutes,
            'mean_RTH_short':number(g.short_fraction_minutes.sum())/minutes,'mean_RTH_net':number(g.net_fraction_minutes.sum())/minutes,
            'mean_active_window_gross':number(g.active_gross_fraction_minutes.sum())/active if active else None,
            'forecast_covered_gross':cover,'forecast_covered_any_time':number(g.forecast_covered_any_minutes.sum())/minutes,
            'fully_forecast_covered_time':number(g.fully_forecast_covered_minutes.sum())/minutes,
            'RTH_minutes':int(g.rth_minutes.sum()),'measured_RTH_minutes':int(minutes),'unmeasurable_minutes':int(g.rth_minutes.sum())-int(minutes),
            'stale_inventory_minutes':int(g.stale_inventory_minutes.sum()),'nonzero_session_fraction':nonzero,'invested_sessions':int(g.invested_minutes.gt(0).sum()),
            'invested_RTH_fraction':number(g.invested_minutes.sum())/minutes,'mean_long_names':number(g.long_count_minutes.sum())/minutes,'mean_short_names':number(g.short_count_minutes.sum())/minutes,
            'long_names_below5_fraction':number(g.long_names_below5_minutes.sum())/minutes,'short_names_below5_fraction':number(g.short_names_below5_minutes.sum())/minutes,
            'near30_long_fraction':number(g.near_30_long_minutes.sum())/minutes,'near30_short_fraction':number(g.near_30_short_minutes.sum())/minutes,
            'near60_gross_fraction':number(g.near_60_gross_minutes.sum())/minutes,'maximum_observed_gross':number(g.max_gross_fraction.max()),
            'gross_drift_minutes':int(g.gross_above_60_minutes.sum()),'name_drift_minutes':int(g.name_above_9_minutes.sum()),
            'mean_free_cash_fraction':number(g.cash_free_fraction_minutes.sum())/minutes,'mean_close_reserved_short_cash':number(g.restricted.mean()),
            'orders':len(o),'orders_filled':int(o.filled_shares.gt(0).sum()),'zero_fill_orders':int(o.filled_shares.eq(0).sum()),'partially_unfilled_orders':int(o.unfilled_shares.ne(0).sum()),
            'fill_portions':int(o.portions.sum()),'special_action_fill_portions':len(specialrows),'actual_turnover_USD':turnover,'turnover_over_mean_NAV':turnover/float(nav.mean()),
            'total_cost_USD':totalcost,'first_source_decision':int(firstsource.min()) if len(firstsource) else None,'first_physical_fill':int(first.min()) if len(first) else None,
            'first_funded_session':str(g.loc[g.invested_minutes.gt(0),'date'].min()),'exposure_goal':threshold,'exposure_status':'PASS' if passed else 'EXPOSURE_NOT_ACHIEVED',
            **{k+'_USD':number(last[k]) for k in ['price_pnl','action_pnl','commission','spread','impact','borrow','funding']}}
        # Reachable intended holding window includes next-open entry AND next-open flat.
        stats['MICRO_intended_window_ceiling']=.6*number((g.rth_minutes-80).sum())/number(g.rth_minutes.sum()) if strategy==STRATEGIES[0] else None
        stats['MICRO_entry_to_close_no_carry_ceiling']=.6*number((g.rth_minutes-66).sum())/number(g.rth_minutes.sum()) if strategy==STRATEGIES[0] else None
        ceiling=stats['MICRO_intended_window_ceiling']
        stats['target_clock_status']='TARGET_CLOCK_INFEASIBLE' if ceiling is not None and ceiling<.45 else 'REACHABLE_BEFORE_SOURCE_AND_EXECUTION_CONSTRAINTS'
        grossyears=number(g.gross_dollar_minutes.sum())/(252*390)
        stats['net_per_1M_gross_dollar_years_nonexecuted']=m['net_PnL_USD']*1e6/grossyears if grossyears else None
        results.append({**m,**stats})
        cost.append({'account_id':str(account),'net':m['net_PnL_USD'],**{k:number(last[k]) for k in ['price_pnl','action_pnl','commission','spread','impact','borrow','funding']}})
        initial=100000.
        for year,y in g.groupby(g.date.str[:4]):
            mm,_=performance(col(y,'nav').to_numpy(float),list(y.date),initial);initial=number(y.nav.iloc[-1]);den=number(y.measurable_minutes.sum())
            ey=ev.loc[ev.year.eq(str(year))];oy=o.loc[o.decision.between(epoch(str(year)+'-01-01T00:00:00+00:00'),epoch(str(int(str(year))+1)+'-01-01T00:00:00+00:00')-1)]
            ay=a.loc[a.account_id.eq(account)&a.origin.isin(ey.origin)]
            years.append({'account_id':str(account),'strategy':strategy,'arm':arm,'year':str(year),**mm,'mean_RTH_gross':number(y.gross_fraction_minutes.sum())/den,
                'forecast_covered_gross':number(y.forecast_covered_gross_fraction_minutes.sum())/den,'nonzero_sessions':int(y.invested_minutes.gt(0).sum()),
                'sessions':len(y),'source_accepted':int(ey.status.eq('READY').sum()),'allocation_stock_decisions':len(ay),'actual_fill_orders':int(oy.filled_shares.gt(0).sum())})
            for stage,count in {'scheduled':len(ey),'rankable_5x5':int(ey.rankable.ge(10).sum()),'common_eligible_5x5':int(ey.common_eligible.ge(10).sum()),
                'source_accepted':int(ey.status.eq('READY').sum()),'requested_stock_decisions':len(ay),'order_intended':int(ay.order_created.sum()),
                'submitted_membership_weight_orders':int(oy.kind.isin(['MEMBERSHIP','WEIGHT']).sum()),'all_physical_orders':len(oy),'physical_orders_with_fills':int(oy.filled_shares.gt(0).sum()),
                'partially_unfilled_orders':int(oy.unfilled_shares.ne(0).sum()),'funded_sessions':int(y.invested_minutes.gt(0).sum()),
                'sessions_with_end_inventory':int(y.physical_names.gt(0).sum()),
                'source_rejected':int(ey.status.ne('READY').sum()),'band_suppressed_stock_decisions':int(ay.band_status.ne('ALLOWED').sum())}.items():
                funnel.append({'account_id':str(account),'year':str(year),'stage':stage,'count':count,'scheduled_event_denominator':len(ey),'session_denominator':len(y),
                    'scope':'COUNTS_HAVE_EXPLICIT_GRAIN; NOT_ALL_STAGES_SHARE_DENOMINATOR'})
        friction=number(last.commission+last.spread+last.impact)
        stress.append({'account_id':str(account),'scenario':'1.5X_FIXED_PATH_FRICTION','net_USD':m['net_PnL_USD']-.5*friction,'status':'NONEXECUTABLE_ACCOUNTING_SENSITIVITY_NO_CASH_REFUNDING'})
        if strategy==STRATEGIES[0]:stress.append({'account_id':str(account),'scenario':'MICRO_5PLUS5_FIXED_PATH','net_USD':m['net_PnL_USD']-(5/3-1)*number(last.spread+last.impact),'status':'NONEXECUTABLE_ACCOUNTING_SENSITIVITY'})
    csv(run,'RESULTS_8_BOOKS.csv',results);csv(run,'YEARLY_RESULTS_AND_EXPOSURE.csv',years);csv(run,'COST_AND_ACTION_ATTRIBUTION.csv',cost)
    csv(run,'FUNNEL_AND_EXPOSURE_REASONS.csv',funnel);csv(run,'UNCHANGED_PATH_SENSITIVITY.csv',stress)
    csv(run,'SOURCE_GATE_WATERFALL.csv',events)
    csv(run,'OBSERVED_SHORTFALL_CONTEXT.csv',load(run/'EXPOSURE_SHORTFALL_CONTEXT.json'))
    csv(run,'ORDER_FAILURE_COUNTS.csv',load(run/'FAILURE_COUNTS.json'))
    pairs=[]
    for strategy in STRATEGIES:
        s=next(r for r in results if r['strategy']==strategy and r['arm']=='S2C_RISK')
        for arm in ARMS[:3]:
            c=next(r for r in results if r['strategy']==strategy and r['arm']==arm)
            row: dict={'strategy':strategy,'control':arm}
            for k in ['net_PnL_USD','Sharpe','Sortino','drawdown_severity','ES95_loss','annual_volatility','mean_RTH_gross','forecast_covered_gross','turnover_over_mean_NAV','total_cost_USD','price_pnl_USD','action_pnl_USD']:
                row['S2C_'+k]=s[k];row['control_'+k]=c[k];row['delta_'+k]=s[k]-c[k] if s[k] is not None and c[k] is not None else None
            across=all(next(y for y in years if y['account_id']==s['account_id'] and y['year']==str(yr))['source_accepted']>=12 for yr in range(2021,2025))
            row['paired_status']='PAIRED_DESCRIPTIVE_VALID' if across and abs(s['mean_RTH_gross']-c['mean_RTH_gross'])<=.05 else 'HOLD_COVERAGE_OR_GROSS_DIVERGENCE'
            row['high_utilization_claim']='SUPPORTED_OCCUPANCY_GATE' if s['exposure_status']=='PASS' and c['exposure_status']=='PASS' else 'HOLD_OCCUPANCY_GOAL_MISSED'
            row['net_assessment']='S2C_BETTER_NET_DESCRIPTIVE' if s['net_PnL_USD']>c['net_PnL_USD'] else 'S2C_WORSE_NET_DESCRIPTIVE'
            row['caveats']='NEW_CLASSICAL_RECIPE; AVAILABILITY_CONDITIONED_MEMBERSHIP; CONDITIONAL_SHORTS; HYPOTHETICAL_COSTS; NO_STATISTICAL_DOMINANCE'
            pairs.append(row)
    csv(run,'PAIRWISE_S2C_VS_CONTROLS.csv',pairs)
    # Real archived outcomes only after the funded run, never part of current entry eligibility.
    geo=pd.read_parquet(CACHE/'movement_geometry.parquet');moves=np.load(CACHE/'matured_source_moves.npy',mmap_mode='r')
    lookup={epoch(t):i for i,(t,end) in enumerate(zip(geo.origin_id,geo.exit_end_utc)) if epoch(end)<epoch('2025-01-01T00:00:00+00:00')}
    a['realized_endpoint_abs_log']=[float(abs(moves[lookup[int(t)],int(j)])) if int(t) in lookup else np.nan for t,j in zip(a.origin,a.ticker)]
    a['bin']=np.where(a.mhat<a.b,'BELOW_PREFIX_MEDIAN','AT_OR_ABOVE_PREFIX_MEDIAN');bins=pd.DataFrame(load(run/'FORECAST_BIN_PNL.json'))
    bins['per_bin_net_status']='HOLD_PENDING_BORROW_BIN_REBIND; TOTAL_ACCOUNT_NET_EXACT; NO_BIN_NET_CLAIM'
    lull=[]
    for key,g in a.groupby(['account_id','bin']):
        account,label=map(str,key);bp=bins.loc[bins.account_id.eq(account)&bins.bin.eq(label)]
        lull.append({'account_id':account,'bin':label,'stock_decisions':len(g),'mean_predicted_abs_log':number(g.mhat.mean()),'real_outcome_count':int(g.realized_endpoint_abs_log.notna().sum()),
            'mean_realized_endpoint_abs_log':number(g.realized_endpoint_abs_log.mean()),'mean_q':number(g.q.mean()),'mean_target_abs_weight':number((abs(g.target_USD)/g.nav).mean()),
            'q_10th_percentile':number(g.q.quantile(.1)),'q_median':number(g.q.median()),'q_90th_percentile':number(g.q.quantile(.9)),
            'q_at_lower_clip_fraction':number(g.q.eq(.5).mean()),'q_at_upper_clip_fraction':number(g.q.eq(1.5).mean()),
            'actual_marked_hold_PnL_last_accepted_bin':number(bp.net_PnL_USD.iloc[0]) if len(bp) else None,'BIN20':'LULL_BIN20_UNAVAILABLE',
            'per_bin_net_status':'HOLD_PENDING_BORROW_BIN_REBIND; TOTAL_ACCOUNT_NET_EXACT; NO_BIN_NET_CLAIM',
            'scope':'POSTHOC_ENDPOINT_CALIBRATION_DISTINCT_FROM_ACTUAL_HOLD_PNL; NO_INFERENCE_OR_DIRECTION'})
    csv(run,'LULL_MAGNITUDE_DIAGNOSTICS.csv',lull)
    csv(run,'FORECAST_BIN_PNL.csv',bins)
    attr['net']=attr.price+attr.actions-attr.commission-attr.spread-attr.impact-attr.borrow;attr['symbol']=attr.ticker.map(dict(enumerate(SYMBOLS)))
    attr['year']=attr.date.str[:4];attr['quarter']=pd.to_datetime(col(attr,'date')).dt.to_period('Q').astype(str)
    projections=[];concentration=[]
    for axis in ['symbol','year','quarter']:
        z=attr.groupby(['account_id',axis])[['price','actions','commission','spread','impact','borrow','net']].sum().reset_index()
        for r in z.to_dict('records'):projections.append({'axis':axis,'label':r.pop(axis),**r})
    for account,g in attr.groupby('account_id'):
        ticker=g.groupby('symbol').net.sum().sort_values(ascending=False);top=ticker.loc[ticker>0].head(2)
        concentration.append({'account_id':str(account),'top_two':'|'.join(top.index),'top_two_PnL':number(top.sum()),'net_without_own_top_two_nonexecuted':number(ticker.sum()-top.sum())})
    csv(run,'ATTRIBUTION_BY_STOCK_AND_TIME.csv',projections);csv(run,'CONCENTRATION.csv',concentration)
    # Preserve source coverage grain with policy/event denoms, without eight copies of market data.
    cov=pd.read_parquet(run/'CONTROL_AND_FORECAST_COVERAGE.parquet');coverrows=[]
    for strategy in STRATEGIES:
        x=cov.loc[cov.origin.isin(events.loc[events.strategy.eq(strategy),'origin'])]
        for key,g in x.groupby(['fold','slot','ticker']):
            coverrows.append({'strategy':strategy,'fold':str(key[0]),'slot':str(key[1]),'ticker':SYMBOLS[int(str(key[2]))],'events':len(g),
                'old_control_ready':int(g.old_classic_ready.sum()),'new_control_ready':int(g.new_classic_ready.sum()),'model_ready':int(g.S2C_ready.sum()),
                'n39':int(g.valid_count.eq(39).sum()),'n40':int(g.valid_count.eq(40).sum()),'n59':int(g.valid_count.eq(59).sum()),'n60':int(g.valid_count.eq(60).sum()),
                'mean_ESS':number(g.ESS.mean()),'max_support_age_minutes':int(g.support_wall_age_minutes.max())})
    csv(run,'CONTROL_COVERAGE_BY_POLICY.csv',coverrows)
    detail_tables(run,events,orders,a,years,bins)
    source_window_bounds(run,d,events)
    funded_sizing_audit(run,a,orders)
    publish(run/'QA.json',qa)
    all_exposed=all(r['exposure_status']=='PASS' for r in results);allpaired=all(r['paired_status']=='PAIRED_DESCRIPTIVE_VALID' for r in pairs)
    decision={'source_estimator':'PASS_NEW_VERSION_ORIGINAL_SUPPORT; OPTIONAL_SUPPLEMENT_PIT_HOLD','occupancy_MICRO':'PASS' if all(r['exposure_status']=='PASS' for r in results if r['strategy']==STRATEGIES[0]) else 'EXPOSURE_NOT_ACHIEVED',
        'occupancy_LONG':'PASS' if all(r['exposure_status']=='PASS' for r in results if r['strategy']==STRATEGIES[1]) else 'EXPOSURE_NOT_ACHIEVED',
        'paired_sizing':'DESCRIPTIVE_VALID' if allpaired else 'HOLD','high_utilization_sizing':'SUPPORTED' if all_exposed and allpaired else 'HOLD',
        'twenty_strategy_screen':'GO_SOURCE_OCCUPANCY_ONLY_NOT_AUTHORIZATION' if all_exposed and allpaired else 'HOLD',
        'screen_launched':False,'S2C_incremental':'SEE_SIX_PAIRS_ALL_NEGATIVE_FINDINGS_RETAINED'}
    publish(run/'DECISION_MATRIX.json',decision)
    text='| Policy | EQUAL net | ROLLING net | EWMA net | S2C net |\n| --- | ---: | ---: | ---: | ---: |\n'
    for strategy in STRATEGIES:
        rr=[next(r for r in results if r['strategy']==strategy and r['arm']==arm) for arm in ARMS]
        text+='| '+strategy+' | '+' | '.join(f"${r['net_PnL_USD']:+,.2f}" for r in rr)+' |\n'
    text+='\nEight independent continuous100k books; new60%-gross/9%-name-cap versions, not a paired replication of old100%r4.\n\n'
    text+='\n'.join('- **'+k+'**: '+str(v) for k,v in decision.items())+'\n\n'
    for r in results:text+=f"- {r['account_id']}: actual RTH gross {r['mean_RTH_gross']:.3%}; forecast-covered gross {r['forecast_covered_gross']:.3%}; invested {r['invested_sessions']}/1005 sessions; {r['exposure_status']}; first funding {r['first_funded_session']}.\n"
    for r in pairs:text+=f"\n{r['strategy']} S2C vs {r['control']}: net Δ ${r['delta_net_PnL_USD']:+,.2f}, Sharpe Δ {display(r['delta_Sharpe'],'+.3f')}, DD-loss Δ {r['delta_drawdown_severity']:+.3%}, ES95-loss Δ {r['delta_ES95_loss']:+.3%}, gross Δ {r['delta_mean_RTH_gross']:+.3%}, cost Δ ${r['delta_total_cost_USD']:+,.2f}. {r['paired_status']}; {r['high_utilization_claim']}.\n"
    text+='''
## Interpretation and next remedy

Source candidate capacity is not executed inventory. FUNNEL_AND_EXPOSURE_REASONS,
YEARLY_RESULTS_AND_EXPOSURE and order contexts separate source holds, membership,
bands, requested/submitted/partial/filled and actually held sessions. Shortfall
contexts are observed binding circumstances, not fabricated marginal causal
attribution. Failed/zero-filled/deferred events remain in denominators. All eight
books remain independent; sizes and actual fill paths may differ despite identical
source-admitted signed opportunities. Own-top-two omissions and fixed-path cost
sensitivities are NONEXECUTABLE descriptors, not newly funded scenarios.

The rigorous missing-control repair is a NEW finite40-of-last60 elapsed-slot RMS
version. The original strict60 policy was deliberate and remains archived. Original
b/floor and S2C q/predictions are unchanged. Supplemental historical endpoint pairs
are reconstructed only as candidates: absent independent historical delivery or
revision evidence they are NOT admitted into primary controls. Primary history is
the original finite matured tape. Thus source input comparability is documented,
not a claim that new controls equal the old ones with missing data. ESS/support age
and missingness concentration remain explicit limitations.

The next causal remedy if occupancy misses its diagnostic goal is to measure
the actual dominant source and execution reasons first, verify genuinely historical
supplement availability, and version any broader derivative explicitly. Do not
extend clocks, suppress costs, remove collateral, backfill predictions or initiate
the80-account screen to hide a deficit. Membership availability filtering is an
explicit new universe condition, independent of forecast magnitude values and
future returns; it is not demonstrated alpha from availability selection.

MICRO intended next-open entry10:36 and next-open flat15:46 imply310/390 minutes
on ordinary days. Calendar-weighted ceiling and entry-to-close upper bound are in
RESULTS; partial fills/carry can extend actual residence but are not intentional
occupancy success. LONG may retain positions through missing daily updates. Model-
covered gross/time means actual ordinary-stock inventory whose last ACCEPTED sizing
review's ORIGINAL240-XNYS-minute target endpoint has not passed; a band-suppressed
review is still a sizing evaluation. It is not full-hold variance coverage or a
claim the portfolio must exit at240min. Any-covered and fully-covered time differ;
OGN is not assigned an invented neural forecast. Per-year coverage prevents a
late2024-only investment from masquerading as four funded years.

Legacy signed dividends, splits, MRK/OGN distribution/conditional first-quote CIL,
borrow and end2024 open inventory/claims remain explicit. Special action disposal
uses the original native5+5 contract; ordinary micro orders use3+3. Costs are raw-
print proxies, not measured NBBO; shorts and150% collateral remain conditional,
locates unverified. Stale held marks and unknown special minutes are counted, not
turned into bars. Detailed model-feature invalidity and provider actual receipt
times are unavailable. No2025stock price is read or manufactured end exit added.

F21–F24 is repeatedly inspected, fixed-survivor research with retrospective action
handling. Neither accounting reconciliation nor a GO engineering flag confers
untouched OOS confirmation, statistical superiority, profitable-direction proof
or independent Stage6 audit. Fairly exposed matched negative findings are useful;
sparse source accounting alone cannot validate high-utilization LSTM allocation.

Per-bin net attribution is HOLD: pending borrow can be flushed under a newly
assigned forecast bin. Aggregate account/net bridges remain exact; these bin
buckets do not establish causal per-bin net benefits. Original forecasts,
q/weights and genuine endpoint magnitude diagnostics remain available. Repairing
the optional bin instrument requires flushing under the old bin before switching
in a separately versioned execution; no extra economic run was performed here.
'''
    (run/'STAGE_B_EXPOSURE_FEASIBILITY_AND_FIX_RECOMMENDATIONS.md').write_text(text)
    pack_holdings(run)
