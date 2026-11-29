# Executed Stage B validation

Financial full-history QA: **PASS**, eight books ×1,005 sessions. All2,810 sealed originals unchanged.

45 tests passed. Each smoke fold has eight independently reconciled five-session books:
- early2021: ['2021-01-04', '2021-01-05', '2021-01-06', '2021-01-07', '2021-01-08']; PASS; 2.712s; 784 physical order summaries.
- action2021: ['2021-06-01', '2021-06-02', '2021-06-03', '2021-06-04', '2021-06-07']; PASS; 2.817s; 686 physical order summaries.
- mid2022: ['2022-11-18', '2022-11-21', '2022-11-22', '2022-11-23', '2022-11-25']; PASS; 3.903s; 733 physical order summaries.
- mid2023: ['2023-11-17', '2023-11-20', '2023-11-21', '2023-11-22', '2023-11-24']; PASS; 5.082s; 638 physical order summaries.
- late2024: ['2024-11-22', '2024-11-25', '2024-11-26', '2024-11-27', '2024-11-29']; PASS; 6.189s; 80 physical order summaries.

Focused fixtures cover0/39/40/59/60 valid observations; leading/middle/trailing gaps; elapsed-slot EWMA; dense legacy parity; exact source slot/keys and future exclusion; b/floor/q clipping; ties and9/10 names; side30/30/cap9; young-member protection; unfunded weekly refresh; cash/collateral; partial/zero-volume child receipt and expiry; original retail minimum/rounding; split, dividend-in-lieu, borrow and Decimal bridges; DST and XNYS early close. Both original22 tests and new23 tests pass. Source-driven smoke dates are fixed before economic results; no profit-based date selection.

All8,040 daily account and side bridges: maximum residual 3.616e-21USD. Forecast-bin accounting residual 1.164e-09USD. All normal order chronology and ending share counts reconcile; all accepted allocation q matches the exact derivative and original model q. 112,040 allocation rows share signed membership across four arms; 30/30 targets and9% name caps pass. Observed mark drift and compulsory trims remain reported, not deleted.

Coverage caveats:3 unmeasurable OGN minutes per LONG arm are excluded only from measurable-minute exposure denominator and retained in the full calendar;3,064 stale held-mark minutes per LONG arm remain flagged and included as received/stale marks. MICRO has0 unmeasurable/stale held minutes. Actual received-mark denominator390,690 MICRO /390,687 LONG per book. There is no fresh-quote interpolation.

Financial/casual tests PASS; occupancy LONG PASS, MICRO EXPOSURE_NOT_ACHIEVED; matched sizing descriptive valid; broad high-utilization claim and20-strategy screen HOLD. All six paired comparisons, unfavorable results and annual panels are retained. No statistical-superiority or Stage6 claim.

Static check: installed Pylance basic profile; Stage B-owned7 Python files0 errors; full repository32 inherited errors in13 unrelated paths. Full release/editor gate HOLD. In VS Code select repository .venv/bin/python, Python Analysis basic and installed Pylance2026.4.1; run Restart Language Server, refresh Problems across project-owned Python and human-confirm the editor result. No exclusions, reduced severity, Any escape hatches or ignore directives were added. Exact commands and diagnostic receipts are in RUN_COMMANDS and STATIC_CHECK_RECEIPT.

PyArrow emits sandbox sysctl CPU-cache capability notices; computations completed normally. No dependency changes. Historical source timing, locates and action vintage remain conditional and are not independently certified. The Track A P2 bound register was read and hash-verified (16 entries); no register status or Track A activation was changed.


Per-bin NET attribution HOLD: the inherited engine defers borrow accrual until flush, and updates the active forecast bin before a sizing-review flush. Total borrow/account NAV reconciles exactly, but some prior-interval borrow is booked to the new bin. Therefore FORECAST_BIN_PNL / LULL_PAIRED_DIFFERENCES and the actual_marked_hold_PnL_last_accepted_bin field are accounting buckets, not exact causal per-bin net results. Their totals bridge, but strict bin attribution is unsupported. Q/weight distributions, original calibrated forecasts and genuine post-hoc endpoint magnitudes remain valid. No per-bin net improvement claim is made. A future separately versioned instrumentation change must flush borrow under the old bin before switching; it is not implemented through another economic run here. Full-account P&L, six paired results, source/occupancy judgments and all original files are unchanged.
