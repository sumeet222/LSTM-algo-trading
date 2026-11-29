# Codex Session Report

## 1. Session metadata

- Date/time: 2026-11-11T22:14:11.348743-05:00
- Contributor/session: Codex, single autonomous Stage B implementation and execution.
- Task: repair causal source eligibility and establish two new60%-gross portfolios, all four sizing arms; no20-strategy screen.
- Branch: feat/track-a-data-intake.
- Starting/ending commit:95e8e5a62b4a7e04c1f1fd69d00536adf5b73c8a (no commits).
- Starting tree: substantial untracked owner prompts, explorer, Track3, r1–r4 and Stage A code/artifacts/reports; preserved.
- Ending tree: same prior work plus additive Stage B package/tests/artifacts and this report. No tracked changes.
- Issue/PR: none.

## 2. Executive summary

Implemented and executed8/8 independent continuous100k books for1,005 XNYS sessions. Single full economic pass385.207s;45 tests and five five-session/eight-book smoke folds pass. All8,040 daily Decimal bridges pass, max3.616e-21USD; ending inventory from all normal fills/splits and exact original forecast/control joins verified.2,810 original hashes and mtimes unchanged. MICRO source admissions196→1,900 of2,003, LONG3→901 of998. First actual funding2021-01-04 all arms. LONG mean gross57.93–58.34%/100% sessions clears goals; MICRO43.79–43.82% misses45%; source-window nominal ceiling45.332%. Screen HOLD. All eight net results negative; S2-C comparison mixed for MICRO and worse net than all LONG controls. No parameter tuning or extra economic variants.

## 3. Research/protocol impact

Authorized new strategy versions MICRO-CROSS-60/LONG-HORIZON-CROSS-60. Changed control missingness to explicitly versioned finite40-of-latest60 with elapsed-slot EWMA and immutable b/floor/model q; common eligible pool before5+5 ranking; weekly LONG startup refresh; v3 clocks/funding/caps/bands. Underlying residual/momentum formulas, universe, folds, model target/weights, borrow/actions/cost contracts unchanged. Availability conditioning changes directional membership and must not be presented as an r4 economic replication. No training/inference, external price download, future market prices, direction/parameter search or20-strategy execution. Repeated-look fixed-survivor caveats retained. Track A P2 register read/hash-verified16 entries; no status or scientific activation changed.

## 4. Files created

- src/lstm_data/trading/track2/stage_b_60pct_source_repair_v1/__init__.py
- src/lstm_data/trading/track2/stage_b_60pct_source_repair_v1/engine.py
- src/lstm_data/trading/track2/stage_b_60pct_source_repair_v1/inputs.py
- src/lstm_data/trading/track2/stage_b_60pct_source_repair_v1/cli.py
- src/lstm_data/trading/track2/stage_b_60pct_source_repair_v1/common.py
- src/lstm_data/trading/track2/stage_b_60pct_source_repair_v1/report.py
- tests/stage_b_60pct_source_repair_v1/test_stage_b.py

- `trading/track2/stage_b_60pct_source_repair_v1/sb60-20261111-r1/`: all new JSON/CSV/Parquet/gzip/Markdown artifacts, full inventory in FINAL_HANDOFF_MANIFEST.json. Core results, daily NAV/exposure, opportunities, allocation q/targets, all normal physical orders, attribution, compact bounded examples, original-source seal, control/source derivative, smoke/QA, commands and interpretations.
- This session report.
- Important generated archive:61,380 physical holding spells, exact lossless gzip with decompressed SHA receipt; no copied minute corpus.

## 5. Files modified

No preexisting repository-owned source/config/report/data file modified. During this session only the newly owned Stage B package/tests/reports were revised. Reporting helpers were extended after economic execution for source-window bounds, funded sizing coverage, band/fill explanations and lossless output packing. Engine/inputs/common remain byte-identical to B1-tested/B2-launched versions. EXECUTED_CODE versus FINAL_HANDOFF_MANIFEST distinguish economic code from later report-only changes.

## 6. Files deleted, renamed, or moved

No original/source/archival file deleted. Only this run's known generated10,611,506-byte HOLDING_DURATIONS.json was losslessly packed to220,739-byte HOLDING_DURATIONS.json.gz after verified byte parity; its original SHA and row count are recorded. No unknown local work cleaned.

## 7. Critical functions, classes, variables, and config keys

- `inputs.estimate(sample, minimum=40, decay=.94)`: finite support median/elapsed-slot RMS, mass/ESS/count/gap indices; dense matches original to4.17e-17. Does not expand history or impute.
- `inputs.history_window(origins, available, slots, slot, decision)`: unique sorted exact same-clock latest60, strictly available before decision; duplicates/order/future rejected.
- `Inputs(run)`: original S2-C/b/floor retained; local classical derivative substituted only.
- `engine.rank_order/choose`: common-mask score rank, alphabetical ties,5/side,10-session tenure/three-rank LONG buffer.
- `Engine.refresh`: weekly refresh precedes missingness return; common signal/source/market pool; matched signed membership, q-positive within-side water filling .30/.09; deficient pool retains book or stays flat.
- `Engine.fit_flags/execute/refresh_retry_capacity`: original cash/action kernel plus60%/side/name limits; known prior-volume child decision before raw-open execution; expiry/partial fills retained.
- `Engine.run_all`: shared market timeline8 books; received/stale/unknown mark denominators, fresh240-minute forecast-covered gross/time, compact all-order accounting.
- `report.verify`: all daily bridges, eight calendars, target allocations, exact keys, ending inventory and bounded child timestamps; no new trading.
- `report.source_window_bounds/funded_sizing_audit/pack_holdings`: post-run source-only time bounds, actual fill/held sizing separation and exact gzip parity. No performance feedback.
- Config: SEALED_CONFIG.json; policies/gross=.6/side=.3/cap=.09/min_valid40/window60/lambda.94/orderexpiry10/participation.01; original model q clip.5–1.5. Native special-action5+5 costs preserved.

## 8. Data/schema/provenance changes

All existing sources immutable. Original source seal2,810 files, model131,111 original archive rows and original per-key issue/fold identities. New typed compact derivative shares20-stock/two-clock arrays;40,060 coverage rows, primary only original finite matured movements.898 reconstructed missing endpoints are candidates with PIT_HOLD,0 promoted. Original canonical/supplement bar identity does not prove historical delivery/revision timing. UTC ledger minutes and ET/DST clocks explicit; no price interpolation.8,040 full-calendar daily rows;125,096 normal order summaries;112,040 allocation rows. LONG3 unknown special minutes per arm and3,064 stale held-mark minutes flagged; MICRO0. No2025 market-price read or fabricated year-end liquidation. Open claims/inventory remain signed and censored.

## 9. Dependency/environment changes

None. Existing .venv Python/pandas/numpy/pyarrow/pytest/exchange_calendars reused; exact versions in ENVIRONMENT.json. STAGE_B_TEST_INPUTS_RUN optionally points tests to a fresh prepared run; default current project-relative namespace. No hosted service/database/model package installation.

## 10. Commands and tests run

See `trading/track2/stage_b_60pct_source_repair_v1/sb60-20261111-r1/RUN_COMMANDS.md` for exact preflight/prepare/pytest/smoke/run/report/verify commands.45 tests pass (23new+22old; final4.22s). Five isolated smoke folds across2021/actions,2022/23/24 and early closes pass, including newly eligible events. B0 preparation12.669s; B2 economic execution385.207s. Full-ledger report and independent verification PASS. Hash+mtime verification repeated before/after all sources.

Exact final static command:
`.venv/bin/python scripts/check_python_types.py --pylance-dist /Users/pradeepgupta/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist`

Final basic profile: 820 files,32 inherited errors,0 Stage B errors across7 owned Python files. Baseline32 unchanged. STATIC_CHECK_RECEIPT lists exact diagnostics. GLOBAL RELEASE/EDITOR GATE HOLD; no suppression or weakening. Select .venv/bin/python in VS Code, retain Pylance basic, Restart Language Server, refresh Problems across owned Python; human-confirm final editor view (not claimed automated). Git diff --check passes, no tracked diff; source files read-only. PyArrow sandbox CPU sysctl notices are nonfatal.

## 11. Experiment/results summary

Experiment:sb60-20261111-r1; configSTAGE_B_60_SOURCE_REPAIR_1; two policies×four arms,2021–2024,20survivors; frozen original C-A FT16/CLOCK/C3 positive magnitude. No models/seeds trained, no new OOS confirmation. Eight exact nets, annual panels, risk/cost/exposure metrics, all six paired deltas and negative findings are in RESULTS_8_BOOKS / PAIRWISE_S2C_VS_CONTROLS. All accounts negative net. MICRO S2-C−63,777.09 versus EQUAL−64,020.72 / ROLLING−64,319.15 / EWMA−63,606.58. LONG S2-C−9,645.04 versus EQUAL−6,369.61 / ROLLING−6,109.01 / EWMA−5,765.74. Costs and actual funded paths differ; no arithmetic sensitivity is presented as another funded book.

## 12. Reproduction instructions

Use documented existing .venv and immutable sources matching SOURCE_MANIFEST, then README preflight/prepare/tests/smoke/run/report/verify with a NEW unique ID. Set STAGE_B_TEST_INPUTS_RUN for nondefault ID. Shared old source packages are currently untracked and must accompany the source handoff/PR; source archives require documented local availability. Never overwrite archived ID. Expected1005sessions/book, eight independent100k starts, no annual resets. Existing results remain authoritative, no need to rerun merely to inspect.

## 13. Git / collaboration status

Branchfeat/track-a-data-intake, starting/ending SHAunchanged. Remote fetched successfully after reviewed sandbox escalation to write FETCH_HEAD; HEAD/upstream0ahead0behind. No commits/push/PR/merge/rebase. Prior untracked work untouched. Only new Stage B namespace/tests/report belong to this task; do not git add all and accidentally mix owner/Track3/explorer/StageA work. Review/stage new code/tests/session report and small metadata intentionally; avoid blindly committing derived caches/raw sources. Keep old required untracked packages safe for reproducibility.

## 14. Known issues, risks, and limitations

MICRO occupancy below45% → broad screen HOLD. Actual received-mark gross31.4–31.7% fresh-horizon coverage for LONG differs from57.9–58.3% total; median physical LONG spells49–53sessions, not a4h risk forecast. Supplement vintage PIT_HOLD, no authentic missing-model backfill. No certified NBBO/provider receipts/locates; hypothetical conditional shorts and original150% collateral/costs; signed retrospective corporate actions. Stale/unknown minutes explicit.32 unrelated global static errors remain; no failing Stage B financial/test gate. Per-minute fully causal shortfall attribution/locate capacity is UNOBSERVABLE, not inferred from generic reason labels. Fixed-path1.5×frictions/top-name omissions are NONEXECUTABLE descriptors. Original Stage A root prompt missing but generated Stage A evidence present. No independent Stage6 audit.

## 15. Decisions requiring human or teammate review

No approval is needed to inspect delivered results. Any future forecast/source extension, gate/clock/cost/risk policy change or20-strategy screen requires separately authorized work and new IDs. Do not silently promote898 endpoint candidates or claim Track A/P2 scientific gate closure. Preserve the source-conditioned comparison and all negative findings. Editor Problems refresh remains human-confirmed.

## 16. Next recommended steps

Keep screen HOLD. Review precise source/key failures and model-coverage clock bound; actual missing exact keys, not latency, now dominate source capacity. Inspect cap/integer/headroom/minimum-ticket cost traces without relaxing policy to force occupancy. Establish authentic historical source-vintage evidence before any further derived-input promotion. If future changes are authorized, new source/causality/cash tests precede a uniquely named execution; never optimize against these returns.

## 17. Artifact inventory

- Code/tests/session report: new untracked reviewable work.
- Config/source seal/environment/B0/SMOKE/RUN/QA/FINAL_VERIFY/STATIC_CHECK/final manifest: compact local audit evidence, untracked.
- DAILY_NAV_EXPOSURE, PHYSICAL_ORDER_SUMMARIES, OPPORTUNITY_AND_ALLOCATION, DAILY_STOCK_ATTRIBUTION, COMMON_OPPORTUNITIES: compressed local derived ledgers; no raw archive copies.
- Repaired-input provenance/control derivative, coverage, source waterfall, mask/failure/fill funnels, funded sizing coverage, physical difference explanations and bounded examples: local diagnostic evidence.
- RESULTS_8_BOOKS, six paired and annual deltas, cost/action/kind attribution, bins/concentration/sensitivities, source clock bounds, decision matrix, README/method/QA/recommendations/commands/budget: local human-readable handoff.
- HOLDING_DURATIONS.json.gz: exact compressed61,380 physical spells,220,739bytes; archive receipt records original byte SHA.
- No new model checkpoints, price corpus, figures/screenshots, dashboard or cloud service.

Final tracked diff: `none`. Complete working-tree inventory at handoff:

```text
## feat/track-a-data-intake...origin/feat/track-a-data-intake
?? HF20_High_Exposure_LongShort_Micro_and_Multiday_Strategy_Design_v1_2026-11-11.md
?? HF20_Track2_High_Exposure_Two_Strategies_Fast_Implementation_and_Diagnostics_Codex_Prompt_2026-11-11.md
?? HF20_Track2_Twenty_LongShort_Strategy_Design_60pct_Lull_Focused_v3_2026-11-11.md
?? reports/codex_sessions/2026-11-11_141500_hf20_final3_visual_explorer.md
?? reports/codex_sessions/2026-11-11_144927_final3_chart_navigation_repair.md
?? reports/codex_sessions/2026-11-11_164420_hf20_high_exposure_eight_books.md
?? reports/codex_sessions/2026-11-11_174752_stage_a_exposure_diagnosis_no_backtest.md
?? reports/codex_sessions/2026-11-11_track3_s2c_free_options_pilot.md
?? src/lstm_data/trading/track2/high_exposure_v1/
?? src/lstm_data/trading/track2/stage_a_exposure_details.py
?? src/lstm_data/trading/track2/stage_a_exposure_diagnostics.py
?? src/lstm_data/trading/track2/stage_b_60pct_source_repair_v1/
?? src/lstm_data/trading/track3/
?? tests/stage_a_exposure_diagnostics/
?? tests/stage_b_60pct_source_repair_v1/
?? tests/track2_high_exposure_v1/
?? tests/track3_options_pilot_v1/
?? trading/track2/high_exposure_v1/
?? trading/track2/stage_a_exposure_diagnostics/
?? trading/track2/stage_b_60pct_source_repair_v1/
?? trading/track3/
?? visualization/
```

## Final optional-diagnostic qualification and Git check

Per-bin NET attribution HOLD: the inherited engine defers borrow accrual until flush, and updates the active forecast bin before a sizing-review flush. Total borrow/account NAV reconciles exactly, but some prior-interval borrow is booked to the new bin. Therefore FORECAST_BIN_PNL / LULL_PAIRED_DIFFERENCES and the actual_marked_hold_PnL_last_accepted_bin field are accounting buckets, not exact causal per-bin net results. Their totals bridge, but strict bin attribution is unsupported. Q/weight distributions, original calibrated forecasts and genuine post-hoc endpoint magnitudes remain valid. No per-bin net improvement claim is made. A future separately versioned instrumentation change must flush borrow under the old bin before switching; it is not implemented through another economic run here. Full-account P&L, six paired results, source/occupancy judgments and all original files are unchanged.

Final git status confirms this session report is untracked alongside the new Stage B package/tests/output namespace; no tracked or prior frozen files changed.

## Optional Git integration guidance (not executed)

First review/preserve the prior untracked high_exposure_v1/Stage A packages this new code imports, and coordinate their separate integration with the teammate. The following stages only this task's owned code/tests/session report, not any unknown prior work or generated price/cache corpus:

```sh
git switch -c feat/hf20-stage-b-60pct
git add src/lstm_data/trading/track2/stage_b_60pct_source_repair_v1 tests/stage_b_60pct_source_repair_v1
git add reports/codex_sessions/2026-11-11_221411_stage_b_60pct_source_repair_eight_books.md
git diff --cached --stat
git diff --cached --check
# After reviewing required precursor packages and intentionally selected compact result/config metadata:
git commit -m "Add causal HF20 Stage B 60pct matched experiment"
git push -u origin HEAD
```

Open a PR; retain immutable local data via the source manifest. Do not stage all untracked repository work, blindly add21MB of generated cache, force push or merge over another session's changes. No commit/push/branch switch above was executed in this session.

Final reporting-status patch compiled and passed full-project installed-Pylance basic check:820 files/32 inherited errors/0 Stage B errors,129.966s; final pytest45 passed in5.47s. DELIVERY_STATIC_CHECK_RECEIPT binds these diagnostics to current code. Economic common/inputs/engine remain identical to B1-tested versions; no additional backtest. Per-bin NET attribution is explicitly HOLD; full-account pairs remain valid.
