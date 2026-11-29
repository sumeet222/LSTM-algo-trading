"""Check presentation paths and write an exact manifest for the completed analysis."""
import re
from pathlib import Path
from common import *
from run_diagnostics import verify_inputs

def run():
    for stage in range(5):assert (OUT/f"G{stage}.json").is_file()
    assert read(OUT/"QA_AND_RECONCILIATION.json")["status"]=="PASS"
    verify_inputs()
    figs=read(OUT/"FIGURE_DATA.json")
    source=pd.read_csv(OUT/"SOURCE_COPY_MANIFEST.csv").dropna(subset=["copy"]).set_index("copy")
    for name,row in source.iterrows():assert sha(OUT/str(name))==row.sha256
    for p in OUT.rglob("*.md"):
        if S in p.parents:continue
        for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)",p.read_text()):
            if target in ("G5.json","OUTPUT_MANIFEST.json"):continue
            assert (p.parent/target).is_file(),(p.name,target)
    static=read(OUT/"STATIC_QA.json");assert static["owned_errors"]==0
    resources=[read(x) for x in (T/"event_evidence").glob("*resource.json")]
    baseline=read(SRC/"STATIC_QA.json")
    def signs(report):
        return {(v["file"],v["range"]["start"]["line"],v["message"]) for v in report["diagnostics"] if v["severity"]=="error"}
    assert signs(static)==signs(baseline),"Project-level findings changed"
    status={f"G{i}":"PASS" for i in range(6)}
    dump(OUT/"G5.json",dict(status="PASS",standard_figures=sum(f["png"].startswith("standard_analytics") for f in figs),later_figures=sum(f["png"].startswith("later_mechanism") for f in figs),later_tables=len(list(L.glob("*"))),profiles=5,scores=45,peak_observer_RSS_bytes=max(x["peak_rss"] for x in resources) if sys.platform=="darwin" else max(x["peak_rss"] for x in resources)*1024,observer_wall_seconds=sum(x["seconds"] for x in resources),elapsed_since_G0_seconds=time.time()-read(OUT/"G0.json")["start"],originals_reverified=True,static_errors_external=static["errors"],new_diagnostic_code_errors=static["owned_errors"]))
    dump(OUT/"STAGE_STATUS.json",dict(protocol="HF20-R3-COURSE-FINAL-DIAGNOSTICS-v1.0",stages=status,scientific_status="Verified descriptive diagnostics for previously inspected dates",project_static_status="HOLD" if static["errors"] else "PASS"))
    members={}
    for p in sorted(OUT.rglob("*")):
        if not p.is_file() or p.name=="OUTPUT_MANIFEST.json":continue
        rel=str(p.relative_to(OUT))
        kind="copied_verified" if S in p.parents else "recomputed_exact_parity" if p.name in ["NAV_DAILY.parquet","QA_AND_RECONCILIATION.json"] or "event_evidence" in p.parts else "computed_from_original_events"
        members[rel]=dict(sha256=sha(p),bytes=p.stat().st_size,status=kind)
        if rel in source.index:members[rel]["origin"]=source.at[rel,"origin"]
    excluded={"provider_publication_and_revision_vintage":"not_observable","actual_NBBO_real_fills_and_borrow_locates":"not_observable","tick_level_path_and_alternative_executable_PnL":"not_observable","standalone_development_five_order_digest_in_120_book_archive":"not_observable","pre_entry_60_session_beta":"optional, not estimated"}
    for f in figs:
        f["status"]="computed_from_original_events";f["calculation"]="code/figures.py";f["source_lock"]=read(OUT/"G0.json")["freeze"]
        if f["period"]=="see caption":f["period"]=f["caption"]
    dump(OUT/"OUTPUT_MANIFEST.json",dict(protocol="HF20-R3-COURSE-FINAL-DIAGNOSTICS-v1.0",files=members,member_bytes=sum(v["bytes"] for v in members.values()),figures=figs,unavailable=excluded,self_exclusion="Manifest excludes its own digest. Member bytes exclude the manifest.",source_register="SOURCE_COPY_MANIFEST.csv",authoritative_freeze=sha(SRC/"NEW_FIVE_FREEZE.json")))
if __name__=="__main__":run()
