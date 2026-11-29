"""Separated causal feature snapshots and post-hoc executable-unit labels."""
from __future__ import annotations
import numpy as np
import pandas as pd
from ..incremental_s2c_screen_v1.signals import micro_features,sd,median
from ..incremental_s2c_screen_v1.common import POLICIES


def unit_entry(day,j: int) -> tuple[int,float] | None:
    """One-share native receipt/volume schedule; not a full-size/broker fill."""
    previous=np.flatnonzero(day.valid[:63,j]);cap=int(day.volumes[previous[-1],j]*.01) if len(previous) else 0;earliest=66
    for t in range(66,min(76,len(day.starts))):
        if cap==0 and t>=earliest-1:
            known=np.flatnonzero(day.valid[:max(0,t-2),j]);cap=int(day.volumes[known[-1],j]*.01) if len(known) else 0;earliest=max(earliest,t+1)
        if t>=earliest and cap>0 and day.valid[t,j]:return t,float(day.opens[t,j])
    return None


def unit_label(day,j: int) -> tuple[float,int,int,str]:
    if len(day.starts)!=390:return np.nan,-1,-1,'KNOWN_HALF_DAY_NO_SAME_SESSION_ENDPOINT'
    entry=unit_entry(day,j)
    if entry is None:return np.nan,-1,-1,'NO_BOUNDED_ENTRY_REFERENCE'
    offset,price=entry;prior=np.flatnonzero(day.valid[:297,j])
    if not day.valid[300,j] or not len(prior) or int(day.volumes[prior[-1],j]*.01)<1:return np.nan,offset,-1,'MISSING_NOMINAL_EXECUTABLE_ENDPOINT'
    return float(np.log(day.opens[300,j]/price)),offset,300,'UNIT_RAW_EXECUTABLE_REFERENCE'


class Collector:
    def __init__(self,inputs,scores: np.ndarray,history: list[dict],factor: np.ndarray):
        self.inputs=inputs;self.scores=scores;self.history=list(history);self.factor=factor.copy();self.features=[];self.returns=[];self.origins=[];self.tickers=[];self.available=[];self.years=[];self.mhat=[];self.status=[];self.pending=None
        import json
        from pathlib import Path
        from ..stage012.model_registry import SYMBOLS
        facts=json.loads(Path('configs/hf1m_p019_verified_event_facts_v1.json').read_text())['events'];self.splits={}
        for r in facts:
            if r['kind']=='SPLIT' and r['date']>='2021-01-01':self.splits.setdefault(r['date'],[]).append((SYMBOLS.index(r['ticker']),float(r['factor_denominator'])))

    def begin(self,day) -> None:
        for j,r in self.splits.get(day.date,[]):self.factor[j]*=r
        f=micro_features(day,60,self.factor);origin=int(day.starts[0])+60;i=self.inputs.index[origin]
        prior=np.asarray([h['r60'] for h in self.history[-20:]],dtype=float);sigma=np.maximum(sd(prior,15),1e-4)
        volumes=np.asarray([h['volume60'] for h in self.history[-20:]],dtype=float);ref=median(volumes,15)
        ratio=np.where(ref>0,f['volume60']/ref,np.nan);b=self.inputs.data['b'][i];m=self.inputs.data['magnitude'][i]
        x=np.column_stack([f['r60'],sigma,ratio,self.scores[i,POLICIES.index('BN-M02')],m/b])
        g=self.inputs.values(origin,origin+5);eligible=np.isfinite(x).all(axis=1)&np.isfinite(g).all(axis=1)&(self.inputs.data['available'][i]<=origin+5)
        self.pending=(f,origin,x,eligible,m)

    def finish(self,day) -> None:
        if self.pending is None:raise AssertionError('MISSING_FEATURE_SNAPSHOT')
        f,origin,x,eligible,m=self.pending
        self.history.append({'r60':f['r60'],'volume60':f['volume60']})
        for j in range(20):
            if not eligible[j]:continue
            r,entry,exit_,status=unit_label(day,j)
            self.features.append(x[j]);self.returns.append(r);self.origins.append(origin);self.tickers.append(j);self.available.append(int(day.starts[0])+exit_+3 if exit_>=0 else -1);self.years.append(int(day.date[:4]));self.mhat.append(m[j]);self.status.append(status)
        self.pending=None

    def arrays(self) -> dict[str,np.ndarray]:
        return {'features':np.asarray(self.features),'returns':np.asarray(self.returns),'origins':np.asarray(self.origins,np.int64),'tickers':np.asarray(self.tickers,np.int16),'available':np.asarray(self.available,np.int64),'years':np.asarray(self.years,np.int16),'mhat':np.asarray(self.mhat),'label_status':np.asarray(self.status,str)}
