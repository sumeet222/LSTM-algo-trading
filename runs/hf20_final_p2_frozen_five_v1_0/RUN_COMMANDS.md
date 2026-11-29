# Reproducing the frozen evaluation

Use the project environment and the Git revision recorded in the lock. Supply the immutable Prompt 1 run, the 216/648 archives, original F24 model, Stage 35 feature and movement caches, and the source archives named by the lock and yearly market manifests. These large licensed/local inputs are prerequisites on another machine. Use an isolated workspace, with only the Python modules in the new run directory initially. The published receipts and outputs are immutable. The modules resolve paths from the repository root.

The code below gives the execution order. Use an empty, caller-owned temporary folder for shared scratch. The original run used a private folder named hf20_final_p2_1119. The clean-workspace environment variable below only abbreviates that argument.

```sh
export P2_SCRATCH="$(mktemp -d)"
export PYTHONDONTWRITEBYTECODE=1
.venv/bin/python -m runs.hf20_final_p2_frozen_five_v1_0.preflight
.venv/bin/python -m runs.hf20_final_p2_frozen_five_v1_0.parity
.venv/bin/python -m runs.hf20_final_p2_frozen_five_v1_0.action_source
.venv/bin/python -m runs.hf20_final_p2_frozen_five_v1_0.ex_dates
.venv/bin/python -m runs.hf20_final_p2_frozen_five_v1_0.forecasts 2025 2025-12-31
.venv/bin/python -m runs.hf20_final_p2_frozen_five_v1_0.prepare "$P2_SCRATCH" 2025 2025-12-31
.venv/bin/python -m runs.hf20_final_p2_frozen_five_v1_0.fund "$P2_SCRATCH" 2025
.venv/bin/python -m runs.hf20_final_p2_frozen_five_v1_0.frontier
.venv/bin/python -m runs.hf20_final_p2_frozen_five_v1_0.forecasts 2026 2026-03-31
.venv/bin/python -m runs.hf20_final_p2_frozen_five_v1_0.prepare "$P2_SCRATCH" 2026 2026-03-31
.venv/bin/python -m runs.hf20_final_p2_frozen_five_v1_0.fund "$P2_SCRATCH" 2026
.venv/bin/python -m runs.hf20_final_p2_frozen_five_v1_0.report "$P2_SCRATCH"
.venv/bin/python -m pytest -q runs/hf20_final_p2_frozen_five_v1_0/test_evaluation.py runs/hf20_final_p1_v1_2_recovery/test_policy.py runs/hf20_final_p1_v1_2_recovery/test_continuity.py
```

The 2025 forecast and dividend acquisitions are independent. The original execution made the first 2025 Alpaca request inside the restricted network, received a DNS failure, then succeeded with authorized network access. Nasdaq supplied a date-scoped December calendar. Its returned records did not establish every NYSE dividend. Published 2025 ex/pay terms crossing the boundary were separately corroborated. Merck declared the $0.85 distribution on November 18, 2025 with a January 8, 2026 payment, and the December 15 ex-date was cross-checked against date-specific historical listings. [Merck announcement](https://www.merck.com/news/merck-announces-first-quarter-2026-dividend/)

To reproduce the exact historical source vintage offline, reuse the archived ACTION_TERMS files and the December ex-date receipt, skipping live retrieval. Preserve the original G1-before-G2 boundary and check G1's daily digest. New retrievals can reflect provider revisions. The 2026 evaluation endpoint is fixed at the published March 31 frontier. The by-slot rolling/EWMA columns in the forecast Parquets are legacy strict-window diagnostics. Funding builds the actual 648-control finite-support estimates with the original estimate/history_window functions, a 40-of-60 minimum and shared neural eligibility.

For the original executed feature implementation see forecasts.py.executed. The public forecasts.py adds a timestamp type assertion and preserves the same timestamp value. Formatting of the research modules was checked for identical Python syntax trees before and after formatting. Static analysis uses the repository checker, the selected .venv and the Pylance distribution specified in the session report. The first combined pytest collection encountered a missing package initializer. After adding it, all 29 focused tests passed.

The score tables quote the same policy, sizing method and account-start convention across years. The original archive serializes M04 BASE as M04_F4-B. Published score tables also provide the canonical M04_F4-B_BASE policy ID. Daily money columns are decimal text. Fractions and ratios are unrounded in the CSVs. The period-specific stock tables with year suffixes store cumulative amounts; STOCK_ATTRIBUTION.csv and SECTOR_ATTRIBUTION.csv use within-period differences for continuous accounts.

The whole-repository type wrapper returned empty checker output. The recovery checked all 894 project-owned Python files in sorted batches of 100 under the same repository basic profile and Pylance stubs. All 32 errors matched inherited file/message pairs outside this run. The 12-file delivered-path check had zero errors/warnings. STATIC_QA.json preserves exact diagnostics. The separate session report records the machine-specific editor command.
