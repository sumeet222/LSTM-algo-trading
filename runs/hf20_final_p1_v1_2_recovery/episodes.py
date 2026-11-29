"""Recover first/last fill clocks from authenticated archived closure records."""
from collections import defaultdict
from decimal import Decimal, ROUND_UP, ROUND_DOWN
import gzip
import json
import math
from pathlib import Path
import pickle
import sys
import numpy as np
import pandas as pd
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from lstm_data.trading.track2.rapid_v1.sources import valid_ohlcv
from .common import OUT, REF, ROSTER, save, sha, now
from .data import HistoricalData
from .prepare import reopen


def external(raw: float, sign: int) -> float:
    price=Decimal(str(raw))*(1+sign*Decimal('.001'))
    return float(price.quantize(Decimal('.01'),rounding=ROUND_UP if sign>0 else ROUND_DOWN))


def run(data: HistoricalData) -> None:
    ending=REF/'ENDING_AGGREGATE_STATE.pkl.gz'
    assert sha(ending)==json.loads((REF/'HANDOFF_QA.json').read_text())['current_artifact_SHA256'][ending.name]
    with gzip.GzipFile(filename=ending,mode='rb') as f:
        state=pickle.load(f)
    closes=np.full((1005,20),np.nan)
    for i in range(len(closes)):
        day=data.day(i)
        closes[i]=np.where(day.valid[-1],day.closes[-1]*data.factors[i],np.nan)
    observations=[]
    for n,book in enumerate(state['books']):
        sid=book.strategy
        if sid not in ROSTER or book.arm!=ROSTER[sid]+'-B':
            continue
        closed=[(key,values) for key,values in state['episode_exits'].items() if (key[0],key[1],key[4])==(sid,ROSTER[sid],'B')]
        rows=[]
        for (key,(end,reason)),wall,physical in zip(closed,state['durations'][n],book.durations,strict=True):
            j=key[2]
            entry=end-wall
            d=physical['entry_session']
            x=physical['exit_session']
            assert j==physical['ticker'] and reason==physical['reason'] and data.opens[d]<=entry<data.ends[d] and data.opens[x]<=end<data.ends[x]
            assert data.opens[d]+60==key[3] and key[3]+5<entry<=key[3]+15
            rows.append((j,1 if physical['side']=='LONG' else -1,d,entry,x,end,reason))
        for j,ep in state['episodes'][n].items():
            d=book.first_held[j]
            rows.append((j,ep.side,d,ep.started,None,None,'OPEN_RIGHT_CENSORED'))
        for j,side,d,entry,x,end,reason in rows:
            pos=int(data.offsets[d]+entry-data.opens[d])
            raw=float(data.raw[pos,j,0])
            entry_fill=external(raw,side)
            price=entry_fill*data.factors[d,j]
            if x is None:
                ep=state['episodes'][n][j]
                assert math.isclose(price,ep.entry*data.factors[-1,j],rel_tol=1e-10)
            rec=dict(account_id=book.account_id,algorithm_id=sid,ticker=SYMBOLS[j],side=side,
                     entry_date=data.dates[d],entry_utc_minute=entry,entry_raw_open=raw,entry_external=entry_fill,
                     exit_date=None if x is None else data.dates[x],exit_utc_minute=end,terminal_event=reason,
                     held_sessions=(1004 if x is None else x)-d,relative6=data.relative[d,j],q=data.q[d,j],
                     atr=data.atr[d,j],stop_momentum=side*data.momentum[d,1,j],rank=data.rank[d,1,j])
            if d>=21:
                v=np.log(closes[d-1]/closes[d-21])
                rec['prior_panel_20']=float(np.nanmean(v)) if np.isfinite(v).sum()>=10 else np.nan
            if x is not None:
                endpos=int(data.offsets[x]+end-data.opens[x])
                exit_raw=float(data.raw[endpos,j,0])
                exit_fill=external(exit_raw,-side)
                out_price=exit_fill*data.factors[x,j]
                rec.update(exit_raw_open=exit_raw,exit_external=exit_fill,exit_signed=side*math.log(out_price/price))
                for h in (5,10,20):
                    if x+h<len(closes):
                        rec[f'post_exit_{h}']=side*np.log(closes[x+h,j]/out_price)
            for h in (1,5,10,20):
                if d+h>=len(closes):
                    continue
                rec[f'entry_h{h}']=side*np.log(closes[d+h,j]/price)
                panel=np.log(closes[d+h]/closes[d])
                rec[f'panel_h{h}']=float(np.nanmean(panel)) if np.isfinite(panel).sum()>=10 else np.nan
            observations.append(rec)
    frame=pd.DataFrame(observations)
    assert frame.entry_date.max()<='2024-12-31' and frame.exit_date.dropna().max()<='2024-12-31'
    assert len(frame)==5205 and not frame.duplicated(['account_id','ticker','entry_utc_minute']).any()
    for side,name in [(1,'LONG'),(-1,'SHORT')]:
        subset=frame[frame.side==side]
        subset.to_parquet(OUT/(name+'_EPISODE_EVENT_STUDY.parquet'),compression='zstd',index=False)
    short=frame[frame.side==-1]
    losses=short[(short.terminal_event=='STOP')&(short.held_sessions<10)&(short.exit_signed<0)]
    eligible=losses[losses.entry_h10.notna()]
    n=len(eligible)
    positive=int((eligible.entry_h10>0).sum())
    coefficient=2.20 if n>=50 and positive*2>=n else 1.55
    save('SHORT_H2_DIRECTION_LOCK.json',dict(locked_UTC=now(),n=n,positive=positive,p=positive/n if n else None,coefficient=coefficient,
         pre_horizon_eligible=len(losses),censored_or_missing=len(losses)-n,closed_short_stops=int((short.terminal_event=='STOP').sum()),source='original archived episode_exits keyed origin and last fill, engine wall durations and physical book durations in identical closure order; archive-only clock reconstruction; original printed raw open and signed retail concession',short_episode_sha256=sha(OUT/'SHORT_EPISODE_EVENT_STUDY.parquet')))
    print('H2 locked',n,positive,coefficient,flush=True)


if __name__=='__main__':
    run(reopen(Path(sys.argv[1])))
