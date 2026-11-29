# HF20 Stage B: two new 60%-gross matched portfolios

This additive namespace contains exactly MICRO-CROSS-60 and LONG-HORIZON-CROSS-60, each EQUAL / ROLLING_RISK / EWMA_RISK / S2C_RISK. Old r4 and Stage A are immutable evidence. Read SOURCE_REPAIR_METHOD_AND_DIFF.md and SEALED_CONFIG.json before interpreting results. Dependencies are unchanged; use the repository .venv.

From the repository root, the reproducible sequence is:

```sh
.venv/bin/python -m lstm_data.trading.track2.stage_b_60pct_source_repair_v1.cli preflight --run-id NEW_UNIQUE_ID
.venv/bin/python -m lstm_data.trading.track2.stage_b_60pct_source_repair_v1.cli prepare --run-id NEW_UNIQUE_ID
STAGE_B_TEST_INPUTS_RUN=trading/track2/stage_b_60pct_source_repair_v1/NEW_UNIQUE_ID .venv/bin/python -m pytest -q tests/stage_b_60pct_source_repair_v1 tests/track2_high_exposure_v1
.venv/bin/python -m lstm_data.trading.track2.stage_b_60pct_source_repair_v1.cli smoke --run-id NEW_UNIQUE_ID
.venv/bin/python -m lstm_data.trading.track2.stage_b_60pct_source_repair_v1.cli run --run-id NEW_UNIQUE_ID
.venv/bin/python -m lstm_data.trading.track2.stage_b_60pct_source_repair_v1.cli report --run-id NEW_UNIQUE_ID
.venv/bin/python -m lstm_data.trading.track2.stage_b_60pct_source_repair_v1.cli verify --run-id NEW_UNIQUE_ID
```

The current run ID is sb60-20261111-r1. Existing output is append-only; do not rerun prepare/run into it. Required immutable local sources are listed by project-relative path and SHA-256 in SOURCE_MANIFEST.json. No source archive copy, neural inference, model fitting, external data feed or 20-strategy screen is involved.

B0_RECEIPT is source capacity only. SMOKE_RECEIPT is isolated causal/accounting fixtures, not continuous economic results. RESULTS_8_BOOKS / DAILY_NAV_EXPOSURE and FINAL_VERIFY describe the single continuous execution once generated. Calendar-level NAV remains authoritative; do not infer realized portfolio performance from source-admitted counts, target allocations, forecast endpoints or the cost sensitivities. Any fixed-path stress or top-name omission is NONEXECUTED and cannot establish its own feasible funded path.

The repeated-look F21–F24 survivor sample, conditional shorts, raw-print cost proxies, retrospective action handling and absence of independent Stage 6 audit apply to all reported results. Supplement endpoint candidates without historical availability proof remain withheld. LULL_BIN20_UNAVAILABLE: no ex-post favorable 20th percentile is manufactured.

Completed: eight continuous books,385.207s economic pass. See STAGE_B_EXPOSURE_FEASIBILITY_AND_FIX_RECOMMENDATIONS.md for the verified decision and all limitations. Financial QA PASS; MICRO exposure below45%, LONG above54% and100% nonzero sessions;20-strategy screen HOLD. Holding spell rows are losslessly compressed in HOLDING_DURATIONS.json.gz, with exact decompressed SHA in HOLDING_ARCHIVE_RECEIPT.json; no full-minute archive was copied.


Per-bin NET attribution HOLD: the inherited engine defers borrow accrual until flush, and updates the active forecast bin before a sizing-review flush. Total borrow/account NAV reconciles exactly, but some prior-interval borrow is booked to the new bin. Therefore FORECAST_BIN_PNL / LULL_PAIRED_DIFFERENCES and the actual_marked_hold_PnL_last_accepted_bin field are accounting buckets, not exact causal per-bin net results. Their totals bridge, but strict bin attribution is unsupported. Q/weight distributions, original calibrated forecasts and genuine post-hoc endpoint magnitudes remain valid. No per-bin net improvement claim is made. A future separately versioned instrumentation change must flush borrow under the old bin before switching; it is not implemented through another economic run here. Full-account P&L, six paired results, source/occupancy judgments and all original files are unchanged.
