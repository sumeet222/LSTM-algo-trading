# Commands and execution record

Run from repository root with the existing `.venv`. No package was installed or
upgraded. Required original local data and source manifests are enumerated in each
run's `SOURCE_MANIFEST.json`. New IDs are exclusive: never overwrite an old run.

The final corrected primary is `he-20261111-r4`:

Final completion: **8/8**, 1,005 sessions per book; 22 targeted tests pass. Financial,
side, source and terminal inventory QA pass. Both exposure targets are SHORTFALL;
read the scientific interpretation before making an allocation-benefit claim.

```sh
.venv/bin/python -m lstm_data.trading.track2.high_exposure_v1.cli preflight --run-id he-20261111-r4
.venv/bin/python -m pytest -q tests/track2_high_exposure_v1
.venv/bin/python -m lstm_data.trading.track2.high_exposure_v1.cli smoke --run-id he-20261111-r4
.venv/bin/python -m lstm_data.trading.track2.high_exposure_v1.cli run --run-id he-20261111-r4
.venv/bin/python -m lstm_data.trading.track2.high_exposure_v1.cli report --run-id he-20261111-r4
.venv/bin/python -m lstm_data.trading.track2.high_exposure_v1.cli verify --run-id he-20261111-r4
```

Final statuses and measured receipts are in `runs/he-20261111-r4/`:
`SMOKE_SUITE.json`, `SMOKE_QA_EXTENDED.json`, `RUN_RECEIPT.json`, `RUNTIME.json`,
`RECONCILIATION_AND_QA.json`, `FINAL_VERIFY.json`, `PERFORMANCE_BUDGET.md` and the
mandatory session report. The extended smoke check calls `report.verify(path,5)`
on all four smoke directories, with the common source manifest linked read-only.
Report-only genuine prefix checks independently stream the selected prior daily
closes; they never place orders or feed outcomes back into execution.

Supplementary source-active folds use the first `MICRO-CROSS` READY 10:30 event in
each of 2022/2023/2024, then five actual calendar sessions. They are selected only
by input availability, never P&L. Each calls `Engine(new_folder, set(dates)).run_all()`
and `report.verify(new_folder, 5)`, with the common manifest linked read-only.
ACTIVE_FOLD_SMOKE_QA.json records exact dates and 120/452/202 filled-order checks.
A second June-2021 five-session engine invocation is byte-compared to the original
smoke files, excluding the measured-time receipt: DETERMINISM_QA.json is PASS.
SCIENTIFIC_INTERPRETATION.md is the final editorial interpretation of the saved
tables; PAIRED_WEIGHT_SUMMARY.csv groups the saved paired-weight differences by
strategy/control into count, mean absolute and maximum absolute NAV-fraction deltas.

## Preserved failures and corrections

- r1: completed computational attempt, **INVALID_FOR_FINAL_COMPARISON**. Deferred
  initial weekly baskets retried only weekly; history also did not advance in
  executed sessions. Neither its balances nor its comparisons are final results.
- r2: completed computational attempt, **INVALID_FOR_FINAL_COMPARISON**. Initial
  basket retry repaired, but history advancement was still wrong. Found before
  final report; all original outputs retained.
- r3: interrupted after more than 200 sessions, **ABORTED_INVALID_FOR_FINAL_COMPARISON**.
  History fixed, but cost additions were omitted from the side attribution while
  correctly charged to cash. Only sparse progress receipts exist for this attempt.
- r4: all three implementation defects repaired, with explicit regression tests.
  No direction, costs, budgets, threshold, model, universe, data or parameter was
  selected or changed based on any attempt's performance.

Each failed attempt has an additive `CONTRACT_FAILURE_HOLD.json`; none was deleted,
overwritten or promoted. Early smoke variants and report fixtures remain labeled
fixtures. Reporting initially failed on undefined flat-book Sharpe ratios and on
empty fully deferred smoke tables; these now remain unavailable/empty rather than
being filled with fictitious ratios or trades. An early r4 smoke invocation before
preflight completion failed for absent manifest and was retried after completion.

## Static verification

Exact full-project command used (local installed Pylance bundle):

```sh
.venv/bin/python scripts/check_python_types.py --pylance-dist /Users/pradeepgupta/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist
```

The absolute argument identifies this machine's installed editor bundle, not an
application dependency. On another machine provide that installation's bundle.
The new package/tests are also checked using `.venv/bin/pyright --project` with
basic severity, repository `.venv`, the same Pylance stubs/typeshed and both owned
directories included. The final receipts distinguish owned errors from inherited
repository errors; no exclusions, ignores, reduced severity or frozen-file fixes.
In VS Code select repository `.venv/bin/python`, retain installed Pylance basic,
restart/refresh the language server and inspect Problems. The final editor refresh
requires human confirmation; a CLI check cannot certify editor UI state.

No commit or push was authorized or performed. Do not stage the whole dirty tree:
earlier explorer/Track3 work and owner prompts predate this task. Review only the
new high-exposure namespace, its tests, compact reports and the session report;
never stage vendor archives or overwrite frozen outputs.
