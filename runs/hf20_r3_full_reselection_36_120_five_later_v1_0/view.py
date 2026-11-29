"""Bind sealed rows at their decision keys and keep original native directions."""
import numpy as np
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from lstm_data.trading.track2.hybrid_screen_v02.data import Candidate
from lstm_data.trading.track2.hybrid_screen_v02.rules import continuous_candidates
from runs.hf20_pit_feature_repair_2021_2026_v2_0.store import partition

def cells(g,h,r):
    assert g.ticker.tolist()==list(SYMBOLS)
    assert h.ticker.tolist()==list(SYMBOLS)*(len(h)//20)
    assert h[["date","ticker","slot"]].reset_index(drop=True).equals(r[["date","ticker","slot"]].reset_index(drop=True))
    assert g.date.nunique()==h.date.nunique()==1 and g.date.iloc[0]==h.date.iloc[0]
    assert (g.prior_available<g.review).all() and (g.calibration_at<g.review).all()
    assert (h.latest_hour_received<=h.decision).all()
    morning=r[r.slot==1]
    atr=np.where(morning.original_atr.notna(),morning.original_atr,g.atr_r3)
    momentum=np.where(r.original_m.notna(),r.original_m,h.m3).reshape(-1,20)
    return atr,momentum,g.atr3_quality.to_numpy(str),h.neutral_missing.to_numpy(bool).reshape(-1,20)

def adapt(d):
    d.quality=np.empty(d.atr.shape,dtype="U24")
    d.neutral=np.zeros(d.momentum.shape,dtype=bool)
    for year in sorted({int(day[:4]) for day in d.dates}):
        daily=partition("daily",year)
        hourly=partition("hourly",year).groupby("date",sort=False)
        risk=partition("risk",year).groupby("date",sort=False)
        for date,g in daily.groupby("date",sort=False):
            i=d.dates.index(date)
            h=hourly.get_group(date);r=risk.get_group(date);mor=r[r.slot==1]
            atr,m,q,neutral=cells(g,h,r)
            slots=len(m)
            for a,b in [(d.atr[i],mor.original_atr),(d.q[i],mor.q),(d.relative[i],mor.rel6),
                        (d.rank[i,:slots].ravel(),r["rank"]),(d.momentum[i,:slots].ravel(),r.original_m)]:
                np.testing.assert_allclose(a,b,equal_nan=True,rtol=1e-11,atol=1e-11)
            d.atr[i]=atr;d.momentum[i,:slots]=m;d.neutral[i,:slots]=neutral;d.quality[i]=q
            if "BN-D04" in d.candidates[i]:
                proposals,n,base=continuous_candidates(g.score_r2.to_numpy(),SYMBOLS)
                d.candidates[i]["BN-D04"]=[Candidate(j,s,v) for j,s,v in proposals]
                d.counts[i]["BN-D04"]=(n,base,len(proposals))
    return d
