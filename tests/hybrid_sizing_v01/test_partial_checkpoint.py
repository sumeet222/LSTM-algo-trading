"""Explicit synthetic partial ENTRY/EXIT checkpoint across a real year boundary.

No historical strategy return is produced by this component fixture.
"""
from __future__ import annotations
import hashlib
import numpy as np
import pandas as pd
import pytest
from lstm_data.trading.track2.hybrid_screen_v02.data import Data
from lstm_data.trading.track2.hybrid_screen_v02.engine import Lane
from lstm_data.trading.track2.hybrid_sizing_v01.engine import Engine
from lstm_data.trading.track2.hybrid_sizing_v01.risk import Provider
from lstm_data.trading.track2.hybrid_sizing_v01.state import digest
from lstm_data.trading.track2.rapid_v1.sources import RawMarket,RawDay
from lstm_data.trading.track2.stage012.calendar_schedule import MarketClock


class Synthetic(Data):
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


@pytest.mark.parametrize('arm',['EQUAL','ROLLING_RISK','EWMA_RISK'])
@pytest.mark.parametrize('method',['B','C'])
def test_partial_orders_resume_without_fake_year_end_close(arm: str,method: str) -> None:
    data=Synthetic();provider=Provider.__new__(Provider)
    provider.original=data.q;provider.values={a:data.q.copy() for a in ('EQUAL','ROLLING_RISK','EWMA_RISK')}
    aa=Engine(data,[Lane('BN-M02','F4',method)],provider,arm)
    bb=Engine(data,[Lane('BN-M02','F4',method)],provider,arm)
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
