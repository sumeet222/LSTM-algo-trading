"""Publish extension hashes and append navigation to the verified parent."""
import os
from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq
from inputs import B, NAVFILES, PARENT, X, dump, read, sha
from run_market_state_diagnostics import sources,verify

def schema(p):
    if p.suffix==".csv":return list(pd.read_csv(p,nrows=0).columns)
    if p.suffix==".parquet":return pq.ParquetFile(p).schema_arrow.names
    if p.suffix==".json":return list(read(p)) if isinstance(read(p),dict) else "JSON array"
    return p.suffix.lstrip(".")

def lineage(p):
    name=p.relative_to(X).as_posix()
    if name.startswith("state_tables/"):return "R3 dated prior close, XNYS calendar and terminal minute; transition and sensitivity summaries also join physical holdings"
    if name.startswith("account_tables/"):return "immutable R3 REPLAY_DAILY_NAV, matched physical events, prior-close state and pre-analysis contract"
    if "figures/" in name or "chart_data/" in name:return "presentation_assets/FIGURE_DATA_INDEX.csv identifies each chart dataset and upstream table"
    if name.startswith("provenance/"):return "predecessor snapshots, locked receipts and validation"
    return "see PRE_ANALYSIS_CONTRACT.json, INPUT_MANIFEST.csv and REPRODUCE.md"

def publish():
    if (X/"OUTPUT_MANIFEST.json").exists() and read(PARENT/"OUTPUT_MANIFEST.json").get("extensions",{}).get(X.relative_to(PARENT).as_posix()):
        verify()
        return
    n=sources()
    local=read(X/"STATIC_LOCAL.json");whole=read(X/"STATIC_QA.json")
    assert local["errors"]==whole["owned_errors"]==0
    assert read(X/"provenance/verification.json")["test_exit"]==0
    original=X/"provenance/parent_manifest.json"
    parent=read(original)
    rel=X.relative_to(PARENT).as_posix()
    index={"README_START_HERE.md":("Market-state dependence of the frozen five","README.md"),
           "FIGURE_INDEX.md":("Market-state figures and source data","presentation_assets/SLIDE_FIGURE_INDEX.md"),
           "PRESENTATION_STORYBOARD.md":("Market-state results for course slides","PRESENTATION_GUIDE.md")}
    for name,(title,link) in index.items():
        base=(X/"provenance"/("parent_"+name)).read_bytes()
        new=base+f"\n## Market-state diagnostics, November 25, 2026\n\n[{title}]({rel}/{link}) covers January 2025 through March 2026.\n".encode()
        p=PARENT/name
        assert p.read_bytes() in (base,new) and (X/link).is_file()
        if p.read_bytes()!=new:
            temp=p.with_suffix(".md.new");temp.write_bytes(new);os.replace(temp,p)
        parent["files"][name].update(sha256=sha(p),bytes=p.stat().st_size)
    dump(X/"STAGE_STATUS.json",dict(protocol="HF20-R3-COURSE-DIAGNOSTICS-MARKET-STATE-v1.0",
        stages={f"G{i}":"PASS" for i in range(7)},sources=n,static_local_errors=local["errors"],external_static_hold=whole["errors"],
        restart="Use verify on sealed outputs. Use reproduce in temporary storage for independent recomputation."))
    binding=sha(X/"INPUT_MANIFEST.csv")
    members={p.relative_to(X).as_posix():dict(sha256=sha(p),bytes=p.stat().st_size,schema=schema(p),lineage=lineage(p),input_manifest_sha256=binding)
          for p in sorted(X.rglob("*")) if p.is_file() and p!=X/"OUTPUT_MANIFEST.json"}
    dump(X/"OUTPUT_MANIFEST.json",dict(protocol="HF20-R3-COURSE-DIAGNOSTICS-MARKET-STATE-v1.0",period=["2025-01-02","2026-03-31"],
        stage_status="G0–G6 PASS",input_manifest_sha256=binding,pre_analysis_contract_sha256=sha(X/"PRE_ANALYSIS_CONTRACT.json"),
        predecessor_manifest_sha256=sha(original),requested_numbered_figures=10,individual_policy_panels=5,omitted_figures=[],
        limitations=["Previously inspected window; shared panel and positions","Assumed receipt clock","External static-check hold","Selected complete holds only for beta estimates"],
        files=members))
    parent["extensions"][rel]=dict(index=rel+"/README.md",figures=rel+"/presentation_assets/SLIDE_FIGURE_INDEX.md",status="PASS",
        manifest=rel+"/OUTPUT_MANIFEST.json",manifest_sha256=sha(X/"OUTPUT_MANIFEST.json"),predecessor_manifest_sha256=sha(original))
    for name,v in members.items():
        parent["files"][rel+"/"+name]=dict(sha256=v["sha256"],bytes=v["bytes"],status="market-state extension",section=rel)
    parent["member_bytes"]=sum(v["bytes"] for v in parent["files"].values())
    ledger=PARENT/"OUTPUT_MANIFEST.json"
    assert sha(ledger)==sha(original)
    tmp=ledger.with_suffix(".new");dump(tmp,parent);os.replace(tmp,ledger)
    verify()

if __name__=="__main__":publish()

