"""Explicit synthetic partial ENTRY/EXIT checkpoint across a real year boundary.

No historical strategy return is produced by this component fixture.
"""
from __future__ import annotations
import hashlib
import numpy as np
import pandas as pd
import pytest
from .data import HistoricalData
from lstm_data.trading.track2.hybrid_screen_v02.engine import Lane
from .engine import PolicyEngine
from lstm_data.trading.track2.hybrid_sizing_v01.state import digest
from lstm_data.trading.track2.rapid_v1.sources import RawMarket,RawDay
from lstm_data.trading.track2.stage012.calendar_schedule import MarketClock


class Synthetic(HistoricalData):
    def __init__(self):
        self.market=RawMarket.__new__(RawMarket)
        self.market.clock=MarketClock('2021-12-01','2022-02-01')
        self.dates=['2021-12-31','2022-01-03']
        cal=self.market.clock.calendar.loc[self.dates]
        self.opens=np.asarray([int(x.timestamp()//60) for x in cal['open']])
        self.ends=np.asarray([int(x.timestamp()//60) for x in cal['close']])
        self.warm_marks=np.full(20,100.)
        self.warm_receipt=np.full(20,self.opens[0]-60,np.int64)
        self.warm_volume=np.full(20,1000.)
        self.q=np.ones((1005,20))  # original provider grid; only two fixture dates used

    def day(self,ix: int) -> RawDay:
        starts=np.arange(self.opens[ix],self.ends[ix])
        p=np.full((len(starts),20),100.);v=np.full_like(p,1000.)
        return RawDay(self.dates[ix],starts,p,p,v,np.ones_like(p,bool),pd.DataFrame(),
                      'EXPLICIT_SYNTHETIC_COMPONENT_ONLY',{},p,p)


@pytest.mark.parametrize('arm',['J1','S1','L2'])
@pytest.mark.parametrize('method',['B','C'])
def test_partial_orders_resume_without_fake_year_end_close(arm: str,method: str) -> None:
    data=Synthetic()
    aa=PolicyEngine(data,[Lane('M04','F4',method)],[arm],1.55)
    bb=PolicyEngine(data,[Lane('M04','F4',method)],[arm],1.55)
    for e in (aa,bb):
        e.actions=[]
        t=int(data.opens[0])+65;e.advance(t);e.mark_at[0]=t-1
        e.ticket(0,0,60,t,t-5,'ENTRY',(3.,0.,0.,-1))
        e.execute(data.day(0),t+1,0)
        assert e.Q[0,0]==10 and e.books[0].pending[0].remaining==50
    payload=aa.state_bytes();aa.restore(payload,hashlib.sha256(payload).hexdigest())
    assert digest(aa.state_bytes())==digest(bb.state_bytes())
    for e in (aa,bb):
        e.current_ix=1;e.current_year='2022'
        t=int(data.opens[1])+65;e.advance(t);e.mark_at[0]=t-1
        e.execute(data.day(1),t,1)  # old entry expires; real inventory survives
        assert e.Q[0,0]==10 and not e.books[0].pending
        e.volumes[0]=500.
        e.mandatory(0,0,t,'STOP');e.execute(data.day(1),t+1,1)
        assert e.Q[0,0]==5 and e.books[0].pending[0].remaining==-5
        assert e.episodes[0][0].pending and e.books[0].pending[0].expiry>data.ends[1]
    payload=aa.state_bytes();aa.restore(payload,hashlib.sha256(payload).hexdigest())
    assert digest(aa.state_bytes())==digest(bb.state_bytes())
    for e in (aa,bb):
        retry=int(data.opens[1])+70;e.advance(retry);e.mark_at[0]=retry-1;e.volumes[0]=1000.
        e.execute(data.day(1),retry,1)  # refresh standing capacity; no same-bar fill
        assert e.Q[0,0]==5
        e.execute(data.day(1),retry+1,1)
        assert e.Q[0,0]==0 and not e.episodes[0] and not e.books[0].pending
        assert sum(e.books[0].commissions)==2  # one minimum per external order
    assert digest(aa.state_bytes())==digest(bb.state_bytes())
    assert aa.order_digest.hexdigest()==bb.order_digest.hexdigest()

@pytest.mark.parametrize('arm,side,rel,expected',[
    ('J1',1,.1,75),('J1',-1,-.1,-60),('H1',-1,0.,0),('L1',1,0.,0),
    ('J1',-1,np.nan,0),('L1',1,np.nan,0),('BASE',1,0.,60),('S1',-1,.1,-60)])
def test_new_proposal_uses_original_q_and_side_budget(arm,side,rel,expected):
    data=Synthetic()
    data.relative=np.full((2,20),rel)
    data.atr=np.full((1005,20),3.)
    data.momentum=np.zeros((1005,7,20))
    data.rank=data.momentum.copy()
    e=PolicyEngine(data,[Lane('M04','F4','B')],[arm],1.55)
    t=int(data.opens[0])+65
    e.advance(t)
    e.mark_at[0]=t-1
    accepted=e.entry_proposal(0,0,side,0,t,-1,1.)
    assert accepted==bool(expected)
    assert (e.books[0].pending[0].remaining if accepted else 0)==expected
    assert data.q[0,0]==1.


def test_j1_held_long_resize_keeps_stop_after_confirmation_changes():
    data=Synthetic()
    data.relative=np.full((2,20),-.1)
    data.atr=np.full((1005,20),3.)
    data.momentum=np.zeros((1005,7,20))
    data.rank=data.momentum.copy()
    e=PolicyEngine(data,[Lane('M04','F4','C')],['J1'],1.55)
    t=int(data.opens[0])+65
    day=data.day(0)
    e.advance(t)
    e.mark_at[0]=t-1
    e.volumes[0]=20000.
    e.ticket(0,0,30,t,t-5,'ENTRY',(3.,0.,0.,-1))
    e.execute(day,t+1,0)
    ep=e.episodes[0][0]
    seed=(ep.started,ep.entry,ep.stop,ep.watermark)
    for offset,q in [(5,1.),(10,.5)]:
        when=t+offset
        e.advance(when)
        e.mark_at[0]=when-1
        data.q[0,0]=q
        assert e.entry_proposal(0,0,1,0,when,-1,0.)
        delta=e.books[0].pending[0].remaining
        assert delta>0 if q==1 else delta<0
        e.execute(day,when+1,0)
        assert e.episodes[0][0] is ep
        assert seed==(ep.started,ep.entry,ep.stop,ep.watermark)
    when=t+15
    e.advance(when)
    e.mark_at[0]=when-1
    assert not e.entry_proposal(0,0,1,0,when,-1,0.)
    assert e.counts[0,'RESIZE_BAND']==1
    ep.stop=99.8
    data.q[0,0]=1.
    assert not e.entry_proposal(0,0,1,0,when,-1,0.)
    assert e.counts[0,'INCREASE_STOP_DISTANCE']==1
