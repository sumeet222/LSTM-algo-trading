# Codex Session Report

## 1. Session metadata

November 28, 2026, Eastern time. Codex reconstructed the repository research history for review against the team's historical conversations. Branch `feat/track-a-data-intake`, starting and ending HEAD `95e8e5a62b4a7e04c1f1fd69d00536adf5b73c8a`. No commit, PR or issue. At start the index contained 1,322 staged additions and porcelain status showed 15 untracked entries. This session added an untracked documentation directory and this untracked report.

## 2. Executive summary

The seven documents trace the transition from four-hour cross-sectional signed ranking and the course USA500 question to absolute move forecasting, independent directional trading, feature-availability repair and the November 25 five-policy freeze. The register identifies 58 research families. The CSV contains 3,659 mappings to 3,582 revision/path pairs. It includes the partner pilot at its own revision. The economic record includes the early three, the original five and the distinct repaired five.

## 3. Research/protocol impact

Documentation and recovery only. The universe, inputs, target, costs, splits, horizon, selection and final-test protocol have their historical definitions. The session ran zero experiments, fits, strategy screens or funded replays. All measurements quoted are historical. The later period had been inspected in earlier work.

## 4. Files created

All seven requested files are in `research_history_reconstruction/`.

| File | Purpose and use |
|---|---|
| MASTER_EXPERIMENT_INVENTORY.md | Family-level methods and findings, original IDs and run links. Includes exact scientific and funded scorecards and a 40-ID native signal crosswalk. |
| RESEARCH_CHRONOLOGY.md | Dated research events, market periods, corrections and freezes. |
| RESEARCH_DECISIONS_AND_CONCLUSIONS.md | Documented motives, empirical findings, alternative explanations and limits to inference. |
| LITERATURE_AND_CITATIONS.md | Project references grouped by their contemporary use. Includes papers, benchmark definitions and source-provider citations. |
| EXPERIMENT_SOURCE_INDEX.csv | Family-to-source mappings carrying date, role, revision, record locator, evidence status and availability. |
| MISSING_EVIDENCE_AND_CONFLICTS.md | Conflicting definitions, unavailable evidence, reproduction limits and questions requiring conversations. |
| HANDOFF_FOR_CHATGPT.md | Primary reading order and reconciliation procedure. |

This dated Markdown session report is the additional repository-mandated handoff.

## 5. Files modified

No project source code or existing document was edited. During index assembly a temporary writer reused its destination variable and wrote CSV bytes to `artifacts/hf20_hf1m_long_v1/p028_approved_runs/A8_immediate_diagnostics/refit/selected_development/cases.parquet`. The index was copied to its correct destination. The affected Parquet was recovered from the intact combined `refit/cases.parquet` in the same archive. It already contained every original development record. Filtering its role, removing the combined-only role field and restoring original local case IDs reverses the consolidation recorded in `src/lstm_data/state_screen_cases.py`. The same operation independently produced byte-identical copies of the intact A7 and A12 sibling files before restoration of A8. The A8 candidate was checked before writing and the restored on-disk file was checked afterward. Both were exactly 41,830 bytes with SHA-256 `19c2d8842f357385eb78a9ad1e42dae1f8a19a2c6522eeb524345491066c4092`. This agrees with the historical A8 artifact inventory and P028 final inventory. The file's filesystem modification time now reflects recovery. No case selection, diagnostics, forecast calculation or training was rerun.

## 6. Files deleted, renamed, or moved

None.

## 7. Critical functions, classes, variables, and config keys

No software interfaces changed. In the CSV, `experiment_id` maps to an inventory heading. `source_path` is relative to the repository root at `revision`. `locator` gives the table row, section, configuration or other evidence cue. `family_status` and `evidence_status` distinguish a family's scientific status from the role of a particular record.

## 8. Data/schema/provenance changes

No market observations, generated research numbers or scientific schemas changed. Track B evidence is identified by commit `1faa33fcf275f94f8c84483eb52278dbf5907c3e`. Original scientific fold weights differ from the later descriptive metrics. The inventory preserves both and identifies the population behind each. Working-tree sources include files absent from HEAD.

## 9. Dependency/environment changes

None. Used the repository's existing interpreter and Pylance distribution.

## 10. Commands and tests run

- Inspected `git status --short --branch`, `git branch --show-current`, `git rev-parse HEAD`, `git remote -v`, `git fetch --all --prune`, and `git rev-list --left-right --count 'HEAD...@{u}'`. Fetched branch ahead/behind 0/0.
- Used recursive filename enumeration, targeted `rg`, structured CSV/JSON/Parquet reads, and `git show` for partner records. The working-tree file survey contained 81,608 paths, including 1,704 Markdown paths across originals and historical copies.
- Documentation smoke check verified all 58 family IDs, all 3,582 source objects including Git-backed ones, and all 442 local Markdown link instances in the seven-file packet. Each of the 59 experiment directories and all six run directories has an indexed record. Of 165 pre-existing session reports, 163 are indexed, with two editor-only handoffs outside the scientific scope.
- Compared archived final scientific and transfer scorecard entries to the inventory. Matched the development, continuous and fresh-Q1 figures and continuous-account side, cost, exposure, Sharpe and drawdown figures for all five. Confirmed 216 screen and 120 variant rows, 15 annual/quarter records and 10 later full-path records. Verified all 139 files in the R3 bundle manifest and all four original F24 bundle components against historical hashes.
- Full static check (standard output and error captured separately in temporary storage):

```sh
env PYTHONDONTWRITEBYTECODE=1 NODE_OPTIONS=--max-old-space-size=6144 .venv/bin/python scripts/check_python_types.py --pylance-dist "$HOME/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist" > /private/tmp/hf_history_static.json 2>/private/tmp/hf_history_static.err
```

Pylance 1.1.414 analyzed 977 Python files, reporting **29 errors, zero warnings** in existing replication sources/tests and the rapid R01 deep-dive module. The repository-wide zero-error gate remains **HOLD**. None of the new deliverables is Python. For editor verification, select the repository's `.venv/bin/python`, reload the VS Code window or restart Pylance, and compare the refreshed Problems list at the repository's existing basic severity to the CLI. Final editor confirmation is human-owned.

- Reviewed working-tree diff and status, checked documentation formatting, references, paths and the SHA of the recovered historical file. No model or trading test suite was invoked.

## 11. Experiment/results summary

This session did not execute a research experiment. The archived final S2-C equal-year magnitude IC is 0.33123597687174317. The five independent frozen R3 accounts sum to −$3,537.21 after $10,358.55 in modeled costs for January 2025 through March 2026. The predictive and trading results have different units, populations and baselines.

## 12. Reproduction instructions

Read the chronology and follow inventory links. On another machine, transfer the cited local research archives in addition to checking out the stated commit. For partner sources use `git show <revision>:<source_path>` with fields from the CSV. Verify the final R3 manifest's per-file size and SHA-256 and the F24 checkpoint/recipe/calibration/phases in `FORECAST_READYNESS_AND_VINTAGE.json`. Use the original scorecard rows identified in the master inventory. Reading and checking the packet requires no model run, trading execution or market credentials.

## 13. Git / collaboration status

Branch stays aligned with its fetched upstream at the starting SHA. The pre-existing staged additions and untracked prompts, session reports, experiment and run directories belong to the existing workspace. New packet and session report remain untracked. The old index is substantial and must be protected. If the team later authorizes a documentation commit, stage the two new paths explicitly and commit only those paths, then review the commit against its parent before any push.

```sh
git add -- research_history_reconstruction/ reports/codex_sessions/2026-11-28_144600_hf20_research_history_reconstruction.md
git commit --only -m "Document HF20 experimental history and evidence" -- research_history_reconstruction/ reports/codex_sessions/2026-11-28_144600_hf20_research_history_reconstruction.md
git show --stat --oneline HEAD
```

Fetch again before pushing. A path-limited commit would preserve other staged entries. Source availability on another machine still depends on the separately held historical bundles.

## 14. Known issues, risks, and limitations

The earlier 2025 and early-2026 inspections, fixed surviving universe, conditional source eligibility, missing market arrival/borrow/quote evidence and separate replication preprocessing prevent broader inference. Several prompts describe abandoned or gated work. Some narrative reasons and attachments are absent. The 29 static errors are outside this documentation task. The P028 recovered artifact has its original bytes and a new modification timestamp.

## 15. Decisions requiring human or teammate review

Recover dated discussion of the original course objective, trade-off between ranking and magnitude, operational S2-C choice, options priority and informal approvals. Preserve any incompatible recollections with attribution. Research freezes remain in force.

## 16. Next recommended steps

Reconcile the marked conversation questions against historical messages. Review each empirical statement for its source, sample and freeze before using it in the final course report. Arrange archive access for the other contributor when preparing the submission.

## 17. Artifact inventory

The seven untracked documentation files and this untracked session report are the deliverables. No plots, checkpoints, scorecards or raw datasets were added. Local scratch validation material remains in temporary storage. The source index points to the original objects and records their local or Git availability.
