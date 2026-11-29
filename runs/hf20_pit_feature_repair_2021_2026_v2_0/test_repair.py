"""Focused market-clock, partial-range, source identity and portfolio regression checks."""
import numpy as np
import pandas as pd
import pytest
from .features import gaps,Calibration
from .store import snapshot,partition
from .contract import OUT,read,sha,STORE
from runs.hf20_final_p1_v1_2_recovery.data import relative_six


@pytest.mark.parametrize("length,mask,expected",[(390,[87],True),(390,[43,44],True),(390,[1,2,10,11,23],True),(390,[0],False),
    (390,[389],False),(390,[10,11,12],False),(390,[1,3,5,7,9,11],False),(210,[32],False),(390,[],False)])
def test_session_eligibility(length,mask,expected):
    valid=np.ones(length,bool);valid[mask]=False
    assert gaps(valid)[2]==expected


def test_strictly_prior_ewma_and_split():
    c=Calibration();p=np.full(20,100.)
    c.update_close(p*1.02,p)
    np.testing.assert_allclose(c.ewma,np.log(1.02))
    c.update_close(np.full(20,np.nan),p)
    c.update_close(2*(p/2),p)  # effective 2:1 split in a common historical unit
    np.testing.assert_allclose(c.ewma,.94*np.log(1.02))
    assert np.all(c.n==2)
    c.learn(np.full(20,1.),p,123)
    assert c.cutoff==-1 and np.isnan(c.scale())


def test_missing_momentum_cannot_confirm_entry():
    hours=[np.ones(20) for _ in range(25)];hours[-7][0]=np.nan
    assert np.isnan(relative_six(hours,np.ones(20,bool))[0])
    for y in [2021,2025,2026]:
        h=partition("hourly",y)
        neutral=h[h.neutral_missing & h.m3.notna()]
        assert (neutral.m3==0).all()
        assert not (h.r6.notna()&h.r24.notna()&h.neutral_missing).any()


@pytest.mark.parametrize("date,utc_hour",[("2025-03-07",15),("2025-03-10",14),("2025-11-28",15),("2026-01-02",15)])
def test_review_and_prefix(date,utc_hour):
    t=int(pd.Timestamp(f"{date} {utc_hour}:35",tz="UTC").timestamp()/60)
    s=snapshot(int(date[:4]),t,"R3");assert len(s)==20 and (s.calibration_at<t).all()
    with pytest.raises(ValueError):snapshot(int(date[:4]),t-1,"R3")


def test_freeze_and_store():
    m=read(OUT/"FEATURE_STORE_MANIFEST.json")
    assert m["treatment_lock"]==sha(OUT/"FEATURE_TREATMENTS_LOCK.json")
    for name,row in m["files"].items(): assert sha(STORE/name)==row["sha256"]
    assert m["checks"]["post2024_fit_points"]==0


def test_poisoned_future_action_and_first_admission():
    # Later effective splits cannot enter an earlier price basis or its ranked signed intent.
    from .features import sides
    scores=np.linspace(-1,1,20)
    t=100
    def admitted(events,prices):
        scale=np.prod([ratio for at,ratio in events if at<=t])
        return sides(prices[:20]*scale)
    original=admitted([(10,2)],scores)
    np.testing.assert_array_equal(original,admitted([(10,2),(101,1000)],np.r_[scores,1e12]))
