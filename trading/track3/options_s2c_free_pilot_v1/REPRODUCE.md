# Reproduce the completed options pilot

Use the existing project `.venv` from the repository root. No dependency installation
was made. Required immutable inputs: original F24 model manifest and four bundle
files; final-slate sign-independent risk NPZ/readiness; Stage35 original signal
manifest and daily F24 partitions; matured-source move/geometry cache; May–December
2024 canonical raw-share stock files and approved action tape. Exact paths/hashes
are in INPUTS_BEFORE.json, ORIGINAL_F24_SAMPLE_PARITY.csv and audit receipt. No
neural forward pass, fitting, paid service, brokerage action or post2024 price read.

For a fresh output namespace on another machine:

```sh
export HF20_OPTIONS_PILOT_ROOT=trading/track3/options_s2c_reproduce_UNIQUE
.venv/bin/python -c 'from lstm_data.trading.track3.options_pilot_v1.common import freeze; freeze()'
.venv/bin/python -c 'from lstm_data.trading.track3.options_pilot_v1.inputs import build_inputs; build_inputs()'
.venv/bin/python -m lstm_data.trading.track3.options_pilot_v1.probe
.venv/bin/python -m lstm_data.trading.track3.options_pilot_v1.download --phase TT
.venv/bin/python -m lstm_data.trading.track3.options_pilot_v1.prepare_references --phase TT
.venv/bin/python -m lstm_data.trading.track3.options_pilot_v1.repair
.venv/bin/python -m lstm_data.trading.track3.options_pilot_v1.conditions
.venv/bin/python -m lstm_data.trading.track3.options_pilot_v1.prepare_references --phase TT --secondary
.venv/bin/python -m lstm_data.trading.track3.options_pilot_v1.prepare_references --phase M
.venv/bin/python -m lstm_data.trading.track3.options_pilot_v1.book --phase TT_SECONDARY --run-id t-smoke-01 --smoke
.venv/bin/python -m lstm_data.trading.track3.options_pilot_v1.book --phase M --run-id m-smoke-01 --smoke
.venv/bin/python -m lstm_data.trading.track3.options_pilot_v1.book --phase TT_SECONDARY --run-id t-full-02
.venv/bin/python -m lstm_data.trading.track3.options_pilot_v1.book --phase M --run-id m-full-01
```

`HF20_OPTIONS_PILOT_ROOT` is an explicitly configured output location, defaulting to
this namespace. Use a NEW unique value; `freeze` refuses an existing root. It captures
that machine's mtimes after validating SHA. Do not clean/delete an existing study.
For a read-only numerical reproduction in this intact local archive, use a new
`--run-id` without preparing/downloading again. Do not overwrite completed run IDs.

Report/audit commands used in this session:

```sh
.venv/bin/python -m lstm_data.trading.track3.options_pilot_v1.report
.venv/bin/python -m lstm_data.trading.track3.options_pilot_v1.audit
.venv/bin/python -m pytest -q tests/track3_options_pilot_v1
.venv/bin/ruff check --select E,F,I src/lstm_data/trading/track3 tests/track3_options_pilot_v1
.venv/bin/pyright --pythonpath .venv/bin/python src/lstm_data/trading/track3 tests/track3_options_pilot_v1 --level error
.venv/bin/python scripts/check_python_types.py --pylance-dist <installed-Pylance-extension>/dist
```

The audit additionally compares the preserved initial t-full-01/SUMMARY.csv when it
exists, proving the export-only fix changed no financial figures. On a clean
reproduction without a failed attempt, this historical engineering comparison is
not applicable; all independent cash, cost, timing and source checks still run.
Do not manufacture a failed run. Network reacquisition may change availability;
exact reproduction requires the original private response cache. If coverage
changes, publish a versioned amendment and review the generated evidence rather
than reusing this study's fixed narrative counts as a new result.
The actual session commands initially prepared via `freeze()`/`build_inputs()` and
made a small sandbox probe; authorized network retry used a separate cache namespace.
No Q quote run or optional overnight study occurred. The M fallback was declared
before any new funded returns, because24 ready-entry references lacked an exit even
after both historical endpoints. All probes and failed/superseded exports remain.

Credentials: only existing APCA_API_KEY_ID/APCA_API_SECRET_KEY (or repository legacy
aliases), loaded from process environment or local `.env`; never paste keys or add
`.env` to Git. APIs are fixed-host GETs; the client refuses order/account endpoints,
uses pagination cap3, at most2 retries, pacing2 requests/sec and initial300 HTTP cap.
The current study made276 attempts,268 successful,6 unsupported feed-parameter
400s (corrected),2 initial transport failures. It downloaded2,588,503 successful
response bytes. The account billing tier was not queried; no new plan/purchase or
chargeable bulk download was initiated. Do not promise continued provider retention
or free entitlements from one successful historical-access probe.

Cache each request by endpoint/parameters hash; after interruption inspect HTTP log,
existing processes and child run receipts first. Successful cache entries are reused;
failed payloads are preserved. Only an explicit new retry cache should retry a bounded
transport failure. No second worker is required; no active study worker was killed.
A missing exit leaves the affected cash book unpriced/HOLD and stops its new entries.
It cannot be repaired by silently resampling another date, expiry or price. Root
reports and every derived output are exclusively created, not truncated.

Runtime: t-full-02 main book aggregation2.043s, peak RSS131.35MB; m-full-01 2.028s,
peak RSS132.55MB on macOS/Python3.14.6. These times exclude acquisition, projection,
implementation, tests/reporting and pacing. HTTP_REQUEST_LOG records measured
per-request elapsed times; final manifest records their sum and the observed task
artifact-window duration. Full source-preparation peak RAM was not independently
measured. No fictitious whole-task stopwatch or memory estimate is reported.

File map: observed_TT = actual identity/bar/trade cache; references_TT = bar-only
pilot, references_TT_SECONDARY = dated-trade fallback for holes, references_M =
MODEL_GENERATED values; runs/t-* and runs/m-* remain separate. Sensitivity CSVs
reprice fixed packages only, with stressed-cap violations flagged. Cash ledgers,
complete candidate/abstention decisions, monthly/source coverage, movement diagnostics,
independent audit, test/type receipts and final manifest are compact derived evidence.
Raw licensed payloads are private and gitignored; metadata and derived results do
not establish a right to redistribute exchange data. Authorized local archives can
supply exact-hash inputs to collaborators; otherwise the bounded downloader is the
reproduction route, subject to then-current access/retention/terms.

Massive's free minute flat files are not included according to its official access
table; none were fetched. QuantConnect's in-Cloud history is not free bulk-local
entitlement. A separate permitted Cloud export for exact missing contract/date quote
windows may be a useful follow-on; no account creation, login or paid node/project
was used. This task already completes M locally, not a promise of a later backtest.
