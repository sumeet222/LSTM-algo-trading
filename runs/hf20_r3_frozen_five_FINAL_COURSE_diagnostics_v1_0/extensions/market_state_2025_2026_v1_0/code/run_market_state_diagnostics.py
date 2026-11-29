"""Verify the sealed delivery or independently rebuild its analysis in temporary storage."""
import argparse
from pathlib import Path
import shutil
import tempfile
import numpy as np
import pandas as pd
from inputs import A, B, E, NAVFILES, PARENT, ROOT, S, X, read, sha, verified_daily

def sources():
    frozen=pd.read_csv(X/"INPUT_MANIFEST.csv")
    for row in frozen.to_dict("records"):
        assert sha(ROOT/row["path"])==row["sha256"],row["path"]
    contract=read(X/"PRE_ANALYSIS_CONTRACT.json")
    assert sha(X/"INPUT_MANIFEST.csv")==contract["input_manifest"]
    assert sha(X/"MARKET_PROXY_MANIFEST.json")==contract["proxy_manifest"]
    assert sha(X/"PRE_ANALYSIS_CONTRACT.json")==read(X/"provenance/G1.json")["contract"]
    for name,digest in contract["source_code"].items():
        assert sha(X/"provenance"/(Path(name).stem+"_pre_analysis.py.txt"))==digest
    archive=read(X/"provenance/parent_manifest.json")
    for name,v in archive["files"].items():
        if name in NAVFILES:
            assert (PARENT/name).read_bytes().startswith((X/"provenance"/("parent_"+name)).read_bytes()),name
        else:
            assert sha(PARENT/name)==v["sha256"],name
    return len(frozen)

def verify():
    n=sources()
    output=read(X/"OUTPUT_MANIFEST.json")
    files=output["files"]
    assert set(files)=={p.relative_to(X).as_posix() for p in X.rglob("*") if p.is_file() and p!=X/"OUTPUT_MANIFEST.json"}
    for name,v in files.items(): assert sha(X/name)==v["sha256"],name
    parent=read(PARENT/"OUTPUT_MANIFEST.json")
    assert parent["extensions"][X.relative_to(PARENT).as_posix()]["manifest_sha256"]==sha(X/"OUTPUT_MANIFEST.json")
    for name,v in parent["files"].items(): assert sha(PARENT/name)==v["sha256"],name
    verified_daily()
    print(f"Verified {n} source bindings, {len(files)} extension members and the parent inventory.")

def compare_table(left,right):
    def load(path):
        return pd.read_parquet(path) if path.suffix==".parquet" else pd.read_csv(path)
    pd.testing.assert_frame_equal(load(left),load(right),check_exact=False,rtol=1e-12,atol=1e-10)

def reproduce():
    import attribution,figures,report,states,summaries
    sources()
    with tempfile.TemporaryDirectory(prefix="hf20_market_state_") as tmp:
        dest=Path(tmp)
        for name in ("code","state_tables","account_tables","provenance","figures/five_strategy_panels","presentation_assets/slide_figures"):
            (dest/name).mkdir(parents=True,exist_ok=True)
        states.X=attribution.X=summaries.X=report.X=figures.X=dest
        states.S=attribution.S=summaries.S=report.S=figures.S=dest/"state_tables"
        attribution.A=summaries.A=report.A=figures.A=dest/"account_tables"
        figures.F=dest/"figures"
        figures.P=report.P=dest/"presentation_assets"
        figures.DATA=figures.P/"chart_data"
        shutil.copyfile(X/"INPUT_MANIFEST.csv",dest/"INPUT_MANIFEST.csv")
        states.build()
        for path in (dest/"state_tables").iterdir():compare_table(path,S/path.name)
        assert sha(dest/"MARKET_PROXY_MANIFEST.json")==sha(X/"MARKET_PROXY_MANIFEST.json")
        # Reapply the original dated pre-analysis receipt after proving state parity.
        for name in ["PRE_ANALYSIS_CONTRACT.json","provenance/G1.json"]:shutil.copyfile(X/name,dest/name)
        attribution.join()
        summaries.run()
        figures.charts()
        report.run()
        tables=list((dest/"state_tables").glob("*"))+list((dest/"account_tables").glob("*"))+list((dest/"presentation_assets").rglob("*.csv"))
        for path in tables:compare_table(path,X/path.relative_to(dest))
        for path in (dest/"figures").rglob("*.png"):
            assert sha(path)==sha(X/path.relative_to(dest)),path
        print(f"Reproduced {len(tables)} analytical and display tables and 15 PNG figures in private temporary storage.")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=["verify","reproduce","check-inputs"])
    command=parser.parse_args().command
    if command=="verify":verify()
    elif command=="reproduce":reproduce()
    else:print(f"Verified {sources()} frozen inputs")

