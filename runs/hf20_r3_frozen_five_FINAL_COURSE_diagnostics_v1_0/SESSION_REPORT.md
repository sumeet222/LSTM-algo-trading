# Codex session report · final five course diagnostics

## 1. Session metadata

November 25, 2026. Branch `feat/track-a-data-intake`, starting and ending HEAD `95e8e5a62b4a7e04c1f1fd69d00536adf5b73c8a`. User requested final course diagnostics under contract HF20-R3-COURSE-FINAL-DIAGNOSTICS-v1.0. The tree already held 1,322 staged additions and 13 untracked entries in the normal collapsed view. The current master places the session report in this single deliverable directory.

## 2. Executive summary

The funded economic analysis covers 45 policy-period scorecards and five strategy profiles. The later-only investigation includes 860 continuous openings and 175 separate fresh Q1 openings. The 16-slide storyboard uses the actual linked figures and datasets. [Executive summary](EXECUTIVE_SUMMARY.md)

## 3. Research and protocol impact

The analysis uses the existing five IDs, target, weights, signals, repaired inputs, costs, calendars, execution and intervention parameters. Standard development statistics include trade wins and losses. Only the two later account designs enter the retrospective price, stop and regime functions. The evaluation is a retrospective description of previously examined dates.

## 4. Files created

All session publications are here. The [output manifest](OUTPUT_MANIFEST.json) provides one relative path, byte count and SHA-256 per file, plus plot dependencies. Files in source_snapshots are byte-identical copies. Generated tables cover account, side, episode, period, instrument, market and forecast observations. The code directory contains reusable entry points, tests and execution logs. The figure index, 16-slide storyboard, five profiles and source inventory guide presentation use.

## 5. Files modified

Only new files within this diagnostics directory were edited while validating the deliverable. Original research source code, parent outputs and frozen records were rechecked against their fingerprints.

## 6. Files deleted, renamed or moved

None in the original project or prior work.

## 7. Critical interfaces

`common.canonical(design)` reads original R3 funded rows for the five IDs. `events.Trace` observes the genuine Funded engine; its ordinary development mode gathers quantities, costs, episode clocks and terminal inventory. Later mode additionally records stop reviews. `standard.run()` computes standard statistics by account and true calendar boundaries. `mechanisms.run()` rejects any development episode and computes mature retrospective labels up to March 31 only. `supplement.run()` measures observed minute closes between actual reviews. `audit.run()` reconciles accounting, clocks, identities and eligibility. `run_diagnostics.py verify` reads hashes. Rebuild mode stages results in a new directory.

## 8. Data, schema and provenance

Keyed populations are account/design/session, physical account/ticker/entry minute, order/fill minute, and model stock/origin. The prospective input receipt convention is bar end plus two minutes. Original first-publication and revision histories are unavailable. R3 calibration uses earlier history and a pre-2025 later lock. Split-consistent diagnostics and signed physical action accounting have different bases. [Input inventory](INPUT_INVENTORY.md) · [Source register](SOURCE_COPY_MANIFEST.csv)

## 9. Dependencies and environment

The repository virtual environment supplied all existing dependencies. No project dependency, secret, environment file or setup route changed. [Version record](code/requirements_or_environment.md)

## 10. Commands and tests

From the root, set `R=runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0` and `export PYTHONDONTWRITEBYTECODE=1`. The completed stages used `.venv/bin/python -B "$R/code/common.py"`, `events.py DEVELOPMENT`, `events.py LATER`, then `standard.py`, `comparison.py`, `mechanisms.py`, `supplement.py`, `audit.py`, `figures.py` and `reports.py`, each via the same interpreter and code directory. Independent account traces also checked the full native order aggregates. The development trace initially caught floating-point noise in the nonmonetary peak-sector ratio. Exact cash and P&L tests remained in force. Arrow emitted sandbox CPU-probe warnings.

```bash
.venv/bin/python -B "$R/code/test_diagnostics.py"
.venv/bin/python -B -m pytest -p no:cacheprovider -q runs/hf20_r3_full_reselection_36_120_five_later_v1_0/test_reselection.py tests/hybrid_screen_v02/test_hybrid.py runs/hf20_pit_feature_repair_2021_2026_v2_0/test_repair.py runs/hf20_final_p1_v1_2_recovery/test_policy.py runs/hf20_final_p1_v1_2_recovery/test_continuity.py runs/hf20_final_p2_frozen_five_v1_0/test_evaluation.py
.venv/bin/python -B "$R/code/check_types.py"
.venv/bin/python -B "$R/code/check_types.py" --whole
.venv/bin/python -B "$R/code/seal.py"
.venv/bin/python -B "$R/code/run_diagnostics.py" verify
```

Ten new diagnostic tests and 95 frozen regression tests passed. The full check covers 957 Python files. All 13 diagnostic modules passed the installed basic profile with zero errors. The prior repository-wide hold reflects 32 pre-existing errors outside these modules. For editor verification, select the root virtual-environment Python, restart Pylance and refresh Problems. [Test output](code/tests.log) · [Frozen regressions](code/frozen_regression.log) · [Full static receipt](STATIC_QA.json)

## 11. Experiment results

All 6,885 account-days and 3,616 closed lifetimes reconcile. M05 moved from +$13,401 development to −$5,328 later, with −$5,278 of later attribution on shorts. BN-M02’s carried and fresh Q1 results were +$2,765 and +$506. R07 had one short among eight continuous openings and no fresh trades. Each result uses separate funded accounts. [Comparison](CROSS_PERIOD_COMPARISON.md) · [Exit and source QA](QA_AND_RECONCILIATION.json)

## 12. Reproduction

Restore the hash-registered archives, use the pinned environment and run the documented verify or rebuild command. A fresh reconstruction starts in an unused sibling under runs and checks completed stages on resume. [Reproduction guide](REPRODUCE.md)

## 13. Git and collaboration

The remote was fetched. HEAD and upstream matched at start and end, ahead/behind 0/0. Pre-existing staged content and unrelated untracked material remain in place; this new directory is untracked. The master directs this deliverable to remain local. A teammate can archive the sealed folder alongside its registered inputs. No commit, push or branch integration occurred.

## 14. Limitations

The original development order hash covers the 120-book population; a historical five-only development hash is unavailable. Checkpoint-native per-account order aggregates, counts, cash, inventory, closure records and daily paths supply independent five-account checks. Later full order digests match. Original timestamps are assumed and simulated prices lack quotes and locates. Fixed survivor membership, previously inspected outcomes, shared exposures, censoring and proxy selection limit inference. [Methods](METHODS_AND_LIMITATIONS.md)

## 15. Human review

The project-wide static hold and manual editor refresh remain distinct from the empirical gates. Provider first-publication proof is unavailable. The course presentation should retain both limitations.

## 16. Handoff

The [storyboard](PRESENTATION_STORYBOARD.md) and [common slide table](presentation_assets/slide_tables/metric_comparison.csv) are ready to use. Any authorized future diagnostic belongs in a new versioned extension. No strategy or forecast changes were made.

## 17. Artifact inventory

[Figure index](FIGURE_INDEX.md), [policy evidence matrix](later_mechanism_diagnostics/FAILURE_EVIDENCE_MATRIX.md), [snapshots and source hashes](SOURCE_COPY_MANIFEST.csv), [financial checks](QA_AND_RECONCILIATION.json), [stage status](STAGE_STATUS.json), [runtime and memory](G5.json) and [full output inventory](OUTPUT_MANIFEST.json). All deliverables remain local and uncommitted.
