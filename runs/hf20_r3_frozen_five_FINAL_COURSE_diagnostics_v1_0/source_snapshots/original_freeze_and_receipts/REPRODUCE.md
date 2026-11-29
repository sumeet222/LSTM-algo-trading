# Reproduce or resume the funded reselection

Use the repository environment on a machine containing the same licensed archives and untracked research dependencies. The Python package, project commit and every protected source fingerprint are recorded in INPUT_AND_CODE_MANIFEST.json. The frozen forecast packs, genuine raw-share minute data, source caches, calendars, corporate-action terms and the complete Stage I store are required. No network market-data fetch or model inference forms part of the run.

## Verify the delivered bundle

From the repository root, run the following commands.

```sh
mod=runs.hf20_r3_full_reselection_36_120_five_later_v1_0
root=runs/hf20_r3_full_reselection_36_120_five_later_v1_0
(cd "$root" && shasum -a 256 -c NEW_FIVE_FREEZE_SHA256.txt)
env PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest -p no:cacheprovider -q "$root/test_reselection.py" tests/hybrid_screen_v02/test_hybrid.py
env PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest -p no:cacheprovider -q runs/hf20_pit_feature_repair_2021_2026_v2_0/test_repair.py runs/hf20_final_p1_v1_2_recovery/test_policy.py runs/hf20_final_p1_v1_2_recovery/test_continuity.py runs/hf20_final_p2_frozen_five_v1_0/test_evaluation.py
```

BUNDLE_SHA256.json lists retained evidence by relative path and byte count. Annual checkpoint receipts refer to each original annual ledger before compaction. The final Parquet files contain the same rows and fields and add a design label. The packer verified value equality of every Arrow row group before publishing the merged file. The latest year checkpoint for each stage contains exact physical holdings, stop and order state, cost accumulators and evidence counters. Pickles should only be loaded from a trusted local bundle after hash verification.

## Run on a separate checkout

Keep the delivered bundle intact. Use a separate checkout containing the verified archive inputs and pristine prior run folders. Copy this new package's Python modules into the same relative directory in that checkout. Start with no generated result files in that new output directory. Set TMPDIR to a writable directory private to this reproduction and export PYTHONDONTWRITEBYTECODE=1. Run from the repository root.

```sh
mod=runs.hf20_r3_full_reselection_36_120_five_later_v1_0
export PYTHONDONTWRITEBYTECODE=1
.venv/bin/python -B -m "$mod.pipeline"
```

The pipeline creates the shared development cache, validates the store, locks the matrix and runs the physical broker. G3 only accepts newly reconciled development books. G5 binds five policies before opening the final evaluation. Actual timestamps, runtime, environment metadata and receipt-file hashes will change across reproductions. Compare the roster, numerical daily ledgers, order digests, selection decisions and scorecards. The initial delivery's precommit_sources/ and PRECOMMIT_TYPE_ADDENDUM.json preserve the original type-narrowing history. A clean run locks the supplied final code directly.

The same command resumes an interrupted run from verified year/stage checkpoints. Run one orchestrator per output namespace. A completed G4 releases the byte-verified development price cache. The source-backed cache restoration routine can reconstruct its original raw bytes in case of interruption during accounting compaction. Reference R3 source files and all prior books are read-only. Funded 2025 and 2026 results are never selector inputs.

## Report and static-check files

The 216 and 120 scorecards give dollar attribution, risk, costs, turnover, cash, claims, entry counts and exposure. Each year's *_inventory.parquet provides signed positions and stop levels. FEATURE_AND_ENTRY_COVERAGE.csv counts flat-entry attempts reaching the engine, mutually exclusive first rejection reasons, opened episodes by ATR provenance, and neutral values supplied at eligible held-position reviews. A raw unavailable indicator can coexist with an unrelated first rejection. A submitted order can expire or fail atomic paired admission. The original 648 classical books have no funded role in this experiment.

For the repository-wide Pylance basic check, set PYLANCE_DIST to the installed VS Code Pylance dist directory containing bundled/stubs and typeshed-fallback, then run the following.

```sh
env PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m runs.hf20_r3_full_reselection_36_120_five_later_v1_0.static_audit "$PYLANCE_DIST"
```

Select the repository .venv interpreter in VS Code, restart Pylance and refresh the Problems panel. STATIC_COMPARISON.json distinguishes diagnostics introduced in this bundle from diagnostics already recorded in the protected repository baseline.
