"""Outcome-blind source, family and search contract."""
from pathlib import Path
import subprocess,sys,platform
import pandas as pd
import numpy as np
from lstm_data.trading.track2.hybrid_screen_v02.common import VALID, HELD
from runs.hf20_final_p1_v1_2_recovery.common import REF
from runs.hf20_pit_feature_repair_2021_2026_v2_0.contract import verify,P1,P2
from runs.hf20_pit_feature_repair_2021_2026_v2_0.store import partition
from .view import cells
from .shared import OUT,PIT,sha,read,save,now

CAD=("F4","W1","W2")
ARMS=("H1","H2","L1","L2","S1","J1")
GROUPS={
 "intraday trend":"M01 LULL-M03", "intraday reversal":"M02 M08 BN-M01",
 "gap reversal":"M03 LULL-M04","confirmed gap":"M04","opening range":"M05",
 "residual continuation":"M06 MICRO-CROSS-60 LULL-M01","clock seasonality":"M07 BN-M04",
 "multi-session trend":"R01 LONG-HORIZON-CROSS-60 LULL-D01 LULL-D03 LULL-D04",
 "moving average trend":"R02 BN-D03","channel":"R03 R07 BN-D04",
 "multi-session reversal":"R04 BN-D01","pair convergence":"R05","residual reversal":"R06 BN-D02 LULL-D02",
 "volume anomaly":"R09","mixed gap and opening return":"BN-M02","VWAP reversal":"BN-M03 LULL-M02",
 "volume relative trend":"BN-M05","overnight divergence":"BN-D05"}
FAMILY={s:g for g,ids in GROUPS.items() for s in ids.split()}
TREND={s for s,g in FAMILY.items() if g in {"intraday trend","confirmed gap","opening range","residual continuation","multi-session trend","moving average trend","channel","volume relative trend"}}
ORDER=["source_finance_pass desc","entries>=40 desc","two-sided entries and positive exposures desc","net>0 desc","Sharpe desc","DD asc","positive years desc","max absolute stock net / sum absolute stock nets asc","turnover USD / commission+spread+impact+borrow USD asc","net desc","cadence F4,W1,W2 or native ID ascending; undefined last"]

def gate():
    assert set(FAMILY)==set(VALID) and len(VALID)==36
    bindings=verify()
    for root,files in [(PIT,read(PIT/"HANDOFF_QA.json")["files"]),(REF,read(REF/"HANDOFF_QA.json")["current_artifact_SHA256"])]:
        for p,v in files.items():
            file=root/p;expected=v["sha256"] if isinstance(v,dict) else v
            assert sha(file)==expected,file
            bindings[str(file)]=expected
    old=read(REF/"FROZEN_RUN_CONTRACT.json")
    for p,expected in old["sources"].items():
        if Path(p).is_file():
            actual=sha(p)
            assert actual==expected["sha256"] or p=="AGENTS.md",p
            bindings[p]=actual
        else:raise FileNotFoundError(p)
    for k in ("six_actual_roots",):
        for x in old[k]:
            if isinstance(x,dict):
                path=Path(x.get("path",x.get("basename","")))
                if path.is_file():
                    assert sha(path)==x["sha256"];bindings[str(path)]=x["sha256"]
    prompt=next(Path(".").glob("HF20_Repaired_Data_36*md"))
    extra=[prompt,Path("AGENTS.md"),P1/"PRE_DEVELOPMENT_CONTRACT.json",P2/"P2_PRE_OUTCOME_LOCK.json",REF/"FROZEN_RUN_CONTRACT.json",PIT/"HANDOFF_QA.json",REF/"HANDOFF_QA.json"]
    for pattern in ["HF20_Hybrid_*md","HF20_Final_Phase_Prompt1*md","HF20_Track2_*Strategy*md","HF20_Point_in_Time_Feature*md"]:
        extra+=list(Path(".").glob(pattern))
    for folder in [Path("src/lstm_data/trading/track2")/s for s in ("hybrid_screen_v02","high_exposure_v1","rapid_v1","incremental_s2c_screen_v1","final_directional_slate")]:
        extra+=list(folder.glob("*.py"))
    for p in extra:
        bindings[str(p)]=sha(p)
    manifest=read(PIT/"FEATURE_STORE_MANIFEST.json")
    assert manifest["status"]=="VALIDATED" and manifest["through"]=="2026-03-31"
    save("INPUT_AND_CODE_MANIFEST.json",dict(utc=now(),git=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),branch=subprocess.check_output(["git","branch","--show-current"],text=True).strip(),git_status=subprocess.check_output(["git","status","--short","--branch"],text=True).splitlines(),python=sys.version,platform=platform.platform(),sources={str(Path(p).relative_to(Path.cwd()) if Path(p).is_absolute() else p):dict(sha256=v,bytes=Path(p).stat().st_size) for p,v in bindings.items()},store_version=manifest["version"],model=old["model"],parameters=old["parameters"],forecast_fold_source=str(REF/"FROZEN_RUN_CONTRACT.json"),later_forecast_lock=str(P2/"P2_PRE_OUTCOME_LOCK.json")))
    registry=pd.read_csv(REF/"SIGNAL_SOURCE_AUDIT.csv")
    assert set(registry.algorithm_id)==set(VALID)|set(HELD)
    registry["mechanism"]=registry.algorithm_id.map(FAMILY)
    registry["L1_applicable"]=registry.algorithm_id.isin(TREND)
    registry["status"]=[HELD.get(s,"COMPLETE") for s in registry.algorithm_id]
    registry.to_csv(OUT/"MECHANISM_AND_L1_APPLICABILITY_LOCK.csv",index=False)
    samples=[]
    for y in range(2021,2027):
        g,h,r=[partition(k,y) for k in ("daily","hourly","risk")]
        date=sorted(g.date.unique())[len(g.date.unique())//2]
        def at(d):return d[d.date==date]
        actual=cells(at(g),at(h),at(r))
        for d,col in [(g,"atr_r3"),(h,"m3"),(r,"original_atr")]:
            d.loc[d.date>date,col]=9e99
        cut=cells(at(g[g.date<=date]),at(h[h.date<=date]),at(r[r.date<=date]))
        for a,b in zip(actual,cut,strict=True):np.testing.assert_array_equal(a,b)
        np.testing.assert_allclose(actual[0],at(g).atr_r3,rtol=1e-11,atol=1e-11,equal_nan=True)
        np.testing.assert_allclose(actual[1].ravel(),at(h).m3,rtol=1e-11,atol=1e-11,equal_nan=True)
        samples.append(date)
    save("MASTER_SEARCH_CONTRACT.json",dict(locked=now(),master_sha256=sha(prompt),rules=prompt.read_text(),inputs=sha(OUT/"INPUT_AND_CODE_MANIFEST.json"),taxonomy=sha(OUT/"MECHANISM_AND_L1_APPLICABILITY_LOCK.csv"),matrix=[[s,c,m] for s in VALID for c in CAD for m in "BC"],selection=ORDER,stage_A_exit="prefer B; C requires Sharpe defined, greater than B (or higher net if B undefined), net>=0, DD<=B+.0075, >1 entry",stage_B_exit="original absolute DD difference<=.0075; same sparse guard",promotion="same-exit BASE; 750/.05/.0075/2 years; primary J1; single must beat same-exit joint Sharpe; simplicity DD Sharpe net arm. Both sides and positive exposure. Two per family maximum.",h2="BASE-B short adverse full closes on STOP before 10 elapsed sessions, 10th session exact closing bar. >=50 and p>=.5 => 2.2 else 1.55.",neutral="Use only for updating existing exit stops. Suppress neutral M at the entry/increase risk gate; never supply rel6. R3 ATR and BN-D04 are the only native-input substitutions.",store=manifest["version"],calibration=manifest["calibration"],receipt="bar end+2 assumed; provider publication/revisions unmeasured",sampled_dates=samples,code={p.name:sha(p) for p in OUT.glob("*.py")},prior_finance=str(P1/"SOURCE_AND_RECOVERY_QA.json"),tests=sha(OUT/"preflight_tests.log"),data_limits=[100000000,350000000]))
if __name__=="__main__":gate()
