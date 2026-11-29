"""Attach descriptive price paths to archived physical clocks without replaying decisions."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from .common import OUT
from .prepare import reopen


def run(scratch: Path) -> None:
    data=reopen(scratch)
    # Only a bounded day's 20-name source is decoded at once. Full days use cached
    # extrema of genuine minute CLOSE marks, never an intraminute high or low.
    high=np.full((1005,20),np.nan)
    low=high.copy()
    count=np.zeros((1005,20),dtype=int)
    for i in range(1005):
        day=data.day(i)
        marks=np.where(day.valid,day.closes*data.factors[i],np.nan)
        count[i]=np.isfinite(marks).sum(axis=0)
        active=count[i]>0
        high[i,active]=np.nanmax(marks[:,active],axis=0)
        low[i,active]=np.nanmin(marks[:,active],axis=0)
    records=[]
    for side in ('LONG','SHORT'):
        entries=pd.read_parquet(OUT/(side+'_EPISODE_EVENT_STUDY.parquet')).to_dict('records')
        for row in entries:
            i=data.dates.index(row['entry_date'])
            j=SYMBOLS.index(row['ticker'])
            first=int(row['entry_utc_minute']-data.opens[i])
            sign=row['side']
            basis=row['entry_external']*data.factors[i,j]
            out={k:row[k] for k in ('account_id','ticker','entry_utc_minute')}
            windows={str(h):(i+h,int(data.lengths[i+h])) for h in (1,5,10,20) if i+h<1005}
            if pd.notna(row['exit_date']):
                x=data.dates.index(row['exit_date'])
                offset=int(row['exit_utc_minute']-data.opens[x])
                windows['actual']=(x,offset)  # exit at open; its minute close occurs later
                mark, _=data.extrema(j,int(row['exit_utc_minute'])-3,int(row['exit_utc_minute']),data.factors[x,j])
                out['exit_open_vs_latest_received_minute_log']=np.log(row['exit_raw_open']/mark) if np.isfinite(mark) else np.nan
            first_day=data.day(i)
            for name,(k,end) in windows.items():
                end_first=end if k==i else len(first_day.starts)
                vals=first_day.closes[first:end_first,j][first_day.valid[first:end_first,j]]*data.factors[i,j]
                if k!=i:
                    day=data.day(k)
                    tail=day.closes[:end,j][day.valid[:end,j]]*data.factors[k,j]
                    vals=np.r_[vals,high[i+1:k,j],low[i+1:k,j],tail]
                vals=vals[np.isfinite(vals)]
                if len(vals):
                    moves=sign*np.log(vals/basis)
                    out['min_signed_'+name]=float(moves.min())
                    out['max_signed_'+name]=float(moves.max())
            records.append(out)
    pd.DataFrame(records).to_parquet(OUT/'EPISODE_PATH_CONTEXT.parquet',index=False,compression='zstd')


if __name__=='__main__':
    run(Path(sys.argv[1]))
