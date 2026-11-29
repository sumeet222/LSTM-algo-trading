"""Apply the repository checker profile in batches and compare inherited diagnostics."""
from pathlib import Path
import sys
from collections import Counter
from .shared import OUT,PIT,read
from runs.hf20_pit_feature_repair_2021_2026_v2_0 import static_check

def main():
    import json
    static_check.OUT=OUT
    static_check.CODE=OUT
    static_check.check(Path(sys.argv[1]).resolve())
    actual=read(OUT/"STATIC_QA.json")
    old=read(PIT/"STATIC_QA.json")
    def signature(r):
        return (r["file"],r["message"],r["severity"])
    baseline=Counter(signature(r) for r in old["diagnostics"])
    latest=Counter(signature(r) for r in actual["diagnostics"])
    result=dict(owned=actual["owned_errors"],checked=actual["files"],total=sum(b["errorCount"] for b in actual["batches"]),new=list((latest-baseline).elements()),resolved=list((baseline-latest).elements()))
    (OUT/"STATIC_COMPARISON.json").write_text(json.dumps(result,indent=2)+"\n")
if __name__=="__main__":main()
