# Codex session report · market-state dependence

## 1. Session metadata

November 25, 2026. The requested work was the HF20-R3-COURSE-DIAGNOSTICS-MARKET-STATE-v1.0 addendum. Branch `feat/track-a-data-intake`, start and end `95e8e5a62b4a7e04c1f1fd69d00536adf5b73c8a`. No issue or pull request was assigned. The existing tree contained 1,322 staged additions and 15 collapsed untracked entries including the prompts, prior local reports and runs. The session report lives in this extension to respect the addendum's single permanent destination.

## 2. Executive summary

All six state axes cover all 311 sessions. Five continuous and five independently funded fresh books reconcile to their original daily NAV. Neutral-direction days contained the largest supported short-dollar losses in four strategies. Long-side results varied by strategy. R07's one short provided too little evidence for a conditional comparison. The study includes 15 original figures in two formats, 10 side profiles and a slide guide.

## 3. Research impact

The existing unsigned 240-minute magnitude forecast, frozen policies, exits, entry gates, sizing, dates, universe and costs supplied every trading outcome. The new retrospective taxonomy describes states known before the open. Earlier prices supply feature warm-up only. Repeated inspection and the fixed panel limit generalization. No final-test selection, model fitting or strategy optimization took place.

## 4. Files created

All new study files reside under the sibling extension `market_state_2025_2026_v1_0`. [The output inventory](OUTPUT_MANIFEST.json) gives each path, file type or schema, size, SHA256 and lineage. The account tables cover full ledgers and aggregates, entry cohorts, actual path transitions, stops, source eligibility, cost and concentration diagnostics. The state tables provide the calendar, breadth and proxy components, conditionals and opportunities. The provenance directory contains preserved predecessor bytes, source-code locks and checks.

## 5. Files modified

The parent `README_START_HERE.md`, `FIGURE_INDEX.md` and `PRESENTATION_STORYBOARD.md` each gained a relative link. The parent `OUTPUT_MANIFEST.json` registers the extension and current navigation hashes. Each previous navigation file and the previous manifest are preserved byte-for-byte in `provenance/`. The predecessor sizing verifier's byte locks on its then-current figure index and storyboard remain historical. Use the current verifier for the new navigation state.

## 6. Files deleted, renamed or moved

None.

## 7. Important interfaces

`inputs.verified_daily` independently validates all original fields, funding and financial bridges before state analysis. `states.classify` accepts aligned market returns, stock returns and the XNYS calendar and emits prior-close features and explicit unknown categories. `attribution.episodes_and_paths` uses physical identifiers and verified fill portions to reconstruct each holding's gross price changes. `summaries.run` builds the distinct held-day and cohort views with period frontiers and support flags. `figures.charts` rereads each display CSV before rendering. `run_market_state_diagnostics.py verify|reproduce` is the release entry point.

## 8. Data, schema and provenance

The locked SHA256 inventory covers 626 bindings. The repaired R3 feature-store manifest digest is `298cd2b2e3253e8a82dc2c2340fe26475ffc986094c0301412a36d95186cd68f`. The original replay daily ledger digest is `98f140f7a48729dbaa59a4c6ab72624c118bca1cfe5eb2d68b0a43beb62ea632`. Keys separate design, exact account ID and XNYS session. Physical events add ticker and entry minute. Times are UTC epoch minutes in source and Eastern-aware timestamps in published tables. The price proxy uses authentic, forward split-adjusted closing prices. The funded economic results preserve signed dividend and borrow effects.

## 9. Environment

The repository virtual environment supplies all dependencies. See [versions and numerical receipts](provenance/verification.json). The local Apple Arrow CPU-probe warnings did not affect decoding or comparison.

## 10. Commands and tests

With `X=runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0/extensions/market_state_2025_2026_v1_0`, the exact static commands were `.venv/bin/python -B "$X/code/check_static.py"` and `.venv/bin/python -B "$X/code/check_static.py" --whole`. The ten study modules returned zero errors and warnings. The full 977-file scan found the same 36 external errors as the preceding sizing-extension scan, with identical file, location and message signatures. Project-wide static acceptance remains on hold. Select the repository's `.venv/bin/python` in VS Code, restart Pylance and refresh Problems for the separate human editor check.

The seven new and 102 inherited regression tests all passed. Independent temporary reconstruction matched 37 tables and all 15 rendered PNGs. Original-quote arithmetic matched all 2,572 fills on 2,556 paid orders. Every primary and secondary axis reconciled. [Exact commands](REPRODUCE.md) · [Tests](provenance/pytest.txt) · [Rebuild](provenance/reproduction.txt)

## 11. Results

The continuous sample contains 860 entries, 842 resolved episodes and 18 terminal open positions. Fresh Q1 contains 175 openings, 157 resolved and 18 open. In 624 continuous episodes the held direction differed from the entry direction on at least one day. All five real account paths, annual splits and distinct fresh comparisons are available. Results are exploratory. [Observed side results](FINDINGS_BY_STRATEGY_LONG_SHORT.md)

## 12. Reproduction

Restore the SHA256-bound archives in their relative locations and install the repository environment. Run the verification and temporary reproduction commands in [the reproduction guide](REPRODUCE.md). No credentials or new data acquisition are needed once the archived inputs are present.

## 13. Git and collaboration

The remote was fetched using `git fetch --all --prune`. Ahead/behind was 0/0. The extension and edited parent run are untracked within the existing local runs tree. The session left all pre-existing staging and untracked work intact. The addendum forbids a commit or push, so the deliverables remain local. Coordinate any later transfer using the exact manifests.

## 14. Issues and limitations

The broad USA500 and SPY archives end in June 2025. The fixed 20-name survivor panel was the required fallback. Unobserved publication/revision histories, modeled fill costs, prior inspection, shared dates and sparse episode cells limit interpretation. Financial and causal checks passed. The independent project-wide static hold is described in section 10.

## 15. Human review

The editor Problems refresh remains a human verification. The evidence supports a retrospective course presentation. A prospective rule would require new authorization and new data.

## 16. Handoff

Use the [presentation guide](PRESENTATION_GUIDE.md) and [figure index](presentation_assets/SLIDE_FIGURE_INDEX.md) for slides. Pair each supported dollar figure with invested days or exposure. Use the episode win-rate and closure counts separately.

## 17. Artifact inventory

[State tables](state_tables/) · [Account tables](account_tables/) · [Figures](figures/) · [Slide assets](presentation_assets/) · [Frozen input manifest](INPUT_MANIFEST.csv) · [Release manifest](OUTPUT_MANIFEST.json). All are local research artifacts under the existing diagnostics directory.
