# Local reproduction

Run from the repository root with its documented editable installation and the same licensed raw partitions, verified model archives and immutable P1/P2 results. The charts require Matplotlib 3.10.8 in the repository virtual environment. The analysis reads frozen forecasts and does no model inference. Its path helpers resolve the output folder from the copied code.

To reproduce independently, choose an unoccupied sibling directory and create it before running. The following shell commands leave the published directory intact.

```sh
original=runs/hf20_final_five_presentation_and_lstm_diagnostics_v1_1
replica=runs/hf20_final_five_presentation_and_lstm_diagnostics_v1_1_replica
mkdir "$replica" || exit 1
mkdir "$replica/data" "$replica/tables" "$replica/figures" "$replica/profiles"
cp -R "$original/code" "$replica/code"
cp "$original/METRIC_DICTIONARY.md" "$original/SOURCE_COVERAGE_AND_CENSORING.md" "$original/RUN_COMMANDS.md" "$replica/"
.venv/bin/python -m pip install -r "$replica/code/requirements-figures.txt"
export PYTHONPATH=.
export PYTHONDONTWRITEBYTECODE=1
export MPLCONFIGDIR="$(mktemp -d)"
for stage in accounts forecast development later_episodes synthesis figures model_figures extensions review_evidence publication
do
  .venv/bin/python "$replica/code/$stage.py" || exit 1
done
.venv/bin/python -m pytest -q "$replica/code/test_diagnostics.py" runs/hf20_final_p1_v1_2_recovery/test_policy.py runs/hf20_final_p2_frozen_five_v1_0/test_evaluation.py
```

The development stage creates and releases a temporary 312,552,000-byte historical mmap. It emits a five-lane event trace and requires exact agreement with the archived daily financial fields. The later stage solves exposure and age constraints using the original session-level ledger. Its output contains no newly funded later portfolios. Scientific endpoint labels use the original source_movements function on a month- and timestamp-filtered projection. Trade path and calendar checks use a shared price view for all five policies.

The original execution used the same stage scripts in this run folder. An initial chart import exposed the missing plotting dependency, which was installed into the repository virtual environment. The source check was corrected to require each ticker's split factor to remain constant across the later period. Historical warm-up splits can leave a valid constant other than one. Other corrected implementation issues concerned timestamp resolution, numerical decode dtype, and indexing the representative stop example. The profile-figure and December cross-boundary coverage exports were regenerated after QA. These were diagnostics changes with no change to the archived accounts or models.

The numerical tests above are sufficient to check a replica. For a new handoff seal, create fresh test and static-check receipts in the replica, using the schema of data/test_receipt.json and data/static_receipt.json and the actual results of that execution. Run code/seal.py afterward. This keeps measured QA specific to the machine and run. Validate the repository with its scripts/check_python_types.py command using the installed matching Pylance distribution. Figure layout may vary slightly across font and Matplotlib installations.

No external services, raw-data downloads, dashboard, slides binary or database are required for this publication pass.

