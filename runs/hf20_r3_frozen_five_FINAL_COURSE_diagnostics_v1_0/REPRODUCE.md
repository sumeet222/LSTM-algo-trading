# Verify or reproduce the course diagnostics

Run from the repository root. The code commit was `95e8e5a62b4a7e04c1f1fd69d00536adf5b73c8a`. The run also depends on archived local input bundles. A clean Git clone alone lacks those artifacts. Restore the exact paths identified by the [source register](SOURCE_COPY_MANIFEST.csv) and [full parent input inventory](source_snapshots/original_freeze_and_receipts/INPUT_AND_CODE_MANIFEST.json), including parent run Python modules, checkpoint files and licensed market inputs.

## Existing environment

```bash
R=runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0
export PYTHONDONTWRITEBYTECODE=1
.venv/bin/python -B "$R/code/run_diagnostics.py" verify
.venv/bin/python -B "$R/code/test_diagnostics.py"
```

Verify checks every delivered file listed in the output manifest, all registered source files and 2,791 parent input fingerprints. A mismatch fails the command. Test cases independently check the population bridge, matched endpoints, causal order timing, censoring, signs, chart data, and the R07 short denominator. The [financial audit](QA_AND_RECONCILIATION.json) records mark/cash/claims/collateral reconciliation and archived closure clocks.

## Clean environment

```bash
python3.14 -m venv .venv
.venv/bin/python -m pip install -e '.[dev,classical,neural]'
.venv/bin/python -m pip install numpy==2.5.3 pandas==3.0.6 pyarrow==23.0.1 exchange-calendars==4.13.2 matplotlib==3.10.8 pyright==1.1.414
```

Install the matching Pylance extension for the repository static check. The [environment record](code/requirements_or_environment.md) gives the measured versions.

## Independent reconstruction

```bash
R=runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0
export PYTHONDONTWRITEBYTECODE=1
.venv/bin/python -B "$R/code/run_diagnostics.py" rebuild --destination runs/hf20_course_reproduction_v1
```

Use an unused sibling directory. Rebuilding copies the entry points, environment record, reproduction notes and historical session report. It verifies source locks, observes only the frozen books, constructs both periods’ standard statistics, computes the later event outcomes, validates the financial bridge, draws figures, writes profiles and tests, and generates a new manifest. The new stage timestamps, runtimes, paths in static receipts, and file-level manifests describe that reproduction. Rendered pixels may depend on installed fonts. Compare keyed economic rows, order receipts, events and funding balances on the same package versions.

An interrupted reconstruction can resume with `.venv/bin/python -B runs/hf20_course_reproduction_v1/code/run_diagnostics.py resume`. Checkpoints fingerprint code and completed stage outputs. Changed sources or changed stage code require a new destination. A sealed destination is verified read-only. The original submitted bundle stays in its own directory.

## Static and visual checks

```bash
.venv/bin/python -B "$R/code/check_types.py" --whole
```

Use this last command on the reproduction copy to generate a fresh static receipt. Open the root project in VS Code with the root virtual environment, restart the Pylance language server and refresh Problems. The shipped [static receipt](STATIC_QA.json) distinguishes diagnostics in the course code from inherited repository errors. [Figure index](FIGURE_INDEX.md) pairs every PNG and SVG with its chart data. [Output manifest](OUTPUT_MANIFEST.json) records byte counts and SHA-256 for all members except itself.
