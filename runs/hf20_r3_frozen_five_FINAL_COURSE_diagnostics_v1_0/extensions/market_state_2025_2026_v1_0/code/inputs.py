"""Frozen authorities, session calendar and read-only source parity."""
from pathlib import Path
from decimal import Decimal
import hashlib
import json
import shutil
import sys
import numpy as np
import pandas as pd
import exchange_calendars as xc

X = Path(__file__).resolve().parents[1]
PARENT = X.parents[1]
ROOT = PARENT.parents[1]
sys.path.insert(0, str(ROOT))
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS

SRC = next((ROOT/"runs").glob("*/NEW_FIVE_FREEZE_SHA256.txt")).parent
PIT = next((ROOT/"runs").glob("*/FEATURE_STORE_MANIFEST.json")).parent
T = PARENT/"standard_analytics/tables"
E = T/"event_evidence"
L = PARENT/"later_mechanism_diagnostics/tables"
B = PARENT/"extensions/lstm_vs_sizing_baselines_2025_2026_v1_0"
A = X/"account_tables"
S = X/"state_tables"
IDS = ["R07_W2-B_J1","BN-D04_W2-B_L2","M05_F4-B_J1","M06_F4-B_L2","BN-M02_F4-B_L2"]
SIDES = ["LONG","SHORT"]
KEY = ["design","account_id","ticker","entry_minute"]
FIRST, LAST = "2025-01-02", "2026-03-31"
CAL = xc.get_calendar("XNYS").schedule.loc["2024-10-01":LAST].copy()
CAL.index = pd.DatetimeIndex(CAL.index).strftime("%Y-%m-%d")
PERIODS = {"FULL":("CONTINUOUS",FIRST,LAST),"2025":("CONTINUOUS",FIRST,"2025-12-31"),
           "Q1_CARRIED":("CONTINUOUS","2026-01-02",LAST),"Q1_FRESH":("FRESH","2026-01-02",LAST)}
NAVKEY = ["design","account_id","date"]
NAVFILES = ["README_START_HERE.md","FIGURE_INDEX.md","PRESENTATION_STORYBOARD.md","OUTPUT_MANIFEST.json"]

def read(p): return json.loads(p.read_text())
def sha(p):
    with p.open("rb") as stream: return hashlib.file_digest(stream,"sha256").hexdigest()
def dump(path, obj):
    path.write_text(json.dumps(obj,indent=2,default=str,allow_nan=False)+"\n")
def csv(p, df): df.to_csv(p,index=False)
def parquet(p, df): df.to_parquet(p,index=False,compression="zstd")
def both(kind):
    return pd.concat([pd.read_parquet(E/f"{d}_{kind}.parquet") for d in ("CONTINUOUS","FRESH")],ignore_index=True)

def verified_daily():
    daily = pd.read_parquet(SRC/"REPLAY_DAILY_NAV.parquet").sort_values(NAVKEY)
    canonical = pd.read_parquet(T/"NAV_DAILY.parquet",filters=[("design","in",["CONTINUOUS","FRESH"])]).sort_values(NAVKEY)
    pd.testing.assert_frame_equal(daily.reset_index(drop=True),canonical[daily.columns].reset_index(drop=True))
    score = pd.read_csv(SRC/"REPLAY_2025_Q1_2026_ACCOUNT_SCORES.csv").set_index(["design","account_id"])
    baseline = pd.read_csv(B/"evidence/BOOK_RECONCILIATION.csv").query("sizing=='S2C_RISK'").set_index(["design","policy"])
    assert set(score.index)==set(baseline.index)=={(d,p) for d in ("CONTINUOUS","FRESH") for p in IDS}
    for (design,policy),g in daily.groupby(["design","account_id"]):
        dates=CAL.loc[FIRST if design=="CONTINUOUS" else "2026-01-02":].index
        assert list(g.date)==list(dates)
        for row in g.to_dict("records"):
            value=lambda k: Decimal(row[k])
            net=sum(value(s+"_price")+value(s+"_actions")-value(s+"_cost") for s in SIDES)
            assert abs(value("nav")-100000-net)<Decimal("1e-18")
            assert abs(value("cash")+value("claims")+value("physical_value")+value("special_value")-value("nav"))<Decimal("1e-18")
        last=g.iloc[-1]
        np.testing.assert_allclose(float(last.nav),[float(str(score.at[(design,policy),"end_NAV"])),float(str(baseline.at[(design,policy),"end_NAV"]))],atol=1e-8,rtol=0)
        for side in SIDES:
            net=float(last[side+"_price"])+float(last[side+"_actions"])-float(last[side+"_cost"])
            assert abs(net-float(str(score.at[(design,policy),side.lower()+"_net"])))<1e-7
    return daily

def intake():
    if (X/"INPUT_MANIFEST.csv").exists(): return
    for name in NAVFILES:
        shutil.copyfile(PARENT/name,X/"provenance"/("parent_"+name.replace("OUTPUT_MANIFEST","manifest")))
    parent=read(PARENT/"OUTPUT_MANIFEST.json")["files"]
    bundle=read(SRC/"BUNDLE_SHA256.json")["files"]
    freeze=read(SRC/"NEW_FIVE_FREEZE.json")
    assert [r["account_id"] for r in freeze["five"]]==IDS and all(r["method"]=="B" for r in freeze["five"])
    assert sha(SRC/"NEW_FIVE_FREEZE.json")==(SRC/"NEW_FIVE_FREEZE_SHA256.txt").read_text().split()[0]
    assert sha(PIT/"FEATURE_STORE_MANIFEST.json")==freeze["store"]
    assert read(SRC/"GATE_SUMMARY.json")["status"]==read(PARENT/"G5.json")["status"]=="PASS"
    paths={}
    def bind(path,role,expected=None):
        h=sha(path)
        if expected: assert h==expected,path
        paths[path.relative_to(ROOT).as_posix()]=dict(sha256=h,role=role,bytes=path.stat().st_size)
    for n,v in parent.items():
        p=PARENT/n
        if n in NAVFILES: p=X/"provenance"/("parent_"+n)
        bind(p,"verified course diagnostics and sizing archive",v["sha256"])
    for n,v in bundle.items(): bind(SRC/n,"immutable funded run; development authenticated only",v["sha256"])
    for year in (2024,2025,2026):
        for kind in (["daily","coverage"] if year==2024 else ["daily","coverage","selection"]):
            p=PIT/"FEATURE_STORE"/f"{kind}_{year}.parquet"
            bind(p,"R3 as-of inputs; 2024 warm-up only",read(PIT/"FEATURE_STORE_MANIFEST.json")["files"][p.name]["sha256"])
    for p in [PIT/"FEATURE_STORE_MANIFEST.json",PIT/"features.py",SRC/"BUNDLE_SHA256.json",
              next(ROOT.glob("HF20_R3_Frozen_Five_Market_State*md")),
              next((ROOT/"data/raw/course").glob("USA500*.csv")),
              next((ROOT/"data/raw/alpaca/track_a_spy_v1").glob("2025-01*.manifest.json")),
              X/"provenance/parent_manifest.json"]: bind(p,"source definition, priority or protocol")
    for d in ("CONTINUOUS","FRESH"):
        receipt=read(E/f"{d}_parity.json")
        for year,r in receipt["proof"].items(): assert r["order_digest"]==read(SRC/f"{d}_{year}_YEAR.json")["qa"]["order_digest"]
    verified_daily()
    csv(X/"INPUT_MANIFEST.csv",pd.DataFrame([dict(path=p,**v) for p,v in sorted(paths.items())]))
    dump(X/"provenance/G0.json",dict(ids=IDS,sizing="S2C_RISK",R3=freeze["store"],books=10,account_days=1860,
         ledger_sha256=sha(SRC/"REPLAY_DAILY_NAV.parquet"),max_decimal_bridge_usd="below 1e-18",inputs=len(paths)))

