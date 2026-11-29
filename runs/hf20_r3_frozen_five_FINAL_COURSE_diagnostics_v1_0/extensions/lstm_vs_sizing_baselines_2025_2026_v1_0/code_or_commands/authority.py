"""Portable input bindings and publication paths for the sizing extension."""
from pathlib import Path
import sys
import pandas as pd
import numpy as np
X=Path(__file__).resolve().parents[1]
PARENT=X.parents[1]
sys.path.insert(0,str(PARENT/"code"))
sys.path.insert(0,str(PARENT.parents[1]))
from runs.hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0.code.common import ROOT,SRC,PIT,T,IDS,five,sha,read,dump,tab
from lstm_data.trading.track2.hybrid_sizing_v01.common import CONTROL,ARMS
from runs.hf20_final_p2_frozen_five_v1_0.forecasts import RAW,INV,CACHE,RISK,Calendar,SYMBOLS,inventory,source_movements
P2=ROOT/"runs/hf20_final_p2_frozen_five_v1_0"
HIST=ROOT/"reports/experiments/hf20_hybrid_36x6_3classical_weight_controls_20261113_r4"
E=X/"evidence"
ALL=("S2C_RISK",*ARMS)
def intake():
    from runs.hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0.code.run_diagnostics import verify_inputs
    from lstm_data.p2_closure import load_deferred_work
    assert load_deferred_work(Path("configs/track_a_p2_engineering_handoff_v1.json"))
    verify_inputs()
    original=read(E/"parent_manifest_original.json")
    manifest={}
    def bind(p,role,expected=None):
        p=Path(p).resolve();h=sha(p)
        if expected:assert h==expected,p
        manifest[str(p.relative_to(ROOT))]=dict(role=role,sha256=h,bytes=p.stat().st_size)
    for n,r in original["files"].items():
        p=PARENT/n
        if n=="README_START_HERE.md" and sha(p)!=r["sha256"]:p=E/"parent_readme_original.md"
        bind(p,"verified parent diagnostic",r["sha256"])
    assert read(PARENT/"G5.json")["status"]=="PASS"
    for n,r in read(SRC/"BUNDLE_SHA256.json")["files"].items():bind(SRC/n,"frozen R3 funding",r["sha256"])
    freeze=read(SRC/"NEW_FIVE_FREEZE.json")
    assert sha(PIT/"FEATURE_STORE_MANIFEST.json")==freeze["store"] and all(r["method"]=="B" for r in five)
    for n in ("FEATURE_STORE_MANIFEST.json","FEATURE_TREATMENTS_LOCK.json"):bind(PIT/n,"R3 version and calibration")
    hand=read(HIST/"HANDOFF_QA.json")
    assert hand["scope"]["new_completed"]==648
    bind(HIST/"FROZEN_BASELINE_CONTRACT.json","original 648 control spec",hand["baseline_contract_SHA256"])
    for n,v in hand["current_artifact_SHA256"].items():bind(HIST/n,"648 verification",v)
    bind(HIST/"HANDOFF_QA.json","historical control identity")
    refs=read(HIST/"FROZEN_BASELINE_CONTRACT.json")["sources"]
    for p in (CONTROL/"CONTROL_DERIVATIVE.npz",CACHE/"movement_geometry.parquet",CACHE/"matured_source_moves.npy",RISK,Path("src/lstm_data/trading/track2/stage_b_60pct_source_repair_v1/inputs.py"),Path("src/lstm_data/trading/track2/final_directional_slate/risk_inputs.py")):
        bind(p,"original risk function, prefix or fixture",refs[str(p)]["sha256"] if str(p) in refs else None)
    for y in (2025,2026):bind(P2/f"F24_TRANSFER_{y}.parquet","original F24 forecasts",read(P2/f"FORECAST_SOURCE_{y}.json")["output_sha256"])
    for pat in ("HF20_R3_Frozen_Five_2025_2026_LSTM_vs*md","HF20_R3_Frozen_Five_Final_Course*md","HF20_Hybrid_36_Algorithms_Three_Sizing*md","HF20_Hybrid_Trading_Methodology*md","HF20_Track2_Twenty_LongShort*md"):
        for p in ROOT.glob(pat):bind(p,"protocol")
    for p in (P2/"forecasts.py",P2/"market.py",ROOT/"src/lstm_data/trading/track2/hybrid_sizing_v01/risk.py",ROOT/"src/lstm_data/trading/track2/hybrid_sizing_v01/engine.py"):bind(p,"risk, clock and arm adapter")
    for p in sorted((PIT/"FEATURE_STORE").glob("*parquet")):
        if p.stem.endswith(("2025","2026")):bind(p,"R3 partition",read(PIT/"FEATURE_STORE_MANIFEST.json")["files"][p.name]["sha256"])
    for p in sorted(RAW.glob("*.parquet")):
        if "2024-02"<=p.stem<="2026-03":bind(p,"genuine minute input",inventory(INV)[str(p)])
    frame=pd.DataFrame([dict(path=n,**v) for n,v in manifest.items()])
    frame["policies"]=";".join(IDS);frame["account_status"]="10 saved S2C; 30 independent prescribed controls"
    tab(X/"SOURCE_AND_POLICY_MANIFEST.csv",frame)
    dump(E/"G0.json",dict(freeze=sha(SRC/"NEW_FIVE_FREEZE.json"),parent_manifest=sha(E/"parent_manifest_original.json"),original_parent_files=len(original["files"]),source_files=len(frame),parent_source_hashes=2791,designs=["CONTINUOUS","FRESH"],arms=ALL,common_mask="finite legally received S2C; genuine native signals and R3 held fixed",sensitivity="NOT_RUN; measure source intersection directly",paired_HAC_lags=9))
if __name__=="__main__":intake()
