"""Causal/statistical/financial gates for the two new60% policies, not a search."""
from collections import Counter
import os
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from lstm_data.trading.track2.final_directional_slate.risk_inputs import control,factor,RiskInputs
from lstm_data.trading.track2.high_exposure_v1.book import D,Ticket
from lstm_data.trading.track2.high_exposure_v1.engine import utc
from lstm_data.trading.track2.high_exposure_v1.policy import waterfill
from lstm_data.trading.track2.rapid_v1.costs import CostReference
from lstm_data.trading.track2.stage_b_60pct_source_repair_v1.common import STRATEGIES,ARMS
from lstm_data.trading.track2.stage_b_60pct_source_repair_v1.engine import Book,Engine,choose,rank_order
from lstm_data.trading.track2.stage_b_60pct_source_repair_v1.inputs import Inputs,estimate,history_window

RUN=Path(os.environ.get('STAGE_B_TEST_INPUTS_RUN','trading/track2/stage_b_60pct_source_repair_v1/sb60-20261111-r1'))


@pytest.mark.parametrize('n',[0,39,40,59,60])
def test_supported_counts(n):
    x=np.full((60,2),np.nan);x[:n]=.01
    r=estimate(x)
    assert (r['count']==n).all()
    assert np.isfinite(r['rolling']).all()==(n>=40)
    assert np.isfinite(r['ewma']).all()==(n>=40)
    if n>=40:assert np.allclose(r['rolling'],.01) and np.allclose(r['ewma'],.01)


def test_dense_exact_original_and_sign_independent():
    x=np.arange(1,1201).reshape(60,20)*.00001
    med,rms,count=control(x);new=estimate(x)
    assert np.array_equal(med,new['rolling']) and np.allclose(rms,new['ewma'],rtol=0,atol=1e-14)
    assert np.allclose(new['mass'],1) and np.allclose(estimate(-x)['ewma'],rms)


@pytest.mark.parametrize('gap',[0,24,59])
def test_leading_middle_trailing_gaps_keep_slot_time(gap):
    x=np.linspace(.001,.1,60);x[gap]=np.nan
    got=estimate(x[:,None]);ix=np.flatnonzero(np.isfinite(x));w=.06*.94**(59-ix);w[0]=.94**(59-ix[0])
    expected=np.sqrt(np.dot(w,x[ix]**2)/w.sum())
    assert np.isclose(got['ewma'][0],expected,atol=1e-14)
    assert got['count'][0]==59 and got['mass'][0]<=1+1e-14
    if gap==24:
        compressed=control(x[np.isfinite(x),None])[1][0]
        assert not np.isclose(expected,compressed,rtol=1e-6)


def test_history_window_is_causal_exact_slot_bounded_not_60_older_valid():
    origins=np.arange(100);available=origins+5;slots=np.where(origins%2,'13:30','10:30')
    h=history_window(origins,available,slots,'10:30',90)
    assert (origins[h]%2==0).all() and (available[h]<90).all()
    changed=available.copy();changed[-5:]+=1000
    assert np.array_equal(h,history_window(origins,changed,slots,'10:30',90))
    with pytest.raises(ValueError):history_window(np.array([1,1]),np.array([3,4]),np.array(['10:30']*2),'10:30',5)
    with pytest.raises(ValueError):history_window(np.array([2,1]),np.array([4,3]),np.array(['10:30']*2),'10:30',5)


def test_reference_floor_clip_and_frozen_model_key():
    b=np.array([.01]*4);floor=np.array([.002]*4);scales=np.array([0.,.001,.01,.2])
    assert np.allclose(factor(b,floor,scales),[1.5,1.5,1.,.5])
    original=RiskInputs();new=Inputs(RUN)
    assert np.array_equal(original.data['g'][:,:,3],new.data['g'][:,:,3],equal_nan=True)
    assert np.array_equal(original.data['b'],new.data['b'],equal_nan=True)
    origin=int(new.data['origin'][1]);assert np.isnan(new.values(origin+1,origin+100)).all()
    assert np.isnan(new.values(origin,origin-1)[:,3]).all()


def test_ten_name_boundary_ties_side_and_magnitude_independence():
    score=np.arange(20,dtype=float);eligible=np.arange(20)<9
    assert choose(score,eligible,{},0)=={}
    eligible[9]=True;selected=choose(score,eligible,{},0)
    assert len(selected)==10 and sum(s==1 for s,_ in selected.values())==5
    tied=choose(np.zeros(20),np.ones(20,bool),{},0)
    assert len(tied)==10 and len(set(tied))==10
    assert rank_order(np.zeros(20),np.ones(20,bool))[0]==4  # alphabetical AAPL
    q=np.linspace(.5,1.5,20);assert choose(score,np.isfinite(q),{},0)==choose(score,np.isfinite(q[::-1]),{},0)


def test_minimum_tenure_and_missing_young_member_holds():
    score=np.arange(20,dtype=float);eligible=np.ones(20,bool);old=choose(score,eligible,{},0)
    assert choose(-score,eligible,old,9,10)==old
    assert choose(-score,eligible,old,10,10)!=old
    eligible[next(iter(old))]=False;assert choose(score,eligible,old,9,10)=={}
    assert len(old)==10


@pytest.mark.parametrize('q',[np.ones(5),np.array([.5,.5,.5,.5,1.5]),np.linspace(.5,1.5,5)])
def test_waterfill_30_30_9(q):
    w=waterfill(q,.3,.09)
    assert abs(w.sum()-.3)<1e-12 and (w<=.09+1e-12).all()


def synthetic_engine():
    e=Engine.__new__(Engine);e.books=[Book(s,a) for s in STRATEGIES for a in ARMS]
    e.marks=np.full(20,100.);e.mark_at=np.full(20,100,np.int64);e.volumes=np.full(20,1000.)
    e.pending_borrow=np.zeros((8,20),np.int64);e.bin_index=np.full((2,20),2,np.int64);e.bin_pnl=np.zeros((8,3));e.last_time=100
    e.context={};e.orders=[];e.samples=[];e.failures=Counter();e.orderlast={}
    return e


def test_funder_no_hidden_leverage_collateral_or_cross_account_cash():
    e=synthetic_engine()
    assert e.fits(0,0,60,100.,.12)
    assert 'NAME_CAP' in e.fit_flags(0,0,100,100.,.2)
    assert not e.fits(0,0,-1000,100.,2.)
    e.ticket(0,0,5,100,98,'MEMBERSHIP')
    day=SimpleNamespace(starts=np.arange(100,120),valid=np.ones((20,20),bool),opens=np.full((20,20),100.))
    e.last_time=101;e.execute(day,101,0)
    assert e.books[0].quantity[0]==5 and all(b.quantity[0]==0 and b.cash==100000 for b in e.books[1:])


@pytest.mark.parametrize('side',[1,-1])
def test_zero_volume_and_partial_child_retry_have_new_decision_then_open(side):
    e=synthetic_engine();e.volumes[:]=0;e.ticket(0,0,5*side,100,98,'MEMBERSHIP')
    day=SimpleNamespace(starts=np.arange(100,120),valid=np.ones((20,20),bool),opens=np.full((20,20),100.))
    e.volumes[:]=200;e.mark_at[:]=101;e.last_time=101;e.refresh_retry_capacity(101);e.execute(day,101,0)
    assert e.books[0].quantity[0]==0 and e.books[0].pending[0].earliest==102
    e.last_time=102;e.execute(day,102,0);assert e.books[0].quantity[0]==2*side
    e.mark_at[:]=105;e.last_time=105;e.refresh_retry_capacity(105);e.execute(day,105,0)
    assert e.books[0].quantity[0]==2*side
    e.last_time=106;e.execute(day,106,0);assert e.books[0].quantity[0]==4*side
    e.last_time=111;e.execute(day,111,0)
    assert not e.books[0].pending and e.orders[-1]['status']=='EXPIRED' and e.books[0].quantity[0]==4*side
    assert all(r['volume_available']<=r['decision']<r['effective'] for r in e.samples)


@pytest.mark.parametrize('side',[1,-1])
def test_new_policy_retail_kernel_split_signed_dividend_borrow_cash_bridge(side):
    b=Book(STRATEGIES[1],'EQUAL');assert b.retail
    o=Ticket('test',0,100,110,10*side,'MEMBERSHIP',98,101,100,1000)
    expected=CostReference('RETAIL_CONSERVATIVE',available_at=100).quote(D('51.2345'),D(4*side),D(0),D(0),100)
    r=b.trade(o,4*side,D('51.2345'),101,0);assert D(r['external'])==expected[0]
    b.trade(o,6*side,D('51.2345'),105,0);assert o.paid==1
    b.dividend('fixture',0,D('.5'),200);assert b.claim_value()==5*side;b.pay('fixture')
    b.split(0,D(2));marks=np.full(20,25.61725);assert b.quantity[0]==20*side
    amount=np.zeros(20,np.int64);amount[0]=1000000000 if side<0 else 0;b.accrue(amount)
    assert abs(b.snapshot(marks,utc(200))['residual'])<D('1e-18')
    assert sum(b.side_costs.values(),D(0))==sum(b.commissions+b.spreads+b.impacts+b.borrows,D(0))


def test_weekly_startup_refresh_precedes_missing_control_return(tmp_path,monkeypatch):
    e=Engine(tmp_path,RUN);r=e.inputs
    def call(date,weekly,missing):
        origin=int(pd.Timestamp(date+' 10:30',tz='America/New_York').timestamp()//60);t=origin+5
        g=np.ones((20,4));g[~np.isfinite(r.data['magnitude'][r.index[origin]]),3]=np.nan
        if missing:g[:11,1]=np.nan
        monkeypatch.setattr(r,'values',lambda origin,decision:g)
        e.marks[:]=100;e.mark_at[:]=t;e.volumes[:]=100000;e.last_time=t
        e.refresh(1,SimpleNamespace(date=date,starts=np.arange(origin-60,origin+330)),origin,t,0 if date.endswith('04') else 5,weekly)
        return origin
    a=call('2021-01-04',True,True);assert not e.members[1]
    b=call('2021-01-11',True,True);assert e.weekly_origin==b and b!=a and not e.members[1]
    call('2021-01-12',False,False)
    assert e.members[1] and all(x['signal_origin']==b for x in e.allocations)


def test_cached_signals_and_new_clock_metadata_are_causal():
    r=Inputs(RUN);x=r.extra;used=x['session_open']>0
    assert (x['control_latest'][used]<r.data['origin'][used]+5).all()
    long=x['weekly_origin']>0;assert (x['long_cutoff'][long]<x['weekly_origin'][long]).all()
    assert ((r.data['origin'][long]-x['weekly_origin'][long])<=7*1440).all()
    for date,hour in [('2021-03-12',15),('2021-03-15',14)]:
        stamp=pd.Timestamp(date+' 10:35',tz='America/New_York').tz_convert('UTC');assert stamp.hour==hour and stamp.minute==35
    from lstm_data.trading.track2.rapid_v1.sources import RawMarket
    m=RawMarket();row=m.clock.calendar.loc['2022-11-25'];assert (row['close']-row['open']).total_seconds()/60==210
    assert (row['close']-pd.Timedelta(minutes=15)).tz_convert('America/New_York').strftime('%H:%M')=='12:45'
