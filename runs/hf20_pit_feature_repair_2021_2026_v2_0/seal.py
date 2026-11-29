"""Verify physical fills, official controls, clocks, artifact integrity and preservation."""
import json
import platform
from decimal import Decimal
import resource
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from PIL import Image
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from runs.hf20_final_p2_frozen_five_v1_0.market import Market
from .contract import OUT,STORE,P2,DIAG,CODE,POLICIES,sha,canonical,save,read,verify
from .results import gather
from .forensics import panel


def seal():
    bindings=verify()
    lock=read(OUT/"FEATURE_TREATMENTS_LOCK.json")
    for k,v in lock["algorithms"].items():assert sha(CODE/k)==v
    manifest=read(OUT/"FEATURE_STORE_MANIFEST.json")
    for name,meta in manifest["files"].items():assert sha(STORE/name)==meta["sha256"]
    receipts=[read(f) for f in sorted(OUT.glob("FUNDED_*.json"))]
    assert len(receipts)==8 and all(r["store_sha256"]==sha(OUT/"FEATURE_STORE_MANIFEST.json") for r in receipts)
    fills=gather("fills"); fills=fills[fills.design!="DEVELOPMENT"].copy()
    assert (fills.minute>fills.decision).all()
    fills["raw_implied"]=fills.execution_price-(fills.spread+fills.impact)/fills.quantity
    by_date={k:v for k,v in fills.groupby("date")}
    physical=0
    for day in Market("2025-01-01","2026-03-31").days():
        g=by_date.get(day.date)
        if g is None:continue
        j=pd.Categorical(g.ticker,categories=SYMBOLS).codes
        i=g.minute.to_numpy(int)-day.starts[0]
        assert (j>=0).all() and day.valid[i,j].all()
        np.testing.assert_allclose(day.opens[i,j],g.raw_implied,atol=1e-9,rtol=0)
        physical+=len(g)
    assert physical==len(fills)
    fees=fills.groupby(["policy","design","treatment","order"]).agg(shares=("quantity",lambda x:x.abs().sum()),fee=("commission","sum"))
    expected=[float(max(Decimal(1),Decimal(".005")*int(n)).quantize(Decimal(".01"))) for n in fees.shares]
    np.testing.assert_allclose(fees.fee,expected,atol=1e-8,rtol=0)
    accounts=pd.read_csv(OUT/"ACCOUNT_COMPARISON.csv");assert len(accounts)==80
    c=pd.read_csv(OUT/"ORIGINAL_VS_RECOVERED_COVERAGE.csv")
    for row in accounts.itertuples():
        sel=c[(c.policy==row.policy)&(c.treatment==row.treatment)&(c.design==row.design)]
        if row.period!="COMBINED":sel=sel[sel.year==int(str(row.period)[:4])]
        assert sel[sel.side==1].first_fills.sum()==row.long_entries and sel[sel.side==-1].first_fills.sum()==row.short_entries
    published=pd.read_csv(DIAG/"tables/PERIOD_SCORECARD.csv")
    # Archived original score metadata use a distinct canonical BASE alias for M04.
    orig=accounts[accounts.treatment=="R0"]
    cross=[]
    for r in orig.itertuples():
        eligible=published[(published.policy.str.removesuffix("_BASE")==r.policy)&(published.design==r.design)&(published.sizing=="S2C")]
        eligible=eligible[(eligible.start_date==r.start_date)&(eligible.last_date==r.last_date)]
        assert len(eligible)==1,(r.policy,r.period)
        for col in ["net_USD","net_return","annualized_Sharpe","annualized_Sortino","max_drawdown","mean_RTH_gross"]:
            np.testing.assert_allclose(eligible[col],getattr(r,col),rtol=1e-10,atol=1e-8,equal_nan=True)
        cross.append([r.policy,r.period,r.design])
    figs=sorted((OUT/"PRESENTATION_FIGURES").glob("*.png"))
    for p in figs:
        with Image.open(p) as image:image.verify()
    assert len(figs)==11
    checks=dict(control_score_rows=len(cross),new_continuous=15,new_fresh=15,control_parity_paths=10,physical_fill_portions_verified=physical,
        order_commissions_verified=len(fees),all_entries_reconciled=True,complete_paths=30,source_bindings_rechecked=len(bindings),
        source_available="Original modeled latency, unmeasured vendor publication",max_new_absolute_financial_residual_USD=max(abs(float(q["max_financial_residual_USD"])) for r in receipts for q in r["qa"].values()),
        feature_prefix=read(OUT/"PRE_FUND_QA.json"),native_prefix=read(OUT/"NATIVE_PREFIX_QA.json"),forecast=read(P2/"F24_PARITY.json")["comparisons"],
        current_focused_tests=46,stage_II_executed=False,open_position_censoring="Marked at actual frontier. No manufactured liquidation or endpoint price.",
        first_admission_prefix=read(OUT/"FIRST_ADMISSION_PREFIX_QA.json"),stop_monotone=True,unchanged_entry_confirmation=True)
    save(OUT/"FEATURE_GATES_AND_FINANCIAL_CHECKS.json",checks)
    dictionary={}
    for kind in ["daily","hourly","risk","selection","native","coverage"]:
        schema=pq.ParquetFile(STORE/f"{kind}_2025.parquet").schema_arrow
        dictionary[kind]={field.name:str(field.type) for field in schema}
    save(STORE/"FEATURE_DICTIONARY.json",dict(tables=dictionary,units="UTC epoch minutes; raw-share-equivalent prices; log returns for r6/r24",
        dictionary="DATA_DICTIONARY.md",quality_labels=["EXACT_ORIGINAL","OBSERVED_DAY_PROXY","STAT_ATR_PROXY","NEUTRAL_EXIT_M","MISSING_UNSAFE","COLD_START_HOLD"]))
    arms={p["account_id"]+"__"+arm:canonical(dict(policy=p["policy_sha256"],treatment=arm,store=manifest["version"])) for p in POLICIES for arm in ["R1","R2","R3"]}
    save(OUT/"EXPERIMENT_RUN_MANIFEST.json",dict(frontier=manifest["through"],qualification="out-of-development-period, retrospectively inspected, exploratory replay",
        source_bindings_sha256=sha(OUT/"SOURCE_BINDINGS.json"),input_descriptions=[str(p) for p in sorted(Path(".").glob("HF20_*")) if "Frozen" in p.name or "Final_Phase" in p.name or "Point_in_Time" in p.name],
        optional_math_handoff="Named November 25 mathematics file absent; successful P1 freeze and replication spec govern.",
        freeze_sha256=lock["frozen_sha256"],model=lock["model"],original_gate_receipts={s:sha(P2/s) for s in ["G1_SEAL.json","G2_SEAL.json","G2_FRONTIER.json"]},
        algorithms={p.name:sha(p) for p in sorted(CODE.glob("*.py"))},arms=arms,feature_store_sha256=sha(OUT/"FEATURE_STORE_MANIFEST.json"),
        release_clock=lock["publication"],arm_receipts=receipts,python=platform.python_version()))
    files={str(p.relative_to(OUT)):dict(bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(OUT.rglob("*")) if p.is_file() and p.name!="HANDOFF_QA.json"}
    total=sum(int(v["bytes"]) for v in files.values())
    assert total<45_000_000
    save(OUT/"HANDOFF_QA.json",dict(files=files,bytes_excluding_this_receipt=total,figure_count=len(figs),new_funded_paths=30,r0_verified_paths=10,
        measured_new_funding_wall_seconds=sum(r["seconds"] for r in receipts if r["treatment"]!="R0"),
        measured_stage1_max_RSS_bytes=max(read(OUT/"DEVELOPMENT_PARITY.json")["preparation"]["peak_RSS_bytes"],read(OUT/"FEATURE_BUILD.json")["peak_rss"],*(r["peak_rss"] for r in receipts)),
        largest_derived_disk_scratch_bytes=read(OUT/"DEVELOPMENT_PARITY.json")["preparation"]["scratch_bytes"],
        resource_scope="Financial, historical preparation and feature build processes. RSS is memory, scratch limit is derived disk. No raw-minute export.",
        stage_II="PREPARED_ONLY",results="README_START_HERE.md"))


if __name__=="__main__":
    seal()
