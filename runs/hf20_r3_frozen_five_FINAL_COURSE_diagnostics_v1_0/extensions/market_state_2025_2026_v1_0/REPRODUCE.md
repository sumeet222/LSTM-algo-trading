# Reproduce the market-state study

Run from the HF20 repository root in the documented virtual environment. Restore the archived R3 funded-reselection package, R3 repair store, original course diagnostics and previous sizing extension at their relative paths. These local research artifacts are required on another machine. The [source inventory](INPUT_MANIFEST.csv) identifies each by SHA256. [Period and vintage details](provenance/INPUT_PERIOD_AND_VINTAGE.csv) extend the immutable pre-analysis inventory. Only the fixed roster's later S2-C books contribute outcomes.

```bash
R=runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0
X="$R/extensions/market_state_2025_2026_v1_0"
export PYTHONDONTWRITEBYTECODE=1
.venv/bin/python -B "$X/code/run_market_state_diagnostics.py" check-inputs
.venv/bin/python -B "$X/code/run_market_state_diagnostics.py" verify
.venv/bin/python -B "$X/code/run_market_state_diagnostics.py" reproduce
.venv/bin/python -B -m pytest -p no:cacheprovider -q "$X/code/test_market_state_diagnostics.py"
```

The independent reproduction command rebuilds the causal panel, all state and account tables, chart datasets, reports and figures in private temporary storage. It compares the rebuilt tables at numerical precision and the 15 rendered PNG files byte-for-byte with the published versions. Image bytes can vary with a different Matplotlib, font rasterizer or font installation. The verification command checks the published hashes without rendering. Original authenticated ledgers are inputs throughout. The first production stage captured the five-policy freeze and original order/finance receipts before any state-conditioned analysis.

The release used the following additional regression and static checks. For static checks against a sealed release, run in a disposable copy of the workspace because the checker saves its diagnostic receipt.

```bash
.venv/bin/python -B -m pytest -p no:cacheprovider -q "$X/code/test_market_state_diagnostics.py" tests/hybrid_sizing_v01 tests/hybrid_screen_v02 runs/hf20_r3_full_reselection_36_120_five_later_v1_0/test_reselection.py runs/hf20_pit_feature_repair_2021_2026_v2_0/test_repair.py runs/hf20_final_p1_v1_2_recovery/test_policy.py
.venv/bin/python -B "$X/code/check_static.py"
.venv/bin/python -B "$X/code/check_static.py" --whole
```

## Source lineage and restart

| Stage | Authoritative source | Output |
|---|---|---|
| G0 | NEW_FIVE_FREEZE, R3 feature manifest, original replay ledger, scorecards, event order digests and completed parent inventories | Frozen input manifest and finance-parity receipt |
| G1 | R3 daily prior close, effective factor, coverage and original adjacent close receipts, with the last session's archived final minute | Locked contract, price index and prior-open state calendar |
| G2 | Original replay cash/claims/NAV and side accumulators, physical fills and stock close marks | Daily side bridge, actual exposures and fill economics |
| G3 | Original adjudicated episode identities, first order submission, closes, ex-post event studies | Entry cohorts, separate stop/forward studies and held stock paths |
| G4 | G1–G3 tables | Six orthogonal axes, cross-tabs, support, continuous sensitivities, sector-independent stock concentration |
| G5 | Canonical account and state tables | Fifteen PNG/SVG pairs, chart-source CSVs, slide table and ten side profiles |
| G6 | Source, numerical, chart, regression and static checks | Tests, stage status and two linked release manifests |

`check-inputs` rechecks the locked population, source bytes and archived predecessor. A sealed result resumes with `verify`. An independent analysis resumes safely by rerunning `reproduce` in a new temporary directory. The captured pre-analysis versions of the two source modules preserve their original hashes. Later type-compatibility edits retain the same computed states and causal checks.

The three original navigation files and prior parent manifest are preserved in `provenance/`. The parent manifest registers this extension, and its updated file hashes cover the appended navigation. The historical sizing extension's original verifier pins the original figure index and storyboard bytes. Use this release's version-aware verifier after the navigation additions. It checks the archived bytes, their live prefixes and all earlier scientific files. The parent course verifier also checks its current inventory.
