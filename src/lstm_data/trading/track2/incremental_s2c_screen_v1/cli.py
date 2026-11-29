"""Sequential frozen-source gates, bounded smoke and one eighty-account run."""
from __future__ import annotations
import argparse
from datetime import datetime
import importlib.metadata
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import time

from .common import ROOT,HOME,STAGE_B,contract,digest,publish,verify_sources,budget


def freeze(run: Path) -> None:
    if run.exists():raise FileExistsError('NEW_UNIQUE_RUN_ID_REQUIRED')
    raw=json.loads((STAGE_B/'SOURCE_MANIFEST.json').read_text())['files']
    paths=list(STAGE_B.rglob('*'))+list(Path('src/lstm_data/trading/track2/stage_b_60pct_source_repair_v1').glob('*.py'))+list(Path('tests/stage_b_60pct_source_repair_v1').glob('*.py'))
    paths+=[Path('AGENTS.md'),Path('HF20_Track2_Twenty_LongShort_Strategy_Design_60pct_Lull_Focused_v3_2026-11-11.md'),Path('HF20_Track2_20_Strategies_Gated_Framework_Bin_Accounting_Incremental_S2C_Screen_Codex_Prompt_2026-11-12.md')]
    entries={}
    for name,r in raw.items():
        p=Path(name);assert digest(p)==r['sha256'],'ORIGINAL_SHA_MISMATCH'
        entries[name]={**r,'mtime_ns':p.stat().st_mtime_ns}
    for p in paths:
        if p.is_file():entries[str(p)]={'sha256':digest(p),'mtime_ns':p.stat().st_mtime_ns,'bytes':p.stat().st_size,'role':'IMMUTABLE_ORIGINAL_STAGE_B_OR_OWNER_SPEC'}
    run.mkdir(parents=True);publish(run/'SOURCE_MANIFEST.json',{'files':entries})
    publish(run/'ENVIRONMENT.json',{'python':sys.version,'versions':{k:importlib.metadata.version(k) for k in ['numpy','pandas','pyarrow','pytest','exchange_calendars']},'new_dependencies':[]})
    c=json.loads(Path(__file__).with_name('contract_v1.json').read_text());c['created']=datetime.now().astimezone().isoformat()
    c['git']={'branch':subprocess.check_output(['git','branch','--show-current'],text=True).strip(),'sha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'status':subprocess.check_output(['git','status','--short','--branch'],text=True)}
    publish(run/'RUN_CONTRACT.json',c);verify_sources(run)


def execute(run: Path) -> dict:
    from .engine import Engine
    contract(run);g=json.loads((run/'G1_G2_RECEIPT.json').read_text());assert g['G1']=='PASS' and str(g['G2']).startswith('PASS')
    smoke_path=run/'SMOKE20_DELIVERY_RECEIPT.json'
    if not smoke_path.exists():smoke_path=run/'SMOKE20_FINAL_RECEIPT.json'
    if not smoke_path.exists():smoke_path=run/'SMOKE20_RECEIPT.json'
    s=json.loads(smoke_path.read_text());assert s['status']=='PASS'
    for name,h in s['tested_economic_code'].items():assert digest(Path(name))==h,'RETEST_CHANGED_ECONOMIC_CODE'
    assert not (run/'EXECUTION_STARTED.json').exists(),'SINGLE_FULL_EXECUTION_ONLY_NEW_RUN_ID_FOR_VERIFIED_TECHNICAL_FAULT'
    verify_sources(run);publish(run/'EXECUTION_STARTED.json',{'at':datetime.now().astimezone().isoformat(),'code':{str(p):digest(p) for p in Path(__file__).parent.glob('*.py')},'contract_SHA256':digest(run/'RUN_CONTRACT.json'),'smoke':str(smoke_path)})
    started=time.perf_counter();e=Engine(run,run);result=e.run_all()
    rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    publish(run/'RUNTIME.json',{'economic_wall_seconds':time.perf_counter()-started,'peak_RSS_bytes':rss if sys.platform=='darwin' else rss*1024,'new_output_bytes':budget(run),'source_audit':verify_sources(run)})
    return result


def main() -> None:
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['freeze','prepare','gates','smoke','run','report','verify','all']);p.add_argument('--run-id',default='is2c-20261112-r2');a=p.parse_args();os.chdir(ROOT)
    run=HOME/'runs'/a.run_id;command=a.command
    if command in ('freeze','all'):freeze(run)
    if command in ('prepare','all'):
        from .signals import prepare
        prepare(run)
    if command=='all':
        env=os.environ.copy();env['SCREEN_TEST_RUN']=str(run)
        subprocess.run([sys.executable,'-m','pytest','-q','tests/incremental_s2c_screen_v1','tests/stage_b_60pct_source_repair_v1','tests/track2_high_exposure_v1'],check=True,env=env)
    if command in ('gates','all'):
        from .gates import stage1_and_2
        stage1_and_2(run)
    if command in ('smoke','all'):
        from .gates import smoke20
        smoke20(run)
    if command in ('run','all'):print(execute(run))
    if command in ('report','all'):
        from .report import report
        report(run)
    if command=='verify':
        from .report import verify
        result=verify(run)
        if (run/'FINAL_VERIFY.json').exists():
            # Revalidate without replacing the immutable first verification receipt.
            print(json.dumps(result,indent=2))
        else:
            publish(run/'FINAL_VERIFY.json',result)
    versions={k:importlib.metadata.version(k) for k in ['numpy','pandas','pyarrow','pytest','exchange_calendars']}
    if not (run/'ENVIRONMENT.json').exists():publish(run/'ENVIRONMENT.json',{'python':sys.version,'versions':versions,'new_dependencies':[]})


if __name__=='__main__':main()
