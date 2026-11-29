"""Check required files, freeze identity, and seal the portable local bundle."""
import json
from .shared import OUT,read,sha,now

REQUIRED="""README_START_HERE.md INPUT_AND_CODE_MANIFEST.json MASTER_SEARCH_CONTRACT.json SELECTED_TEN_LOCK.json MECHANISM_AND_L1_APPLICABILITY_LOCK.csv SHORT_H2_DIRECTION_LOCK.json VARIANT_LOCK.json NEW_FIVE_FREEZE.json NEW_FIVE_FREEZE_SHA256.txt STAGE_STATUS.json SCREEN_216_ACCOUNT_SCORES.csv SCREEN_216_ANNUAL.csv SCREEN_36_ID_RANKING.csv TEN_SELECTION_AUDIT.csv SCREEN_DAILY_NAV.parquet SCREEN_SIGNAL_AND_SIDE_COUNTS.csv SCREEN_FINANCIAL_RECONCILIATION.json VARIANT_120_ACCOUNT_SCORES.csv VARIANT_120_ANNUAL.csv VARIANT_PROMOTION_AUDIT.csv VARIANT_DAILY_NAV.parquet VARIANT_SIDE_COST_AND_EXPOSURE.csv VARIANT_FINANCIAL_RECONCILIATION.json NEW_FIVE_SELECTION_AUDIT.md NEW_FIVE_REPLICATION_SPEC.md DEVELOPMENT_RESULTS.md REPLAY_2025_Q1_2026_ACCOUNT_SCORES.csv REPLAY_ANNUAL_QUARTER.csv REPLAY_DAILY_NAV.parquet REPLAY_SIDE_COST_EXPOSURE.csv REPLAY_RECONCILIATION.json FEATURE_AND_ENTRY_COVERAGE.csv QA_AND_CAUSALITY.md GATE_SUMMARY.json REPRODUCE.md EXECUTIVE_SUMMARY.md""".split()

def seal():
    assert all((OUT/n).is_file() and (OUT/n).stat().st_size for n in REQUIRED)
    assert set(read(OUT/"STAGE_STATUS.json")["gates"].values())=={"COMPLETE"}
    assert sha(OUT/"NEW_FIVE_FREEZE.json")==(OUT/"NEW_FIVE_FREEZE_SHA256.txt").read_text().split()[0]
    files={str(p.relative_to(OUT)):dict(bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(OUT.rglob("*")) if p.is_file() and p.name!="BUNDLE_SHA256.json"}
    size=sum(int(r["bytes"]) for r in files.values())
    path=OUT/"BUNDLE_SHA256.json"
    path.write_text(json.dumps(dict(utc=now(),files=files,bytes_excluding_this_receipt=size),indent=2)+"\n")
    assert size+path.stat().st_size<=100000000
if __name__=="__main__":seal()
