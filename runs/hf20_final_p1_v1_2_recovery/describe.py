"""Retrospective descriptions of signed entries and stops, separate from funded comparisons."""
from pathlib import Path
import pandas as pd
from .common import REF,OLD,OUT,ROSTER


def rate(series: pd.Series) -> str:
    valid=series.dropna()
    return f"{(valid>0).sum():,}/{len(valid):,} ({(valid>0).mean():.1%})" if len(valid) else '0 supported'


def describe() -> None:
    path=pd.read_parquet(OUT/'EPISODE_PATH_CONTEXT.parquet')
    scores=pd.read_csv(OLD/'SIDE_COSTS_AND_EXPOSURE.csv')
    sides=[]
    stratified=[]
    for name,sign in [('SHORT',-1),('LONG',1)]:
        frame=pd.read_parquet(OUT/(name+'_EPISODE_EVENT_STUDY.parquet')).merge(path,on=['account_id','ticker','entry_utc_minute'],validate='one_to_one')
        frame['year']=frame.entry_date.str[:4]
        closed=frame[frame.terminal_event=='STOP']
        losses=closed[closed.exit_signed<0]
        fast=losses[losses.held_sessions<10]
        rec=frame[frame.relative6*sign>0]
        missing=frame.relative6.isna()
        rows=[f'# {name.title()} entries and trailing exits','',f'Ten archived B accounts contributed {len(frame):,} physical episodes on {frame.entry_date.nunique()} distinct entry sessions. Stops closed {len(closed):,}. The remaining {len(frame)-len(closed)} positions were open at the cutoff. Median closed duration was {closed.held_sessions.median():.0f} exchange-session intervals. A hard-cap reduction may trim shares within an episode. No archived closure in this group was attributed to a hard-risk exit.','',
              '| Sessions from entry | Favorable signed close return / supported | Nonpositive | Missing or censored |','|---:|---:|---:|---:|']
        for h in (1,5,10,20):
            col=f'entry_h{h}'
            r=frame[col]
            rows.append(f'| {h} | {rate(r)} | {(r<=0).sum():,} | {r.isna().sum():,} |')
            for keys,g in frame.groupby(['account_id','ticker','year']):
                v=g[col]
                stratified.append(dict(side=name,account_id=keys[0],ticker=keys[1],year=keys[2],horizon=h,entries=len(g),observed=v.count(),positive=(v>0).sum(),negative=(v<0).sum(),flat=(v==0).sum(),missing=v.isna().sum()))
        rows+=['',f'{len(losses):,} stopped episodes had a signed first-to-last executed price loss. Among these, a subsequent favorable move from the last fill occurred at 5 sessions for {rate(losses.post_exit_5)} and at 10 sessions for {rate(losses.post_exit_10)}. At 10 sessions, {(losses.post_exit_10<0).sum():,} had further adverse movement. Among losing stops closed before ten sessions, {rate(fast.entry_h10)} were favorable at the fixed ten-session mark measured from entry. This distinguishes potential missed continuation from potential protection. Neither price path is a funded alternative exit.','',
              f'The prospective six-hour confirmation supported {len(rec):,}/{len(frame):,} archived entries; {missing.sum():,} lacked source support. Ten-session signed outcomes were favorable for {rate(rec.entry_h10)} among confirmations and {rate(frame.loc[(frame.relative6*sign<=0), "entry_h10"])} among observed failures. The comparison conditions on original admissions. A veto can discard subsequent winners. L1 is evaluated only on its eight designated families.','',
              f'With a rising pre-entry 20-session equal-weight broad-panel proxy, ten-session signed outcomes were favorable for {rate(frame.loc[frame.prior_panel_20>0,"entry_h10"])}. With a nonpositive prior proxy they were favorable for {rate(frame.loc[frame.prior_panel_20<=0,"entry_h10"])}. Conditioning instead on a subsequently rising panel gives {rate(frame.loc[frame.panel_h10>0,"entry_h10"])} versus {rate(frame.loc[frame.panel_h10<=0,"entry_h10"])} for a flat/falling panel. Subsequent panel moves are descriptive labels only. Panel moves use the mean of observed stock log changes, with ten names required.','',
              f'Median observed minimum and maximum signed minute-close moves before the actual exit were {closed.min_signed_actual.median():.2%} and {closed.max_signed_actual.median():.2%} (log units). The median absolute gap from the latest eligible minute close three minutes before the fill to the actual final raw exit open was {closed.exit_open_vs_latest_received_minute_log.abs().median():.3%} on {closed.exit_open_vs_latest_received_minute_log.count():,} observed exits. The trigger-to-fill gap, initial share count and per-lot net are unavailable at the saved grain. The diagnostic entry price is the first external fill; the exit is the final external fill. Intermediate resizes and partials belong to the actual financial ledger.','',
              f'On the original 216 independent two-sided books, mean {name.lower()} price P&L was ${scores[name+"_price"].mean():,.2f}, mean signed actions ${scores[name+"_actions"].mean():,.2f} and mean allocated costs ${scores[name+"_cost"].mean():,.2f}. Median allocated net was ${scores[name+"_net"].median():,.2f}. Positive attributed price P&L occurred in {(scores[name+"_price"]>0).sum()} books and positive attributed net in {(scores[name+"_net"]>0).sum()}. See SIDE_COST_EXPOSURE.csv and the reference ledgers for the new and old funded decompositions. Separate side-specific commission and concession are unavailable from the archived side aggregate. Borrow is charged to shorts at 2% ACT/365.','',
              'All clocks and durations were joined directly from the original terminal state. Price diagnostics use recorded fill times, the original retail fill formula, and split-consistent raw source marks. January start-of-window prior-panel context is missing where the 20-session development lookback is unavailable. Horizon-specific missing prices and December right-censoring remain missing. Episodes share stocks, dates and price paths.']
        (OUT/(name+'_SIDE_DIAGNOSTICS.md')).write_text('\n'.join(rows)+'\n')
    pd.DataFrame(stratified).to_csv(OUT/'EPISODE_SUPPORT_BY_STOCK_YEAR.csv',index=False)


if __name__=='__main__':
    describe()
