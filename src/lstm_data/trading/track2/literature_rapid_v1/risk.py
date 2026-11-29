"""Signed causal risk support and strictly pre-2021 reference/mapping checks."""
from __future__ import annotations
from collections import Counter
from pathlib import Path
import json
import numpy as np
import pandas as pd

from ..stage_b_60pct_source_repair_v1.inputs import Inputs,estimate,history_window
from ..stage_b_60pct_source_repair_v1.engine import choose
from ..incremental_s2c_screen_v1.signals import sd,ret
from ..rapid_v1.sources import RawMarket
from ..stage012.model_registry import SYMBOLS
from .common import CACHE,STAGE_B

CUTOFF=int(pd.Timestamp('2021-01-01',tz='UTC').timestamp()//60)


def ewma_side(sample: np.ndarray) -> np.ndarray:
    """Count observed zeros; preserve elapsed slots and original seed/mass."""
    return np.stack([estimate(np.minimum(sample,0))['ewma'],estimate(np.maximum(sample,0))['ewma']],axis=1)


def covariance(sample: np.ndarray) -> tuple[np.ndarray | None,int]:
    good=np.isfinite(sample).all(axis=1);x=sample[good];n=len(x)
    if n<40 or (x.std(axis=0,ddof=1)<=0).any():return None,n
    c=.75*np.corrcoef(x,rowvar=False)+.25*np.eye(x.shape[1])
    if not np.isfinite(c).all() or np.linalg.eigvalsh(c).min() < -1e-10:raise AssertionError('NON_PSD_RISK')
    return c,n


def variance(c: np.ndarray,sigma: np.ndarray,side: np.ndarray) -> float:
    w=.06*side*sigma
    value=float(w@c@w)
    if not np.isfinite(value) or value<=0:raise AssertionError('INVALID_PORTFOLIO_RISK')
    return value


class Risk:
    def __init__(self):
        self.inputs=Inputs(STAGE_B)
        geo=pd.read_parquet(CACHE/'movement_geometry.parquet')
        self.origins=pd.DatetimeIndex(pd.to_datetime(geo.origin_id,utc=True)).to_numpy(dtype='datetime64[ns]').astype(np.int64)//60000000000
        self.available=pd.DatetimeIndex(geo.exit_end_utc).to_numpy(dtype='datetime64[ns]').astype(np.int64)//60000000000+2
        self.slots=geo.slot.to_numpy(str);self.geo_index={int(t):i for i,t in enumerate(self.origins)}
        self.moves=np.load(CACHE/'matured_source_moves.npy',mmap_mode='r')
        self.slot_index={int(t):(0 if slot=='10:30' else 1) for t,slot in zip(self.origins,self.slots) if slot in ('10:30','13:30')}
        self.windows: dict[int,np.ndarray]={}
        self.side=np.full((len(self.inputs.index),20,2),np.nan)
        self.refs=np.full((2,20,4),np.nan);self.ref_counts=np.zeros((2,20,4),np.int32)
        self.T4: dict[int,tuple[float,float,int]]={};self.prefix: dict={}

    def history(self,origin: int) -> np.ndarray:
        if origin not in self.windows:
            slot='10:30' if self.slot_index[origin]==0 else '13:30'
            self.windows[origin]=history_window(self.origins,self.available,self.slots,slot,origin+5)
        return self.windows[origin]

    def sample(self,origin: int) -> np.ndarray:
        return np.asarray(self.moves[self.history(origin)])

    def prepare_controls(self) -> dict:
        values=[[[] for _ in range(4)] for _ in range(2)]
        for origin in self.origins:
            t=int(origin)
            if t>=CUTOFF or t not in self.slot_index:continue
            st=estimate(self.sample(t));d=ewma_side(self.sample(t));slot=self.slot_index[t]
            for k,a in enumerate([st['rolling'],st['ewma'],d[:,0],d[:,1]]):values[slot][k].append(a)
        for slot in range(2):
            for k in range(4):
                x=np.asarray(values[slot][k]);count=np.isfinite(x).sum(axis=0);self.ref_counts[slot,:,k]=count
                for j in range(20):
                    valid=x[np.isfinite(x[:,j]),j]
                    if len(valid)>=20 and np.median(valid)>0:self.refs[slot,j,k]=float(np.median(valid))
        parity=0;support=Counter()
        for t,i in self.inputs.index.items():
            if self.inputs.extra['session_open'][i]<=0:continue
            sample=self.sample(t);self.side[i]=ewma_side(sample)
            if parity<100 and i%7==0:
                st=estimate(sample)
                assert np.allclose(st['rolling'],self.inputs.data['rolling'][i],equal_nan=True,rtol=0,atol=1e-14)
                assert np.allclose(st['ewma'],self.inputs.data['ewma'][i],equal_nan=True,rtol=0,atol=1e-14);parity+=1
            support[str(pd.Timestamp(t*60,unit='s',tz='UTC').year),'origin_events']+=1
            support[str(pd.Timestamp(t*60,unit='s',tz='UTC').year),'side_ready_names']+=int(np.isfinite(self.side[i]).all(axis=1).sum())
        self.prefix={'source':'ORIGINAL_SIGNED_MATURED_TAPE; noPIT_HOLDsupplement','prefix':'2020-09-01..2020-12-31; only available before each snapshot','reference_semantics':['ROLLING','EWMA_RMS','LONG_NEGATIVE_RMS','SHORT_POSITIVE_RMS'],'reference_values':self.refs,'reference_counts':self.ref_counts,'minimum_reference_snapshots':20,'floor':'max1e-6,.25ref','original_classic_numerical_parity_samples':parity,'coverage':[{'year':k[0],'measure':k[1],'count':v} for k,v in support.items()]}
        return self.prefix

    def downside_q(self,origin: int,js: list[int],side: np.ndarray) -> np.ndarray:
        i=self.inputs.index[origin];slot=self.slot_index[origin];col=np.where(side>0,0,1)
        b=self.refs[slot,js,2+col];d=self.side[i,js,col];floor=np.maximum(1e-6,.25*b)
        return np.where(np.isfinite(b)&(b>0)&np.isfinite(d),np.clip(b/np.maximum(d,floor),.5,1.5),np.nan)

    def state(self,origin: int,js: list[int],kind: str) -> float:
        i=self.inputs.index[origin];slot=self.slot_index[origin]
        if kind=='S2C':value=self.inputs.data['magnitude'][i,js];b=self.inputs.data['b'][i,js];floor=self.inputs.data['floor'][i,js]
        else:
            col=0 if kind=='ROLL' else 1;value=self.inputs.data['rolling' if col==0 else 'ewma'][i,js];b=self.refs[slot,js,col];floor=np.maximum(1e-6,.25*b)
        if not (np.isfinite(value)&np.isfinite(b)&(b>0)&np.isfinite(floor)).all():return np.nan
        return float(np.median(value/np.maximum(b,floor)))

    def basket_risk(self,origin: int,js: list[int],side: np.ndarray,mhat: np.ndarray | None=None) -> tuple[float,float,int]:
        sample=self.sample(origin);c,n=covariance(sample[:,js])
        if c is None:return np.nan,np.nan,n
        hist=estimate(sample)['ewma'][js]
        if not np.isfinite(hist).all():return np.nan,np.nan,n
        vh=variance(c,hist,side)
        if mhat is None:
            i=self.inputs.index.get(origin);mhat=self.inputs.data['magnitude'][i,js] if i is not None else np.full(len(js),np.nan)
        assert mhat is not None
        vp=variance(c,np.sqrt(np.pi/2)*mhat,side) if (np.isfinite(mhat)&(mhat>=0)).all() and (mhat>0).any() else np.nan
        return vh,vp,n


def prefix_sources(risk: Risk) -> tuple[dict,list[dict],np.ndarray,np.ndarray]:
    """One2020 warmup source pass; no screened performance or later history."""
    folder=Path('reports/experiments/hf20_s9_mag_stage2_s2c_ca_2026-10-28/F21')
    cal=pd.read_parquet(folder/'calibration_scores.parquet');coef={str(r['group']):(float(r['scale']),float(r['c_star'])) for r in pd.read_csv(folder/'calibration_coefficients.csv').to_dict('records')}
    magnitudes={}
    for r in cal.to_dict('records'):
        if str(r['slot']) not in ('10:30','13:30'):continue
        origin=int(pd.Timestamp(r['origin_id']).timestamp()//60)
        if int(pd.Timestamp(r['label_maturity_utc']).timestamp()//60)>=CUTOFF:continue
        scale,cstar=coef[str(r['category'])];m=scale*max(0.,np.exp(float(r['Mhat']))*cstar-1)
        magnitudes.setdefault(origin,np.full(20,np.nan))[SYMBOLS.index(str(r['ticker']))]=m
    facts=json.loads(Path('configs/hf1m_p019_verified_event_facts_v1.json').read_text())['events'];splits={}
    for r in facts:
        if r['kind']=='SPLIT':splits.setdefault(r['date'],[]).append((SYMBOLS.index(r['ticker']),float(r['factor_denominator'])))
    factor=np.ones(20);last=np.full(20,np.nan);last_marks=last.copy();last_at=np.full(20,-1,np.int64)
    gaps=[];firsts=[];feature_history=[];hist_vars=[];proxy=[];realized=[];failure=Counter();pre_baskets=0
    for day in RawMarket(first='2020-01-01',last='2020-12-31').days():
        for j,v in splits.get(day.date,[]):factor[j]*=v
        gap=np.where(day.valid[0],np.log(day.opens[0]*factor/last),np.nan);first=ret(day,60,60)
        gs=sd(np.asarray(gaps[-20:]),15) if gaps else np.full(20,np.nan);us=sd(np.asarray(firsts[-20:]),15) if firsts else np.full(20,np.nan)
        score=.5*gap/np.maximum(gs,1e-4)+.5*first/np.maximum(us,1e-4);old={}
        for offset in [60,240]:
            if offset>=len(day.starts):continue
            origin=int(day.starts[0])+offset
            if origin not in risk.slot_index:continue
            st=estimate(risk.sample(origin));eligible=np.isfinite(score)&np.isfinite(st['rolling'])&np.isfinite(st['ewma'])
            selected=choose(score,eligible,old,0);old=selected
            if not selected:failure['NO_2020_SOURCE_BASKET']+=1;continue
            pre_baskets+=1;js=sorted(selected);side=np.asarray([selected[j][0] for j in js]);m=magnitudes.get(origin,np.full(20,np.nan))[js]
            vh,vp,count=risk.basket_risk(origin,js,side,m)
            if not np.isfinite(vh):failure['INSUFFICIENT_SHARED_CORRELATION_SUPPORT']+=1;continue
            hist_vars.append(vh)
            gi=risk.geo_index[origin]
            if risk.available[gi]>=CUTOFF:continue
            target=np.asarray(risk.moves[gi,js])
            if np.isfinite(vp) and np.isfinite(target).all():proxy.append(vp);realized.append(float((.06*side@target)**2))
        from ..incremental_s2c_screen_v1.signals import micro_features
        f=micro_features(day,60,factor);feature_history.append({'r60':f['r60'],'volume60':f['volume60']})
        gaps.append(gap);firsts.append(first);last=np.where(day.valid[-1],day.closes[-1]*factor,np.nan)
        for j in range(20):
            valid=np.flatnonzero(day.valid[:,j])
            if len(valid):last_marks[j]=day.closes[valid[-1],j];last_at[j]=int(day.starts[valid[-1]])+3
    ratio=float(np.mean(realized)/np.mean(proxy)) if proxy else np.nan
    status='PASS' if len(hist_vars)>=30 and len(proxy)>=20 and .1<=ratio<=10 else 'HOLD_RISK_REFERENCE' if len(hist_vars)<30 else 'HOLD_RISK_MAPPING'
    result={'status':status,'historical_portfolio_variances':len(hist_vars),'V_ref':float(np.median(hist_vars)) if len(hist_vars)>=30 else None,'genuine_2020_base_baskets':pre_baskets,'calibration_risk_pairs':len(proxy),'mean_realized_squared_over_mean_proxy_variance':ratio,'required_pairs':20,'required_reference_baskets':30,'sanity_ratio_interval':[.1,10],'calibration_warning':'Original restricted F21 network predictions transformed by original C3 fitted on this2020 calibration sample; all known before2021, but in-calibration sanity is NOT independent validation nor a2020 issuance claim','source_failures':dict(failure),'PSD':'.75 samplecorr+.25I; complete-case>=40/60; no absent returns imputed','not_original_paper_replication':True,'factor_end_2020':factor.copy()}
    return result,feature_history[-20:],last_marks,last_at
