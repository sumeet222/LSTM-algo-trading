"""preflight -> tests -> smoke -> run -> report -> verify; immutable additive outputs."""
from __future__ import annotations

import argparse
import os
import resource
import sys
import time
from pathlib import Path

import pandas as pd

from .engine import Engine
from .io import HOME, ROOT, digest, load, preflight, publish, verify_sources
from .report import build_report, verify


def smoke(run: Path) -> None:
    version=1
    while (run/('SMOKE_SUITE.json' if version==1 else f'SMOKE_SUITE_{version:02d}.json')).exists():version+=1
    folder='smoke' if version==1 else f'smoke_{version:02d}'
    dates={2021:['2021-06-01','2021-06-02','2021-06-03','2021-06-04','2021-06-07'],
        2022:['2022-11-18','2022-11-21','2022-11-22','2022-11-23','2022-11-25'],
        2023:['2023-11-17','2023-11-20','2023-11-21','2023-11-22','2023-11-24'],
        2024:['2024-11-22','2024-11-25','2024-11-26','2024-11-27','2024-11-29']}
    rows=[];started=time.perf_counter()
    for year,days in dates.items():
        out=run/folder/str(year)
        out.mkdir(parents=True,exist_ok=False)
        print('SMOKE',year,flush=True)
        engine=Engine(out,set(days));receipt=engine.run_all()
        for r in engine.samples:
            if not r.get('special'):
                assert r['origin']<=r['parent_decision']<=r['decision']<r['effective']
                assert r['volume_available']<=r['decision'] and abs(int(r['quantity']))<=r['volume_cap']
        # Source manifest is shared by reference; only verify new smoke cash/wealth directly.
        daily=pd.read_parquet(out/'DAILY_NAV_EXPOSURE.parquet')
        from .book import D
        for account,g in daily.groupby('account_id'):
            assert len(g)==5
            for r in g.to_dict('records'):
                assert r['status']=='OBSERVED'
                nav=D(r['nav']);assert abs(nav-D(100000)-D(r['price_pnl'])-D(r['action_pnl'])+sum((D(r[k]) for k in ['commission','spread','impact','borrow','funding']),D(0)))<D('1e-7')
            last=g.iloc[-1]
            rows.append({'year':year,'account_id':str(account),'sessions':5,'net_USD':float(last.nav)-100000,
                'mean_gross':float(g.gross_fraction_minutes.sum()/g.measurable_minutes.sum()),
                'cost_USD':sum(float(last[k]) for k in ['commission','spread','impact','borrow']),
                'status':'PASS','seconds':receipt['elapsed_seconds']})
    receipt='SMOKE_SUITE.json' if version==1 else f'SMOKE_SUITE_{version:02d}.json'
    publish(run/receipt,{'status':'PASS','case_years':32,'sessions_per_fold':5,'elapsed_seconds':time.perf_counter()-started,'rows':rows,'source_audit':verify_sources(run),
        'tested_execution_code':{str(p):digest(p) for p in sorted(Path('src/lstm_data/trading/track2/high_exposure_v1').glob('*.py')) if p.name in ['book.py','engine.py','policy.py']}})


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['preflight','smoke','run','report','verify'])
    parser.add_argument('--root',type=Path,default=ROOT)
    parser.add_argument('--run-id',default='he-20261111-r1')
    args=parser.parse_args()
    os.chdir(args.root.resolve())
    run=HOME/'runs'/args.run_id
    if args.command=='preflight':
        preflight(run)
    elif args.command=='smoke':
        verify_sources(run);smoke(run)
    elif args.command=='run':
        suite=sorted(run.glob('SMOKE_SUITE*.json'))[-1]
        gate=load(suite)
        if gate['status']!='PASS':raise ValueError('SMOKE_GATE_HOLD')
        for p,sha in gate.get('tested_execution_code',{}).items():
            if digest(Path(p))!=sha:raise ValueError('RETEST_CHANGED_EXECUTION_CODE')
        verify_sources(run)
        publish(run/'EXECUTED_CODE.json',{str(p):digest(p) for p in sorted(Path('src/lstm_data/trading/track2/high_exposure_v1').glob('*.py'))})
        receipt=Engine(run).run_all()
        rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        publish(run/'RUNTIME.json',{'seconds':receipt['elapsed_seconds'],'peak_RSS_bytes':int(rss if sys.platform=='darwin' else rss*1024),'source_audit':verify_sources(run)})
    elif args.command=='report':
        from .diagnostics import supplement
        result=build_report(run)
        supplement(run)
        print('REPORTED',result['completed_cases'],'cases',flush=True)
    else:
        result=verify(run);publish(run/'FINAL_VERIFY.json',result)
        print(result,flush=True)


if __name__=='__main__':main()
