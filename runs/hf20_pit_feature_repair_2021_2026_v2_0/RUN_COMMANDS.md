# Reproduce Stage I

Use the repository root and its documented virtual environment. This run used the existing HF20 Python stack, including NumPy, pandas, PyArrow, exchange_calendars, PyTorch, matplotlib and Pillow. It requires the immutable historical inputs, frozen risk caches, and original P1/P2/diagnostic releases named in SOURCE_BINDINGS.json. An ordinary source-only Git checkout lacks these licensed and local artifacts. The workflow uses no external download or credential. Allocate at least 313 MB temporary disk for the development parity mmap and space for the new results.

The commands below use a **new** output directory for a replica. The module name identifies the read-only implementation in this release. Keep the delivered folder intact. Source hashes and treatment formulas should match; lock timestamps, resource measurements and therefore run-receipt hashes can differ. Static Markdown guides in this release describe both the first run and its replica.

```sh
export PYTHONDONTWRITEBYTECODE=1
export HF20_PIT_OUTPUT=runs/hf20_pit_feature_repair_independent_replica
mod=runs.hf20_pit_feature_repair_2021_2026_v2_0
.venv/bin/python -m "$mod.contract"
.venv/bin/python -m "$mod.features"
.venv/bin/python -m "$mod.native" dev
.venv/bin/python -m "$mod.native" later
.venv/bin/python -m "$mod.validate"
.venv/bin/python -m "$mod.opportunities"
.venv/bin/python -m "$mod.forensics"
.venv/bin/python -m "$mod.source_fields"
.venv/bin/python -m "$mod.funded" R0 R1 R2 R3
.venv/bin/python -m "$mod.prefix_orders"
.venv/bin/python -m "$mod.results"
.venv/bin/python -m "$mod.figures"
.venv/bin/python -m pytest -q runs/hf20_pit_feature_repair_2021_2026_v2_0/test_repair.py runs/hf20_final_p1_v1_2_recovery/test_policy.py runs/hf20_final_p1_v1_2_recovery/test_continuity.py runs/hf20_final_p2_frozen_five_v1_0/test_evaluation.py
.venv/bin/python -m "$mod.static_check" "$PYLANCE_DIST"
.venv/bin/python -m "$mod.seal"
```

Set PYLANCE_DIST to the installed VS Code Pylance extension's dist directory, containing bundled/stubs and typeshed-fallback. The repository-wide checker also supports `.venv/bin/python scripts/check_python_types.py --pylance-dist "$PYLANCE_DIST"`. It returned empty checker stdout on this machine. The equivalent batched check preserves the repo interpreter, basic severity and installed stubs. For editor verification, select .venv/bin/python, restart the Pylance language server and refresh Problems.

The pre-funding validator checks the immutable store, stock/clock ordering, source-complete parity, masked errors, prefix boundaries and calibration history. The original development books were traced solely for parity and entry/resize classification. No development treatment was funded or optimized. For later accounts, native directions, q and stop inputs are read from the sealed store. The underlying engine still reads the original raw shares, corporate actions and physical execution marks. Ex-post event labels are computed only after the corresponding book finishes.

During this execution, the first R0 parity check compared a cumulative in-memory order counter with the archived Q1-only counter. Daily money had already matched. The corrected check compares the same year's orders and restarts only the digest accumulator at the year boundary. Every original annual order digest and daily money field then matched, including the continuous carry. No policy, formula or market input was changed. R0 scores are archive-verified controls; R1–R3 are independently financed books. Output folders with a sealed contract or store refuse an accidental rebuild. The funding entry point can resume fully sealed arm/design pairs.
