"""Run or resume successive sealed stages with separate process memory."""
from pathlib import Path
import hashlib
import os
import subprocess
import sys
from .shared import OUT,SCRATCH,sha,read,now

def launch(module,*args):
    assert __package__
    proc=subprocess.run([sys.executable,"-B","-m",__package__+"."+module,*args],env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"})
    proc.check_returncode()

def status():
    import json
    checks={"G0":"INPUT_AND_CODE_MANIFEST.json","G1":"MASTER_SEARCH_CONTRACT.json","G2":"SCREEN_FINANCIAL_RECONCILIATION.json","G3":"VARIANT_LOCK.json","G4":"VARIANT_FINANCIAL_RECONCILIATION.json","G5":"NEW_FIVE_FREEZE_SHA256.txt","G6":"REPLAY_RECONCILIATION.json","G7":"GATE_SUMMARY.json"}
    content={g:("COMPLETE" if (OUT/f).is_file() else "PENDING") for g,f in checks.items()}
    path=OUT/"STAGE_STATUS.json";tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(dict(updated=now(),gates=content),indent=2)+"\n");tmp.replace(path)

def release_cache():
    receipt=read(OUT/"DEV_CACHE_RECEIPT.json")
    for name,key in [("shared_raw_float64.bin","raw"),("shared.pkl.gz","cache")]:
        p=SCRATCH/name
        if p.exists():
            assert sha(p)==receipt[key]
            p.unlink()

def screen_accounting():
    # The finalized replacement parquet may temporarily coexist with the annual
    # files. Park the verified raw mmap in RAM so derived disk scratch stays bounded.
    p=SCRATCH/"shared_raw_float64.bin"
    expected=read(OUT/"DEV_CACHE_RECEIPT.json")["raw"]
    if not p.exists():
        restore_raw()
    raw=p.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==expected
    p.unlink()
    try:launch("accounting","SCREEN")
    finally:
        p.write_bytes(raw)
        assert sha(p)==expected

def restore_raw():
    import numpy as np
    from lstm_data.trading.track2.rapid_v1.sources import RawMarket
    target=SCRATCH/"shared_raw_float64.bin"
    temp=target.with_suffix(".rebuilding")
    with temp.open("wb") as f:
        for day in RawMarket().days():
            if "2021-01-04"<=day.date<="2024-12-31":
                np.stack([day.opens,day.closes,day.volumes,day.highs,day.lows],axis=-1).astype(np.float64).tofile(f)
    assert sha(temp)==read(OUT/"DEV_CACHE_RECEIPT.json")["raw"]
    temp.replace(target)

def main():
    # Reproduction starts in an empty bundle containing the supplied source files.
    if not (OUT/"DEV_CACHE_RECEIPT.json").exists():launch("shared")
    if not (OUT/"MASTER_SEARCH_CONTRACT.json").exists():
        targets=["runs/hf20_pit_feature_repair_2021_2026_v2_0/test_repair.py","runs/hf20_final_p1_v1_2_recovery/test_policy.py","runs/hf20_final_p1_v1_2_recovery/test_continuity.py","runs/hf20_final_p2_frozen_five_v1_0/test_evaluation.py"]
        with (OUT/"preflight_tests.log").open("w") as f:
            subprocess.run([sys.executable,"-B","-m","pytest","-p","no:cacheprovider","-q",*targets],stdout=f,stderr=subprocess.STDOUT,check=True)
        launch("design")
    status()
    if not (OUT/"SCREEN_PHYSICAL_SOURCE_QA.json").exists():launch("physical")
    assert not read(OUT/"SCREEN_PHYSICAL_SOURCE_QA.json")["positive_open_but_invalid_days"]
    if not (OUT/"SCREEN_H2_EVIDENCE.parquet").exists():launch("funding","SCREEN")
    if not (OUT/"SCREEN_FINANCIAL_RECONCILIATION.json").exists():screen_accounting()
    status()
    if not (OUT/"VARIANT_LOCK.json").exists():launch("selection","ten")
    status()
    if not (OUT/"VARIANT_2024_YEAR.json").exists():
        if not (SCRATCH/"shared_raw_float64.bin").exists():restore_raw()
        launch("funding","VARIANT")
    release_cache()
    if not (OUT/"VARIANT_FINANCIAL_RECONCILIATION.json").exists():launch("accounting","VARIANT")
    status()
    if not (OUT/"SAME_RULE_PARITY.json").exists():launch("paired_qa")
    if not (OUT/"DEVELOPMENT_RESULTS.md").exists():launch("dev_report")
    if not (OUT/"NEW_FIVE_FREEZE_SHA256.txt").exists():launch("selection","five")
    status()
    if not (OUT/"FRESH_2026_YEAR.json").exists():launch("later")
    if not (OUT/"REPLAY_RECONCILIATION.json").exists():launch("accounting","CONTINUOUS","FRESH")
    status()
    launch("publish")
    status()
    launch("delivery")
if __name__=="__main__":main()
