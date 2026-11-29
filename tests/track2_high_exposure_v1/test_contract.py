"""Deterministic gates for the newly authorized eight-book experiment."""
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from lstm_data.trading.track2.final_directional_slate.risk_inputs import RiskInputs, control
from lstm_data.trading.track2.high_exposure_v1.book import D, Book, Ticket
from lstm_data.trading.track2.high_exposure_v1.engine import Engine, utc
from lstm_data.trading.track2.high_exposure_v1.policy import basket, common_ready, discretionary, momentum, residual60, waterfill
from lstm_data.trading.track2.rapid_v1.sources import RawMarket


def ticket(j=0,quantity=10,decision=100,kind="MEMBERSHIP"):
    return Ticket("synthetic-order",j,decision,decision+10,quantity,kind,decision-2,decision+1,decision,10000)


def test_sixty_minutes_leave_one_out_and_future_invariance():
    op = np.full((300,20),100.)
    cl = np.tile(100*np.exp(np.arange(1,301)[:,None]*np.arange(1,21)[None,:]*.000001),(1,1))
    valid = np.ones_like(cl,dtype=bool)
    scores = residual60(op,cl,valid,60)
    returns = np.log(cl[59]/op[0])
    assert np.allclose(scores,[r-np.median(np.delete(returns,j)) for j,r in enumerate(returns)])
    mutated = cl.copy(); mutated[60:] *= 100
    assert np.allclose(scores,residual60(op,mutated,valid,60))
    valid[25,0] = False
    assert np.isnan(residual60(op,cl,valid,60)[0])
    valid[:,1:13] = False
    assert np.isnan(residual60(op,cl,valid,60)).all()
    assert np.isnan(residual60(op,cl,valid,59)).all()


def test_momentum_completed_126_indices_and_missing():
    history = [np.full(20,float(n+100)) for n in range(130)]
    assert np.allclose(momentum(history),np.log(history[-22]/history[-126]))
    assert np.isnan(momentum(history[:125])).all()
    history[-40][0] = np.nan
    assert np.isnan(momentum(history)[0])


def test_hysteresis_and_ten_completed_sessions():
    scores = np.arange(20,dtype=float)
    initial = basket(scores,{},0)
    assert {j for j,(s,_) in initial.items() if s>0}==set(range(15,20))
    retained = basket(-scores,initial,9,10)
    assert retained==initial
    replaced = basket(-scores,initial,10,10)
    assert {j for j,(s,_) in replaced.items() if s>0}==set(range(5))
    buffered = basket(scores,initial,1)
    assert buffered==initial
    assert basket(np.full(20,np.nan),initial,2)=={}


@pytest.mark.parametrize("q",[np.ones(5),np.array([.5,.5,.5,1.5,1.5]),np.array([.5,.7,1.2,1.5])])
def test_waterfill_exact_side_cap_and_determinism(q):
    w = waterfill(q)
    assert abs(w.sum()-.5)<1e-12 and (w<=.15+1e-12).all() and (w>0).all()
    assert np.array_equal(w,waterfill(q))


def test_insufficient_capacity_and_bad_q():
    with pytest.raises(ValueError):waterfill(np.ones(3))
    with pytest.raises(ValueError):waterfill(np.array([1.,1.,np.nan,1.]))
    with pytest.raises(ValueError):waterfill(np.array([1.,1.,0.,1.]))


def test_band_and_replacement_exception():
    assert not discretionary(10000,12000,False)
    assert discretionary(10000,12001,False)
    assert not discretionary(100,1100,False)
    assert not discretionary(5000,6500,True)
    assert discretionary(5000,7001,True)
    assert discretionary(5000,5001,True,True)


def test_original_control_ewma_and_common_missing_gate():
    samples = np.arange(60*20).reshape(60,20)*.00001+.0001
    median,rms,count = control(samples)
    expected = samples[0]**2
    for r in samples[1:]:expected = .94*expected+.06*r**2
    assert np.allclose(median,np.median(samples,axis=0)) and np.allclose(rms,np.sqrt(expected)) and (count==60).all()
    assert np.isnan(control(samples[:39])[0]).all()
    g = np.ones((20,4));selected={j:(1 if j<5 else -1,0) for j in range(10)}
    assert common_ready(g,selected)
    g[2,3]=np.nan
    assert not common_ready(g,selected)  # equal is held too, not given an unpaired opportunity
    risk = RiskInputs();i=10;origin=int(risk.data['origin'][i]);q=risk.values(origin,origin-1)
    assert np.isnan(q[:,3]).all()
    eligible=np.isfinite(risk.data['magnitude'][i]);expected=np.clip(risk.data['b'][i]/np.maximum(risk.data['magnitude'][i],risk.data['floor'][i]),.5,1.5)
    assert np.allclose(risk.data['g'][i,eligible,3],expected[eligible])


@pytest.mark.parametrize("side",[1,-1])
def test_decimal_finance_split_dividend_borrow_and_unchanged_min_fee(side):
    b=Book("LONG-HORIZON-CROSS","EQUAL");marks=np.full(20,100.)
    order=ticket(quantity=10*side)
    b.trade(order,4*side,D(100),101,0)
    b.trade(order,6*side,D(100),105,0)
    assert sum(b.side_costs.values(),D(0))==sum(b.commissions+b.spreads+b.impacts+b.borrows,D(0))
    assert order.paid==D(1)  # one actual external order, not one minimum per partial
    b.dividend("synthetic-div",0,D(".5"),200)
    assert b.claim_value()==D(5*side)
    b.pay("synthetic-div");assert b.claim_value()==0
    b.split(0,D(2));marks[0]=50
    assert b.quantity[0]==20*side and b.basis[0]==50
    integrals=np.zeros(20,dtype=np.int64)
    if side<0:integrals[0]=1000000000*1440
    b.accrue(integrals)
    s=b.snapshot(marks,utc(200));assert abs(s['residual'])<D('1e-20')
    closing=ticket(quantity=-20*side,decision=200,kind="HARD_RISK")
    b.trade(closing,-20*side,D(51),201,12);marks[0]=51
    assert b.quantity[0]==0 and abs(b.snapshot(marks,utc(205))['residual'])<D('1e-20')


def fixture_engine():
    e=Engine.__new__(Engine)
    e.books=[Book(s,a) for s in ['MICRO-CROSS','LONG-HORIZON-CROSS'] for a in ['EQUAL','ROLLING_RISK','EWMA_RISK','S2C_RISK']]
    e.marks=np.full(20,100.);e.mark_at=np.full(20,100,dtype=np.int64);e.volumes=np.full(20,1000.)
    e.pending_borrow=np.zeros((8,20),dtype=np.int64);e.bin_pnl=np.zeros((8,3));e.bin_index=np.full((2,20),2,dtype=np.int64)
    e.last_time=100;e.orders=[];e.samples=[]
    from collections import Counter
    e.failures=Counter()
    return e


def test_collateral_no_phantom_leverage_and_eight_independent_books():
    e=fixture_engine()
    assert e.fits(0,0,100,100.,.2)
    assert not e.fits(0,0,200,100.,.4)  # 15% name cap
    assert not e.fits(0,0,-2000,100.,4.)  # cash collateral/gross cannot be recycled
    e.books[0].trade(ticket(),10,D(100),101,0)
    assert all(b.quantity[0]==0 and b.cash==100000 for b in e.books[1:])


def test_next_valid_bar_prior_volume_partial_expiry_and_no_same_bar():
    e=fixture_engine();o=ticket(quantity=5);o.volume_cap=2;e.books[0].pending[0]=o
    day=SimpleNamespace(starts=np.arange(100,120),valid=np.ones((20,20),dtype=bool),opens=np.full((20,20),100.))
    e.execute(day,100,0);assert e.books[0].quantity[0]==0
    day.valid[1,0]=False
    e.execute(day,101,0);assert e.books[0].quantity[0]==0
    e.last_time=102;e.execute(day,102,0);assert e.books[0].quantity[0]==2 and o.remaining==3
    e.last_time=111;e.execute(day,111,0);assert not e.books[0].pending and e.orders[-1]['status']=='EXPIRED'
    assert e.books[0].quantity[0]==2  # actual open inventory survives expiry; no fake close


@pytest.mark.parametrize("side",[1,-1])
def test_original_ogn_signed_claim_and_conditional_payment(side):
    b=Book('LONG-HORIZON-CROSS','EQUAL');b.quantity[6]=23*side;b.basis[6]=D(70);b.cash-=D(23*side)*70
    market=RawMarket();b.distribute(market.clock)
    assert b.special is not None and b.special.physical_whole==D(2*side) and b.special.physical_fraction==D('.3')*side
    at=datetime(2021,6,3,13,33,tzinfo=timezone.utc)
    ref,cap,_=b.special_tick({'o':35,'c':35.1,'v':100000},0,at,None,None,at)
    from datetime import timedelta
    b.special_tick({'o':35.2,'c':35.3,'v':100000},1,at+timedelta(minutes=4),ref,cap,at)
    assert b.special is not None and b.special.whole_settled
    b.special_payment(b.special.pay_at)
    marks=np.full(20,70.);marks[6]=67
    assert abs(b.snapshot(marks,b.special.pay_at)['residual'])<D('1e-18')


def test_calendar_holiday_first_full_session_and_halfday_clock():
    e=Engine(Path('/private/tmp/synthetic-unused-high-exposure'))
    assert '2021-06-01' in e.weekly_dates and '2021-06-02' not in e.weekly_dates
    assert '2022-11-25' not in e.weekly_dates
    row=e.market.clock.calendar.loc['2022-11-25']
    assert (row['close']-row['open']).total_seconds()/60==210
    flat=row['close'].to_pydatetime().astimezone(__import__('zoneinfo').ZoneInfo('America/New_York'))
    from datetime import timedelta
    assert (flat-timedelta(minutes=15)).hour==12 and (flat-timedelta(minutes=15)).minute==45


def test_retail_quote_parity_with_original_executed_kernel():
    from lstm_data.trading.track2.rapid_v1.costs import CostReference
    for amount in [211,-211]:
        b=Book('LONG-HORIZON-CROSS','EQUAL');o=ticket(quantity=amount)
        expected=CostReference('RETAIL_CONSERVATIVE',available_at=100).quote(D('51.2345'),D(amount),D(0),D(0),100)
        row=b.trade(o,amount,D('51.2345'),101,0)
        assert D(row['external'])==expected[0] and D(row['commission'])==expected[1] and o.paid==expected[2]


def test_initial_weekly_basket_retries_daily_without_reranking_or_replacing_established():
    from collections import Counter
    e=fixture_engine()
    e.members=[{},{}];e.pending_initial={};e.opportunities=[];e.allocations=[];e.matched_origins=Counter()
    e.history=[np.exp(np.arange(20)*n*.0001) for n in range(130)]
    g=np.ones((20,4));g[19,3]=np.nan
    data={k:np.full((1,20),.01) for k in ['magnitude','b','floor']}
    data['available']=np.zeros((1,20),dtype=np.int64);data['control_latest']=np.array([0])
    class FixtureRisk(RiskInputs):
        def __init__(self):
            self.data=data
            self.index={1000:0,2440:0,3880:0,5320:0}

        def values(self, origin: int, decision: int) -> np.ndarray:
            return g
    e.risk=FixtureRisk()
    def refresh(origin,session,weekly):
        e.mark_at[:]=origin+2;e.last_time=origin+2
        e.refresh(1,SimpleNamespace(starts=np.arange(origin-60,origin+330),date='2021-01-04'),origin,origin+2,session,weekly)
    refresh(1000,0,True)
    frozen=e.pending_initial.copy()
    assert frozen and not e.members[1] and not e.allocations
    e.history=[np.exp(-np.arange(20)*n*.0001) for n in range(130)]
    g[:]=1
    refresh(2440,1,False)
    assert {j:s for j,(s,_) in e.members[1].items()}=={j:s for j,(s,_) in frozen.items()}
    assert all(since==1 for _,since in e.members[1].values()) and not e.pending_initial
    assert {r['arm'] for r in e.allocations}=={'EQUAL','ROLLING_RISK','EWMA_RISK','S2C_RISK'}
    old=e.members[1].copy()
    for b in e.books:b.pending.clear()
    g[:]=np.nan
    refresh(3880,20,True)
    assert e.members[1]==old and not e.pending_initial
    g[:]=1
    refresh(5320,21,False)
    assert e.members[1]==old


def test_report_undefined_ratios_remain_unavailable():
    from lstm_data.trading.track2.high_exposure_v1.report import display
    assert display(None,'.3f')=='N/A' and display(float('nan'),'.3f')=='N/A'
    assert display(.125,'+.2%')=='+12.50%'


def test_stream_advances_daily_history_only_after_completed_session(tmp_path,monkeypatch):
    e=Engine(tmp_path)
    e.history=[np.full(20,90.) for _ in range(125)]
    days=[]
    for date,price in [('2020-12-31',100.),('2021-01-04',101.),('2021-01-05',102.)]:
        row=e.market.clock.calendar.loc[date]
        start=int(row['open'].timestamp()//60)
        days.append(SimpleNamespace(date=date,starts=np.arange(start,start+390),
            opens=np.full((390,20),price),closes=np.full((390,20),price),
            volumes=np.full((390,20),10000.),valid=np.ones((390,20),dtype=bool),ogn={}))
    monkeypatch.setattr(e.market,'days',lambda:iter(days))
    observed=[]
    def capture(strategy,day,origin,t,session,weekly):
        if strategy==1:observed.append((day.date,e.history[-1].copy(),len(e.history)))
    monkeypatch.setattr(e,'refresh',capture)
    e.run_all()
    assert [(r[0],r[2]) for r in observed]==[('2021-01-04',126),('2021-01-05',127)]
    assert np.array_equal(observed[0][1],np.full(20,100.))
    assert np.array_equal(observed[1][1],np.full(20,101.))
    assert len(e.history)==128 and np.array_equal(e.history[-1],np.full(20,102.))


@pytest.mark.parametrize('strategy',['MICRO-CROSS','LONG-HORIZON-CROSS'])
def test_side_costs_cover_open_add_partial_close_and_reversal(strategy):
    b=Book(strategy,'EQUAL')
    for n,amount in enumerate([10,4,-3,-15,-2,9,-3]):
        b.trade(ticket(quantity=amount,decision=100+n*10),amount,D('123.456'),101+n*10,n)
        expected=sum(b.commissions+b.spreads+b.impacts+b.borrows,D(0))
        assert abs(sum(b.side_costs.values(),D(0))-expected)<D('1e-20')
