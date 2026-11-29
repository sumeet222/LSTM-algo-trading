"""Fail-closed selector, adapter and funding checks on bounded fixtures."""
import numpy as np
import pandas as pd
import pytest
from .selection import choose_exit,development,ranking
from .design import TREND,VALID,FAMILY
from .view import cells
from .shared import OUT,read
from runs.hf20_pit_feature_repair_2021_2026_v2_0.store import partition

def test_late_score_rejected():
    with pytest.raises(ValueError):
        development(pd.DataFrame([dict(start_date="2021-01-04",last_date="2025-01-02")]))

def test_cannot_promote_single_winning_trade():
    cols=dict(finance_pass=True,net_USD=1500,max_drawdown=.1,entries=1)
    table=pd.DataFrame([dict(method=m,Sharpe=v,**cols) for m,v in zip("BC",[.1,.8])])
    assert choose_exit(table).method=="B"
    table.loc[table.method=="C","entries"]=20
    assert choose_exit(table).method=="C"
    table.loc[table.method=="C","max_drawdown"]=.15
    assert choose_exit(table).method=="B"

def test_conservative_missing_and_deterministic_tie():
    row=dict(start_date="2021-01-04",last_date="2024-12-31",finance_pass=True,both_sides=True,entries=50,net_USD=3000.,positive_years=3,concentration=.4,turnover_cost_ratio=100.,max_drawdown=.05,cadence="W1")
    frame=pd.DataFrame([dict(**row,native=n,Sharpe=s) for n,s in [("C",.4),("A",np.nan),("B",.4)]])
    assert ranking(frame,"native").native.tolist()==["B","C","A"]

def test_native_taxonomy_matches_frozen_source():
    assert len(VALID)==len(FAMILY)==36
    assert {"BN-D04","MICRO-CROSS-60","BN-M05","M06","M04","M05","R07","R03"}<=TREND
    assert not {"LULL-M04","BN-D05","R05","M02","BN-M02"}&TREND

def test_misaligned_feature_days_fail():
    g,h,r=[partition(k,2021) for k in ("daily","hourly","risk")]
    days=sorted(g.date.unique())
    with pytest.raises(AssertionError):
        cells(g[g.date==days[1]],h[h.date==days[0]],r[r.date==days[0]])

def test_one_way_neutral_stop_and_missing_confirmation():
    from runs.hf20_final_p1_v1_2_recovery.rules import PolicyEpisode
    from runs.hf20_final_p1_v1_2_recovery.data import relative_six
    hours=[np.ones(20) for _ in range(7)];hours[0][0]=np.nan
    assert np.isnan(relative_six(hours,np.ones(20,bool))[0])
    for side in (-1,1):
        ep=PolicyEpisode(side,100.,100.,100.-side*5.,5.,0,0)
        initial=ep.stop
        ep.check(100.,100.+side*2.,2.,0.,.4,"C",5)
        assert side*(ep.stop-initial)>=0
        level=ep.stop
        ep.check(100.,100.,np.nan,np.nan,np.nan,"C",65)
        assert side*(ep.stop-level)>=0
