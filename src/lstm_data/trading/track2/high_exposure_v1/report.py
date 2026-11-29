"""Post-execution accounting/risk diagnostics from compact ledgers, never trading feedback."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

from ..final_directional_slate.risk_inputs import RiskInputs
from ..final3_risk_attribution.metrics import nonexecutable_proxy, performance, simple_returns
from ..stage012.model_registry import SYMBOLS
from .book import D
from .io import ARMS, STRATEGIES, load, publish, verify_sources


def col(frame: pd.DataFrame, name: str) -> pd.Series:
    result = frame[name]
    if not isinstance(result,pd.Series):
        raise ValueError("AMBIGUOUS_COLUMN "+name)
    return result


def number(value: object) -> float:
    return float(str(value))


def display(value: float | None, spec: str) -> str:
    """Flat or uninvested books have undefined risk ratios, never manufactured zeros."""
    return "N/A" if value is None or not math.isfinite(value) else format(value,spec)


def csv(run: Path, name: str, rows: list[dict] | pd.DataFrame) -> None:
    path = run/name
    if path.exists():
        raise FileExistsError(path)
    pd.DataFrame(rows).to_csv(path,index=False,float_format="%.12g")


def verify(run: Path, expected_sessions: int = 1005) -> dict:
    daily = pd.read_parquet(run/"DAILY_NAV_EXPOSURE.parquet")
    allocations = pd.read_parquet(run/"OPPORTUNITY_AND_ALLOCATION.parquet")
    orders = pd.read_parquet(run/'PHYSICAL_ORDER_SUMMARIES.parquet')
    if allocations.empty:
        # A fully deferred smoke fold has zero rows, not made-up zero-valued trades.
        kinds={'account_id':'str','strategy':'str','arm':'str','side':'int64','ticker':'int64','origin':'int64',
            'decision':'int64','forecast_available':'int64','control_latest':'int64',
            'q':'float64','mhat':'float64','b':'float64','floor':'float64','target_USD':'float64','nav':'float64'}
        allocations=pd.DataFrame({k:pd.Series(dtype=v) for k,v in kinds.items()})
    if orders.empty:
        orders=pd.DataFrame({k:pd.Series(dtype='str' if k=='account_id' else 'int64') for k in
            ['account_id','filled_shares','first_fill','last_fill','decision','expiry','requested_shares','attempts','portions','signed_filled_shares','ticker']})
    books = load(run/"ENDING_INVENTORY.json")
    checks=[]
    assert len(books)==8 and daily.account_id.nunique()==8 and len(daily)==8*expected_sessions
    calendar=None
    for account,d in daily.groupby("account_id",sort=True):
        dates=list(d.date)
        assert dates==sorted(set(dates)) and len(dates)==expected_sessions
        if calendar is None:calendar=dates
        assert calendar==dates
        maximum=0.
        for row in d.to_dict("records"):
            nav = D(row['nav'])
            assert row['status']=='OBSERVED' and nav>0
            residual=nav-D(100000)-D(row['price_pnl'])-D(row['action_pnl'])+sum((D(row[k]) for k in ['commission','spread','impact','borrow','funding']),D(0))
            balance=nav-D(row['cash'])-D(row['claims'])-D(row['physical_value'])-D(row['special_value'])
            side_net=sum((D(row[side+'_price_PnL'])+D(row[side+'_action_PnL'])-D(row[side+'_cost']) for side in ['LONG','SHORT']),D(0))
            assert abs(side_net-(nav-D(100000)))<D('1e-7')
            assert abs(residual)<D('1e-7') and abs(balance)<D('1e-7')
            maximum=max(maximum,abs(float(residual)),abs(float(balance)))
        checks.append({'account_id':str(account),'sessions':len(dates),'max_residual_USD':maximum,'status':'PASS'})
    assert (allocations.forecast_available<=allocations.decision).all()
    assert (allocations.control_latest<allocations.decision).all()
    assert allocations.q.between(.5,1.5).all()
    risk=RiskInputs()
    ix=np.asarray([risk.index[int(t)] for t in allocations.origin],dtype=np.int64)
    ticker=col(allocations,'ticker').to_numpy(int)
    arm=np.asarray([ARMS.index(str(a)) for a in allocations.arm],dtype=np.int64)
    assert np.allclose(col(allocations,'q').to_numpy(float),risk.data['g'][ix,ticker,arm],rtol=0,atol=1e-14)
    for saved,source in [('mhat','magnitude'),('b','b'),('floor','floor')]:
        assert np.allclose(col(allocations,saved).to_numpy(float),risk.data[source][ix,ticker],rtol=0,atol=1e-14)
    for _,g in allocations.groupby(['account_id','origin']):
        assert len(g.ticker.unique())==len(g) and set(g.side)=={-1,1}
        for side in (1,-1):
            s=g.loc[g.side.eq(side)]
            assert np.allclose(abs(col(s,'target_USD')).sum(),.5*number(s.nav.iloc[0]),atol=1e-7)
            assert (abs(s.target_USD)<=.15*s.nav+1e-7).all()
    # Every accepted common origin has the same stock/sign identities in every arm.
    for _,g in allocations.groupby(['strategy','origin']):
        keys=[set(zip(x.ticker,x.side)) for _,x in g.groupby('arm')]
        assert len(keys)==4 and all(x==keys[0] for x in keys)
    for row in load(run/'SAMPLED_EXECUTIONS.json'):
        if row.get('special'):continue
        assert row['effective']>row['decision']>=row['origin']
        assert row['posted']==row['effective']+3 and row['volume_available']<=row['decision']
        assert abs(int(row['quantity']))<=row['volume_cap'] and number(row['raw'])>0
    filled=orders.loc[orders.filled_shares.gt(0)]
    assert (filled.first_fill>filled.decision).all() and (filled.last_fill<=filled.expiry).all()
    assert (filled.last_fill>=filled.first_fill).all() and (filled.filled_shares<=abs(filled.requested_shares)).all()
    assert (filled.attempts>=filled.portions).all()
    assert (np.sign(col(filled,'signed_filled_shares'))==np.sign(col(filled,'requested_shares'))).all()
    split_events=[r for r in load(Path('configs/hf1m_p019_verified_event_facts_v1.json'))['events'] if r['kind']=='SPLIT']
    end_boundary=int(pd.Timestamp(str(daily.date.max()),tz='UTC').timestamp()//60)+1440
    for book in books:
        reconstructed=np.zeros(20,dtype=np.int64)
        for row in filled.loc[filled.account_id.eq(book['account_id'])].to_dict('records'):
            quantity=int(row['signed_filled_shares']);j=int(row['ticker'])
            for event in split_events:
                boundary=int(pd.Timestamp(event['date'],tz='UTC').timestamp()//60)
                if SYMBOLS[j]==event['ticker'] and int(row['last_fill'])<boundary<end_boundary:
                    quantity*=int(event['factor_denominator'])
            reconstructed[j]+=quantity
        assert np.array_equal(reconstructed,np.asarray(book['quantity'],dtype=np.int64))
    source=verify_sources(run)
    binrows=pd.DataFrame(load(run/'FORECAST_BIN_PNL.json'))
    binresidual=0.
    for account,g in binrows.groupby('account_id'):
        last=daily.loc[daily.account_id.eq(account)].iloc[-1]
        residual=number(g.net_PnL_USD.sum())-(number(last.nav)-100000)
        binresidual=max(binresidual,abs(residual))
    # Cash-in-lieu cent allocation and float grouping are accounted; no fictitious bin repair.
    result={'status':'PASS','completed_cases':8,'accounts':checks,'calendar_sessions':expected_sessions,
        'common_membership_keys':'PASS','causal_q_and_execution_samples':'PASS','side_waterfill':'PASS',
        'all_allocation_forecast_control_exact_keys':'PASS',
        'all_order_summary_chronology_and_signed_inventory':'PASS','daily_side_PnL_bridge':'PASS',
        'accepted_allocation_rows_checked':len(allocations),'filled_order_summaries_checked':len(filled),
        'source_audit':source,'forecast_bin_float_residual_USD':binresidual,
        'forecast_bin_status':'PASS' if binresidual<1e-5 else 'ATTRIBUTION_HOLD_RETAIN_RAW_COMPONENTS'}
    return result


def build_report(run: Path, expected_sessions: int = 1005) -> dict:
    qa=verify(run,expected_sessions)
    daily=pd.read_parquet(run/'DAILY_NAV_EXPOSURE.parquet')
    orders=pd.read_parquet(run/'PHYSICAL_ORDER_SUMMARIES.parquet')
    allocations=pd.read_parquet(run/'OPPORTUNITY_AND_ALLOCATION.parquet')
    opportunities=pd.read_parquet(run/'COMMON_OPPORTUNITIES.parquet')
    attribution=pd.read_parquet(run/'DAILY_STOCK_ATTRIBUTION.parquet')
    exact_terminal_nav={str(account):str(g.iloc[-1].nav) for account,g in daily.groupby('account_id')}
    results=[]; yearly=[]; exposure=[]; episodes=[]; costs=[]; stress=[]
    numeric_keys=['nav','cash','restricted','claims','physical_value','special_value','long_value','short_value','price_pnl','action_pnl','commission','spread','impact','borrow','funding','residual']
    for k in numeric_keys:daily[k]=pd.to_numeric(col(daily,k))
    for k in ['commission','spread','impact','executed_notional','raw_notional']:orders[k]=pd.to_numeric(col(orders,k))
    for account,g in daily.groupby('account_id',sort=True):
        g=g.sort_values('date');last=g.iloc[-1];strategy=str(last.strategy);arm=str(last.arm)
        nav=col(g,'nav').to_numpy(float);dates=list(g.date)
        metrics,dd=performance(nav,dates)
        r=simple_returns(nav)
        rows=pd.DataFrame({'date':pd.to_datetime(col(g,'date')),'r':r,'delta':np.diff(np.r_[100000.,nav])})
        rows['week']=rows.date.dt.to_period('W-SUN').astype(str)
        weeks=rows.groupby('week').agg(r=('r',lambda x:float(np.prod(1+x)-1)),pnl=('delta','sum'))
        o=orders.loc[orders.account_id.eq(account)];minutes=number(g.measurable_minutes.sum());rth=int(g.rth_minutes.sum())
        gross=number(g.gross_fraction_minutes.sum())/minutes
        grossyears=number(g.gross_dollar_minutes.sum())/(252*390)
        expenses=sum(number(last[k]) for k in ['commission','spread','impact','borrow','funding'])
        threshold=.8 if strategy=='MICRO-CROSS' else .9
        stats={'account_id':str(account),'strategy':strategy,'arm':arm,
            'mean_RTH_gross':gross,'mean_RTH_net':number(g.net_fraction_minutes.sum())/minutes,
            'mean_RTH_long':number(g.long_fraction_minutes.sum())/minutes,'mean_RTH_short':number(g.short_fraction_minutes.sum())/minutes,
            'RTH_minutes_expected':rth,'RTH_minutes_measurable':int(minutes),'RTH_minutes_unknown':rth-int(minutes),
            'invested_RTH_fraction':number(g.invested_minutes.sum())/minutes,
            'nonzero_session_fraction':number(g.invested_minutes.gt(0).mean()),'zero_exposure_sessions':int(g.invested_minutes.eq(0).sum()),
            'sessions_mean_gross_ge80':int((g.gross_fraction_minutes/g.measurable_minutes>=.8).sum()),
            'sessions_mean_gross_ge90':int((g.gross_fraction_minutes/g.measurable_minutes>=.9).sum()),
            'mean_concurrent_longs':number(g.long_count_minutes.sum())/minutes,'mean_concurrent_shorts':number(g.short_count_minutes.sum())/minutes,
            'sessions_without_shorts':int(g.short_count_minutes.eq(0).sum()),'gross_drift_minutes':int(g.gross_above_100_minutes.sum()),
            'name_drift_minutes':int(g.name_above_15_minutes.sum()),'stale_inventory_minutes':int(g.stale_inventory_minutes.sum()),
            'mean_free_cash_fraction':number(g.cash_free_fraction_minutes.sum())/minutes,
            'RTH_gross_dollar_years':grossyears,'exposure_goal':threshold,
            'exposure_target_status':'EXPOSURE_TARGET_PASS' if gross>=threshold and (strategy=='MICRO-CROSS' or g.invested_minutes.gt(0).mean()>=.9) else 'SHORTFALL',
            'external_orders':len(o),'orders_with_fills':int(o.filled_shares.gt(0).sum()),'fill_portions':int(o.portions.sum()),
            'order_attempts':int(o.attempts.sum()),'expired_orders':int(o.status.str.contains('EXPIRED').sum()),
            'shares_traded':int(o.filled_shares.sum()),'executed_notional':number(o.executed_notional.sum()),
            'turnover_over_mean_NAV':number(o.executed_notional.sum())/float(nav.mean()),
            'net_per_1M_gross_dollar_years':metrics['net_PnL_USD']*1e6/grossyears if grossyears else None,
            'cost_per_gross_dollar_year':expenses/grossyears if grossyears else None,
            'mandatory_orders':int(o.kind.isin(['HARD_RISK','CARRY_LIQUIDATION','SCHEDULED_FLAT']).sum()),
            'weight_orders':int(o.kind.eq('WEIGHT').sum()),'membership_orders':int(o.kind.eq('MEMBERSHIP').sum()),
            'ending_cash':number(last.cash),'ending_claims':number(last.claims),'ending_physical_value':number(last.physical_value),
            'mean_restricted_cash':number(g.restricted.mean()),'missing_day_marks':int(g.status.ne('OBSERVED').sum())}
        exposure.append(stats)
        result={**metrics,**stats,'net_USD_exact':str(D(exact_terminal_nav[str(account)])-D(100000)),
            'terminal_NAV_USD_exact':exact_terminal_nav[str(account)],
            **{k+'_USD':number(last[k]) for k in ['price_pnl','action_pnl','commission','spread','impact','borrow','funding']},
            'total_cost_USD':expenses,'worst_week_return':number(weeks.r.min()),'worst_week_PnL_USD':number(weeks.pnl.min()),
            'max_ledger_residual_USD':number(g.residual.abs().max()),'status':'COMPLETE_CONDITIONAL_EXECUTION'}
        results.append(result)
        episodes.extend([{'account_id':str(account),**x} for x in dd[:5]])
        initial=100000.
        for year,y in g.groupby(g.date.str[:4],sort=True):
            m,_=performance(col(y,'nav').to_numpy(float),list(y.date),initial)
            yearly.append({'account_id':str(account),'strategy':strategy,'arm':arm,'year':str(year),**m})
            initial=number(y.nav.iloc[-1])
        costs.append({'account_id':str(account),'price_PnL':number(last.price_pnl),'signed_actions':number(last.action_pnl),
            'commission':number(last.commission),'assumed_spread':number(last.spread),'assumed_impact':number(last.impact),
            'borrow':number(last.borrow),'funding':number(last.funding),'net':metrics['net_PnL_USD'],
            **{side+'_net':number(last[side+'_price_PnL'])+number(last[side+'_action_PnL'])-number(last[side+'_cost']) for side in ['LONG','SHORT']}})
        friction=number(last.commission)+number(last.spread)+number(last.impact)
        stress.append({'account_id':str(account),'scenario':'1.5X_FEES_CONCESSION_IMPACT','net_USD':metrics['net_PnL_USD']-.5*friction,'status':'NONEXECUTABLE_UNCHANGED_PATH_FRICTION_ADD_BACK','borrow_unchanged':True})
        if strategy=='MICRO-CROSS':
            stress.append({'account_id':str(account),'scenario':'MICRO_5PLUS5_BPS','net_USD':metrics['net_PnL_USD']-(5/3-1)*(number(last.spread)+number(last.impact)),'status':'NONEXECUTABLE_UNCHANGED_PATH_FRICTION_ADD_BACK','borrow_unchanged':True})
            for rate in [.01,.05]:
                stress.append({'account_id':str(account),'scenario':'BORROW_RATE_DESCRIPTION_'+str(rate),'net_USD':metrics['net_PnL_USD']-(rate/.02-1)*number(last.borrow),'status':'NONEXECUTABLE_RATE_DESCRIPTION_NOT_A_NEW_RUN','borrow_unchanged':False})
    csv(run,'RESULTS_8_ARMS.csv',results);csv(run,'YEARLY_METRICS.csv',yearly);csv(run,'EXPOSURE_AND_TURNOVER.csv',exposure)
    csv(run,'COST_AND_PNL_ATTRIBUTION.csv',costs);csv(run,'UNCHANGED_PATH_SENSITIVITIES.csv',stress)
    publish(run/'DRAWDOWN_EPISODES.json',episodes)
    csv(run,'MISSINGNESS_AND_FAILURES.csv',pd.DataFrame(load(run/'FAILURE_COUNTS.json')))
    csv(run,'COMMON_MISSINGNESS_BY_YEAR.csv',pd.DataFrame(load(run/'COMMON_SKIP_COUNTS.json')))
    # Genuine calibration outcomes read only here, after the funded paths are sealed.
    cache=Path('trading/track2/stage35/completion_v2/audits/cache')
    geometry=pd.read_parquet(cache/'movement_geometry.parquet')
    epochs=pd.DatetimeIndex(geometry.origin_id).to_numpy(dtype='datetime64[ns]').astype(np.int64)//60000000000
    ends=pd.DatetimeIndex(geometry.exit_end_utc)
    index={int(t):i for i,t in enumerate(epochs) if ends[i].year<=2024}
    moves=np.load(cache/'matured_source_moves.npy',mmap_mode='r')
    allocations['realized_endpoint_abs_log']=[float(abs(moves[index[int(origin)],int(ticker)])) if int(origin) in index else np.nan for origin,ticker in zip(allocations.origin,allocations.ticker)]
    allocations['lull_bin']=np.where(allocations.mhat<allocations.b,'BELOW_PREFIX_MEDIAN','AT_OR_ABOVE_PREFIX_MEDIAN')
    allocations['deployed_abs_fraction_at_decision']=abs(allocations.current_USD)/allocations.nav
    lull=[];binpnl=pd.DataFrame(load(run/'FORECAST_BIN_PNL.json'))
    for key,g in allocations.groupby(['strategy','arm','lull_bin']):
        if not isinstance(key,tuple):raise ValueError('GROUP_KEY_SCHEMA')
        strategy,arm,binlabel=map(str,key)
        account=strategy+'_'+arm
        p=binpnl.loc[binpnl.account_id.eq(account)&binpnl.bin.eq(binlabel)]
        lull.append({'strategy':strategy,'arm':arm,'bin':binlabel,'count':len(g),'mean_predicted_abs_log':number(g.mhat.mean()),
            'genuine_endpoint_outcomes':int(g.realized_endpoint_abs_log.notna().sum()),'mean_realized_endpoint_abs_log':number(g.realized_endpoint_abs_log.mean()),
            'mean_target_abs_fraction':number((abs(g.target_USD)/g.nav).mean()),'mean_existing_abs_fraction':number(g.deployed_abs_fraction_at_decision.mean()),
            'last_accepted_forecast_bin_net_PnL_USD':number(p.net_PnL_USD.iloc[0]) if len(p) else None,
            'pnl_scope':'ALL_MARKED_HOLD_PNL_UNTIL_NEXT_ACCEPTED_FORECAST; NOT_240M_INVESTMENT_RETURN',
            'twentieth_percentile_status':'LULL_BIN20_UNAVAILABLE_ORIGINAL_PREFIX_HAS_MEDIAN_ONLY'})
    csv(run,'LULL_STATE_DIAGNOSTICS.csv',lull)
    # Six paired comparisons, no winner search; every absolute value accompanies its delta.
    pairs=[];normalizers=[];overlap=[]
    for strategy in STRATEGIES:
        s=next(r for r in results if r['strategy']==strategy and r['arm']=='S2C_RISK')
        sd=daily.loc[daily.account_id.eq(s['account_id'])]
        for arm in ARMS[:3]:
            c=next(r for r in results if r['strategy']==strategy and r['arm']==arm)
            row={'strategy':strategy,'control':arm,'S2C_account':s['account_id'],'control_account':c['account_id']}
            keys=['net_PnL_USD','Sharpe','Sortino','annual_volatility','drawdown_severity','ES95_loss','ES99_loss','mean_RTH_gross','mean_RTH_net','mean_RTH_long','mean_RTH_short','net_per_1M_gross_dollar_years','total_cost_USD','turnover_over_mean_NAV','price_pnl_USD','action_pnl_USD']
            for k in keys:
                row['S2C_'+k]=s[k];row['control_'+k]=c[k]
                row['delta_'+k]=s[k]-c[k] if s[k] is not None and c[k] is not None else None
            for year in range(2021,2025):
                sm=next((x for x in yearly if x['account_id']==s['account_id'] and x['year']==str(year)),None)
                cm=next((x for x in yearly if x['account_id']==c['account_id'] and x['year']==str(year)),None)
                if sm and cm:row['delta_return_'+str(year)]=sm['total_return']-cm['total_return']
            gain=row['delta_net_PnL_USD'];lower_gross=row['delta_mean_RTH_gross']<-.01
            risk_better=any(s[k] is not None and c[k] is not None and s[k]<c[k] for k in ['drawdown_severity','ES95_loss']) or (s['Sharpe'] is not None and c['Sharpe'] is not None and s['Sharpe']>c['Sharpe'])
            if abs(row['delta_mean_RTH_gross'])>.05:
                verdict='HOLD'
            elif gain>0:
                verdict='S2C_INCREMENTAL_POSITIVE' if risk_better and not lower_gross else 'S2C_LOSS_REDUCTION_ONLY'
            elif risk_better:
                verdict='S2C_RISK_BENEFIT_ONLY'
            else:verdict='S2C_NO_BENEFIT'
            row['assessment']=verdict;row['interpretation']='DESCRIPTIVE_REPEATED_SAMPLE; ALL_WORSENED_METRICS_RETAINED'
            pairs.append(row)
            for kind,key in [('MEAN_RTH_GROSS','mean_RTH_gross'),('VOLATILITY','annual_volatility')]:
                normalizers.append({'strategy':strategy,'control':arm,'kind':kind,**nonexecutable_proxy(simple_returns(col(sd,'nav').to_numpy(float)),list(sd.date),c[key],s[key],kind)})
            sets=[]
            for account in [s['account_id'],c['account_id']]:
                p=orders.loc[orders.account_id.eq(account)&orders.filled_shares.gt(0)]
                sets.append(set(zip(p.origin,p.decision,p.ticker,p.kind)))
            overlap.append({'strategy':strategy,'control':arm,'S2C_filled_keys':len(sets[0]),'control_filled_keys':len(sets[1]),'intersection':len(sets[0]&sets[1]),'S2C_only':len(sets[0]-sets[1]),'control_only':len(sets[1]-sets[0]),'scope':'physical_order_event_keys; size_and_actual_path_can_differ'})
    csv(run,'S2C_VS_CONTROLS_6_PAIRS.csv',pairs);csv(run,'NONEXECUTABLE_EXPOSURE_NORMALIZATION.csv',normalizers);csv(run,'PHYSICAL_PATH_DIVERGENCE.csv',overlap)
    # Stock/quarter/side contributions remain exact projections of the same ledger.
    attribution['symbol']=attribution.ticker.map(dict(enumerate(SYMBOLS)))
    attribution['net']=attribution.price+attribution.actions-attribution.commission-attribution.spread-attribution.impact-attribution.borrow
    attribution['quarter']=pd.to_datetime(col(attribution,'date')).dt.to_period('Q').astype(str)
    projections=[];concentration=[]
    for axis in ['symbol','quarter']:
        summed=attribution.groupby(['account_id','strategy','arm',axis])[['price','actions','commission','spread','impact','borrow','net']].sum()
        if not isinstance(summed,pd.DataFrame):raise ValueError('GROUP_TABLE_SCHEMA')
        grouped=summed.reset_index()
        for r in grouped.to_dict('records'):projections.append({'axis':axis,'label':r.pop(axis),**r})
    for r in costs:
        for side in ['LONG','SHORT']:projections.append({'account_id':r['account_id'],'axis':'side','label':side,'net':r[side+'_net']})
    for account,g in attribution.groupby('account_id'):
        ticker=g.groupby('symbol').net.sum().sort_values(ascending=False)
        total=number(ticker.sum());top=ticker.loc[ticker>0].head(2);bottom=ticker.tail(2)
        concentration.append({'account_id':str(account),'net_USD':total,'top_two':'|'.join(top.index),'top_two_PnL':number(top.sum()),'worst_two':'|'.join(bottom.index),'worst_two_PnL':number(bottom.sum()),'net_without_own_top_two':total-number(top.sum()),'scope':'ARITHMETIC_ONLY_NOT_FUNDED_COUNTERFACTUAL'})
    csv(run,'ALLOCATION_ATTRIBUTION.csv',projections);csv(run,'CONCENTRATION.csv',concentration)
    intent_deltas=[]
    for key,g in allocations.groupby(['strategy','origin','ticker']):
        if not isinstance(key,tuple):raise ValueError('GROUP_KEY_SCHEMA')
        strategy,origin,j=str(key[0]),int(str(key[1])),int(str(key[2]))
        s=g.loc[g.arm.eq('S2C_RISK')].iloc[0]
        for arm in ARMS[:3]:
            c=g.loc[g.arm.eq(arm)].iloc[0]
            intent_deltas.append({'strategy':strategy,'control':arm,'origin':int(origin),'ticker':int(j),'S2C_weight':number(s.target_USD/s.nav),'control_weight':number(c.target_USD/c.nav),'delta_weight':number(s.target_USD/s.nav-c.target_USD/c.nav)})
    pd.DataFrame(intent_deltas).to_parquet(run/'PAIRED_WEIGHT_DIFFERENCES.parquet',index=False,compression='zstd')
    publish(run/'RECONCILIATION_AND_QA.json',qa)
    summary=['| Strategy | EQUAL net | ROLLING net | EWMA net | S2C net | S2C Sharpe / DD loss |','| --- | ---: | ---: | ---: | ---: | --- |']
    for strategy in STRATEGIES:
        rs=[next(r for r in results if r['strategy']==strategy and r['arm']==arm) for arm in ARMS]
        summary.append('| '+strategy+' | '+' | '.join(f"${r['net_PnL_USD']:+,.2f}" for r in rs)+' | '+display(rs[-1]['Sharpe'],'.3f')+' / '+display(rs[-1]['drawdown_severity'],'.2%')+' |')
    text='\n'.join(summary)+'\n\nEight independent continuous $100k MATCHED books; new designs, not old final-three replication.\n\n'
    for p in pairs:
        text+=f"- **{p['strategy']} S2C vs {p['control']} — {p['assessment']}**: net Δ ${p['delta_net_PnL_USD']:+,.2f}; Sharpe Δ {display(p['delta_Sharpe'],'+.3f')}; DD loss Δ {p['delta_drawdown_severity']:+.3%}; ES95 loss Δ {p['delta_ES95_loss']:+.3%}; gross Δ {p['delta_mean_RTH_gross']:+.3%}; price Δ ${p['delta_price_pnl_USD']:+,.2f}; signed actions Δ ${p['delta_action_pnl_USD']:+,.2f}; costs Δ ${p['delta_total_cost_USD']:+,.2f}.\n"
    for strategy in STRATEGIES:
        rs=[r for r in results if r['strategy']==strategy]
        text+='\n'+strategy+': '+', '.join(f"{r['arm']} mean gross {r['mean_RTH_gross']:.2%} ({r['exposure_target_status']})" for r in rs)+'. '
        text+='Exposure is measured from every received-mark RTH interval, with exact known/unknown minute denominators. Common missing inputs block all four refreshes; integer shares, source gaps, fill latency, liquidity and mandatory hard-cap trims can lower deployment. The target was not used as a performance filter. Weight differences and threshold-suppressed updates are saved; daily near-term weights are not a multiday variance forecast.\n'
    text+='''\nPositive net is not uniformly positive incremental S2C value. Every comparator and worsened metric remains visible; losses are not hidden. Difference attribution includes signed actions and costs; own-top-two omissions and constant exposure normalizers are nonexecuted arithmetic descriptors. Physical paths can diverge despite identical directional intent; large realized gross differences (>5percentagepoints) are HOLD for comparative benefit claims. Full CSVs include absolute control and S2C metrics, yearly differences and exposure/turnover denominators.

The 13:30 micro240minute forecast extends beyond planned flat time. Long direction may persist for weeks/months while weights repeatedly use a240minute magnitude proxy. Forecast calibration uses genuine archived endpoint outcomes, after execution only; last accepted forecast-bin P&L is a different, actual marked holding-window statistic. Original causal prefix median exists; prefix20th percentile does not, so LULL_BIN20_UNAVAILABLE is explicit. Model magnitudes are neither signs, probabilities, IV nor multiday variance.

Costs are hypothetical fixed raw-print concessions, not observed NBBO. Shorts/locates/margin are conditional academic assumptions, not verified executable rights. Original retrospective actions, five-session conditional CIL and market-price/receipt limitations persist. Carried accounting marks are explicitly stale when sources are absent; no market bars are manufactured. Unfilled exits/censored end2024inventory and unpaid signed claims remain visible. No2025stock price was read.

This survivor-selected2021–2024sample has been repeatedly investigated. These are exploratory descriptions, not fresh independent OOS confirmation or statistical superiority. No Stage6 independent execution audit or optional parameter/architecture/universe search. No optional reversed-direction control or dynamic-gross branch was run. Friction sensitivities are NONEXECUTABLE unchanged-order add-backs because changed fees could change cash, sizing and fills.
'''
    (run/'FINDINGS_AND_VERDICT.md').write_text(text)
    return {'completed_cases':8,'qa':qa,'results':results,'pairs':pairs}
