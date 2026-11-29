# Codex session report · later sizing controls

## 1. Session metadata

November 25, 2026. Branch `feat/track-a-data-intake`, starting and ending SHA `95e8e5a62b4a7e04c1f1fd69d00536adf5b73c8a`. The request authorized the bounded HF20-R3-COURSE-DIAGNOSTICS-BASELINES-v1.0 addendum. The pre-existing working tree contained 1,322 staged additions and 14 untracked entries in the collapsed status display, including earlier reports and runs. This report follows the explicit one-folder output requirement.

## 2. Executive summary

Thirty baseline books were independently funded. Ten verified saved LSTM books supplied the comparison. Forty books generated 80 policy-period scores, 60 paired contrasts and seven PNG/SVG figure pairs. [Findings](README.md)

## 3. Research impact

Only the historical risk multiplier changes between arms. No signal, intervention, size parameter, portfolio rule, horizon, model, source receipt policy or earlier funded result was modified. Continuous and fresh Q1 are independent designs. The analysis is retrospective.

## 4. Files created

New scripts, figures, evidence, tables, documentation and hashes are registered in [the full inventory](OUTPUT_HASHES_SHA256.txt). Each figure’s chart source and IDs appear in FIGURES_INDEX.csv. The source reference is a manifest, not a local duplicate of the raw market store.

## 5. Files modified

The existing parent README retains its original text plus a navigation section. The parent output manifest retains its original scientific entries and adds the extension index and hashes. Archived byte-identical originals reside in evidence/parent_readme_original.md and evidence/parent_manifest_original.json.

## 6. Removed or moved files

None. No existing outputs or unrelated local files were deleted, moved or renamed.

## 7. Important interfaces

`authority.intake` verifies locks. `risk_tape.build` calls the historical estimate, history_window, source_movements and factor routines. `funding.run_arm` supplies only an arm-specific q matrix to a separate original Funded engine/observer instance and preserves intrinsic J1 and L2 behavior. `analysis.run` aggregates and reconciles actual records, with dates and immutable book IDs. `run.py verify` verifies the published extension and parent without trading. `seal.py` updates the authorized navigation paths.

## 8. Data and provenance

F24 stock/slot b/floors and saved forecasts, R3 features and eligible marks, native decisions, original 240-minute endpoint movement history and signed actions are hash bound. Scheduled session geometry and actual receipt order govern selection. Unique funded keys are policy × sizing × starting design. The earliest and latest supporting historical clocks accompany each q.

## 9. Environment

Existing repository virtual environment, Python 3.14.6, NumPy, pandas, PyArrow, matplotlib, exchange-calendars and existing project dependencies. No new dependency or account access was required.

## 10. Tests and commands

From root set `R=runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0`, `X="$R/extensions/lstm_vs_sizing_baselines_2025_2026_v1_0"` and `export PYTHONDONTWRITEBYTECODE=1`. Each empirical stage ran via `.venv/bin/python -B "$X/code_or_commands/<stage>.py"` in the order authority, risk_tape, funding, analysis, figures, publish and test_sizing. The verification and release commands were:

```bash
.venv/bin/python -B -m pytest -p no:cacheprovider -q tests/hybrid_sizing_v01 tests/hybrid_screen_v02 runs/hf20_r3_full_reselection_36_120_five_later_v1_0/test_reselection.py runs/hf20_pit_feature_repair_2021_2026_v2_0/test_repair.py runs/hf20_final_p1_v1_2_recovery/test_policy.py
.venv/bin/python -B "$X/code_or_commands/static_check.py"
.venv/bin/python -B "$X/code_or_commands/static_check.py" --whole
.venv/bin/python -B "$X/code_or_commands/static_check.py" --external
.venv/bin/python -B "$X/code_or_commands/seal.py"
.venv/bin/python -B "$X/code_or_commands/run.py" verify
```

Nine new and 102 inherited tests passed. The ten extension Python files have zero error-level diagnostics; the 967-file scan found 36 external errors. Of those, 32 match the parent receipt. Four additional NumPy pad-overload diagnostics concern two sealed legacy files whose source hashes are unchanged. See STATIC_EXTERNAL_RECHECK.json. Arrow emitted nonfatal sandbox CPU-probe warnings. All seven figures were visually inspected.

## 11. Results

S2-C had higher continuous net than equal on four policies, rolling on two, and EWMA on two. Every policy had a classical comparator with higher net. EWMA had lower ES95 and drawdown than S2-C across the five. No model-ready stock review lacked corrected classical support. [Slide findings](SLIDE_READY_FINDINGS.md)

## 12. Reproduction

Restore the registered archived inputs in a separate research workspace with the original sealed parent. Use the build command and exact setup in [the reproduction guide](BASELINE_REPRODUCTION_AND_QA.md). The release hashes and numerical account data can be verified in place.

## 13. Git status

Remote fetched. HEAD and upstream matched with 0 ahead and 0 behind. No commit or push. The extension and prior parent are local, untracked material in the shared runs tree. Unrelated staged/untracked work was preserved.

## 14. Limitations

The publication clock is assumed; first release and vendor revisions are unobserved. The model predicts magnitude. Survivor membership, estimated execution costs, unverified real quotes and locates, serial correlation and previously inspected market windows limit inference.

## 15. Human review

The inherited static hold remains open. Select .venv/bin/python, restart Pylance and refresh Problems for manual editor confirmation. No strategy or sizing selection is authorized by this diagnostic.

## 16. Handoff

The presentation summary and figure index are ready to use. The short Q1 comparisons use 61 sessions, and the R07 fresh account has zero trades under all four sizing methods.

## 17. Artifact inventory

The primary files are ACCOUNT_PERIOD_SCORECARD.csv, BASELINE_VS_S2C_PAIRED_DELTAS.csv, DAILY_NAV_ALL_ARMS.parquet, LONG_SHORT_COST_ATTRIBUTION.csv, SIZING_EXPOSURE_TURNOVER.csv, TRADE_EPISODE_DISTRIBUTIONS.csv, SOURCE_READINESS_AND_Q_COVERAGE.csv, QA_RECEIPTS.json and seven paired figure formats. All remain local; [output hashes](OUTPUT_HASHES_SHA256.txt) enumerate the complete deliverable.
