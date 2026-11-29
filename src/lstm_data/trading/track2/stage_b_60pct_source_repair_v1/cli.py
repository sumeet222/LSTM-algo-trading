"""Append-only preflight, prepare, smoke, run, report, verify for exactly eight books."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import resource
import sys

from .common import HOME,ROOT,digest,load,publish,verify_sources,preflight
from .inputs import prepare


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['preflight','prepare','smoke','run','report','verify'])
    parser.add_argument('--run-id',default='sb60-20261111-r1');args=parser.parse_args();os.chdir(ROOT)
    run=HOME/args.run_id
    if args.command=='preflight':preflight(run);return
    if args.command=='prepare':prepare(run);return
    from .engine import Engine
    if args.command=='smoke':
        from .report import verify
        dates={
            'early2021':['2021-01-04','2021-01-05','2021-01-06','2021-01-07','2021-01-08'],
            'action2021':['2021-06-01','2021-06-02','2021-06-03','2021-06-04','2021-06-07'],
            'mid2022':['2022-11-18','2022-11-21','2022-11-22','2022-11-23','2022-11-25'],
            'mid2023':['2023-11-17','2023-11-20','2023-11-21','2023-11-22','2023-11-24'],
            'late2024':['2024-11-22','2024-11-25','2024-11-26','2024-11-27','2024-11-29']}
        rows=[]
        for label,ds in dates.items():
            out=run/'smoke'/label;out.mkdir(parents=True,exist_ok=False)
            print('SMOKE',label,flush=True);receipt=Engine(out,run,set(ds)).run_all()
            rows.append({'label':label,'dates':ds,'run':receipt,'qa':verify(out,run,5)})
        code={str(p):digest(p) for p in sorted(Path('src/lstm_data/trading/track2/stage_b_60pct_source_repair_v1').glob('*.py')) if p.name in ['engine.py','inputs.py','common.py']}
        publish(run/'SMOKE_RECEIPT.json',{'status':'PASS','folds':rows,'tested_code':code,'source_audit':verify_sources(run)})
    elif args.command=='run':
        gate=load(run/'SMOKE_RECEIPT.json');assert gate['status']=='PASS'
        for path,h in gate['tested_code'].items():assert digest(Path(path))==h,'RETEST_CHANGED_EXECUTION_CODE'
        verify_sources(run);publish(run/'EXECUTED_CODE.json',{str(p):digest(p) for p in Path('src/lstm_data/trading/track2/stage_b_60pct_source_repair_v1').glob('*.py')})
        Engine(run,run).run_all()
        rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        publish(run/'RUNTIME.json',{'peak_RSS_bytes':rss if sys.platform=='darwin' else rss*1024,'source_audit':verify_sources(run)})
    elif args.command=='report':
        from .report import report
        report(run)
    else:
        from .report import verify
        publish(run/'FINAL_VERIFY.json',verify(run,run,1005))


if __name__=='__main__':main()
