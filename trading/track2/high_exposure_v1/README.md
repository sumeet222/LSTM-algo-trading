# New HF20 high-exposure portfolios

This additive experiment implements the two owner-specified strategies in the
root `HF20_High_Exposure_LongShort_Micro_and_Multiday_Strategy_Design_v1_2026-11-11.md`
and its companion implementation prompt. It does not replace the frozen final
three policies or their accounts. The final eligible run is **he-20261111-r4**.
The preserved r1, r2 and incomplete r3 attempts are **INVALID_FOR_FINAL_COMPARISON**: initial
weekly deferrals retried too infrequently (r1), and completed daily history did not
advance in executed sessions (r1/r2), and added-inventory costs were missing from
side attribution (all three; cash charges were correct). See each
`CONTRACT_FAILURE_HOLD.json`. Repairs change no economic parameters and have
stateful regression tests; final QA checks daily side/account parity too.

Read `runs/he-20261111-r4/FINDINGS_AND_VERDICT.md` first. Exact eight-arm results,
six paired comparisons, annual results, exposure denominators, cost/action splits,
source coverage, failure counts, ending inventory and financial QA accompany it.

All eight accounting runs completed and reconcile. Both realized exposure goals
failed: about 9.0% MICRO mean RTH gross and 8.6–8.7% LONG, with LONG first funded
only August 22, 2024. Read `SCIENTIFIC_INTERPRETATION.md`: this is a sparse common-
source test, not a successfully established continuously funded four-year study.

## Reproduction

Use the repository's documented environment and `.venv/bin/python`; no dependency
was added or upgraded. The immutable local raw-share archives, original prediction
partitions, risk tensor, action records and manifests listed in `SOURCE_MANIFEST.json`
must be supplied at their project-relative locations. This code never downloads
data or loads a neural model. Run from repository root, selecting a **new run ID**:

```sh
.venv/bin/python -m lstm_data.trading.track2.high_exposure_v1.cli preflight --run-id my-new-run
.venv/bin/python -m pytest -q tests/track2_high_exposure_v1
.venv/bin/python -m lstm_data.trading.track2.high_exposure_v1.cli smoke --run-id my-new-run
.venv/bin/python -m lstm_data.trading.track2.high_exposure_v1.cli run --run-id my-new-run
.venv/bin/python -m lstm_data.trading.track2.high_exposure_v1.cli report --run-id my-new-run
.venv/bin/python -m lstm_data.trading.track2.high_exposure_v1.cli verify --run-id my-new-run
```

Preflight verifies all 131,111 eligible saved original magnitudes against the
existing risk tensor and seals original hashes. Smoke is four independent
five-session yearly fixtures. Run streams raw 2020 warmup and 2021–2024 once across
eight independent continuous $100k accounts. Report recomputes diagnostics from
compact saved results, without strategy replay; original genuine endpoint outcomes
are accessed only at this stage. Existing output files are never replaced. To
regenerate reports, copy/link the compact input files into a new report directory
and call `build_report` plus `diagnostics.supplement`; preserve the original run.

## Interfaces and semantics

- `policy.py`: completed-window residual/momentum, deterministic buffered baskets,
  positive clipped within-side water-fill and strict notional change bands.
- `book.py`: Decimal cash, raw signed inventory, cumulative physical-order fees,
  dividends in lieu, splits, original conditional OGN distributions and borrow.
- `engine.py`: one shared received-mark stream; common directional intent and
  source gates; eight cash/collateral-constrained physical accounts. Only compact
  daily/order/decision summaries and bounded traces are stored.
- `io.py`: exclusive output publishing, frozen config and source hash checks.
- `report.py`, `diagnostics.py`: report-only metric and attribution projections.
- `tests/track2_high_exposure_v1/test_contract.py`: deterministic targeted gates.

10:30/13:30 ET are nominal completed-input endpoints. With two-minute receipt,
decision is 10:32/13:32 and earliest simulated raw open is 10:33/13:33. All saved
identities use UTC epoch minutes; reports explicitly convert scheduled slots to
America/New_York. Intraday data are never interpolated or forward-filled into
market observations. Carried accounting marks and source gaps remain disclosed.

S2-C predicts **240 scheduled-minute endpoint absolute log return**, not direction,
variance, a probability or a multiday return. The saved original C-A FT16/CLOCK/C3
forecasts change only stock sizes within the already chosen sides. Forecast-bin
holding P&L and realized endpoint calibration are different diagnostics. The
original causal prefix median exists; its twentieth percentile does not.

Mean RTH gross is measured at every received-mark minute, with explicit measurable
and missing denominators. Daily close exposure is a separate diagnostic. Integer
shares, common unavailable inputs, liquidity, receipt lag and mandatory hard-cap
reductions can prevent target deployment. Never infer constant realized gross from
the 100% requested budget. No H85, vintage cap or overlapping cohort engine is used.

## Qualifications

Conditional simulated shorts, raw-print concessions and conservative 150% short
collateral do not certify broker rights or historical NBBO. Original retrospective
action complications persist. Year-end holdings/claims are marked, not liquidated
using 2025 prices. No 2025 market prices, inference, retraining, optional direction
variants, dynamic gross, optimization, UI or independent Stage 6 audit ran.

The survivor-selected 2021–2024 sample was repeatedly investigated. Every result
is exploratory. See `DIAGNOSTIC_LIMITATIONS.md` for unavailable attribution and
`PERFORMANCE_BUDGET.md` for measured runtime/storage. The session report records
the preserved dirty working tree and inherited repository static-check HOLD.
