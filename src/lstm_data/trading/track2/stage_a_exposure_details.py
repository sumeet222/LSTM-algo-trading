"""Bounded diagnostic additions: weekly source candidates and historical gap traces."""
from pathlib import Path
import json

import numpy as np
import pandas as pd

from .stage_a_exposure_diagnostics import CACHE, R4, epoch, selected, sha, write_csv
from .final_directional_slate.risk_inputs import RiskInputs
from .high_exposure_v1.policy import momentum
from .rapid_v1.sources import RawMarket
from .stage012.model_registry import SYMBOLS


def details(out: Path) -> None:
    events=pd.read_parquet(out/'DECISION_PANEL.parquet')
    opportunities=pd.read_parquet(R4/'COMMON_OPPORTUNITIES.parquet')
    original_selected={(str(r['strategy']),int(r['origin'])):str(r['selected']) for r in opportunities.to_dict('records')}
    names=pd.read_parquet(out/'TICKER_SOURCE_PANEL.parquet');risk=RiskInputs()
    geo=pd.read_parquet(CACHE/'movement_geometry.parquet')
    ends=pd.DatetimeIndex(geo.exit_end_utc).to_numpy(dtype='datetime64[ns]').astype(np.int64)//60000000000+2
    origins=pd.DatetimeIndex(pd.to_datetime(geo.origin_id,utc=True)).to_numpy(dtype='datetime64[ns]').astype(np.int64)//60000000000
    slots=geo.slot.to_numpy(str);moves=np.load(CACHE/'matured_source_moves.npy',mmap_mode='r')
    maturity=[]
    for r in events.to_dict('records'):
        t=int(r['origin']);decision=int(r['decision']);slot=str(r['slot'])
        if not ((slots==slot)&(ends>decision)&(ends<=t+60)).any():continue
        js=list(selected(original_selected[(str(r['strategy']),t)]))
        for delay in [5,10,15,30,60]:
            sample=np.flatnonzero((slots==slot)&(ends<t+delay))[-60:]
            counts=np.isfinite(moves[sample]).sum(axis=0)
            ok=bool(js) and len(sample)>=40 and bool((counts[js]==len(sample)).all()) and bool(np.isfinite(risk.data['magnitude'][risk.index[t],js]).all())
            maturity.append({'event_id':r['event_id'],'wait_from_generation':delay,'updated_classical_sample_sufficient':ok,
                'original_allq':r['selected_all_arm_q_ready'],'status':'CONTROL_WINDOW_REBUILD_NOT_UNCHANGED_CACHE_WAIT'})
    write_csv(out,'MATURING_HISTORY_BOUND.csv',maturity)
    # At most 16 historical missing endpoint examples; source timestamps fixed before read.
    samples=[];wanted={}
    for (year,slot),g in names.loc[names.selected&~names.rolling_ready&names.ticker.eq('AVGO')].groupby(['year','slot']):
        r=g.iloc[0];t=int(str(r.event_id).split(':')[-1]);js=SYMBOLS.index('AVGO')
        ix=np.flatnonzero((slots==str(slot))&(ends<t+2))[-60:]
        bad=ix[~np.isfinite(moves[ix,js])]
        for k in bad[:2]:
            a=epoch(geo.iloc[int(k)]['entry_end_utc'])-1;b=epoch(geo.iloc[int(k)]['exit_end_utc'])-1
            samples.append({'year':int(str(year)),'slot':str(slot),'ticker':'AVGO','event_id':str(r.event_id),'historical_origin':int(origins[k]),
                'anchor_minute':a,'target_minute':b,'endpoint_available':int(ends[k]),'control_count':int(str(r.control_count))})
            wanted[(a,js)]=False;wanted[(b,js)]=False
    oldpath=CACHE/'bounded_raw_anchor_tape.parquet';oldhash=sha(oldpath)
    tape=pd.read_parquet(oldpath,columns=['ticker','timestamp','close'])
    old={(int(t.timestamp()//60),SYMBOLS.index(str(s))):bool(np.isfinite(p) and p>0) for s,t,p in tape.itertuples(index=False,name=None)}
    market=RawMarket();history=[];factor=np.ones(20);facts=json.loads(Path('configs/hf1m_p019_verified_event_facts_v1.json').read_text())['events'];splits={}
    for f in facts:
        if f['kind']=='SPLIT':splits.setdefault(f['date'],[]).append((SYMBOLS.index(f['ticker']),float(f['factor_denominator'])))
    byday={str(d):g for d,g in events.loc[events.strategy.eq('LONG-HORIZON-CROSS')].groupby('date')}
    week_seen=set();candidate={};signal_date='';rows=[]
    for day in market.days():
        for j,f in splits.get(day.date,[]):factor[j]*=f
        for t,j in wanted:
            if int(day.starts[0])<=t<=int(day.starts[-1]):wanted[(t,j)]=bool(day.valid[t-int(day.starts[0]),j])
        if day.date>='2021-01-01' and day.date in byday:
            week=pd.Timestamp(day.date).date().isocalendar()[:2]
            if len(day.starts)==390 and week not in week_seen:
                score=momentum(history);order=sorted(np.flatnonzero(np.isfinite(score)),key=lambda j:(-score[j],int(j)))
                candidate={int(j):1 for j in order[:5]}|{int(j):-1 for j in order[-5:]} if len(order)>=10 else {}
                week_seen.add(week);signal_date=day.date
            for r in byday[day.date].to_dict('records'):
                t=int(r['origin']);ix=risk.index[t];js=list(candidate)
                rows.append({'event_id':r['event_id'],'strategy':'LONG-HORIZON-CROSS','date':day.date,'signal_date':signal_date,
                    'selected':'|'.join(SYMBOLS[j]+':'+str(s) for j,s in candidate.items()),
                    'pure_weekly_refresh_source_ready':bool(js) and bool(np.isfinite(risk.values(t,t+2)[js]).all()),
                    'weekly_review':r['event_type']=='LONG_WEEKLY','original_allq':r['selected_all_arm_q_ready'],
                    'status':'NONEXECUTED_P3_INITIAL_CANDIDATE_REFRESH_ONLY; NO_TENURE_OR_FUNDED_STATE_REPLAY'})
        history.append(np.where(day.valid[-1],day.closes[-1]*factor,np.nan))
    write_csv(out,'P3_FIXED_WEEKLY_CANDIDATE.csv',rows)
    for r in samples:
        j=SYMBOLS.index(str(r['ticker']))
        for tag,key in [('anchor','anchor_minute'),('target','target_minute')]:
            k=(int(str(r[key])),j);r['old_cached_'+tag+'_present']=old.get(k,False);r['r4_raw_'+tag+'_valid']=wanted[k]
        assert int(str(r['endpoint_available']))<int(str(r['event_id']).split(':')[-1])+2
    assert sha(oldpath)==oldhash
    write_csv(out,'CONTROL_ENDPOINT_GAP_TRACES.csv',samples)
    # Conditional one-bar capacity uses an observed past print, never a fill or quote.
    capacity=[]
    for strategy,g in events.groupby('strategy'):
        for population in ['ALL_SELECTED','ORIGINAL_ALL_ARM_READY']:
            e=g if population=='ALL_SELECTED' else g.loc[g.selected_all_arm_q_ready]
            eligible=names.loc[names.event_id.isin(e.event_id)&names.selected]
            grouped=eligible.groupby('event_id').agg(min_cap_USD=('prior_print_capacity_USD_one_bar','min'))
            capacity.append({'strategy':str(strategy),'population':population,'events':len(e),
                'all_selected_prior_print_cap_ge6000':int(grouped.min_cap_USD.ge(6000).sum()),
                'all_selected_prior_print_cap_ge9000':int(grouped.min_cap_USD.ge(9000).sum()),
                'benchmark':'100k SYMBOLIC_NAV; 6pct_EQUAL/9pct_CAP; ONE_PRIOR_BAR_PRINT_NOTIONAL_ONLY',
                'actual_cash_locate_quote_feasibility':'NOT_IDENTIFIABLE; NO_FUNDED_COUNTERFACTUAL'})
    write_csv(out,'SIXTY_PERCENT_SOURCE_CAPACITY.csv',capacity)
    print('DETAILS COMPLETE',len(rows),len(samples),len(maturity),flush=True)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,required=True)
    details(parser.parse_args().out)
