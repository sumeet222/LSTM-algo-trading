"""Streaming day reduction and backward-only construction for the frozen treatments."""
from __future__ import annotations
import bisect
import itertools
import time
import resource
from pathlib import Path
import numpy as np
import pandas as pd
from lstm_data.trading.track2.rapid_v1.sources import RawMarket
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from lstm_data.trading.track2.hybrid_screen_v02.rules import historical_atr, continuous_candidates
from runs.hf20_final_p1_v1_2_recovery.data import historical_events, EVENTS
from runs.hf20_final_p2_frozen_five_v1_0.market import Market
from .contract import OUT, STORE, save, sha, read


def gaps(valid: np.ndarray):
    """Session-local coverage. Run length counts scheduled consecutive absences."""
    miss = np.flatnonzero(~valid)
    lengths = np.diff(np.r_[-1, np.flatnonzero(np.diff(miss) != 1), len(miss)-1]) if len(miss) else [0]
    longest = int(max(lengths))
    return miss, longest, len(valid)==390 and 0<len(miss)<=5 and longest<=2 and bool(valid[0] and valid[-1])


def channel(history: list[dict], key: str, prior: np.ndarray):
    hi = np.max([r["high"+key] for r in history[-20:]], axis=0)
    lo = np.min([r["low"+key] for r in history[-20:]], axis=0)
    width = hi-lo
    return hi, lo, np.where(width>0, 2*np.clip((prior-lo)/np.maximum(width,1e-300),0,1)-1, np.nan)


def sides(scores):
    intents, _, _ = continuous_candidates(scores, SYMBOLS)
    s = np.zeros(20, dtype=int)
    for j, side, _ in intents:
        s[j] = side
    return s


def zscores(scores):
    good = np.isfinite(scores)
    if good.sum()<10:
        return np.full(20,np.nan)
    med = np.median(scores[good])
    mad = np.median(abs(scores[good]-med))
    return (scores-med)/(1.4826*mad) if mad>0 else np.full(20,np.nan)


class Calibration:
    """Ordered stream of strictly mature cross-stock scale ratios."""
    def __init__(self):
        self.ratios: list[float] = []
        self.low, self.high = np.inf, -np.inf
        self.cutoff = -1
        self.ewma = np.full(20, np.nan)
        self.n = np.zeros(20, int)

    def update_close(self, close, previous):
        move = np.abs(np.log(close/previous))
        ok = np.isfinite(move)
        self.ewma[ok] = np.where(self.n[ok]>0, .94*self.ewma[ok]+.06*move[ok],move[ok])
        self.n += ok

    def scale(self):
        n = len(self.ratios)
        return (self.ratios[(n-1)//2]+self.ratios[n//2])/2 if n>=60 else np.nan

    def learn(self, atr, previous_raw, at):
        scale = atr/previous_raw
        ok = (self.n>=20)&np.isfinite(scale)&(scale>0)&(self.ewma>0)
        for v in (scale[ok]/self.ewma[ok]):
            bisect.insort(self.ratios,float(v))
        if ok.any():
            self.low = min(self.low, np.min(scale[ok]))
            self.high = max(self.high,np.max(scale[ok]))
            self.cutoff = at


def write_table(kind, year, frames):
    pd.concat(frames, ignore_index=True).to_parquet(STORE/f"{kind}_{year}.parquet",index=False,compression="zstd")


def build():
    started=time.monotonic()
    binding=read(OUT/"SOURCE_BINDINGS.json")
    assert sha(OUT/"FEATURE_TREATMENTS_LOCK.json")==binding["treatment_sha256"]
    assert not list(STORE.glob("*.parquet")), "Use a new output folder"
    dev=RawMarket()
    later=Market("2025-01-01","2026-03-31")
    splits={}
    for row in historical_events(EVENTS):
        splits.setdefault(row["date"],[]).append((SYMBOLS.index(row["ticker"]),row["factor_denominator"]))
    factor=np.ones(20)
    hist: list[dict]=[]
    hours: list[tuple[int,np.ndarray]]=[]
    patterns: dict[int,np.ndarray]={}
    daily=[]; hourly=[]; catalog=[]; errors=[]
    cal=Calibration()
    last_year=2020
    for day in itertools.chain(dev.days(),later.days()):
        date=day.date
        year=int(date[:4])
        if year!=last_year and daily:
            for kind,frames in [("daily",daily),("hourly",hourly),("coverage",catalog)]:
                write_table(kind,last_year,frames)
                frames.clear()
        last_year=year
        for j, ratio in splits.get(date,[]):
            factor[j]*=ratio
        op=int(day.starts[0]); end=int(day.starts[-1])+1
        prev=hist[-1]["close"] if hist else np.full(20,np.nan)
        atr=historical_atr(hist, factor)
        recent=[r for r in hist if r["full"]][-14:]
        partial=[dict(r,high=r["high2"],low=r["low2"]) for r in recent]
        atr2=historical_atr(partial,factor)
        k=cal.scale()
        vector=k*cal.ewma
        qualified=(cal.n>=20)&(vector>=cal.low)&(vector<=cal.high)&np.isfinite(prev)
        estimate=np.where(qualified,prev/factor*vector,np.nan)
        atr3=np.where(np.isfinite(atr2),atr2,estimate)
        if year>=2021:
            hi,lo,score=channel(hist,"",prev)
            hi2,lo2,score2=channel(hist,"2",prev)
            assert cal.cutoff<op and (year<=2024 or cal.cutoff<28928160) if cal.cutoff>=0 else True
            daily.append(pd.DataFrame(dict(date=date,ticker=SYMBOLS,review=op+65,prior_available=hist[-1]["receipt"],
                atr_start=recent[0]["date"],channel_start=hist[-20]["date"],factor=factor.copy(),prior_close=prev/factor,
                atr_r0=atr,atr_r2=atr2,atr_r3=atr3,stat_estimate=estimate,ewma=cal.ewma.copy(),ewma_count=cal.n.copy(),
                kappa=k,calibration_n=len(cal.ratios),calibration_at=cal.cutoff,ratio_min=cal.low if cal.ratios else np.nan,
                ratio_max=cal.high if cal.ratios else np.nan,channel_high=hi/factor,channel_low=lo/factor,score_r0=score,
                channel_high_r2=hi2/factor,channel_low_r2=lo2/factor,score_r2=score2,
                missing_hl14=np.sum([~np.isfinite(r["high"]) for r in recent],axis=0),
                missing_prior14=np.sum([~np.isfinite(r["previous_close"]) for r in recent],axis=0),
                missing_hl20=np.sum([~np.isfinite(r["high"]) for r in hist[-20:]],axis=0),
                atr2_quality=np.where(np.isfinite(atr),"EXACT_ORIGINAL",np.where(np.isfinite(atr2),"OBSERVED_DAY_PROXY","MISSING_UNSAFE")),
                atr3_quality=np.where(np.isfinite(atr),"EXACT_ORIGINAL",np.where(np.isfinite(atr2),"OBSERVED_DAY_PROXY",
                    np.where(np.isfinite(estimate),"STAT_ATR_PROXY",np.where((cal.n<20)|(len(cal.ratios)<60),"COLD_START_HOLD","MISSING_UNSAFE")))))))
            if year<=2024:
                cal.learn(atr,prev/factor,op+65)
        for slot in range(1+(len(day.starts)-6)//60):
            i=slot*60
            if slot:
                hours.append((op+i+2,np.where(day.valid[i-60:i].all(axis=0),day.closes[i-1]*factor,np.nan)))
            if year>=2021:
                (latest,p0),(at6,p6),(at24,p24)=[hours[idx] for idx in (-1,-7,-25)]
                assert at24<at6<latest<=op+i+5
                r6=np.log(p0/p6); r24=np.log(p0/p24)
                hs=dict(date=date,ticker=SYMBOLS,slot=slot,decision=op+i+5,latest_hour_received=latest,
                        hour6_received=at6,hour24_received=at24,r6=r6,r24=r24,neutral_missing=~(np.isfinite(r6)&np.isfinite(r24)))
                for name, arr in [("m0",atr),("m2",atr2),("m3",atr3)]:
                    scale=np.maximum(arr*factor/prev,.002)
                    m=.60*r6/scale+.40*r24/(2*scale)
                    hs[name]=np.where(hs["neutral_missing"] & np.isfinite(arr),0.,m) if name=="m3" else m
                hourly.append(pd.DataFrame(hs))
        valid=day.valid
        complete=valid.all(axis=0)
        close=np.where(valid[-1],day.closes[-1]*factor,np.nan)
        hi=np.where(complete,day.highs.max(axis=0)*factor,np.nan)
        lo=np.where(complete,day.lows.min(axis=0)*factor,np.nan)
        h2=hi.copy(); l2=lo.copy()
        coverage=[]; scenarios={}
        for j,ticker in enumerate(SYMBOLS):
            missing,longest,allow=gaps(valid[:,j])
            if allow:
                h2[j]=day.highs[valid[:,j],j].max()*factor[j]
                l2[j]=day.lows[valid[:,j],j].min()*factor[j]
            if year>=2021:
                extrema_ids=np.r_[np.flatnonzero(valid[:,j] & (day.highs[:,j]==h2[j]/factor[j])),np.flatnonzero(valid[:,j] & (day.lows[:,j]==l2[j]/factor[j]))] if allow else np.array([],int)
                coverage.append(dict(date=date,ticker=ticker,source_hash=day.source_hash,open_minute=op,end_minute=end,assumed_available=end+2,
                    scheduled=len(valid),valid=int(valid[:,j].sum()),present_invalid=int((np.isfinite(day.opens[:,j]) & ~valid[:,j]).sum()),
                    longest=longest,first=bool(valid[0,j]),last=bool(valid[-1,j]),partial=allow,missing_offsets=",".join(map(str,missing)),
                    near_observed_extreme=bool(len(extrema_ids) and np.min(abs(extrema_ids[:,None]-missing))<=1)))
            if 2021<=year<=2024 and len(valid)==390 and complete[j]:
                a=1+(op//390+j*37)%380
                fixtures={"one":[a],"two":[a,a+1],"five":[a,a+1,a+3,a+4,a+6]}
                if j in patterns:
                    fixtures["prior_observed"]=patterns[j].tolist()
                for label,idx in fixtures.items():
                    keep=np.ones(390,bool);keep[idx]=False
                    mh=day.highs[keep,j].max()*factor[j]; ml=day.lows[keep,j].min()*factor[j]
                    if label not in scenarios:
                        scenarios[label]=(hi.copy(),lo.copy(),[])
                    sh,sl,samples=scenarios[label];sh[j]=mh;sl[j]=ml
                    samples.append((j,(mh-hi[j])/hi[j],(ml-lo[j])/lo[j],len(idx)))
            if allow:
                patterns[j]=missing
        row=dict(date=date,receipt=end+2,high=hi,low=lo,high2=h2,low2=l2,close=close,previous_close=prev,full=len(valid)==390)
        hist.append(row)
        if coverage:
            catalog.append(pd.DataFrame(coverage))
        for label,(sh,sl,samples) in scenarios.items():
            alt=hist[:-1]+[dict(row,high=sh,low=sl)]
            a0=historical_atr(hist,factor); a1=historical_atr(alt,factor)
            s0=channel(hist,"",close)[2]; s1=channel(alt,"",close)[2]
            z0,z1=zscores(s0),zscores(s1)
            changes=sides(s0)!=sides(s1)
            for j,he,le,nmiss in samples:
                errors.append((date,SYMBOLS[j],label,nmiss,he,le,a1[j]/a0[j]-1,s1[j]-s0[j],z1[j]-z0[j],float(changes[j]) if np.isfinite(z0[j]) else np.nan))
        cal.update_close(close,prev)
        hist=hist[-48:];hours=hours[-32:]
    for kind,frames in [("daily",daily),("hourly",hourly),("coverage",catalog)]:
        write_table(kind,last_year,frames)
    err=pd.DataFrame(errors,columns=["date","ticker","pattern","masked","high_rel","low_rel","atr_rel","channel_delta","z_delta","admission_flip"])
    err.to_parquet(OUT/"MASKED_REFERENCE.parquet",compression="zstd",index=False)
    save(OUT/"FEATURE_BUILD.json", dict(raw=dev.reads+later.reads,seconds=time.monotonic()-started,peak_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        gap_supplement=dev.gaps,final_calibration_n=len(cal.ratios),kappa=cal.scale(),cutoff=cal.cutoff))


if __name__=="__main__":
    build()
