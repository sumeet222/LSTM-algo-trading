"""Read only the hash-verified terminal development state and group archived episodes."""
from collections import Counter
import csv
import gzip
import json
import pickle
import pandas as pd
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from .verify_archive import ROSTER, REF, OUT, sha


def summarize() -> None:
    if any(OUT.glob('*_ARCHIVED_EPISODE_SESSIONS.parquet')):
        raise FileExistsError('Archived episode report already exists in this namespace')
    path=REF/'ENDING_AGGREGATE_STATE.pkl.gz'
    trusted=json.loads((REF/'HANDOFF_QA.json').read_text())['current_artifact_SHA256']
    assert sha(path)==trusted[path.name]
    with gzip.GzipFile(filename=path,mode='rb') as stream:
        archive=pickle.load(stream)
    dates=sorted(pd.read_parquet(REF/'DAILY_NAV.parquet',columns=['date'])['date'].unique())
    assert len(dates)==1005 and dates[0]=='2021-01-04' and dates[-1]=='2024-12-31'
    outputs={'LONG':[], 'SHORT':[]}
    for n,b in enumerate(archive['books']):
        if b.strategy not in ROSTER or b.arm!=ROSTER[b.strategy]+'-B':
            continue
        for d in b.durations:
            i=d['entry_session']
            x=d['exit_session']
            outputs[d['side']].append(dict(account_id=b.account_id,ticker=SYMBOLS[d['ticker']],entry_session=dates[i],
                exit_session=dates[x],held_session_intervals=x-i,terminal_event=d['reason']))
        for j,ep in archive['episodes'][n].items():
            i=b.first_held[j]
            outputs['LONG' if ep.side>0 else 'SHORT'].append(dict(account_id=b.account_id,ticker=SYMBOLS[j],
                entry_session=dates[i],exit_session=None,held_session_intervals=len(dates)-1-i,terminal_event='OPEN_RIGHT_CENSORED'))
    for side,rows in outputs.items():
        pd.DataFrame(rows).to_parquet(OUT/(side+'_ARCHIVED_EPISODE_SESSIONS.parquet'),index=False,compression='zstd')
        counts=Counter(r['terminal_event'] for r in rows)
        with (OUT/(side+'_FAILURE_CLASSIFICATION.csv')).open('x') as stream:
            writer=csv.writer(stream)
            writer.writerow(['source_population','archived_terminal_event','count','wrong_sign_vs_premature_exit'])
            for reason,count in counts.items():
                writer.writerow(['ten original B books',reason,count,'UNVERIFIED'])
        print(side,counts)
    sides=pd.read_csv(OUT/'SIDE_COSTS_AND_EXPOSURE.csv')
    for s in outputs:
        price=sides[s+'_price']
        before=price+sides[s+'_actions']
        net=sides[s+'_net']
        print(s,'price positive',sum(price>0),'positive before costs',sum(before>0),'positive net',sum(net>0),
            'cost reversals',sum((before>0)&(net<=0)), 'mean price/action/cost/net',sides[[s+'_'+k for k in ('price','actions','cost','net')]].mean().to_dict())
    y=pd.read_csv(OUT/'ARCHIVED_ANNUAL_SIDES.csv')
    print(y.groupby('year')[['LONG_net','SHORT_net']].median())
    print(sides.nsmallest(3,'SHORT_net')[['account_id','SHORT_net']])
    print('positive total',sum(sides.net_USD>0))


if __name__=='__main__':
    summarize()
