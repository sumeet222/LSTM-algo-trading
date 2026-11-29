# Codex Session Report

## 1. Session metadata

- Date/time: 2026-11-11T16:44:20.551232-05:00 (America/New_York).
- Contributor/session: Codex; HF20 new high-exposure two-strategy implementation.
- Requested: read both root design/prompt documents; implement, backtest eight matched books, test and diagnose under compact storage constraints.
- Branch: `feat/track-a-data-intake`.
- Starting/ending HEAD: `95e8e5a62b4a7e04c1f1fd69d00536adf5b73c8a`; no commits.
- Start: untracked owner root prompts, earlier explorer/Track3 code/artifacts/tests and three prior session reports. No tracked modifications.
- End: same prior work plus this new package/tests/high-exposure output namespace and this report, all uncommitted. No issue/PR.

## 2. Executive summary

Completed corrected run `he-20261111-r4`: **8/8** continuous $100k books, 1,005 XNYS
sessions each, both strategies and all four sizing arms. All 8,040 daily rows
reconcile; maximum currency residual 1.5681e-21 USD.
All 7,960 accepted allocation rows join exact original risk/forecast identities;
16,790 filled physical order summaries pass chronology and signed-ending-inventory
checks. The original 2,083 source hashes and mtimes are unchanged.

**Both deployment objectives fail.** MICRO mean RTH gross is about 9.0% versus 80%;
LONG 8.6–8.7% versus 90%, with only 91 invested sessions starting 2024-08-22. The
high-occupancy scientific question remains unresolved. The strict common source
gate admits only 196/2,003 MICRO and 3/998 LONG updates; no fills were invented to
meet targets. S2C trails EQUAL in both; it beats ROLLING in both and beats EWMA by
only $15.74 in MICRO, while trailing EWMA in LONG.

| Strategy | EQUAL net USD | ROLLING net USD | EWMA net USD | S2C net USD | S2C Sharpe / DD loss |
| --- | ---: | ---: | ---: | ---: | --- |
| MICRO-CROSS | -26,786.58 | -27,666.61 | -27,065.16 | -27,049.42 | -3.193 / 27.049% |
| LONG-HORIZON-CROSS | +12,634.70 | +10,410.35 | +11,865.93 | +11,033.23 | 0.603 / 3.866% |

Three earlier attempts are explicitly invalid: r1/r2 completed before correctness
problems were discovered; r3 was interrupted. Their evidence is preserved. They
are not eligible results or extra selected strategy variants. All economic-config
hashes are identical; no parameter/model selection followed P&L.

## 3. Research/protocol impact

This is the owner's explicitly authorized new Track2 branch, not a change to the
frozen final-three accounts or the core project protocol. New directions are
completed 60-minute leave-one-out residual continuation and prior completed
6-minus-1-month momentum. Fixed 50/50 side budgets, 100% intended gross, 15% name
cap, fixed review/flat schedules, ten-session minimum normal LONG tenure, original
risk references, controls and LSTM magnitudes. No learned forecast target, horizon,
feature set, universe, split, cost or hyperparameter changed. No original final-test
protocol was touched. New results remain repeatedly investigated exploratory
2021–2024 survivor-stock descriptions; no independent OOS/Stage6 claim.

## 4. Files created

- `src/lstm_data/trading/track2/high_exposure_v1/__init__.py`: additive package.
- `policy.py`: residual, momentum, buffered common basket, cap water-fill/bands.
- `io.py`: project paths, immutable source preflight/config and exclusive outputs.
- `book.py`: Decimal physical net inventory, cash, costs, claims/actions/OGN.
- `engine.py`: shared market stream, eight independent books, scheduled/forced actions.
- `cli.py`: preflight/smoke/run/report/verify entry points with root/run-ID options.
- `report.py`: compact-ledger metrics, financial/source/causal QA, six comparisons.
- `diagnostics.py`: source coverage, durations, bins, target deltas and real-prefix checks.
- `tests/track2_high_exposure_v1/test_contract.py`: 22 targeted tests.
- `trading/track2/high_exposure_v1/REUSE_MAP.md`, `IMPLEMENTATION_DECISIONS.md`,
  `README.md`, `RUN_COMMANDS.md`: sealed decisions, provenance, setup and actual workflow.
- `runs/he-20261111-r1` through `r4`: additive sealed sources, smoke evidence and
  attempt-specific outputs; only r4 is the eligible primary. Failure receipts are
  never deleted. Sparse progress every 100 sessions is not a minute journal.
- This mandatory session report.

## 5. Files modified

No preexisting tracked file, source archive, model prediction, frozen account,
experiment report, explorer or Track3 file was modified. Newly created files were
iterated during this task; correctness addenda and invalid attempts preserve that
history. Final FINDINGS links an editorial source-coverage interpretation, computed
from saved tables; it is not a new economic run.

## 6. Files deleted, renamed, or moved

None. No destructive Git/file operation, old-output overwrite or cleanup.

## 7. Critical functions, classes, variables, and config keys

- `residual60(opens, closes, valid, offset) -> ndarray`: exact completed intraday
  prefix, eight other peers, no overnight/gap splice or future rows.
- `momentum(history) -> ndarray`: all 126 prior session closes valid, `[-22]/[-126]`;
  original split-genesis signal basis only. No dividend-total-return price invented.
- `basket(scores, previous, session, minimum=0) -> dict`: stable universe-index ties,
  top/bottom K, rank buffer and ten-completed-session LONG commitment.
- `waterfill(q, budget=.5, cap=.15) -> ndarray`: finite positive q, exact side sum/cap;
  `discretionary` implements >20% AND strict $1k/$2k bands and replacement exceptions.
- `Book.trade(ticket, amount, raw, effective, session)`: physical signed inventory,
  source retail kernel or fixed micro costs; one cumulative minimum per order,
  exact cash/basis/price/action/cost bridge and side cost partition.
- `Engine.refresh`: direction before q, common retain/defer, daily retry of fixed
  initial weekly basket; no arm-specific source benefit. `run_all` streams once,
  advances completed daily history only after session accounting and writes compact
  aggregates. New information at origin+2, earliest raw open origin+3.
- `preflight(run)`/`verify_sources(run)`: 131,111 original eligible magnitudes exactly
  matched to saved tensor; all used source SHA-256 and mtimes sealed/checked.
- `build_report(run, expected_sessions=1005)`/`supplement(run)`: report-only, no trade
  feedback; endpoint labels restricted to endpoints through 2024.
- Config is identical across attempts: micro .002/share, 3+3bps; retail .005/share
  $1 cumulative minimum, 5+5bps original cent rounding; 2% ACT365 borrow; 10 wall-minute
  expiry; <=1% previously received volume; 150% short collateral; no H85/vintage cap.

## 8. Data/schema/provenance changes

No original schema/data change or copied raw corpus. Original C-A FT16/CLOCK/C3,
F21–F24 prediction partitions and original causal b/floor/rolling/EWMA tensor are
read-only. The full relative-path source inventory is r4/SOURCE_MANIFEST.json.
RawMarket supplies observed raw-share 2020 warmup plus 2021–2024 prices and original
executed gap supplement. Original action provenance and signed OGN contract reused.
No 2025 stock price or post-2024 endpoint value used; future calendar metadata is
not a price source. UTC epoch minutes identify events; ET slots use NY DST.

New grain: one shared daily account panel; accepted stock/arm/origin allocation;
common opportunity; physical order summary; daily stock accounting contribution.
Decimal-exact account/cost source strings retained; floats only for descriptive
metrics/attribution. No per-minute account or all-price journal. Empty source-held
smoke tables remain genuinely empty. Missing time-of-day P&L, rejected notional and
intraday spell minutes are explicitly NOT_IDENTIFIABLE_FROM_SAVED_FIELDS.

## 9. Dependency/environment changes

None added, removed or upgraded. Existing repository .venv; numpy/pandas/pyarrow,
pytest, original exchange calendar/accounting packages. Exact installed versions,
Python, platform and final free disk are in ENVIRONMENT.json. No new services,
secrets, paid feed, browser/UI, torch/model load or network market-data acquisition.

## 10. Commands and tests run

- Required initial Git inspection and `git fetch --all --prune`: success after
  sandbox-reviewed network escalation. Upstream 0 ahead / 0 behind; dirty work
  preserved, no pull/rebase/reset/stash/commit/push.
- Both root design/prompt documents read in full; relevant recent session reports,
  original source kernels, financial fixtures, data hashes and manifests inspected.
- `.venv/bin/python -m pytest -q tests/track2_high_exposure_v1`: **22 passed**;
  final receipt TARGETED_TESTS.txt, 4.45 seconds.
- `.venv/bin/python -m lstm_data.trading.track2.high_exposure_v1.cli preflight --run-id he-20261111-r4`: PASS original source/model gate.
- `... cli smoke --run-id he-20261111-r4`: PASS, four five-session yearly fixtures,
  32 account/fold cases, 25.370 seconds. Extended verify checks
  all four. Nov2022–24 fixtures were unfunded; separate first-source-accepted morning
  fixtures pass with 120/452/202 filled order summaries, selected without P&L.
- `... cli run --run-id he-20261111-r4`: COMPLETE 8/8, 351.374
  seconds for engine, peak RSS 501.809 MB.
- `... cli report --run-id he-20261111-r4`: PASS full results and six paired comparisons.
- `... cli verify --run-id he-20261111-r4`: PASS all daily/side bridges, same calendar,
  exact q/magnitude/ref/floor joins, order-summary chronology, signed terminal
  inventory from fills/splits, water-fill and 2,083 unchanged original hashes.
- Final five-session 2021 replay: see DETERMINISM_QA.json, byte-identical compact
  ledgers/events, excluding timing receipt. Forecast-bin float residual
  1.30967e-10 USD < 1e-5.
- Real-prefix QA: ten accepted weekly stock scores at 2024-08-26 exactly match
  independent prior-close reconstruction; single accepted scored weekly review.
- Exact static command:
  `.venv/bin/python scripts/check_python_types.py --pylance-dist /Users/pradeepgupta/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist`
  Full **810 files, 32 inherited errors, zero warnings**: global HOLD. Errors match
  prior explorer receipt exactly by path/range/message. Current owned basic check
  **9 files, zero errors/warnings**, using .venv and same installed Pylance stubs.
  No ignores/severity reductions/exclusions. Final receipts copied into r4.
- VS Code: select repository `.venv/bin/python`, installed Pylance basic; restart
  language server/refresh Problems. Editor refresh itself requires human confirmation.
- `git diff --check`, status and targeted new-file review: no tracked whitespace
  errors or changes; original work untouched. See handoff checks for new-file audit.

Initial report fixtures caught undefined flat Sharpe/empty-fold schema handling.
An early smoke invoked before preflight finished failed missing-manifest and was
retried after completion. Financial attempt r1/r2 invalidity and r3 interruption
are not hidden: initial daily retry, completed-history advancement and side-cost
partition were repaired with regression tests. No economic parameter changed.
Arrow CPU capability sysctl warnings are sandbox/environment diagnostics; reads,
financial tests, reports and QA still completed successfully.

## 11. Experiment/results summary

Final eligible run: `he-20261111-r4`, economic config HIGH_EXPOSURE_1, no seed/model
fit/search, survivor20, 2021–2024 continuous books. No independent confirmation.
S2C net deltas versus EQUAL/ROLLING/EWMA: MICRO −$262.84/+$617.19/+$15.74;
LONG −$1,601.47/+$622.89/−$832.69. All six absolute comparator metrics and worsened
risk/tail/cost measures remain in S2C_VS_CONTROLS_6_PAIRS.csv. Mechanical favorable
single-risk labels are not robust/statistical dominance. Gross matched within
0.08 percentage points, but absolute gross is far below intended occupancy.
LONG S2C profit depends heavily on TSLA/MS: $11,224.03 combined; arithmetic own-top-two
omission gives −$190.80, not a funded counterfactual. MICRO's tiny EWMA advantage is
cost savings despite worse raw-price contribution. All actual year-end LONG positions
remain marked/open; no 2025 synthetic exit. Stress tables are unchanged-path,
NONEXECUTABLE arithmetic sensitivity, not newly funded variants.

## 12. Reproduction instructions

Use repository setup/.venv and supply local immutable sources at manifest-relative
paths. See high_exposure_v1/README.md and RUN_COMMANDS.md for exact six-command route
with a **new run ID**, never overwrite r4. Core reports recalculate from compact
saved tables, without source-feature reconstruction/backtest. Source label reads
are report-only. Supplementary editorial interpretation and case selection criteria
are documented separately; no data download is performed.

## 13. Git / collaboration status

Existing named branch and HEAD unchanged; 0 ahead / 0 behind after fetch. No commits,
merge, rebase, stash, remote write or PR. All new work uncommitted; unrelated earlier
untracked explorer/Track3/owner prompt work preserved. Stage only reviewed new package,
its tests, compact high-exposure docs/results and this session report if owner elects
to commit. Do not `git add .` or stage raw vendor data. No current tracked conflict;
new high-exposure namespace is the merge-sensitive component. Before a future push,
fetch and review branch state again; no force action.

## 14. Known issues, risks, and limitations

- Both exposure targets **SHORTFALL**: this does not answer the intended approximately
  fully funded long/short allocation question. Common strict source completeness is
  the dominant limitation, not an excuse to invent forecasts or change direction.
- LONG funded only Aug–Dec2024, with three accepted refreshes and ten ending open
  spells. No claim of four invested years or broad daily LSTM resizing evidence.
- Fully deferred November smoke folds were supplemented explicitly; not mislabeled
  as funded action tests. Separate signed action/OGN and causal synthetic fixtures.
- 275 stale held-mark minutes per LONG arm; 10,374 missing stock-minute source cells
  over sample retained. No market-bar filling or future-price liquidation.
- Conditional shorts/margin, fixed-print costs, retrospective action receipts;
  no NBBO/locate certification or independent Stage6 audit.
- Exact clock-slot P&L, rejected intended notional and intraday spell minutes absent
  from compact grain. Prefix20th quantile absent. Descriptive cash-after-ordinary-
  short-collateral field is not total buying power after all signed claims.
- Repository static gate remains HOLD for 32 inherited errors; owned new files zero.
  Human editor Problems refresh pending. No promised global zero-error project.
- Failed attempts consume storage but are intentionally retained; none feeds final
  conclusions. Storage measured across all attempts, not just the winning run.

## 15. Decisions requiring human or teammate review

No permission or research change is pending for this task's completed authorized
run. Owner should review sparse common coverage before treating it as the intended
high-occupancy experiment. Any altered missingness/initial-basket/control rule or
new interval would require a separately predeclared experiment, not a retrospective
fix to improve these results. Original protocol/32 inherited static diagnostics
must not be silently edited by the next session. Editor refresh remains human-only.

## 16. Next recommended steps

Read FINDINGS_AND_VERDICT plus SCIENTIFIC_INTERPRETATION and the six-pair table;
review/commit only this additive work if desired. Preserve failed attempts and
source hashes. Do not claim superiority, prospective OOS, certified execution or
occupancy success. Future research should be owner-specified and address source
coverage/prospective validation before another large empirical run.

## 17. Artifact inventory

All artifacts currently local/uncommitted:

- Final r4 RESULTS_8_ARMS.csv, S2C_VS_CONTROLS_6_PAIRS.csv, YEARLY_METRICS.csv.
- EXPOSURE_AND_TURNOVER.csv, COST_AND_PNL_ATTRIBUTION.csv,
  MISSINGNESS_AND_FAILURES.csv, COMMON_GATE_BY_YEAR_AND_SLOT.csv.
- DAILY_NAV_EXPOSURE.parquet (8,040 rows), OPPORTUNITY_AND_ALLOCATION.parquet
  (7,960 rows), COMMON_OPPORTUNITIES.parquet, PHYSICAL_ORDER_SUMMARIES.parquet
  (16,821 orders), DAILY_STOCK_ATTRIBUTION.parquet. No full market corpus copied.
- LULL_STATE_DIAGNOSTICS.csv, LULL_PAIRED_INCREMENTAL_PNL.csv,
  PAIRED_WEIGHT_DIFFERENCES.parquet, PAIRED_WEIGHT_SUMMARY.csv,
  ALLOCATION_ATTRIBUTION.csv, CONCENTRATION.csv, HOLDING_SURVIVAL.csv,
  UNCHANGED_PATH_SENSITIVITIES.csv and nonexecuted exposure normalizers.
- Ending inventory/claims, bounded execution samples, source/run/code/financial/
  static/smoke/real-prefix/determinism receipts and sparse progress checkpoints.
- README, RUN_COMMANDS, sealed REUSE_MAP/IMPLEMENTATION_DECISIONS, final
  FINDINGS_AND_VERDICT, SCIENTIFIC_INTERPRETATION, DIAGNOSTIC_LIMITATIONS and
  PERFORMANCE_BUDGET. Budget counts all new failed-attempt evidence too.
- Preserved invalid r1/r2 and interrupted r3, plus their failure receipts; optional
  early/final report fixtures remain fixtures, not additional eligible strategies.
- No model checkpoints, new plot/UI, PDFs, screenshots or external service artifacts.
