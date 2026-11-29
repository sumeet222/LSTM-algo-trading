"""Rebuild a new sibling bundle or verify this sealed, immutable delivery."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from common import ROOT,OUT,SRC,read,sha

CODE=OUT/"code"
def verify():
    manifest=read(OUT/"OUTPUT_MANIFEST.json")
    actual={str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file() and p.name!="OUTPUT_MANIFEST.json"}
    if actual!=set(manifest["files"]):raise ValueError("Output membership changed")
    for p,v in manifest["files"].items():
        if sha(OUT/p)!=v["sha256"]:raise ValueError("Changed output "+p)
    verify_inputs()
    print("Verified original inputs, copies and",len(manifest["files"]),"delivered files.")

def verify_inputs():
    import csv
    with (OUT/"SOURCE_COPY_MANIFEST.csv").open() as f:
        for row in csv.DictReader(f):
            if sha(ROOT/row["origin"])!=row["sha256"]:raise ValueError("Changed input "+row["origin"])
    for name,origin in read(SRC/"INPUT_AND_CODE_MANIFEST.json")["sources"].items():
        if sha(ROOT/name)!=origin["sha256"]:raise ValueError("Changed frozen input "+name)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action",choices=["verify","rebuild","resume"])
    ap.add_argument("--destination",type=Path,help="New sibling under runs, used for a clean reproducibility check.")
    a=ap.parse_args()
    if a.action=="verify":verify();return
    if a.action=="rebuild":
        if a.destination is None:ap.error("Specify a new sibling directory with --destination")
        dest=a.destination.resolve()
        if dest.parent!=OUT.parent or dest.exists():ap.error("Destination must be a new sibling under runs")
        dest.mkdir();(dest/"code").mkdir()
        for f in CODE.glob("*.py"):shutil.copyfile(f,dest/"code"/f.name)
        for f in ["REPRODUCE.md","SESSION_REPORT.md","code/requirements_or_environment.md"]:
            shutil.copyfile(OUT/f,dest/f)
        subprocess.run([sys.executable,"-B",str(dest/"code"/"run_diagnostics.py"),"resume"],check=True,cwd=ROOT)
        return
    if (OUT/"OUTPUT_MANIFEST.json").exists():verify();return
    with tempfile.TemporaryDirectory(prefix="hf20_mpl_") as cache:
        env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1",MPLCONFIGDIR=cache)
        def call(script,*args):
            subprocess.run([sys.executable,"-B",str(CODE/script),*args],check=True,cwd=ROOT,env=env)
        locks=OUT/"REBUILD_CHECKPOINTS.json"
        def stage(name,steps,files):
            signature={p.name:sha(p) for p in CODE.glob("*.py")}
            old=read(locks) if locks.exists() else {}
            if name in old:
                rec=old[name]
                if signature!=rec["code"] or any(sha(OUT/k)!=v for k,v in rec["outputs"].items()):raise ValueError("Stale checkpoint "+name+"; rebuild into a new sibling")
                return
            for cmd in steps:call(*cmd)
            paths=[p for pat in files for p in OUT.glob(pat) if p.is_file()]
            assert paths,name
            old[name]=dict(code=signature,outputs={str(p.relative_to(OUT)):sha(p) for p in paths})
            locks.write_text(json.dumps(old,indent=2)+"\n")
        stage("intake",[("common.py",)],["G0.json","source_snapshots/**/*","SOURCE_COPY_MANIFEST.csv"])
        verify_inputs()
        stage("development",[("events.py","DEVELOPMENT")],["standard_analytics/tables/event_evidence/DEVELOPMENT_*"])
        stage("later",[("events.py","LATER")],["standard_analytics/tables/event_evidence/CONTINUOUS_*","standard_analytics/tables/event_evidence/FRESH_*","standard_analytics/tables/event_evidence/later_market.npz"])
        stage("standard",[("standard.py",),("comparison.py",)],["standard_analytics/tables/*.csv","standard_analytics/tables/*.parquet","G1.json","G2.json"])
        stage("later outcomes",[("mechanisms.py",),("supplement.py",)],["later_mechanism_diagnostics/tables/*","G3.json"])
        stage("audit",[("audit.py",)],["G4.json","QA_AND_RECONCILIATION.json"])
        stage("figures",[("figures.py",)],["FIGURE_DATA.json","**/figures/*"])
        call("reports.py")
        with (CODE/"tests.log").open("w") as output:
            subprocess.run([sys.executable,"-B",str(CODE/"test_diagnostics.py")],check=True,cwd=ROOT,env=env,stdout=output,stderr=subprocess.STDOUT)
        regressions=[SRC/"test_reselection.py",ROOT/"tests/hybrid_screen_v02/test_hybrid.py",OUT.parent/"hf20_pit_feature_repair_2021_2026_v2_0/test_repair.py",OUT.parent/"hf20_final_p1_v1_2_recovery/test_policy.py",OUT.parent/"hf20_final_p1_v1_2_recovery/test_continuity.py",OUT.parent/"hf20_final_p2_frozen_five_v1_0/test_evaluation.py"]
        with (CODE/"frozen_regression.log").open("w") as output:
            subprocess.run([sys.executable,"-B","-m","pytest","-p","no:cacheprovider","-q",*map(str,regressions)],check=True,cwd=ROOT,env=env,stdout=output,stderr=subprocess.STDOUT)
        call("check_types.py")
        call("check_types.py","--whole")
        call("seal.py")
        verify()
if __name__=="__main__":main()
