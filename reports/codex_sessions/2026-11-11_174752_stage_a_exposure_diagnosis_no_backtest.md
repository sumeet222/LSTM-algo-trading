# Codex Session Report

## 1. Session metadata

- Date/time: 2026-11-11T17:47:52.618959-05:00, America/New_York.
- Task: Stage A empirical exposure diagnosis and causal Stage B specification; NO backtest.
- Branch: feat/track-a-data-intake. Starting/ending HEAD:95e8e5a62b4a7e04c1f1fd69d00536adf5b73c8a.
- Start dirty tree: untracked owner design documents, prior explorer/Track3/new high-exposure code, their artifacts/tests and earlier session reports. Preserved.
- End: same original work plus two additive diagnostic source modules, dedicated tests, new diagnostic namespace and this report. No commit/PR/push.

## 2. Executive summary

Closing status **PARTIAL_SOURCE_GAPS**: main root cause is measured and exact; actual
provider arrival times, unlogged rejected-event funding states, detailed original
model-feature invalidity causes and global source-cache repair recovery remain
unresolved. Final diagnosis: `trading/track2/stage_a_exposure_diagnostics/sa-20261111-r3`.
This is distinct from economic `he-20261111-r3` (invalid); authoritative economic
run remains immutable `he-20261111-r4`.

Reproduced all3001 decision identities: MICRO196/2003 accepted, LONG3/998. Required
classical scales missing on1799 MICRO and995 LONG events; missing S2C alone blocks
only7/0. Waiting5/15/30min adds0 unchanged-source admissions. All40060 distinct
expected prediction archive keys exist. LONG waits for AVGO's cached window to
become60/60 on2024-08-22; launch candidate age914 sessions.10/16 missing historical
endpoint pairs in bounded AVGO examples are now complete via r4's existing gap
supplement, which the old classical source cache did not consume;6 remain absent.
No portfolio, new orders, funded counterfactual, performance table, inference,
training, optimizer or20-strategy/80-account screen ran.

## 3. Research/protocol impact

None to frozen strategies/accounts/models, original source data,20-strategy
program, costs, target, horizons, universe or scientific gates. Stage A computes
source predicates and original signal formulas only. P1–P5 and the one source
bundle are explicitly NONEXECUTED_SOURCE_FEASIBILITY. Changed eligibility or
classical recipes would be a new Stage B version, not repaired r4 performance.
No retrospective return/P&L selection and no independent OOS/Stage6 claim.

## 4. Files created

- `src/lstm_data/trading/track2/stage_a_exposure_diagnostics.py`: exact archive/risk
  joins, pure signal/source readiness,3k-event/60k-stock-event compact panels,
  waits, pool probes, observed-order deficits and immutable-source audit.
- `src/lstm_data/trading/track2/stage_a_exposure_details.py`: independent fixed-week
  startup candidate probe,14 historical-maturity cases,16 bounded endpoint gaps,
  symbolic prior-print one-bar dollar capacity. No account-engine import/call.
- `tests/stage_a_exposure_diagnostics/test_read_only.py`:8 source-only regressions.
- `trading/track2/stage_a_exposure_diagnostics/sa-20261111-r1,r2,r3/`: diagnostic
  builds only. r1/r2 preserved preliminary schema/type/expiry-label iterations;
  final r3 includes all reports and audits. Source counts unchanged between builds.
- Final required root cause/fix/dependency/traces reports; event funnel, first-
  failure overlaps, year/slot coverage, waits, probes and QA/resource receipts.
- Supplemental source panels, monthly/ticker/side coverage, exact source-line map,
  endpoint lineage and sixty-percent conditional feasibility documentation.
- This mandatory session report.

## 5. Files modified

No preexisting source, model, frozen r4 result/config/audit, policy code, original
experiment report or owner document modified. Newly created diagnostic modules
were tightened for typed timestamp parsing and correct next-open expiry accounting.
Final analytical tables distinguish event-level overlaps from per-name flags and
pure fixed-week persistence from re-ranked pool bounds. These are diagnostic
presentation/verification corrections, never economic reruns.

## 6. Files deleted, renamed, or moved

None. No destructive Git/file operations or overwritten original experiments.

## 7. Critical interfaces and invariants

- `run(out: Path) -> dict`: exclusive new diagnostic directory; same-r4 origin/
  strategy identities; exact archived fold/ticker/time joins; hashes before/after.
- `forecast_mask(risk, origin, decision)`: exact index only; no nearest/forward
  timestamp; finite saved magnitude plus true archived availability check.
- `capacity(scores, eligible, k)`: source candidate-pool count >=2k; not a portfolio,
  not existing-position tenure and not funding. P2 rank universe explicitly changes.
- `epoch(value)`: requires a real timezone-aware timestamp; explicit UTC minutes.
- `details(out: Path)`: old endpoint cached presence versus r4 raw availability;
  standalone weekly frozen candidate (pure P3), not replayed funded membership.
- `DECISION_PANEL`:3001 rows, canonical event_id strategy:UTC-origin, ET/DST display,
  actual directional snapshot age, first flag/all flags, masks, submissions and
  same-session observed inventory. Latest daily signal versus stale startup signal
  is distinct; no generic origin mislabeled as a fresh old direction.
- `TICKER_SOURCE_PANEL`:60020 rows including unselected universe, exact original
  archive metadata, control_count/window, model availability, raw receipt/cap flags.
- RiskInputs.g, original b/floor and original model predictions are never written.
  Classical40-valid sensitivity computes only sample sufficiency, no new q values.

## 8. Data/schema/provenance

r4 has2003 MICRO/998 LONG events; every corresponding stock archive key exists,
including input-ineligible rows. There are40060 distinct source-stock keys and60020
strategy-stock rows because policies share morning origins. All folds match years.
All finite selected predictions are available by origin+2 at these clocks. Missing
magnitudes correspond to archived input_eligible=False; feature-specific missing
columns were not reconstructed or falsely diagnosed.

Original control requires count==window and count>=40; window is60 throughout.
9875 selected missing-control instances have40–59 valid samples; only10 have<40.
Endpoint return cache needs two anchor prices, not all240 intervening bars.
Bounded32 endpoint positions confirm original plan requested the keys; missing
points are10 supplement-restored/6 still absent, not a guessed plan-key error.
No repair/imputation of those returns was performed.

One monthly raw reader streams20 names2020 warmup–2024 for fixed signal masks and
entry windows; no giant V5 scan or source-price cache copy. UTC minute identities,
XNYS halfdays, original split-signal factors; raw-share execution observations.
True provider arrival times are absent; raw close+2 receipt is the inherited
assumption. Historical midpoint/locate rights are not certified. No2025 stock data.
Original source SHA/mtime audit covers2083 files; all r4 files/code/config hashes
also unchanged after analysis. Extra bounded read sources have separate receipts.

## 9. Dependencies/environment

No new/updated packages, external service or model loader. Repository .venv and
existing numpy/pandas/pyarrow/pytest/calendar modules. Diagnostics run from repo
root with project-relative sources; no username-specific runtime paths. Installed
local Pylance bundle path is recorded only as a verification environment argument.

## 10. Commands and tests

- Read AGENTS, most recent relevant report, owner v1 design/implementation prompt,
  v3 proposed60% design, exact r4 config/source/code/audit tables. Missing-resource
  status: all requested main documents available; unlogged fields explicitly held.
- `git status --short --branch`; `git branch --show-current`; `git rev-parse HEAD`;
  `git remote -v`; `git fetch --all --prune`: successful, branch0ahead/0behind.
  No pull over dirty work, merge, stash, reset, clean, commit or push.
- `.venv/bin/python -m lstm_data.trading.track2.stage_a_exposure_diagnostics --out trading/track2/stage_a_exposure_diagnostics/sa-20261111-r3`
  PASS count/causality/provenance checks; core measured 47.881s,
  peak RSS native macOS bytes 401,686,528. Earlier r1/r2 diagnostic
  builds also preserved; not economic accounts or performance-selected runs.
- `.venv/bin/python -m lstm_data.trading.track2.stage_a_exposure_details --out trading/track2/stage_a_exposure_diagnostics/sa-20261111-r3`
  COMPLETE998 pure-week rows,16 historical gap cases,14x5 maturity wait checks.
- `.venv/bin/python -m pytest -q tests/stage_a_exposure_diagnostics`:8 PASS. ET/DST,
  halfday/next-open timing, exact keys/no future issue,60-window missing veto,
  minimum peer count, symmetric capacity, unsigned magnitudes, no engine/inference
  imports, no stale-origin relabel and split-basis separation.
- Additional assertions:16790 actual r4 filled summaries first_fill>decision and
  last_fill<=expiry; primary rejected sum2802; exact fold/year; every finite model
  metadata timestamp <=decision; first LONG actual fill2024-08-22T14:33Z.
- Exact full static command:
  `.venv/bin/python scripts/check_python_types.py --pylance-dist /Users/pradeepgupta/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist`
  813 files, 32 inherited errors,0 warnings;
  identical paths/ranges/messages to r4 baseline. Repository static gate HOLD.
- Owned basic check via `.venv/bin/pyright --project /private/tmp/stage_a_pylance_config.json --outputjson`:
  .venv, installed Pylance stubs/typeshed, three new files, **0 errors/warnings**.
  Early direct pyright lacked interpreter selection; explicit environment config
  corrected parity, and Scalar timestamp typing was fixed without ignores/casts.
- Editor check: select repo .venv/bin/python, installed Pylance basic; restart/refresh
  Problems. Final editor UI state requires human confirmation; CLI is not that UI.
- Source before/after SHA and mtime PASS; new code AST/whitespace/diff/status review.
  Arrow sandbox sysctl capability warnings did not prevent source reads or QA.

## 11. Diagnostic results, no economic results

- Unchanged-origin waits5/10/15/30/60: no extra source admissions. Later complete
  feature construction is a new signal; later model origins are different targets.
  Original expiry is decision+10; candidate+1 must fit.15/30min generation waits
  exceed that expiry and original post-delay signal lifetime is unspecified.
-14 same-slot historical maturity-window changes within60min also rescue0 fixed
  basket events under rebuilt-count sufficiency; unchanged cached q never changes.
- P1 EQUAL-only original-basket source readiness2002 MICRO/998 LONG; classical-only
 203/3; S2C-only1682/834. Independent EQUAL is not a matched LSTM benefit estimate.
- P2 original-control eligible-pool K5:1644/2003 and816/998 (171/209 LONG weekly);
  K4:1644/821. These are membership-changing event capacity bounds, no tenure replay.
- Pure P3 fixed candidate refreshed weekly:79/998; first source-ready2021-05-27,
  first normal weekly-ready2022-05-09; only16/209 weekly reviews source-ready.
- P4 fixed-basket40-valid sufficiency1675/834; recipe version change, not original
  q recovery. No stale forecast substitution or scalar imputation allowed.
- Predeclared diagnostic bundle1904/949 candidate-capacity bounds; no funded state,
  no exact delayed-quote claim for changed names, no performance selection.
- P5 existing records:153 capital/borrow hold ATTEMPTS,31 zero-fill orders out16821,
 135 incomplete-share orders,2008 multi-portion orders. Downstream of q veto.
-60%-gross symbolic6k/name prior-print cap:918/2003 MICRO,521/998 LONG; original
  admitted subset78/196 and0/3. One-bar capacity is not10-minute fill capacity.
  Rejected/revised-event cash/locate/cap full dollar funding NOT_IDENTIFIABLE.
- MICRO original-source entry-to-flat opportunity-window upper bound35472 minutes
  across176 sessions;30min wait30544. These are not predicted inventory/exposure.

## 12. Reproduction

Supply immutable local original sources at existing repository-relative paths.
Run the two modules above with a NEW diagnostic directory, then the eight tests.
Both modules exclude account-engine/model calls. Core CSV/Parquet outputs reproduce
from exact r4 saved keys; details stream prior closes and bounded endpoint checks.
Final editorial reports and small table enrichments group these saved panels:
per-event overlaps, pure-P3 versus eligible-pool labels, session denominators,
adjacent-origin availability, source-window unions and original-plan/source lineage.
No funded replay or provider access is necessary. Exact final code hashes and source
manifests accompany the outputs. RUN_COMMANDS_AND_RESOURCE_BUDGET records scope and
resource measurements; do not infer interactive authoring time from compute timing.

## 13. Git/collaboration

Original branch/HEAD unchanged, remote fetched0/0. No commit, integration or remote
write. Earlier untracked owner prompts/explorer/Track3/high-exposure work preserved.
Only new diagnostic modules, their tests, stage_a namespace and this report belong
to this turn. Stage these deliberately if owner elects; never `git add .` or vendor
source data. Potential future conflicts are confined to this new diagnostic namespace.

## 14. Issues/limitations

PARTIAL_SOURCE_GAPS, not fabricated completion: actual provider arrival metadata,
inside-feature causes of original input ineligibility, global event rescue from a
new repaired source derivative, rejected-event capital/short state and prospective
60% funding are unknown. No fresh forecast reuse beyond target/horizon is implied.
The all-ten gate and strict controls were intentional; changing them changes the
experimental population or benchmark. Pool bounds do not implement weekly locks,
minimum tenure, taxes/action-state exceptions or cash/participation dynamics.
The full project retains32 inherited static errors; new files0. No Stage6 audit.
Repeated2021–2024 survivors and retrospective sources remain exploratory.

## 15. Human/teammate decisions

No approval is needed for further Stage A work; diagnosis is complete to available
source evidence. Stage B is NOT launched. Before future implementation, predeclare
control-data/recipe versions, eligibility and startup-weekly rules; preserve r4.
Do not weaken control benchmarks, reuse stale forecasts as new origins, remove
risk/short/cost constraints or launch80 accounts to conceal missingness. Human editor
Problems refresh remains unverified; inherited errors need separate scope.

## 16. Recommended next steps

Read the one-page root-cause and full fix specification. First audit/version the
control derivative's existing-gap-source inputs; then validate symmetric eligible
ranking and genuine weekly startup refresh individually with source-only gates.
Only a separately authorized Stage B should test small funded executions and
occupancy with explicit per-attempt state.30-minute waiting and the80-account screen
are not credible first fixes. No direction/performance optimization is justified.

## 17. Artifact inventory

All local/uncommitted, final namespace above:
STAGE_A_EXPOSURE_ROOT_CAUSE.md; FIX_RECOMMENDATIONS_FOR_STAGE_B.md/FIX_SPEC.csv;
GATE_DEPENDENCY_MAP.md/REASON_DICTIONARY_CODE_LOCATIONS.csv; EVENT_FUNNEL.csv;
FIRST_FAILURE_AND_OVERLAP.csv; SOURCE_COVERAGE_BY_YEAR_SLOT.csv plus monthly/ticker/
side tables; WAIT_WINDOW_FEASIBILITY.csv; GATE_PROBE_SUMMARY.csv; EXAMPLE_TRACES.md;
DIAGNOSTIC_QA.json; RUN_COMMANDS_AND_RESOURCE_BUDGET.md.
Compact DECISION_PANEL.parquet/TICKER_SOURCE_PANEL.parquet; original-data/r4 hash
audits;16 endpoint examples/32-point source lineage; isolated peer failure trace;
pure weekly-candidate/maturity bounds; sixty-percent source/independent-denominator
report/tables; adjacent-origin and entry-window bounds; observed order deficits;
static/test receipts. No price-history corpus, checkpoints, performance tables,
plots/browser/PDF/service artifacts or new trading results.
