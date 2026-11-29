"""All twenty ex-ante stock signals, from shared completed raw-source observations."""
from __future__ import annotations

from pathlib import Path
import time
import warnings

import numpy as np
import pandas as pd

from ..rapid_v1.sources import RawMarket
from ..high_exposure_v1.policy import residual60,momentum
from ..stage_b_60pct_source_repair_v1.inputs import Inputs
from ..stage012.model_registry import SYMBOLS
from .common import POLICIES,MICRO,STAGE_B,contract,publish,digest,verify_sources


def sd(x: np.ndarray, minimum: int, axis: int=0) -> np.ndarray:
    """Observed support only, sample standard deviation, minimum explicitly enforced."""
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        value=np.nanstd(x,axis=axis,ddof=1)
    return np.where(np.isfinite(x).sum(axis=axis)>=minimum,value,np.nan)


def median(x: np.ndarray, minimum: int=1) -> np.ndarray:
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning);value=np.nanmedian(x,axis=0)
    return np.where(np.isfinite(x).sum(axis=0)>=minimum,value,np.nan)


def residual(x: np.ndarray, mean: bool=False) -> np.ndarray:
    out=np.full(20,np.nan)
    for j in range(20):
        other=np.delete(x,j);other=other[np.isfinite(other)]
        if np.isfinite(x[j]) and len(other)>=8:out[j]=x[j]-(other.mean() if mean else np.median(other))
    return out


def ret(day, end: int, k: int) -> np.ndarray:
    if end<k:return np.full(20,np.nan)
    start=end-k;base=day.opens[0] if start==0 else day.closes[start-1]
    good=day.valid[max(0,start-1):end].all(axis=0)&(base>0)
    return np.where(good,np.log(day.closes[end-1]/base),np.nan)


def micro_features(day, end: int, factor: np.ndarray) -> dict[str,np.ndarray]:
    """No forward fills. Bar-based typical-price VWAP is explicitly a proxy."""
    out={f'r{k}':ret(day,end,k) for k in [30,60,90]}
    out['close']=np.where(day.valid[end-1],day.closes[end-1]*factor,np.nan)
    out['open']=np.where(day.valid[0],day.opens[0]*factor,np.nan)
    good=day.valid[:end];vol=np.where(good,day.volumes[:end]/factor,np.nan)
    typical=(day.highs[:end]+day.lows[:end]+day.closes[:end])/3*factor
    total=np.nansum(vol,axis=0);vwap=np.nansum(typical*vol,axis=0)/np.maximum(total,1e-300)
    covered=(good.sum(axis=0)>=np.ceil(.95*end))&(total>0)&good[-1]
    out['vwapdev']=np.where(covered,np.log(out['close']/vwap),np.nan)
    for k in [60,90]:
        if end<k:
            for key in ['range','slope','volume']:out[key+str(k)]=np.full(20,np.nan)
            continue
        v=day.valid[end-k:end].all(axis=0)
        hi=np.max(day.highs[end-k:end],axis=0);lo=np.min(day.lows[end-k:end],axis=0)
        out['range'+str(k)]=np.where(v&(hi>lo),(hi-lo)/day.closes[end-1],np.nan)
        out['slope'+str(k)]=np.where(v,np.log(day.closes[end-1]/day.closes[end-k]),np.nan)
        out['volume'+str(k)]=np.where(v,np.sum(day.volumes[end-k:end]/factor,axis=0),np.nan)
    if end>=60:
        # Each minute close-to-close return has its observed prior close/session open.
        starts=np.vstack([day.opens[0],day.closes[:-1]])
        minute=np.log(day.closes[end-60:end]/starts[end-60:end])
        valid=day.valid[max(0,end-61):end].all(axis=0)
        out['rv60']=np.where(valid,np.sqrt((minute*minute).sum(axis=0)),np.nan)
    return out


def past(hist: list[dict], key: str, minimum: int=15, kind: str='sd') -> np.ndarray:
    if not hist:return np.full(20,np.nan)
    x=np.asarray([v[key] for v in hist[-20:]])
    return sd(x,minimum) if kind=='sd' else median(x,minimum)


def append_clock_histories(pending: list[tuple[int,dict,dict]], bn_hist: list[list[dict]],
                           lull_hist: list[list[dict]]) -> None:
    """One entry per completed XNYS session, even if a clock did not exist.

    An early close has no13:30 observation. Its NaN feature record is missing
    support, never a market bar, and prevents expanding a20-session lookback.
    """
    observed={slot:(f,l) for slot,f,l in pending}
    keys=set().union(*(f.keys() for _,f,_ in pending))
    for slot in [0,1]:
        if slot in observed:
            f,l=observed[slot]
        else:
            f={name:np.full(20,np.nan) for name in keys};l=f.copy()
        bn_hist[slot].append(f);lull_hist[slot].append(l)


def micro_scores(day, end: int, factor: np.ndarray, hist: list[dict],
                 opening: np.ndarray, gap_scale: np.ndarray, opening_scale: np.ndarray,
                 lull_hist: list[dict], current_gap: np.ndarray) -> tuple[np.ndarray,dict,dict]:
    # BN1/3/5 use latest received frontier; all LULL use the named original cutoff.
    f=micro_features(day,min(end+3,len(day.starts)),factor);l=micro_features(day,end,factor)
    out=np.full((10,20),np.nan);out[0]=residual60(day.opens,day.closes,day.valid,end)
    out[1]=-residual(f['r30'])/np.maximum(past(hist,'r30'),1e-4)
    out[2]=.5*current_gap/np.maximum(gap_scale,1e-4)+.5*opening/np.maximum(opening_scale,1e-4)
    out[3]=-f['vwapdev']/np.maximum(past(hist,'vwapdev'),1e-4)
    if hist:
        x=np.asarray([v['fixed_r30'] for v in hist[-20:]]);good=np.isfinite(x).sum(axis=0)>=15
        out[4]=np.where(good,np.nansum(x,axis=0)/np.maximum(np.isfinite(x).sum(axis=0),1)/np.maximum(sd(x,15),1e-4),np.nan)
    out[5]=residual(f['r60'])/np.maximum(past(hist,'r60'),1e-4)*np.clip(np.sqrt(f['volume60']/np.maximum(past(hist,'volume60',kind='median'),1e-300)),.5,2)
    vref=past(hist,'volume60',kind='median');out[5]=np.where(vref>0,out[5],np.nan)
    sigma30=past(lull_hist,'r30');sigma60=past(lull_hist,'r60');vref_l=past(lull_hist,'volume60',kind='median')
    out[6]=np.clip((.5*residual(l['r30'])+.5*residual(l['r60']))/np.maximum(.5*sigma30+.5*sigma60,1e-4),-10,10)
    activity=l['volume60']/np.maximum(vref_l,1e-300)
    out[7]=np.where(vref_l>0,-l['vwapdev']/np.maximum(sigma60,1e-4)*np.clip(1/np.sqrt(np.maximum(activity,.25)),.5,2),np.nan)
    k=60 if end==60 else 90;rang=l['range'+str(k)];ref=past(lull_hist,'range'+str(k),kind='median')
    out[8]=np.clip(l['slope'+str(k)]/np.maximum(rang,1e-4),-2,2)*np.clip(np.sqrt(ref/np.maximum(rang,1e-4)),.5,2)
    quiet=np.clip(1/(1+l['rv60']/np.maximum(sigma60,1e-4)),.25,1)
    out[9]=-residual(current_gap)/np.maximum(gap_scale,1e-4)*quiet
    f['fixed_r30']=l['r30']
    return out,f,l


def daily_scores(history: list[dict]) -> np.ndarray:
    out=np.full((10,20),np.nan)
    if len(history)<126:return out
    c=np.asarray([x['close'] for x in history]);o=np.asarray([x['open'] for x in history]);h=np.asarray([x['high'] for x in history]);l=np.asarray([x['low'] for x in history])
    r=np.log(c[1:]/c[:-1]);out[0]=momentum([np.asarray(x) for x in c])
    out[1]=np.where(np.isfinite(c[-6:]).all(axis=0),-np.log(c[-1]/c[-6]),np.nan)
    recent=r[-65:];market=np.full_like(recent,np.nan)
    for i in range(len(recent)):
        for j in range(20):
            peers=np.delete(recent[i],j);peers=peers[np.isfinite(peers)]
            if len(peers)>=8:market[i,j]=peers.mean()
    # Fit returns d-65..d-6, score d-5..d-1; no fit/scoring overlap.
    fit_y=r[-65:-5];fit_x=market[-65:-5];score_y=r[-5:];score_x=market[-5:]
    for j in range(20):
        good=np.isfinite(fit_x[:,j])&np.isfinite(fit_y[:,j])
        if good.sum()<50 or not (np.isfinite(score_y[:,j])&np.isfinite(score_x[:,j])).all():continue
        x=fit_x[good,j];y=fit_y[good,j];den=((x-x.mean())**2).sum()
        if den<=1e-20:continue
        beta=float(np.dot(x-x.mean(),y-y.mean())/den);shock=float((score_y[:,j]-beta*score_x[:,j]).sum())
        out[2,j]=-shock;scale=float(np.std(y-beta*x,ddof=1))
        out[7,j]=-np.clip(shock/max(np.sqrt(5)*scale,1e-4),-10,10)
    sigma=sd(r[-60:],50);complete60=np.isfinite(c[-60:]).all(axis=0)
    out[3]=np.where(complete60,np.log(np.mean(c[-20:],axis=0)/np.mean(c[-60:],axis=0))/np.maximum(sigma,1e-4),np.nan)
    high=np.max(h[-20:],axis=0);low=np.min(l[-20:],axis=0);width=high-low
    good=np.isfinite(h[-20:]).all(axis=0)&np.isfinite(l[-20:]).all(axis=0)&np.isfinite(c[-1])&(width>0)
    out[4]=np.where(good,2*np.clip((c[-1]-low)/np.maximum(width,1e-300),0,1)-1,np.nan)
    overnight=np.log(o[-10:]/c[-11:-1]);intraday=np.log(c[-10:]/o[-10:])
    out[5]=np.where((np.isfinite(overnight)&np.isfinite(intraday)).all(axis=0),(overnight-intraday).sum(axis=0),np.nan)
    out[6]=np.clip(out[0]/np.maximum(sigma,1e-4),-20,20)
    rr=r[-20:];path=abs(rr).sum(axis=0);out[8]=np.where(np.isfinite(rr).all(axis=0),np.where(path>1e-6,rr.sum(axis=0)/np.maximum(path,1e-300),0),np.nan)
    ranges=[]
    for block in range(5):
        end=len(c)-20*block;start=end-20
        hh=h[start:end];ll=l[start:end];cc=c[end-1]
        valid=np.isfinite(hh).all(axis=0)&np.isfinite(ll).all(axis=0)&np.isfinite(cc)&(cc>0)
        ranges.append(np.where(valid,(hh.max(axis=0)-ll.min(axis=0))/cc,np.nan))
    ref=median(np.asarray(ranges),5);rng=width/c[-1];trend=np.log(c[-1]/c[-21])
    out[9]=np.where(good,np.clip(trend/np.maximum(rng,1e-4),-2,2)*np.clip(np.sqrt(np.maximum(ref,1e-4)/np.maximum(rng,1e-4)),.5,2),np.nan)
    out[~np.isfinite(out)]=np.nan
    return out


def prepare(run: Path) -> dict:
    started=time.perf_counter();contract(run);verify_sources(run)
    risk=Inputs(STAGE_B);size=(len(risk.data['origin']),20,20);scores=np.full(size,np.nan)
    history=[];bn_hist=[[],[]];lull_hist=[[],[]];gap_hist=[];opening_hist=[];factor=np.ones(20);weeks=set();weekscore=np.full((10,20),np.nan)
    facts=__import__('json').loads(Path('configs/hf1m_p019_verified_event_facts_v1.json').read_text())['events'];splits={}
    for x in facts:
        if x['kind']=='SPLIT':splits.setdefault(x['date'],[]).append((SYMBOLS.index(x['ticker']),float(x['factor_denominator'])))
    rows=[]
    for day in RawMarket().days():
        for j,v in splits.get(day.date,[]):factor[j]*=v
        previous=history[-1]['close'] if history else np.full(20,np.nan)
        gap=np.where(day.valid[0],np.log(day.opens[0]*factor/previous),np.nan)
        first=ret(day,60,60);pending=[]
        week=pd.Timestamp(day.date).date().isocalendar()[:2];weekly=len(day.starts)==390 and week not in weeks
        if weekly:weekscore=daily_scores(history);weeks.add(week)
        for slot,end in enumerate([60,240]):
            if end>=len(day.starts):continue
            gscale=sd(np.asarray(gap_hist[-20:]),15) if gap_hist else np.full(20,np.nan)
            uscale=sd(np.asarray(opening_hist[-20:]),15) if opening_hist else np.full(20,np.nan)
            value,f,l=micro_scores(day,end,factor,bn_hist[slot],first,gscale,uscale,lull_hist[slot],gap);pending.append((slot,f,l))
            if day.date<'2021-01-01':continue
            origin=int(day.starts[0])+end;i=risk.index[origin];scores[i,:10]=value
            if end==60 and len(day.starts)==390:scores[i,10:]=weekscore
            for policy in range(20):
                if policy>=10 and not (end==60 and len(day.starts)==390):continue
                signal=np.isfinite(scores[i,policy]);q=risk.values(origin,origin+5);market=risk.extra['market_ready'][i]
                ready=signal&np.isfinite(q).all(axis=1)&market
                rows.append({'strategy':POLICIES[policy],'date':day.date,'year':day.date[:4],'origin':origin,'decision':origin+5,'slot':'10:30' if slot==0 else '13:30','membership_review':policy<10 or weekly,'rankable':int(signal.sum()),'common_eligible':int(ready.sum()),'candidate_5x5':bool(ready.sum()>=10),'primary':'CANDIDATE_READY_NONEXECUTED' if ready.sum()>=10 else 'SIGNAL_LT10' if signal.sum()<10 else 'SOURCE_POOL_LT10'})
        append_clock_histories(pending,bn_hist,lull_hist)
        valid=day.valid;allvalid=valid.all(axis=0)
        history.append({'close':np.where(valid[-1],day.closes[-1]*factor,np.nan),'open':np.where(valid[0],day.opens[0]*factor,np.nan),'high':np.where(allvalid,day.highs.max(axis=0)*factor,np.nan),'low':np.where(allvalid,day.lows.min(axis=0)*factor,np.nan)})
        gap_hist.append(gap);opening_hist.append(first)
    used=risk.extra['session_open']>0
    assert np.allclose(scores[used,0],risk.extra['micro_score'][used],equal_nan=True,rtol=0,atol=1e-14)
    daily=risk.extra['weekly_origin']>0
    assert np.allclose(scores[daily,10],risk.extra['long_score'][daily],equal_nan=True,rtol=0,atol=1e-14)
    np.savez_compressed(run/'COMPLETED_SIGNAL_SCORES.npz',scores=scores)
    frame=pd.DataFrame(rows);frame.to_parquet(run/'SOURCE_SIGNAL_PREFLIGHT.parquet',index=False,compression='zstd')
    summary=frame.groupby(['strategy','year','slot']).agg(scheduled=('origin','size'),rankable=('rankable',lambda x:int((x>=10).sum())),common_5x5=('candidate_5x5','sum')).reset_index();summary.to_csv(run/'SOURCE_SIGNAL_COVERAGE.csv',index=False)
    receipt={'status':'PASS_SOURCE_PRECOMPUTE_ONLY','seconds':time.perf_counter()-started,'events':len(rows),'policies':20,'original_two_score_parity':'PASS','score_SHA256':digest(run/'COMPLETED_SIGNAL_SCORES.npz'),'source_audit':verify_sources(run)}
    publish(run/'PREPARE_RECEIPT.json',receipt);return receipt
