"""Prospective intervention and cutoff invariants. No market-outcome tests."""
from decimal import Decimal
import json
import numpy as np
import pytest
from lstm_data.trading.track2.hybrid_screen_v02.engine import Book, Lane
from lstm_data.trading.track2.hybrid_screen_v02.rules import distance as original
from .data import historical_events, relative_six
from .engine import PolicyEngine
from .rules import PolicyEpisode, distance


def test_cutoff_counterfactual(tmp_path):
    records=[dict(date='2024-07-15',ticker='X',kind='SPLIT',factor_denominator=2)]
    results=[]
    for future in (3,70):
        path=tmp_path/'fixture.json'
        path.write_text(json.dumps(dict(events=records+[dict(date='2025-01-01',ticker='X',kind='SPLIT',factor_denominator=future)])))
        terms=historical_events(path)
        assert all(x['date']<='2024-12-31' for x in terms)
        book=Book('synthetic','B')
        book.quantity[0]=10
        book.basis[0]=Decimal(10)
        ep=PolicyEpisode(1,10,12,9,3,0,0)
        for event in terms:
            book.split(0,Decimal(event['factor_denominator']))
            ep.split(event['factor_denominator'])
        results.append((book.quantity.tolist(),book.basis,book.cash,ep))
    assert results[0]==results[1]


def test_relative_six():
    hours=[np.ones(12) for _ in range(7)]
    hours[-1]=np.exp(np.arange(12)*.01)
    eligible=np.ones(12,bool)
    assert np.allclose(relative_six(hours,eligible),[i*.01-np.median(np.delete(np.arange(12)*.01,i)) for i in range(12)])
    hours[-1][1]=np.nan
    assert np.isfinite(relative_six(hours,eligible)[0])
    eligible[2]=False
    assert np.isnan(relative_six(hours,eligible)).all()
    assert np.isnan(relative_six(hours[:6],eligible)).all()


@pytest.mark.parametrize('side',[1,-1])
@pytest.mark.parametrize('method',['B','C'])
def test_stop(side,method):
    args=(side,2.,1.,100.,102.,.4,method)
    assert distance(*args)==original(*args)
    adjusted=distance(*args,2.85,1.55)[0]
    assert adjusted>distance(*args)[0] if side==1 else adjusted<distance(*args)[0]
    ep=PolicyEpisode(side,100.,100.,95. if side==1 else 105.,5.,0,0,long_k=2.85,short_k=1.55)
    old=ep.stop
    ep.check(100.,100.,9.,1.,.4,method,1)
    assert ep.stop>=old if side>0 else ep.stop<=old
    ep.split(2)
    assert ep.stop>=old/2 if side>0 else ep.stop<=old/2


@pytest.mark.parametrize('strategy',['M04','BN-D05','LULL-M04'])
def test_arm_identity(strategy):
    arms=['H1','H2','L1','L2','S1','J1']
    e=PolicyEngine.__new__(PolicyEngine)
    e.arms=arms
    e.lanes=[Lane(strategy,'F4','C')]*6
    assert [e.coefficient(i,-1) for i in range(6)]==[.06]*6
    assert [e.coefficient(i,1) for i in range(6)]==[.06,.06,.06,.06,.075,.075]
    assert [e.applies(i,-1) for i in range(6)]==[True,False,False,False,False,True]
    assert [e.applies(i,1) for i in range(6)]==[False,False,strategy=='M04',False,False,strategy=='M04']
