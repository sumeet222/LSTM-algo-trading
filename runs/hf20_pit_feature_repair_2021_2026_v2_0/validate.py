"""Pre-funding audit. Recompute source windows with independent receipt-time slicing."""
import itertools
from collections import deque
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from lstm_data.trading.track2.rapid_v1.sources import RawMarket
from runs.hf20_final_p1_v1_2_recovery.data import relative_six, historical_events, EVENTS
from runs.hf20_final_p2_frozen_five_v1_0.market import Market
from .contract import STORE,OUT,sha,canonical,save,read
from .features import gaps,channel,historical_atr,sides
from .store import partition


def prefix(days, at, mode, events, audit, hourly, risk):
    history=[];hours=[];factor=np.ones(20)
    for day in days:
        starts=day.starts
        allowed=starts+3<=at
        if mode=="prefix" and not allowed.any():
            break
        valid=day.valid.copy()
        op,hi,lo,cl=(x.copy() for x in (day.opens,day.highs,day.lows,day.closes))
        if mode=="poison":
            for array in [op,hi,lo,cl]:
                array[~allowed]=1e12
            valid[~allowed]=True
        if starts[0]>at:
            continue
        for j,ratio in events.get(day.date,[]):
            factor[j]*=ratio
        valid[~allowed]=False
        for end in range(60,len(starts)+1,60):
            if starts[end-1]+3<=at:
                hours.append(np.where(valid[end-60:end].all(axis=0),cl[end-1]*factor,np.nan))
        if starts[-1]+3>at:
            continue
        full=valid.all(axis=0)
        high=np.where(full,hi.max(axis=0)*factor,np.nan)
        low=np.where(full,lo.min(axis=0)*factor,np.nan)
        h2=high.copy();l2=low.copy()
        for j in range(20):
            if gaps(valid[:,j])[2]:
                h2[j]=hi[valid[:,j],j].max()*factor[j];l2[j]=lo[valid[:,j],j].min()*factor[j]
        prev=history[-1]["close"] if history else np.full(20,np.nan)
        history.append(dict(close=np.where(valid[-1],cl[-1]*factor,np.nan),high=high,low=low,high2=h2,low2=l2,
                            previous_close=prev,full=len(starts)==390))
    prev=history[-1]["close"]
    orig=historical_atr(history,factor)
    proxy=historical_atr([dict(r,high=r["high2"],low=r["low2"]) for r in history],factor)
    rel=relative_six(hours,np.isfinite(risk.q.to_numpy()))
    r6=np.log(hours[-1]/hours[-7]);r24=np.log(hours[-1]/hours[-25])
    s=channel(history,"2",prev)[2]
    values=[orig,proxy,channel(history,"",prev)[2],s,r6,r24,rel,sides(s)]
    expected=[audit.atr_r0,audit.atr_r2,audit.score_r0,audit.score_r2,hourly.r6,hourly.r24,risk.rel6,sides(audit.score_r2.to_numpy())]
    for v,e in zip(values,expected,strict=True):
        np.testing.assert_allclose(v,e,atol=1e-11,rtol=1e-11,equal_nan=True)
    return np.array(values)


def run():
    daily=pd.concat([partition("daily",y,False) for y in range(2021,2027)])
    hours=pd.concat([partition("hourly",y,False) for y in range(2021,2027)])
    risk=pd.concat([partition("risk",y,False) for y in range(2021,2027)])
    assert (hours.latest_hour_received<=hours.decision).all() and (daily.prior_available<daily.review-60).all()
    points=[];count=0;lo=np.inf;hi=-np.inf;last=-1
    for date,g in daily.groupby("date",sort=True):
        n=len(points)
        k=np.median(points) if n>=60 else np.nan
        np.testing.assert_allclose(g.kappa,k,equal_nan=True)
        assert (g.calibration_n==n).all() and (g.calibration_at==last).all() and last<g.review.iloc[0]-60
        v=k*g.ewma; predicted=np.where((g.ewma_count>=20)&(v>=lo)&(v<=hi),v*g.prior_close,np.nan)
        np.testing.assert_allclose(g.stat_estimate,predicted,equal_nan=True)
        if str(date)<"2025":
            scale=g.atr_r0/g.prior_close
            ok=(g.ewma_count>=20)&(g.ewma>0)&(scale>0)
            if ok.any():
                points.extend((scale[ok]/g.ewma[ok]).tolist());last=int(g.review.iloc[0]);lo=min(lo,scale[ok].min());hi=max(hi,scale[ok].max())
        count+=len(g)
    target=set([str(g.date.iloc[0]) for _,g in daily.groupby(daily.date.str[:4])]+["2024-12-31","2025-12-31","2026-03-31"])
    events={}
    for r in historical_events(EVENTS):
        events.setdefault(r["date"],[]).append((SYMBOLS.index(r["ticker"]),r["factor_denominator"]))
    cache=deque(maxlen=32);checked=[]
    for day in itertools.chain(RawMarket().days(),Market("2025-01-01","2026-03-31").days()):
        cache.append(day)
        if day.date not in target:
            continue
        dg=daily[daily.date==day.date];hg=hours[(hours.date==day.date)&(hours.slot==1)];rg=risk[(risk.date==day.date)&(risk.slot==1)]
        t=int(dg.review.iloc[0])
        results=[prefix(cache,t,mode,events,dg,hg,rg) for mode in ("full","prefix","poison")]
        for x in results[1:]:
            np.testing.assert_array_equal(results[0],x)
        checked.append(day.date)
    assert set(checked)==target
    err=pd.read_parquet(OUT/"MASKED_REFERENCE.parquet")
    severe=(err.atr_rel.dropna()<-.10).mean()
    flips=err.admission_flip.mean()
    assert severe<=.01 and flips<=.01
    qa=dict(representative_real_prefix_and_poison_dates=checked,independent_calibration_rows=count,post2024_fit_points=0,
        r2_masked_rows=len(err),severe_atr_rate=severe,admission_flip_rate=flips,operational_clock="bar end+2 minutes assumed; provider first publication unmeasured",
        exact_original_field_parity="native.py verifies all ATR, hourly M and BN-D04 signed intents by date prior to seal")
    save(OUT/"PRE_FUND_QA.json",qa)
    files={p.name:dict(sha256=sha(p),bytes=p.stat().st_size,rows=pq.ParquetFile(p).metadata.num_rows,
        schema_sha256=__import__("hashlib").sha256(pq.ParquetFile(p).schema_arrow.remove_metadata().serialize().to_pybytes()).hexdigest(),year=int(p.stem[-4:])) for p in sorted(STORE.glob("*.parquet"))}
    assert len(files)==36
    quals=daily.groupby([daily.date.str[:4],"atr2_quality","atr3_quality"]).size().rename("rows").reset_index()
    save(OUT/"FEATURE_STORE_MANIFEST.json",dict(status="VALIDATED",start="2021-01-04",through="2026-03-31",files=files,
        version=canonical(files),treatment_lock=sha(OUT/"FEATURE_TREATMENTS_LOCK.json"),source_build=sha(OUT/"FEATURE_BUILD.json"),
        calibration=dict(frozen_k=float(k),count=len(points),cutoff=last,sha256=canonical(dict(k=float(k),n=len(points),cutoff=last))),
        quality_by_year=quals.to_dict("records"),checks=qa))


if __name__=="__main__":
    run()
