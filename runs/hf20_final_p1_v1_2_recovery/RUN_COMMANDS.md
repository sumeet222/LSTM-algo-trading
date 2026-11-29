# Development run and reproduction

Use the repository environment and the unchanged source and model manifests named by PRE_DEVELOPMENT_CONTRACT.json. All commands start at the repository root. These are the stage entry points used for the sealed development run. The temporary scratch argument in the actual session was /private/tmp/hf20p1_recovery_1119. On another machine supply a new, writable temporary directory name that does not yet exist.

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
pkg=runs.hf20_final_p1_v1_2_recovery
.venv/bin/python -m "$pkg.prepare" "$scratch_path"
.venv/bin/python -m pytest runs/hf20_final_p1_v1_2_recovery/test_policy.py -q
.venv/bin/python -m "$pkg.episodes" "$scratch_path"
.venv/bin/python -m "$pkg.fund" "$scratch_path"
.venv/bin/python -m "$pkg.path_context" "$scratch_path"
.venv/bin/python -m "$pkg.describe"
.venv/bin/python -m "$pkg.report"
.venv/bin/python -m "$pkg.select"
.venv/bin/python -m "$pkg.validate"
.venv/bin/python -m "$pkg.handoff"
.venv/bin/python -m pytest runs/hf20_final_p1_v1_2_recovery/test_continuity.py -q
```

The original 137-test receipt was reused. Nine cutoff, peer-support, stop and arm tests passed before funding. Fifteen additional synthetic tests cover partial orders, restored year-boundary inventory, received entry gates, held-position resizing and the near-stop guard. The final combined run passed all 24 tests. The two-day fixture was adapted from tests/hybrid_sizing_v01/test_partial_checkpoint.py. None of these tests adds a research account.

HistoricalData.prepare is a versioned adapter over the original single-pass feature builder. It uses the preexisting raw-source and frozen forecast/feature archives; the transient derived mmap and compact candidate arrays are shared across every arm. Only the previously identified mixed-year metadata file is accepted by the amended event reader. The 20 original full-period BASE account ledgers remain in the original run. The twelve-path 20-session pilot verifies BASE engineering parity. It is excluded from the 120 funded interventions.

For a separate reproduction, copy the Python files from this directory into a **new** importable package under runs/ and update pkg and the pytest paths. Assign scratch_path before the first command. Stage JSON receipts and preparation directories use exclusive creation. Perform reporting only in that new package. To reproduce the precise originally executed source bytes, supply engine.py.funded as engine.py in the new package. The public engine.py is the identical implementation with two references to a data attribute renamed to avoid a type-name collision. The validation step for the sealed run checks this byte-level equivalence. Validation of an exact-source reproduction should compare its resulting account and order identities to the sealed results; wall-clock timestamps and run-receipt hashes are execution-specific.

The stored DAILY_NAV.parquet uses the original exact decimal text representation. Decimal bridges are checked at the individual account/day grain. Report code reads a single account at a time. A reporting-only first attempt stopped on an absent zero counter when reconstructing the saved Counter; the reader now restores Counter semantics. The successful retry uses the same immutable funded ledger and terminal state.

The final postprocessing also derives ARCHIVED_AND_NEW_SIDE_COST_BRIDGE.csv by subtracting the recorded ACT/365 borrow from short-side allocated costs. Long borrow is zero. Spread, impact and commission are separately reported at the complete-book grain. The ordinary-stock short borrow-bearing dollar-years equal short borrow divided by 0.02. This wall-clock integral and RTH exposure fractions have different denominators.

To reproduce the exact bytes used for funding in a new namespace, also retain a copy of engine.py.funded for provenance. The read-only validation accepts either the original funded engine or the equivalently renamed public engine when comparing to the run's own contract.
