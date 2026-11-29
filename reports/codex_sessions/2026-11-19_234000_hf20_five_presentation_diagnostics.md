# Codex Session Report

## 1. Session metadata

November 19, 2026, America/New_York. Codex executed the frozen-five presentation and forecast diagnostics instruction on branch feat/track-a-data-intake. Starting and ending HEAD is 95e8e5a62b4a7e04c1f1fd69d00536adf5b73c8a. The tree already had 1,322 staged additions, untracked research prompts, reports and runs. This session added a local diagnostics namespace and this report. No issue, PR, commit or push.

## 2. Executive summary

Published 48 slide-ready figures, 46 CSV files, five strategy profiles and a 16-slide storyboard under runs/hf20_final_five_presentation_and_lstm_diagnostics_v1_1/. The 2025 and Q1 2026 unsigned forecast retained matched MSE skill against the stock/slot reference. Native short direction was weak in 2025 and long direction was weak in Q1. A native source gate explains the dormant 2025 BN-D04 account.

## 3. Research and protocol impact

This is a retrospective diagnostic of an existing freeze. Source-observed absolute endpoint returns are labels for analysis and never enter a funded decision. Reused the original 20-stock universe, model bundles, horizon, feature fields, funding, costs, timing, account definitions and selection policy. No training, new inference, threshold selection or later-period portfolio reruns. All observations end March 31, 2026. Development was repeatedly selected, and both later periods have the previously disclosed access-history qualifications.

## 4. Files created

The run's HANDOFF_QA.json enumerates every delivered file with relative path, bytes and SHA-256 excluding its own self-hash. README_START_HERE.md, METRIC_DICTIONARY.md, SOURCE_COVERAGE_AND_CENSORING.md, EXECUTIVE_FINDINGS.md, LSTM_FORECAST_EVALUATION.md, FAILURE_DIAGNOSTIC_MATRIX.md and PRESENTATION_STORYBOARD.md contain the narrative. FIGURE_INDEX.md links every chart. The tables, data, figures, profiles and code subdirectories hold the numerical and reproducibility assets. RUN_COMMANDS.md explains independent reproduction. This session report is the separate repository-required collaboration record.

## 5. Files modified

The session edited only files it created. Earlier P1, P2, source, model and accounting artifacts retain their original identities. The local virtual environment gained the chart renderer.

## 6. Files removed or moved

No prior repository file was removed or moved. Temporary historical mmap files and this run's transient Python bytecode were released after use.

## 7. Critical interfaces and invariants

accounts.run differences continuous dollar accounts and calls the existing frame_stats. forecast.later checks the frozen F24 source bindings, regenerates calendar endpoints, and reuses source_movements. development.Trace observes individual funded fills and quote levels of the five development lanes. later_episodes.recover_clocks conditions on originally booked physical episodes and solves observed daily position-minute and position-age constraints without running a later funded book. attribution.bridge_flow identifies an episode amount when its edge uniquely bridges archived side/time and ticker/year balances. synthesis.run keeps opening-period event studies and closing-period realized distributions separate. seal.run verifies local links, image integrity, output size and the file inventory.

## 8. Data, schema and provenance

Read-only inputs are listed in INPUT_INVENTORY.md, tables/INPUT_ARTIFACTS.csv and tables/RECEIPTED_MODEL_AND_MARKET_INPUTS.csv. The run stores one compressed research forecast panel, a compact position-episode panel, daily chart series, example traces and limited intermediate evidence. Monetary tests use original Decimal values. Derived display values use floating point after reconciliation. Exchange-local session labels and physical UTC-minute identities retain both holiday and overnight gaps. Distinct funding-design keys prevent splicing carried and fresh Q1 positions.

## 9. Dependencies and environment

Used the repository .venv interpreter. Added matplotlib==3.10.8 and its required plotting dependencies locally because the environment lacked a static renderer. The run-specific code/requirements-figures.txt and RUN_COMMANDS.md document this dependency for collaborators. The original experiment environments, pinned model artifacts and code were preserved.

## 10. Commands and tests

The run's RUN_COMMANDS.md lists the stages in dependency order. The last focused invocation was PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q runs/hf20_final_five_presentation_and_lstm_diagnostics_v1_1/code/test_diagnostics.py runs/hf20_final_p1_v1_2_recovery/test_policy.py runs/hf20_final_p2_frozen_five_v1_0/test_evaluation.py. All 24 tests passed. The ten new checks cover original hashes, clocks, genuine marks, loss scale, q, graph uniqueness, partial fills, splits, cross-year positions, cash-only treatment and financial/stock/month chains. Compact date-constraint and rendering smoke checks ran in the analysis stages. Arrow emitted sandbox CPU-probe notices without source-read failures.

## 11. Experiment results

The original five development traces matched 5,025 exact financial account-days and 2,527 archived closures. The model evaluation matched 80,260 original scientific rows, 34,260 in 2025, and 8,415 in Q1 2026. Mean magnitude rank IC was 0.333, 0.292 and 0.259 respectively. Matched stock/slot reference MSE reductions were 19.1%, 19.1% and 17.3%. MICRO-CROSS was the sole profitable 2025 book at +1.23%. All five lost in both Q1 funding designs. The funded 2025–26 records and prior qualifications remain authoritative.

## 12. Reproduction

Follow RUN_COMMANDS.md from the repository root with the original licensed inputs, cached risk matrices and prior sealed runs. Use an unoccupied sibling output path for a replica. A different machine will require the documented data and original artifact identities. The run does not fetch a fresh market corpus.

## 13. Git and collaboration status

Fetched the configured remote and verified zero commits ahead and behind upstream. Reviewed git status, unstaged diff, and existing staged summary. All new work remains uncommitted. No integration action is authorized by this task. Protect the pre-existing staged work before any separate future integration.

## 14. Known issues and limitations

Time and dollar counterfactuals have different support. Later exit minutes are uniquely identified for 417 of 444 closes across the two designs, and only 98 have identified episode net dollars. Capital, collateral and joint position ownership prevent reliable arbitrary allocation of the remaining charges. Annual full-account dollars and exposure remain observable. Full Q1 fresh and carried observations overlap in source time. Longer later horizons, a funded long-only comparison, per-lot fees for all historical accounts and a pristine holdout claim are outside this publication.

## 15. Decisions requiring review

Before using the charts for external submission, the authors should preserve licensed-data redistribution rules, window qualifications, the original magnitude target and the distinction between identifiable net trades and signed price outcomes. Human confirmation is required for the final VS Code Problems refresh. No research decision was left pending for this diagnostics run.

## 16. Handoff

Open README_START_HERE.md and PRESENTATION_STORYBOARD.md. For quantitative claims use the linked files and the corresponding denominators. Global engineering issues unrelated to this analysis remain separate from the frozen account and model checks.

## 17. Artifact inventory

The 48 PNGs include 47 SVG counterparts, with dense hexbin kept raster-only. Tables include matched baselines, calibration, rank IC, stock/sector contributions, actual account scores, gate counts, durations, identifiable best/worst trades and price event studies. There are no new checkpoints, slide binaries or deployment artifacts. The bundle is intentionally local. QA_AND_RECONCILIATION.json holds economic, source-clock and closure evidence. HANDOFF_QA.json records final measured size, stage times, image count and per-process peak RSS.

### Final engineering verification

The whole-tree command was `.venv/bin/python scripts/check_python_types.py --pylance-dist /Users/pradeepgupta/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist`. Its initial snapshot caught in-progress presentation type diagnostics. After corrections, `.venv/bin/pyright --project /private/tmp/hf20_diag_owned_profile.json --outputjson` passed all 15 new files with zero errors and zero warnings. The final same-profile whole-project command `.venv/bin/python /private/tmp/hf20_diag_delivered_batches.py` checked all 909 enumerated files in sorted groups of 100. It returned the same 32 external file/message error pairs documented before this work and zero warnings. The diagnostic code passes its static gate. Global release remains on HOLD. Select the repository .venv, use Pylance basic, restart the language server and refresh the VS Code Problems list for human confirmation.

The sealed bundle totals 22,286,362 bytes, of which 11,167,864 are images. Successful measured analytical stages total 228.5 seconds. Peak analytical process RSS was 791,461,888 bytes, and the temporary raw mmap used 312,552,000 bytes. Full publication wall time includes authoring, verification and retries. All 15 Markdown files passed local link verification and the complete PNG set passed image integrity checks. The 1,322 existing staged additions were retained. No new items were staged.
