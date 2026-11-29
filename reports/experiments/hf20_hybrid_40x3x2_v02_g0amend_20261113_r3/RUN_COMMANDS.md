# Commands and technical attempt history

Run from the project root with the existing repository `.venv` and the original manifest-bound source bundle. No package installation or environment upgrade was made. A different machine must supply the documented immutable original inputs; this session does not claim a clean-clone data reproduction rehearsal.

## Successful gated execution (exit 0)

```bash
env PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python -m lstm_data.trading.track2.hybrid_screen_v02.cli all --run-id hf20_hybrid_40x3x2_v02_g0amend_20261113_r3
```

The `all` entry point refuses an existing run directory. Do not use that ID to overwrite or silently rerun a completed account. Reproduction uses a NEW_UNIQUE_ID with unchanged source/config hashes, not new parameters. The frozen contract precedes the successful pilot/full-run outcomes.

## Actual G1 command inside the runner

```bash
env PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/hybrid_screen_v02 tests/track2_high_exposure_v1 tests/stage_b_60pct_source_repair_v1 tests/incremental_s2c_screen_v1 -q
```

110 passed in 6.51 seconds in the successful gated run. This includes 43 new hybrid tests and 67 inherited tests. Source fixtures then check actual prior-14-session ATR, 09:35 and DST, exact source q on DST/half-days, AMZN split long/short, MRK/OGN signed settlement/native financial parity, a real source partial fill and a 2024 dividend claim long/short. The fixed 20-session 12-account pilot compares resumed and uninterrupted daily rows and order digests exactly. R07 has no candidate entries during that pilot; this is not described as a funded R07 pilot.

## Read-only post-run verification (exit 0)

```bash
env PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m lstm_data.trading.track2.hybrid_screen_v02.cli verify --run-id hf20_hybrid_40x3x2_v02_g0amend_20261113_r3
```

Rechecks 2,217 original bound hashes/mtimes, exactly 240 unique roster rows, and all 217,080 stored Decimal financial bridges/1,005-date calendars. Maximum financial residual is 4.141e-21 USD. Does not recompute strategy P&L or perform an independent broker audit.

## Preserved technical attempts, not financial alternatives

The same `all` invocation with `--run-id hf20_hybrid_40x3x2_v02_g0amend_20261113_r1` stopped after source preparation: its fixture compared label-bearing OGNDistribution objects across intentionally different cohort IDs. It had no pilot/full portfolio accounts. The economic cash/components and complete financial snapshot comparisons were strengthened, and two regression tests added; original before-patch fixture bytes/receipt remain appended in r1. Its recorded pipeline duration is 50.122 seconds.

The r2 invocation stopped after source preparation/earlier successful source fixtures because the final dividend fixture called startswith on the canonical datetime.date ex_date. No pilot/full books ran. The fixture now explicitly string-formats that date for the predeclared 2024 sample, with a regression test; before-patch fixture/receipt remain appended in r2. Recorded duration is 52.767 seconds. No strategy, threshold, fill, exit or P&L parameter changed in either repair. Only r3 performed one full 216-book pass. Across the three attempts there were three raw preparation passes, not one total historical read.

## Static checks and editor verification

The mandated full-project command was executed:

```bash
.venv/bin/python scripts/check_python_types.py --pylance-dist /Users/pradeepgupta/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist
```

It failed parsing the underlying checker output (empty stdout / JSONDecodeError). A direct retry with all project-owned Python files, relative includes, identical basic severity, repository interpreter and installed Pylance stubs captures stdout/stderr separately. Its actual final status is in HANDOFF_QA and the session report. An intermediate absolute-include diagnostic command was invalid (Pyright ignored those include paths and scanned unrelated temp files); none of its error counts is treated as project evidence.

The focused command actually run was `.venv/bin/pyright --project /private/tmp/hf20_hybrid_amend_owned_types.json --outputjson`, repeated after the final code changes: 9 owned Python files, 0 errors/warnings, 3.637 seconds. The temporary profile includes the entire new source and tests, basic severity, `.venv`, and the exact installed Pylance stub/type paths. No ignores, exclusions, weaker severity or broad Any casts were used to hide errors. The full relative retry includes every project-owned Python file from `git ls-files --cached --others --exclude-standard -z '*.py'` under the same profile; no unrelated source edit is made to close old diagnostics.

For another machine use its installed Pylance extension path with the repository checker. In the editor choose `.venv/bin/python`, retain Pylance basic, restart the language server and refresh all Problems. Final editor Problems verification requires human confirmation. Global release/editor closure is separate from the reconciled economic gates.

## Storage encoding and final seal

After G3, DAILY_NAV.parquet was losslessly re-encoded with installed PyArrow ZSTD level 12, preserving Arrow schema/metadata, all 217,080 rows × 49 columns, row order and every value (table equality checked). Only this run's newly generated redundant temporary encoding was replaced. LOSSLESS_STORAGE_REPACK.json records old/new hashes and sizes, 16.850 seconds, 446,365,696-byte peak RSS. No financial reexecution or rounding occurred. Original core artifact hashes are retained under the final handoff seal; final artifact hashes/resource bytes are in HANDOFF_QA. The preferred 30 MB result target is exceeded to retain exact accounting evidence; the hard 100 MB output and 350 MB scratch caps pass.

No commit, push, next-stage experiment, classifier refit/forward pass, model inference, feed download, 2025 price/label research, or protected 2026 data access occurred.

Authoritative full relative retry: `.venv/bin/pyright --project /private/tmp/hf20_hybrid_amend_full_relative.config.json --outputjson`, exit1, **851 files / 32 inherited errors / 0 new diagnostics**, analyzer268.857s, subprocess269.920s. Stderr empty; unlike the invalid absolute-include attempt, every project-owned file was actually included. Full basic profile and exact diagnostics are embedded in HANDOFF_QA. No exclusions/severity changes. Global release/editor HOLD remains.
