"""Causal finite-support control version; archived neural forecasts stay untouched."""
from __future__ import annotations

from pathlib import Path
import time

import numpy as np
import pandas as pd

from ..final_directional_slate.risk_inputs import RiskInputs, factor, control as strict_control
from ..high_exposure_v1.policy import momentum, residual60
from ..rapid_v1.sources import RawMarket
from ..stage012.model_registry import SYMBOLS
from .common import CACHE, R4, digest, load, parquet, publish, verify_sources


def estimate(sample: np.ndarray, minimum: int=40, decay: float=.94) -> dict[str,np.ndarray]:
    """Seed first finite square, retain elapsed slots, normalize observed support.

    On a complete window this is the original recurrence, including initialization.
    Missing rows contribute no value or weight; their elapsed decay is still applied.
    """
    n,k=sample.shape
    result={name:np.full(k,np.nan) for name in ['rolling','ewma','mass','ess','first','last']}
    count=np.isfinite(sample).sum(axis=0);result['count']=count
    for j in range(k):
        ix=np.flatnonzero(np.isfinite(sample[:,j]))
        if not len(ix):continue
        result['first'][j]=ix[0];result['last'][j]=ix[-1]
        w=(1-decay)*decay**(n-1-ix)
        w[0]=decay**(n-1-ix[0])
        mass=float(w.sum());result['mass'][j]=mass;result['ess'][j]=mass**2/float((w*w).sum())
        if len(ix)<minimum:continue
        x=abs(sample[ix,j])
        result['rolling'][j]=np.median(x)
        result['ewma'][j]=np.sqrt(np.dot(w,x*x)/mass)
    return result


def history_window(origins: np.ndarray, available: np.ndarray, slots: np.ndarray,
                   slot: str, decision: int) -> np.ndarray:
    if len(np.unique(origins))!=len(origins):raise ValueError('DUPLICATE_HISTORICAL_ORIGIN')
    if (np.diff(origins)<=0).any() or not (available>origins).all():raise ValueError('INVALID_HISTORICAL_ORDER_OR_MATURITY')
    # Strictly mature/received before decision; no forward labels or older-window expansion.
    return np.flatnonzero((slots==slot)&(available<decision))[-60:]


class Inputs(RiskInputs):
    def __init__(self, run: Path):
        super().__init__()
        d=dict(np.load(run/'CONTROL_DERIVATIVE.npz',allow_pickle=False))
        for name in ['g','rolling','ewma','control_count','control_latest']:
            self.data[name]=d[name]
        self.extra=d


def prepare(run: Path) -> None:
    started=time.perf_counter();verify_sources(run)
    risk=RiskInputs();m=RawMarket();geo=pd.read_parquet(CACHE/'movement_geometry.parquet')
    origins=pd.DatetimeIndex(pd.to_datetime(geo.origin_id,utc=True)).to_numpy(dtype='datetime64[ns]').astype(np.int64)//60000000000
    targets=pd.DatetimeIndex(geo.exit_end_utc).to_numpy(dtype='datetime64[ns]').astype(np.int64)//60000000000
    anchor=pd.DatetimeIndex(geo.entry_end_utc).to_numpy(dtype='datetime64[ns]').astype(np.int64)//60000000000-1
    avail=targets+2;slots=geo.slot.to_numpy(str)
    oldmoves=np.load(CACHE/'matured_source_moves.npy',allow_pickle=False)
    primary=oldmoves.copy()  # never silently replace a frozen finite observation
    eligible_slot=np.isin(slots,['10:30','13:30'])
    missing=~np.isfinite(oldmoves)&eligible_slot[:,None]&(targets[:,None]<28928160)
    a=np.full(oldmoves.shape,np.nan);b=a.copy();a_kind=np.zeros(oldmoves.shape,np.int8);b_kind=a_kind.copy()
    requests={}
    for i,j in zip(*np.where(missing)):
        requests.setdefault(int(anchor[i]),[]).append((int(i),int(j),0))
        requests.setdefault(int(targets[i]-1),[]).append((int(i),int(j),1))
    factor_now=np.ones(20);facts=load(Path('configs/hf1m_p019_verified_event_facts_v1.json'))['events'];splits={}
    for row in facts:
        if row['kind']=='SPLIT':splits.setdefault(row['date'],[]).append((SYMBOLS.index(row['ticker']),float(row['factor_denominator'])))
    shape=risk.data['magnitude'].shape
    micro=np.full(shape,np.nan);long=np.full(shape,np.nan);weekly_origin=np.full(shape[0],-1,np.int64)
    weekly=np.zeros(shape[0],bool);session_open=np.full(shape[0],-1,np.int64);session_close=session_open.copy()
    long_cutoff=session_open.copy();previous_close=-1;weekcut=-1
    history=[];week_seen=set();weekscore=np.full(20,np.nan);weekorigin=-1
    event_meta=[];at_decision_mark=np.full(shape,False)
    for day in m.days():
        for j,f in splits.get(day.date,[]):factor_now[j]*=f
        lo,hi=int(day.starts[0]),int(day.starts[-1])+1
        needed=[t for t in requests if lo<=t<hi]
        supplement=set()
        if needed and day.date in m.gaps:
            supplement={(int(pd.Timestamp(r['t']).timestamp()//60),SYMBOLS.index(r['symbol'])) for r in load(Path(m.gaps[day.date]['path']))['bars']}
        for t in needed:
            offset=t-lo
            for i,j,leg in requests[t]:
                if day.valid[offset,j]:
                    value=day.closes[offset,j]*factor_now[j]
                    kind=2 if (t,j) in supplement else 1
                    if leg==0:a[i,j]=value;a_kind[i,j]=kind
                    else:b[i,j]=value;b_kind[i,j]=kind
        if day.date>='2021-01-01':
            week=pd.Timestamp(day.date).date().isocalendar()[:2]
            review=len(day.starts)==390 and week not in week_seen
            if review:weekscore=momentum(history);weekorigin=lo+60;weekcut=previous_close;week_seen.add(week)
            for offset in [60,240]:
                if offset>=len(day.starts):continue
                t=lo+offset;ix=risk.index[t]
                micro[ix]=residual60(day.opens,day.closes,day.valid,offset)
                if offset==60 and len(day.starts)==390:long[ix]=weekscore;weekly_origin[ix]=weekorigin;weekly[ix]=review;long_cutoff[ix]=weekcut
                session_open[ix]=lo;session_close[ix]=hi
                for j in range(20):
                    prior=np.flatnonzero(day.valid[:offset+3,j])
                    at_decision_mark[ix,j]=bool(len(prior) and t+5-(lo+int(prior[-1])+3)<=5)
                event_meta.append((day.date,t,ix,offset,len(day.starts)==390))
        history.append(np.where(day.valid[-1],day.closes[-1]*factor_now,np.nan))
        previous_close=hi
    # Source-observation identity is verified, but historical delivery/revision time is not.
    # Therefore reconstructed supplemental candidates are NOT promoted into primary history.
    candidate=np.full(oldmoves.shape,np.nan)
    good=missing&np.isfinite(a)&np.isfinite(b)&(a>0)&(b>0)
    candidate[good]=np.log(b[good]/a[good])
    lineage=[]
    for i in np.flatnonzero(eligible_slot):
        if targets[i]>=28928160:continue
        for j in range(20):
            original=np.isfinite(oldmoves[i,j]);recovered=bool(good[i,j])
            lineage.append({'origin':int(origins[i]),'ticker':j,'slot':str(slots[i]),'anchor_minute':int(anchor[i]),'target_minute':int(targets[i]-1),
                'mature_available_assumed':int(avail[i]),'original_value':float(oldmoves[i,j]) if original else None,
                'candidate_value':float(candidate[i,j]) if recovered else None,'anchor_kind':int(a_kind[i,j]),'target_kind':int(b_kind[i,j]),
                'source_code':'ORIGINAL_FINITE' if original else 'VERIFIED_SUPPLEMENT_CANDIDATE_PIT_HOLD' if recovered and max(a_kind[i,j],b_kind[i,j])==2 else 'VERIFIED_CANONICAL_CANDIDATE_PIT_HOLD' if recovered else 'STILL_MISSING_OR_INVALID',
                'primary_allowed':bool(original),'availability_proof':'ORIGINAL_FROZEN_MATURITY_CONTRACT' if original else 'NO_INDEPENDENT_HISTORICAL_DELIVERY_OR_REVISION_PROOF'})
    parquet(run/'REPAIRED_INPUT_PROVENANCE.parquet',lineage)
    g=risk.data['g'].copy();roll=np.full(shape,np.nan);ewma=roll.copy();counts=np.zeros(shape,np.int16)
    latest=np.full(shape[0],-1,np.int64);mass=np.full(shape,np.nan);ess=mass.copy();first=mass.copy();last=mass.copy()
    g[:,:,1:3]=np.nan;rows=[];parity=[]
    for date,t,ix,offset,full in event_meta:
        decision=t+5;slot='10:30' if offset==60 else '13:30'
        h=history_window(origins,avail,slots,slot,decision)
        st=estimate(primary[h]);roll[ix]=st['rolling'];ewma[ix]=st['ewma'];counts[ix]=st['count']
        mass[ix]=st['mass'];ess[ix]=st['ess'];first[ix]=st['first'];last[ix]=st['last']
        latest[ix]=int(avail[h[-1]]) if len(h) else -1
        g[ix,:,1]=factor(risk.data['b'][ix],risk.data['floor'][ix],roll[ix]);g[ix,:,2]=factor(risk.data['b'][ix],risk.data['floor'][ix],ewma[ix])
        strict_r,strict_e,_=strict_control(primary[h]);dense=np.isfinite(primary[h]).all(axis=0)&(len(h)>=40)
        if dense.any():
            assert np.allclose(roll[ix,dense],strict_r[dense],rtol=0,atol=1e-14)
            assert np.allclose(ewma[ix,dense],strict_e[dense],rtol=0,atol=1e-14)
            parity.append(float(np.max(abs(ewma[ix,dense]-strict_e[dense]))))
        for j in range(20):
            valid=np.flatnonzero(np.isfinite(primary[h,j]));last_h=int(h[valid[-1]]) if len(valid) else -1
            first_h=int(h[valid[0]]) if len(valid) else -1
            refs=bool(np.isfinite(risk.data['b'][ix,j]) and np.isfinite(risk.data['floor'][ix,j]) and risk.data['b'][ix,j]>0 and risk.data['floor'][ix,j]>0)
            rows.append({'date':date,'origin':t,'decision':decision,'fold':'F'+date[2:4],'slot':slot,'ticker':j,'window':len(h),'valid_count':int(counts[ix,j]),
                'old_count':int(risk.data['control_count'][ix,j]),'old_classic_ready':bool(np.isfinite(risk.data['g'][ix,j,1:3]).all()),
                'rolling':float(roll[ix,j]),'ewma':float(ewma[ix,j]),'q_rolling':float(g[ix,j,1]),'q_ewma':float(g[ix,j,2]),
                'new_classic_ready':bool(np.isfinite(g[ix,j,1:3]).all()),'S2C_ready':bool(np.isfinite(g[ix,j,3]) and risk.data['available'][ix,j]<=decision),
                'S2C_available':int(risk.data['available'][ix,j]),'reference_ready':refs,'weight_mass':float(mass[ix,j]),'ESS':float(ess[ix,j]),
                'first_support_origin':int(origins[first_h]) if first_h>=0 else -1,'last_support_origin':int(origins[last_h]) if last_h>=0 else -1,
                'last_support_available':int(avail[last_h]) if last_h>=0 else -1,'support_wall_age_minutes':decision-int(avail[last_h]) if last_h>=0 else -1,
                'leading_missing_slots':int(valid[0]) if len(valid) else len(h),'trailing_missing_slots':len(h)-1-int(valid[-1]) if len(valid) else len(h),
                'candidate_recovered_points_within_window':int(good[h,j].sum()),'primary_source':'ORIGINAL_FINITE_SUPPORT_ONLY'})
    assert np.array_equal(g[:,:,3],risk.data['g'][:,:,3],equal_nan=True)
    np.savez_compressed(run/'CONTROL_DERIVATIVE.npz',g=g,rolling=roll,ewma=ewma,control_count=counts,control_latest=latest,
        micro_score=micro,long_score=long,weekly_origin=weekly_origin,weekly_flag=weekly,session_open=session_open,session_close=session_close,market_ready=at_decision_mark,
        weight_mass=mass,ESS=ess,long_cutoff=long_cutoff)
    parquet(run/'CONTROL_AND_FORECAST_COVERAGE.parquet',rows)
    coverage=pd.DataFrame(rows)
    coverage.groupby(['fold','slot','ticker']).agg(events=('origin','size'),old_classical=('old_classic_ready','sum'),new_classical=('new_classic_ready','sum'),model=('S2C_ready','sum'),min_count=('valid_count','min'),mean_count=('valid_count','mean')).reset_index().to_csv(run/'CONTROL_AND_FORECAST_COVERAGE.csv',index=False)
    old=pd.read_parquet(R4/'COMMON_OPPORTUNITIES.parquet');old_ready={(str(r['strategy']),int(r['origin'])):r['status']=='READY' for r in old.to_dict('records')}
    waterfall=[]
    for date,t,ix,offset,full in event_meta:
        available=g[ix].copy();available[risk.data['available'][ix]>t+5,3]=np.nan
        for policy,scores in [('MICRO-CROSS-60',micro[ix])]+([('LONG-HORIZON-CROSS-60',long[ix])] if offset==60 and full else []):
            rankable=np.isfinite(scores);ready=rankable&np.isfinite(available).all(axis=1)&at_decision_mark[ix]
            waterfall.append({'strategy':policy,'date':date,'year':date[:4],'origin':t,'decision':t+5,'slot':'10:30' if offset==60 else '13:30',
                'rankable':int(rankable.sum()),'common_eligible':int(ready.sum()),'candidate_5x5':bool(ready.sum()>=10),
                'old_r4_accepted':old_ready[(policy.removesuffix('-60'),t)],'status':'B0_CANDIDATE_CAPACITY_ONLY_NOT_FUNDED'})
    pd.DataFrame(waterfall).to_csv(run/'B0_SOURCE_GATE_WATERFALL.csv',index=False)
    assert old.loc[old.strategy.eq('MICRO-CROSS'),'status'].eq('READY').sum()==196
    assert old.loc[old.strategy.eq('LONG-HORIZON-CROSS'),'status'].eq('READY').sum()==3
    publish(run/'B0_RECEIPT.json',{'status':'PASS','events':len(waterfall),'old_micro':{'scheduled':2003,'accepted':196},'old_long':{'scheduled':998,'accepted':3},
        'dense_EWMA_max_abs_error':max(parity,default=0.),'primary_model_q_unchanged':True,'optional_gap_candidates':int(good.sum()),'candidates_withheld_PIT':int(good.sum()),
        'primary_gap_promotions':0,'seconds':time.perf_counter()-started,'control_sha256':digest(run/'CONTROL_DERIVATIVE.npz'),'source_audit':verify_sources(run)})
