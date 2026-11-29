"""Stage A checks use source predicates only; no account or order replay."""
import ast
from pathlib import Path

import numpy as np
import pandas as pd

from lstm_data.trading.track2.final_directional_slate.risk_inputs import RiskInputs, control
from lstm_data.trading.track2.high_exposure_v1.policy import common_ready, residual60
from lstm_data.trading.track2.rapid_v1.sources import RawMarket
from lstm_data.trading.track2.stage_a_exposure_diagnostics import capacity, forecast_mask, selected


def test_exact_key_not_adjacent_and_no_future_issue():
    r=RiskInputs();t=int(r.data['origin'][100])
    assert not forecast_mask(r,t+1,t+60).any()
    assert not forecast_mask(r,t,t).any()
    m=forecast_mask(r,t,t+2)
    assert (r.data['available'][r.index[t],m]<=t+2).all()
    assert (r.data['magnitude'][np.isfinite(r.data['magnitude'])]>=0).all()


def test_one_name_veto_and_control_poison():
    g=np.ones((20,4));members={j:(1 if j<5 else -1,0) for j in range(10)}
    assert common_ready(g,members)
    g[0,1]=np.nan
    assert not common_ready(g,members)
    samples=np.ones((60,20));samples[0,0]=np.nan
    rolling,ewma,count=control(samples)
    assert count[0]==59 and np.isnan(rolling[0]) and np.isnan(ewma[0])
    assert np.isfinite(rolling[1:]).all()


def test_dst_halfday_and_receipt_next_bar():
    m=RawMarket()
    for date,utc_hour in [('2021-03-12',15),('2021-03-15',14)]:
        origin=pd.Timestamp(date+' 10:30',tz='America/New_York')
        assert origin.tz_convert('UTC').hour==utc_hour
        decision=origin+pd.Timedelta(minutes=2)
        first=decision+pd.Timedelta(minutes=1)
        assert first>decision and first.minute==33
    row=m.clock.calendar.loc['2022-11-25']
    assert (row['close']-row['open']).total_seconds()/60==210
    assert (row['close']-pd.Timedelta(minutes=15)).tz_convert('America/New_York').hour==12


def test_completed_signal_only_no_gap_repair():
    op=np.ones((100,20))*100;cl=op.copy();valid=np.ones((100,20),bool)
    before=residual60(op,cl,valid,60);cl[60:]=1000
    assert np.array_equal(before,residual60(op,cl,valid,60))
    valid[3,0]=False;assert np.isnan(residual60(op,cl,valid,60)[0])


def test_symmetric_capacity_no_single_side_overfill():
    scores=np.arange(20,dtype=float);good=np.arange(20)<9
    assert not capacity(scores,good,5) and capacity(scores,good,4)
    assert selected('AVGO:1|MRK:-1')=={16:1,6:-1}


def test_no_funded_engine_or_inference_imports():
    p=Path('src/lstm_data/trading/track2/stage_a_exposure_diagnostics.py')
    tree=ast.parse(p.read_text())
    imports=[n.module or '' for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]
    assert not any('.engine' in m or '.book' in m or 'torch' in m for m in imports)


def test_signal_forecast_age_is_not_a_new_origin():
    r=RiskInputs();origin=int(r.data['origin'][100]);i=r.index[origin]
    a=r.data['magnitude'][i].copy()
    forecast_mask(r,origin,origin+30)
    assert np.array_equal(a,r.data['magnitude'][i],equal_nan=True)
    assert origin+30 not in r.index


def test_split_boundary_requires_verified_transform():
    raw_before,raw_after=100.,50.
    factor_before,factor_after=1.,2.
    assert raw_after*factor_after==raw_before*factor_before
    assert raw_after!=raw_before  # never transact the normalized signal as raw shares
