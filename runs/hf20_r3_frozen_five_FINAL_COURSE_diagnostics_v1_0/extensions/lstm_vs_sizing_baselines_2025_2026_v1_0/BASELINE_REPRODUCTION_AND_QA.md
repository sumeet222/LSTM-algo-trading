# Reproduction and verification

The extension binds the original 648-account sizing contract, the corrected risk derivative, the R3 five-policy freeze, the F24 transfer forecast archives, repaired features, signed corporate actions and the source minute files. The [input register](SOURCE_AND_POLICY_MANIFEST.csv) lists SHA-256 values and roles. The five-policy freeze SHA-256 is `474961935cd26035840f76a388e451cf7b208ed189681af8342a785731a65b20`. The parent manifest and README as originally delivered are archived in this extension. All 351 original registered files matched before funding. Finder had previously added an unregistered `.DS_Store`; the updated parent index records this local metadata separately.

## Verify the delivered files

Run from the repository root on the existing environment and archived data.

```bash
R=runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0
X="$R/extensions/lstm_vs_sizing_baselines_2025_2026_v1_0"
export PYTHONDONTWRITEBYTECODE=1
.venv/bin/python -B "$X/code_or_commands/run.py" verify
.venv/bin/python -B "$X/code_or_commands/test_sizing.py"
```

Verification rereads source hashes, the archived parent manifest, the extension member checksums and the updated parent manifest. The extension checksum file excludes itself. The parent manifest records its digest. The original financial files remain in place. The parent README and output manifest received the authorized index links.

## Rebuild in a separate research workspace

Use the project environment at commit `95e8e5a62b4a7e04c1f1fd69d00536adf5b73c8a`. Restore the hash-registered data and run directories at their repository-relative paths. The local archived artifacts are required in addition to the Git checkout. On the separate copy, start with the original sealed parent folder and its original navigation files. At the same relative extension path, supply only `code_or_commands/`, this reproduction guide and `SESSION_REPORT.md`. The latter two record the original delivery. Run the following commands in that copy.

```bash
R=runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0
X="$R/extensions/lstm_vs_sizing_baselines_2025_2026_v1_0"
export PYTHONDONTWRITEBYTECODE=1
.venv/bin/python -B "$X/code_or_commands/run.py" build
```

The runner performs source and fixture verification, constructs the 6,220-row stock-review tape, reuses one prepared R3 market timeline, executes the 30 independent baseline books, imports ten saved S2-C books, reconstructs the period tables, renders charts, runs tests and verifies the release. A sealed destination is verified read-only. Local policy modules, forecasts and R3 store are imported as read-only authorities. No API keys, downloads or model inference are required. On a new machine use the parent environment specification, including the installed Pylance profile for the engineering check. Numerical source and book values should reproduce; runtime records and installed fonts may vary.

## Scientific and financial checks

- The original source-backed estimator and inverse-risk function reproduce 40,200 cached q values exactly at 1,005 historical morning reviews. All 20,100 original per-name finite support counts match. Each live decision uses a last-60 same-slot window with strictly earlier receipt. Historical data carry over independently of the funding reset. The oldest origin and latest included receipt are recorded for each stock/review.
- The resulting common eligible set contains 6,212 of 6,220 stock reviews and 1,560 of 1,562 scheduled candidate rows. The eight absent model inputs were unavailable to every arm. No classical-only readiness hole was found. Independent account postures can still affect admissible orders. [Candidate cohort](evidence/COMMON_SUPPORT_CANDIDATES.csv) · [Flat-entry rejection denominators](evidence/FLAT_ATTEMPTS_AND_FIRST_REJECTION_RATES.csv)
- Every control received the same timestamped R3 native direction, B stop, J1/L2 parameters, calendar, execution checks and action schedule. The observer hashed the frozen directions and non-sizing inputs before and after each arm. Shared physical market and feature data were read-only outside the engine’s temporary exit-neutral mask. B stop rank-independence and the common forecast veto are tested directly.
- The 1,860 saved S2-C account-days matched the archived daily money columns. Yearly S2-C order digests for continuous 2025, carried Q1 and fresh Q1 matched the original yearly receipts. Period net, Sharpe, drawdown, turnover, costs and openings were checked against the sealed funded scorecards. New baseline paths have their own year receipts and order digests.
- Reconciliation covered 7,440 account-days and all 40 books. Cash plus marked inventory and signed claims, net P&L components, both sides and 150% short collateral reconciled within **$1.02 × 10⁻²¹**. Every 15-month net equals 2025 plus carried Q1. Every physical fill passed the prior-volume, chronology and participation tests. Actual cumulative commission was checked on 8,914 filled orders across 9,007 fill portions. Actual spread and impact reconciled to each adverse physical fill. Closed and frontier-marked net episodes reconciled to account wealth within $7.28 × 10⁻¹². [Per-book receipts](evidence/BOOK_RECONCILIATION.csv)
- Nine addendum tests and 102 inherited sizing, hybrid engine, R3 repair and frozen policy tests passed. The addendum modules passed the installed basic static profile with zero errors. The full 967-file check found 36 errors outside the extension. The parent receipt contained 32. Four additional NumPy pad-overload diagnostics occurred in two legacy engine files whose bytes match their pre-run SHA-256. The project-wide engineering gate remains on hold. [External diagnostic comparison](STATIC_EXTERNAL_RECHECK.json). Select the repository virtual environment in VS Code, restart Pylance and refresh Problems for editor parity. [Addendum tests](evidence/tests.log) · [Inherited tests](evidence/frozen_tests.log) · [Full static receipt](STATIC_QA.json)

[Machine-readable QA](QA_RECEIPTS.json) · [Output hashes](OUTPUT_HASHES_SHA256.txt) · [Sizing specification](BASELINE_CONTROL_SPEC_AND_FAIRNESS.md)
