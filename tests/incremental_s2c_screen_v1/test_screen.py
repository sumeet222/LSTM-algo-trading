"""Independent causal/bin/calendar/recipe fixtures; no strategy return selection."""
from pathlib import Path
import os
from types import SimpleNamespace
import numpy as np
import pandas as pd
import pytest

from lstm_data.trading.track2.incremental_s2c_screen_v1.common import POLICIES,TENURE,DEFAULT,STAGE_B
from lstm_data.trading.track2.incremental_s2c_screen_v1.engine import Engine,Book
from lstm_data.trading.track2.incremental_s2c_screen_v1.signals import daily_scores,micro_features,sd,residual
from lstm_data.trading.track2.high_exposure_v1.book import D,YEAR_MICRO_MINUTES
from lstm_data.trading.track2.stage_b_60pct_source_repair_v1.engine import choose

TEST_RUN=Path(os.environ.get('SCREEN_TEST_RUN',str(DEFAULT)))


def toy(q=-10,at=100):
    e=Engine.__new__(Engine);e.N=1;e.Q=np.zeros((1,20),np.int64);e.Q[0,0]=q;e.books=[Book('BN-D01','EQUAL')];e.books[0].quantity=e.Q[0]
    e.marks=np.full(20,100.);e.pending_borrow=np.zeros((1,20),np.int64);e.pending_bin=np.zeros((1,20,4),np.int64)
    e.active_bin=np.full((1,20),2,np.int8);e.active_bin[0,0]=0;e.binding_end=np.full((1,20),1000,np.int64)
    e.bin_components=np.zeros((1,4,6));e.bin_index=np.zeros((1,20),np.int64);e.bin_pnl=np.zeros((1,3));e.last_time=at;e.diagnostics=True;e.cash_cache=np.full(1,100000.)
    return e


@pytest.mark.parametrize('first,second',[(0,1),(1,0),(0,2)])
def test_pending_borrow_never_rebound_to_new_bin(first,second):
    e=toy();e.active_bin[0,0]=first;e.advance(110);e.active_bin[0,0]=second;e.advance(120);e.flush(0)
    expected=100*10*10*.02/(365*1440)
    assert np.isclose(e.bin_components[0,first,5],expected)
    assert np.isclose(e.bin_components[0,second,5],expected)
    assert e.books[0].cash==D(100000)-D(20000000000)*D('.02')/YEAR_MICRO_MINUTES


def test_horizon_crossing_splits_elapsed_support_not_clock_compression():
    e=toy();e.binding_end[0,0]=105;e.advance(110);e.flush(0)
    expected=1000*5*.02/(365*1440)
    assert np.isclose(e.bin_components[0,0,5],expected) and np.isclose(e.bin_components[0,3,5],expected)


@pytest.mark.parametrize('date,delta',[('2021-03-12 15:00',3*24*60),('2021-12-31 15:00',3*24*60),('2024-12-31 15:00',60)])
def test_dst_rollover_and_censor_interval_uses_exact_utc_minutes(date,delta):
    t=int(pd.Timestamp(date,tz='UTC').timestamp()//60);e=toy(at=t);e.binding_end[:]=t+delta+1;e.advance(t+delta);e.flush(0)
    assert np.isclose(e.bin_components[0,0,5],1000*delta*.02/(365*1440))


def test_no_inventory_no_synthetic_borrow_or_bins():
    e=toy(0);e.advance(500);e.flush(0);assert e.books[0].cash==100000 and not e.bin_components.any()


def test_pending_borrow_split_and_signed_dividend_in_lieu():
    e=toy();e.advance(105);e.flush(0);before=e.books[0].cash;e.books[0].split(0,D(2));e.marks[0]/=2
    e.books[0].dividend('test',0,D('.25'),120);assert e.books[0].claim_value()==-5;e.books[0].pay('test')
    e.active_bin[0,0]=1;e.advance(110);e.flush(0)
    assert np.isclose(e.bin_components[0,0,5],e.bin_components[0,1,5]);assert e.books[0].cash<before-5


def test_all_policy_ids_tenures_and_same_direction_with_all_positive_scores():
    assert len(set(POLICIES))==20 and TENURE['BN-D01']==5 and TENURE['LONG-HORIZON-CROSS-60']==10
    selected=choose(np.arange(1,21,dtype=float),np.ones(20,bool),{},0)
    assert sum(s>0 for s,_ in selected.values())==5 and sum(s<0 for s,_ in selected.values())==5
    assert choose(np.ones(20),np.arange(20)<9,{},0)=={}


def test_causal_signal_cache_two_legacy_identities_and_no_future_join():
    from lstm_data.trading.track2.stage_b_60pct_source_repair_v1.inputs import Inputs
    r=Inputs(STAGE_B);s=np.load(TEST_RUN/'COMPLETED_SIGNAL_SCORES.npz')['scores'];used=r.extra['session_open']>0;daily=r.extra['weekly_origin']>0
    assert np.allclose(s[used,0],r.extra['micro_score'][used],equal_nan=True,atol=1e-14,rtol=0)
    assert np.allclose(s[daily,10],r.extra['long_score'][daily],equal_nan=True,atol=1e-14,rtol=0)
    origin=int(r.data['origin'][0]);assert np.isnan(r.values(origin+1,origin+100)).all()


def test_vwap_observed_volume_and_no_missing_bar_fill():
    n=90;price=np.tile(np.arange(1,n+1)[:,None]+100.,(1,20));valid=np.ones_like(price,dtype=bool);vol=np.ones_like(price)*10
    day=SimpleNamespace(starts=np.arange(n),opens=price,closes=price,highs=price+1,lows=price-1,volumes=vol,valid=valid)
    f=micro_features(day,60,np.ones(20));vwap=price[:60].mean(axis=0)
    assert np.allclose(f['vwapdev'],np.log(price[59]/vwap));assert np.all(f['volume60']==600)
    day.valid[4:8,0]=False;g=micro_features(day,60,np.ones(20));assert np.isnan(g['r60'][0]) and np.isnan(g['vwapdev'][0])
    assert np.isnan(g['range90']).all() and np.all(g['volume60'][1:]==600)


def test_daily_formula_endpoints_efficiency_and_fit_is_outside_scored_days():
    rng=np.random.default_rng(16);returns=rng.normal(.001,.01,(140,20));close=100*np.exp(np.cumsum(returns,axis=0))
    history=[{'close':c,'open':c*.999,'high':c*1.01,'low':c*.99} for c in close]
    a=daily_scores(history);assert np.allclose(a[1],-np.log(close[-1]/close[-6]))
    rr=np.diff(np.log(close),axis=0);assert np.allclose(a[8],rr[-20:].sum(axis=0)/abs(rr[-20:]).sum(axis=0))
    # Independently calculate one beta from the strictly excluded last-five window.
    j=0;market=np.delete(rr,j,axis=1).mean(axis=1);x=market[-65:-5];y=rr[-65:-5,j];beta=np.dot(x-x.mean(),y-y.mean())/np.dot(x-x.mean(),x-x.mean())
    assert np.isclose(a[2,j],-(rr[-5:,j]-beta*market[-5:]).sum())
    assert np.isfinite(a).all()


def test_std_minimum_and_peer_support_do_not_impute():
    x=np.ones((20,20));x[:6,0]=np.nan;assert np.isnan(sd(x,15)[0])
    y=np.arange(20,dtype=float);y[:12]=np.nan;assert np.isnan(residual(y)).all()


def ranking_fixture():
    """Synthetic arithmetic only: deliberately loss-making books, no market backtest."""
    from lstm_data.trading.track2.incremental_s2c_screen_v1.common import ARMS
    records=[];years=[];coverage=[];stocks=[]
    for p in POLICIES:
        for i,arm in enumerate(ARMS):
            net=[-1000.,-1100.,-1200.,-900.][i];account=p+'_'+arm
            row={'account_id':account,'strategy':p,'arm':arm,'net_PnL_USD':net,'Sharpe':[-1.,-1.1,-1.2,-.9][i],'Sortino':[-2.,-2.2,-2.4,-1.8][i],
                'drawdown_severity':[.2,.22,.24,.18][i],'ES95_loss':[.01,.011,.012,.009][i],'annual_volatility':.1,'mean_RTH_gross':.45,
                'forecast_horizon_covered_gross':.3,'total_cost_USD':100.,'friction_USD':100.,'turnover_USD':10000.,'price_pnl_USD':net+100.,'action_pnl_USD':0.,'occupancy_status':'PASS_REFERENCE'}
            records.append(row)
            for year in ['2021','2022','2023','2024']:
                years.append({**row,'year':year,'net_PnL_USD':net/4})
                coverage.append({'account_id':account,'year':year,'funded_review_events':20})
                stocks.append({'account_id':account,'year':year,'ticker':0,'price':net/4+25,'actions':0.,'commission':25.,'spread':0.,'impact':0.,'borrow':0.})
    return records,years,coverage,stocks


def test_ranking_rewards_less_loss_and_is_invariant_to_absolute_profit(tmp_path):
    from lstm_data.trading.track2.incremental_s2c_screen_v1.report import pair_and_rank
    args=ranking_fixture();one=tmp_path/'one';one.mkdir();pairs,rank,short=pair_and_rank(one,*args)
    assert len(pairs)==60 and len(rank)==20 and len(short)==5
    assert all(r['tier']=='TIER_A_MULTI_CONTROL' and r['positive_net_controls']==3 for r in rank)
    assert all(r['S2C_absolute_net_USD_CONTEXT_ONLY']<0 for r in short)
    assert all(r['delta_DD_improve']>0 and r['delta_ES95_improve']>0 for r in pairs)
    records,years,cov,stocks=ranking_fixture();policy=POLICIES[-1]
    for r in records:
        if r['strategy']==policy:r['net_PnL_USD']+=200000;r['price_pnl_USD']+=200000
    for r in years:
        if r['strategy']==policy:r['net_PnL_USD']+=50000
    for r in stocks:
        if r['account_id'].startswith(policy+'_'):r['price']+=50000
    two=tmp_path/'two';two.mkdir();_,rank2,_=pair_and_rank(two,records,years,cov,stocks)
    assert [r['strategy'] for r in rank2]==[r['strategy'] for r in rank]


def test_relative_gross_gate_cannot_be_hidden_by_small_absolute_difference(tmp_path):
    from lstm_data.trading.track2.incremental_s2c_screen_v1.report import pair_and_rank
    records,years,cov,stocks=ranking_fixture();policy=POLICIES[0]
    for r in records:
        if r['strategy']==policy:r['mean_RTH_gross']=.011 if r['arm']=='S2C_RISK' else .01
    _,rank,_=pair_and_rank(tmp_path,records,years,cov,stocks)
    r=next(x for x in rank if x['strategy']==policy)
    assert r['tier']=='HOLD_COMPARABILITY' and 'GROSS_MISMATCH' in r['flags']


def test_tail_worsening_and_safety_are_visible_without_rewriting_the_evidence_tier(tmp_path):
    from lstm_data.trading.track2.incremental_s2c_screen_v1.report import pair_and_rank
    records,years,cov,stocks=ranking_fixture();policy=POLICIES[0]
    for r in records:
        if r['strategy']==policy:
            r['friction_USD']=60000
            if r['arm']=='S2C_RISK':r['ES95_loss']=.02
    pairs,rank,short=pair_and_rank(tmp_path,records,years,cov,stocks)
    r=next(x for x in rank if x['strategy']==policy)
    assert r['tier']=='TIER_A_MULTI_CONTROL' and r['safety']=='SAFETY_OR_EXECUTION_HOLD'
    assert all(x['strategy']!=policy for x in short)
    assert all(x['delta_ES95_improve']<0 and 'ES95_WORSENED' in x['flags'] for x in pairs if x['strategy']==policy)


def test_unfunded_completed_cash_book_is_not_given_invented_sharpe_or_a_tier(tmp_path):
    from lstm_data.trading.track2.incremental_s2c_screen_v1.report import pair_and_rank
    records,years,cov,stocks=ranking_fixture();policy=POLICIES[0]
    for group in [records,years]:
        for r in group:
            if r['strategy']==policy:
                for k in ['net_PnL_USD','mean_RTH_gross','forecast_horizon_covered_gross','price_pnl_USD','action_pnl_USD','total_cost_USD','friction_USD','turnover_USD','drawdown_severity','ES95_loss','annual_volatility']:r[k]=0.
                r['Sharpe']=None;r['Sortino']=None;r['occupancy_status']='OCCUPANCY_BELOW_REFERENCE'
    for r in cov:
        if r['account_id'].startswith(policy+'_'):r['funded_review_events']=0
    stocks=[r for r in stocks if not r['account_id'].startswith(policy+'_')]
    pairs,rank,short=pair_and_rank(tmp_path,records,years,cov,stocks)
    row=next(r for r in rank if r['strategy']==policy)
    assert row['tier']=='HOLD_COMPARABILITY' and row['max_deltaSharpe'] is None
    assert not any(r['strategy']==policy for r in short)
    assert all(r['delta_Sharpe'] is None and r['gross_relative_difference'] is None for r in pairs if r['strategy']==policy)


def test_band_suppressed_current_forecast_preserves_old_binding_bin(tmp_path,monkeypatch):
    """Diagnostic state fixture, not an executed market/performance experiment."""
    from lstm_data.trading.track2.incremental_s2c_screen_v1.common import ARMS
    from lstm_data.trading.track2.stage_b_60pct_source_repair_v1.engine import choose
    e=Engine(tmp_path,TEST_RUN,('MICRO-CROSS-60',),keep_rows=True)
    origin=int(pd.Timestamp('2021-01-04 10:30',tz='America/New_York').timestamp()//60);t=origin+5;i=e.inputs.index[origin]
    actual=e.inputs.values(origin,t);eligible=np.isfinite(actual).all(axis=1)
    score=np.where(eligible,np.arange(20,dtype=float),np.nan);e.scores[i,0]=score
    e.members[0]=choose(score,eligible,{},0)
    js=list(e.members[0]);assert len(js)==10
    q=np.where(eligible[:,None],np.ones((20,4)),np.nan)
    monkeypatch.setattr(e.inputs,'values',lambda origin,decision:q)
    e.marks[:]=100.;e.mark_at[:]=t;e.last_time=t
    for n,b in enumerate(e.books):
        for j,(side,_) in e.members[0].items():
            b.quantity[j]=60*side
            new_state=int(not e.inputs.data['magnitude'][i,j]<e.inputs.data['b'][i,j])
            e.active_bin[n,j]=1-new_state;e.binding_end[n,j]=origin-20
    before=e.active_bin.copy();ends=e.binding_end.copy()
    e.refresh(0,SimpleNamespace(date='2021-01-04',starts=np.arange(origin-60,origin+330)),origin,t,0,False)
    assert len(e.books)==len(ARMS) and all(not b.pending for b in e.books)
    assert np.array_equal(e.active_bin,before) and np.array_equal(e.binding_end,ends)
    assert (e.cover_end[0,js]>t).all()  # fresh review is distinct from binding size/bin
    assert e.opportunities[-1]['status']=='READY'


def test_twenty_calendar_sessions_do_not_expand_around_halfday():
    from lstm_data.trading.track2.incremental_s2c_screen_v1.signals import append_clock_histories,past
    bn=[[],[]];lull=[[],[]]
    for i in range(21):
        f={"r30":np.full(20,float(i))}
        pending=[(0,f,f)] + ([(1,f,f)] if i!=10 else [])
        append_clock_histories(pending,bn,lull)
    assert len(bn[1])==21 and np.isnan(bn[1][10]["r30"]).all()
    expected=np.array([float(i) for i in range(1,21) if i!=10])
    assert np.allclose(past(bn[1],"r30"),expected.std(ddof=1))
    assert np.allclose(past(lull[1],"r30",kind="median"),np.median(expected))
    assert np.isfinite(np.asarray([r["r30"] for r in bn[1][-20:]])).sum(axis=0).tolist()==[19]*20


def test_missing_clock_support_cannot_borrow_older_sessions_to_reach_fifteen():
    from lstm_data.trading.track2.incremental_s2c_screen_v1.signals import append_clock_histories,past
    bn=[[],[]];lull=[[],[]]
    for i in range(30):
        f={"r30":np.full(20,float(i))}
        append_clock_histories([(0,f,f)]+([(1,f,f)] if i not in range(10,16) else []),bn,lull)
    assert np.isnan(past(bn[1],"r30")).all()
    assert np.isnan(past(lull[1],"r30",kind="median")).all()
    assert np.isfinite(past(bn[0],"r30")).all()


def test_repeated_verify_preserves_existing_receipt(tmp_path,monkeypatch,capsys):
    import json
    from lstm_data.trading.track2.incremental_s2c_screen_v1 import cli,report
    run=tmp_path/'runs/fixture';run.mkdir(parents=True)
    receipt=run/'FINAL_VERIFY.json';receipt.write_text('{"original":"immutable"}\n');before=receipt.read_bytes()
    monkeypatch.setattr(cli,'HOME',tmp_path)
    monkeypatch.setattr(cli.sys,'argv',['screen','verify','--run-id','fixture'])
    monkeypatch.setattr(report,'verify',lambda run:{'status':'RECHECK_PASS'})
    cli.main()
    assert receipt.read_bytes()==before
    assert json.loads(capsys.readouterr().out)['status']=='RECHECK_PASS'
