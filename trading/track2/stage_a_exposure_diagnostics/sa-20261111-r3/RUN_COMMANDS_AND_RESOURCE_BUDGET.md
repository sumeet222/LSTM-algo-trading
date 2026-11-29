# Commands and measured resource budget

All commands below ran from repository root with existing .venv. No dependency
upgrade, provider call, order engine, portfolio replay, training or inference.

```sh
.venv/bin/python -m lstm_data.trading.track2.stage_a_exposure_diagnostics --out trading/track2/stage_a_exposure_diagnostics/sa-20261111-r3
.venv/bin/python -m lstm_data.trading.track2.stage_a_exposure_details --out trading/track2/stage_a_exposure_diagnostics/sa-20261111-r3
.venv/bin/python -m pytest -q tests/stage_a_exposure_diagnostics
.venv/bin/python scripts/check_python_types.py --pylance-dist /Users/pradeepgupta/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist
```

For reproduction, use a NEW diagnostic output directory in both commands. The
builder refuses an existing directory. Required existing sources are the immutable
r4 tables/config/manifest, original risk tensor, original forecast partitions,
calendar/action facts, canonical monthly raw sources and existing gap supplements.
No original experiment folder is a write target. The details helper also reads the
old bounded anchor tape and historical movement geometry/missingness. Its outputs
are source predicates only. It never rebuilds control scales or runs a portfolio.

Core final calculation: **47.881030 seconds**, measured by
perf_counter across seal/read/source computations/output/hash audits. Final core
peak RSS **401,686,528 bytes (401.687 MB)** on
macOS. Preliminary diagnostic runs recorded a maximum607.846 MB; no overall
session/process-tree memory claim. Final details launch-to-last-output interval
approximately **10.936 seconds**, measured from command log creation
to SIXTY_PERCENT_SOURCE_CAPACITY.csv mtime; not a separate CPU benchmark.

Interactive inspection, coding, static checks, report authoring and additional
bounded lineage queries are not included in that core runtime; end-to-end authoring
was not instrumented and is not claimed to meet the10-minute goal. Three diagnostic
builds were preserved during typed-schema/signal-cutoff/expiry-label verification;
counts are not performance-selected. Their storage is included below. No funded
run was repeated. The full static check took154.035 seconds and reports32 inherited
errors; new code/tests3 files,0 errors/warnings with same installed Pylance basic
stubs/typeshed and .venv. Early plain pyright selected no interpreter; the explicit
owned config fixed parity and actual source Scalar typing was fixed. Nothing was
ignored or severity-reduced. Final editor Problems refresh remains human-only:
select repo .venv/bin/python, installed Pylance basic, restart/refresh language server.

Measured storage including all new diagnostic builds, source/test bytecode, docs,
receipts and mandatory session report: **2,834,374 bytes (2.834 MB)**.
Named /private/tmp/stage_a_* logs/config/type receipts: **286,317 bytes**.
Combined delivered + named session temporaries: **3,120,691 bytes (3.121 MB)**.
10 MB target: PASS;30 MB hard cap: PASS.
Unchanged source datasets/libraries and unrelated earlier work excluded. Framework
scratch outside these roots is not a delivered cache. No price corpus copied.
Source reader projects the existing monthly20-name RTH stream to preserve original
validity/gap semantics for all3001 events; it is not a V5/multi-scenario scan.

## Final table projections and trace commands

The core/data helper commands produce compact typed panels and aggregate tables.
The final report also makes transparent read-only projections from those panels:

- FIRST_FAILURE_AND_OVERLAP appends OVERLAPPING_EVENT_COUNTS (any selected missing
  classical/model, both/only, in-flight/stale flags), keeping original per-name counts
  separately labeled. Disjoint primaries remain first logged failure strings.
- GATE_PROBE_SUMMARY adds grouped P3_FIXED_WEEKLY_CANDIDATE and explicitly renames
  the duplicate re-ranked weekly-pool bound; it is not the pure P3 state test.
- SOURCE_ADMISSIBLE_WINDOWS unions integer scheduled [earliest potential entry,
  close-15min) intervals over unchanged-q-ready MICRO events, NOT exposure.
- SIXTY_PERCENT_INDEPENDENT_DENOMINATORS groups event masks and distinct dates;
  SOURCE_FAILURES_BY_TICKER and SIDE_SOURCE_CAPACITY retain conditional side identities.
- ADJACENT_ORIGIN_AVAILABILITY inspects genuine earlier/later cached model origins
  as DIFFERENT_TARGET_ANCHOR, never uses them to repair the original join.
- ENDPOINT_SOURCE_LINEAGE checks16 AVGO gaps/32 exact endpoints with time-filtered
  canonical Parquet and existing supplement JSON; extra source hashes are recorded.
  All original plan keys are present;10 missing points now appear in the existing
  supplement and6 remain absent. No source return or q was regenerated.
- DIRECTION_CAPACITY_FAILURE_TRACE reads only2023-06-05 raw source:8 valid60-minute
  stock windows imply7 other peers, below8. A changed window would be signal redesign.
- EXAMPLE_TRACES deterministically chooses first accept/reject per year/clock/type
  and boundary/action dates, plus the isolated peer case; never chooses by P&L.
- STAGE_A_EXPOSURE_ROOT_CAUSE, FIX_RECOMMENDATIONS and SIXTY_PERCENT_FEASIBILITY are
  editorial interpretation of saved counts. No scientific result changed.

Exact event/ticker predicates and timestamp columns are in the panels; these
projections need no trade ledger replay. Stage A first-pass r1/r2 outputs remain
preliminary evidence; final r3 contains corrected actual directional source cutoff
and next-open<=expiry labeling. All source identities and original economic files
are protected by SHA-256 + mtime checks. DIAGNOSTIC_QA.json records remaining unknowns.
No borrowed/provider rights, full constrained dollar funding, model-feature-specific
missingness, or globally repaired-cache recovery was fabricated.

Closing status: **PARTIAL_SOURCE_GAPS**. Stage B and the20-strategy/80-account program
were not launched. All changes remain uncommitted; do not stage unrelated dirty work.
