"""Seal the extension and append its link to the two existing navigation artifacts."""
import json,re,os
from authority import *
def original_proof():
    parent=read(E/"parent_manifest_original.json")
    for path,v in parent["files"].items():
        source=PARENT/path
        if path=="README_START_HERE.md":
            base=E/"parent_readme_original.md"
            assert source.read_bytes().startswith(base.read_bytes())
            source=base
        assert sha(source)==v["sha256"],path
    for row in pd.read_csv(X/"SOURCE_AND_POLICY_MANIFEST.csv").itertuples():
        source=ROOT/str(row.path)
        if source==PARENT/"README_START_HERE.md":source=E/"parent_readme_original.md"
        assert sha(source)==row.sha256,source
    from runs.hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0.code.run_diagnostics import verify_inputs
    verify_inputs()
    return parent
def verify():
    original_proof()
    hashes={}
    for line in (X/"OUTPUT_HASHES_SHA256.txt").read_text().splitlines():
        h,n=line.split("  ",1);assert sha(X/n)==h,n;hashes[n]=h
    assert set(hashes)=={str(p.relative_to(X)) for p in X.rglob("*") if p.is_file() and p.name!="OUTPUT_HASHES_SHA256.txt"}
    from runs.hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0.code.run_diagnostics import verify as parent_verify
    parent_verify()
    print(f"Verified {len(hashes)} extension members plus their checksum file.")
def run():
    parent=original_proof();rel=X.relative_to(PARENT)
    static=read(X/"STATIC_QA.json")
    err=lambda q:{(v["file"],v["range"]["start"]["line"],v["message"]) for v in q["diagnostics"] if v["severity"]=="error"}
    assert static["owned_errors"]==0 and read(X/"STATIC_EXTERNAL_RECHECK.json")["current_error_count"]==static["errors"]
    inputs=read(E/"G0.json");qa=read(E/"G2.json")
    digests: dict[str,str]={}
    receipt=dict(protocol="HF20-R3-COURSE-DIAGNOSTICS-BASELINES-v1.0",status="PASS",stages={f"G{i}":"PASS" for i in range(5)},source=inputs,control_identity=read(E/"risk_qa.json"),funding=read(E/"G1.json"),accounting=qa,presentation=read(E/"G3.json"),optional_common_support_funding="NOT_RUN; zero control-only source holes",reference_order_digests=digests,unobservable="Provider first-publication/revision history, live quotes/locates/fills and actual borrow rates",parent_verified_members=len(parent["files"]),unchanged_parent_manifest_archive_sha=sha(E/"parent_manifest_original.json"),static_files=static["files"],baseline_static_errors=static["errors"],local_static_errors=0,extension_code={p.name:sha(p) for p in (X/"code_or_commands").glob("*.py")})
    for d in ("FRESH","CONTINUOUS"):
        for y,v in read(T/"event_evidence"/f"{d}_parity.json")["proof"].items():
            assert v["order_digest"]==read(SRC/f"{d}_{y}_YEAR.json")["qa"]["order_digest"]
            digests[d+"_"+y]=v["order_digest"]
    for p in [X/"README.md",X/"BASELINE_REPRODUCTION_AND_QA.md",X/"SLIDE_READY_FINDINGS.md",X/"METHODS_AND_LIMITATIONS.md",X/"BASELINE_CONTROL_SPEC_AND_FAIRNESS.md"]:
        for link in re.findall(r"\[[^\]]*\]\(([^)]+)\)",p.read_text()):
            assert (p.parent/link).exists() or link in ("QA_RECEIPTS.json","OUTPUT_HASHES_SHA256.txt"),link
    dump(X/"QA_RECEIPTS.json",receipt)
    files=[p for p in sorted(X.rglob("*")) if p.is_file() and p.name!="OUTPUT_HASHES_SHA256.txt"]
    (X/"OUTPUT_HASHES_SHA256.txt").write_text("".join(f"{sha(p)}  {p.relative_to(X)}\n" for p in files))
    path=PARENT/"README_START_HERE.md";original=(E/"parent_readme_original.md").read_bytes()
    note=f"\n## Sizing controls, November 25, 2026\n\n[Funded LSTM versus equal, rolling and EWMA sizing]({rel}/README.md) compares all five frozen policies across continuous and fresh accounts.\n"
    next_text=original+note.encode()
    assert path.read_bytes() in (original,next_text)
    if path.read_bytes()!=next_text:path.write_bytes(next_text)
    ledger=PARENT/"OUTPUT_MANIFEST.json";old=read(ledger)
    assert sha(ledger)==inputs["parent_manifest"] or str(rel) in old.get("extensions",{})
    out=parent;members=out["files"]
    members["README_START_HERE.md"].update(sha256=sha(path),bytes=path.stat().st_size)
    for p in [*files,X/"OUTPUT_HASHES_SHA256.txt"]:
        members[str(p.relative_to(PARENT))]=dict(sha256=sha(p),bytes=p.stat().st_size,status="sizing extension",section=str(rel))
    # Finder metadata predated this extension; retain it so the immutable parent verifier can check membership.
    for p in PARENT.rglob(".DS_Store"):
        n=str(p.relative_to(PARENT))
        if n not in members:members[n]=dict(sha256=sha(p),bytes=p.stat().st_size,status="preexisting local filesystem metadata")
    out["member_bytes"]=sum(v["bytes"] for v in members.values())
    out["extensions"]={str(rel):dict(index=str(rel/"README.md"),figures=str(rel/"FIGURES_INDEX.csv"),status="PASS",checksum=sha(X/"OUTPUT_HASHES_SHA256.txt"),original_manifest_sha256=inputs["parent_manifest"])}
    tmp=ledger.with_suffix(".tmp");dump(tmp,out);os.replace(tmp,ledger)
if __name__=="__main__":
    if "--verify" in sys.argv:verify()
    else:run();verify()
