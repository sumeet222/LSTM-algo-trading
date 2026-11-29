# CODEX MASTER EXECUTION PROMPT — HF20 R3 Final Course Strategies: Consolidated Results + Later-Period Diagnostics
## One permanent presentation-ready folder; ordinary analytics in BOTH periods, deep failure/event studies ONLY in 2025–Q1 2026

**Protocol ID:** `HF20-R3-COURSE-FINAL-DIAGNOSTICS-v1.0`  
**Prepared:** 2026-11-25  
**Place:** The root of the EXISTING HF20 repository; execute from that root.  
**Authorization:** RUN this entire diagnostic/archival/visualization task end-to-end. The five policies below are **permanently frozen as the course-submission algorithms**. No improvement, new candidate screen, parameter search, model training, new strategic trading experiment, or policy change is authorized. The final output must live under ONE NEW DEDICATED DIAGNOSTICS DIRECTORY; subsequent diagnostics for these five policies must be appended there in clearly versioned subdirectories or snapshots without replacing validated prior results. Reuse existing R3 repaired features, code, financial/account histories, and earlier diagnostics wherever valid. Work efficiently and make actual reproducible artifacts, not just a proposed plan.

## A. The critical scope separation (DO NOT CONFUSE)

| Analysis | R3 repaired 2021–2024 development | R3 repaired 2025–2026-03-31 later period |
|---|---|---|
| **STANDARD descriptive trading/performance analysis**: equity curves, monthly/yearly/quarterly net P&L, annualization, Sharpe/Sortino, volatility, drawdowns, benchmark/context, long/short, trades/win%, avg winner/loser, expectancy, holdings, costs, exposure, sizing/coverage, stock/sector, tables/plots | **REQUIRED** | **REQUIRED** |
| Development vs later comparisons of standard performance/behavior and forecast accuracy where source-supported | **REQUIRED as baseline** | **REQUIRED** |
| **DEEP FAILURE-MECHANISM DIAGNOSTICS**: retrospective 1/5/10/20-session post-entry and post-exit price labels, wrong sign, premature/protective stop, MAE/MFE and post-exit excursion, exit timing, entry/exit mechanism failure classifications, conditional market/regime diagnosis, detailed per-episode counterfactual-style **descriptions only** | **DO NOT RUN OR RECOMPUTE**; old historical diagnostic documents may be kept clearly labeled as archived references but are not this task's analytical population | **REQUIRED ONLY HERE**, for 2025 through the supported 2026-03-31 session, subject to right-censoring |
| Optimization, changing the freeze, new trading arms, fitted indicators or rules | **FORBIDDEN** | **FORBIDDEN** |

**Important nuance:** Standard *trade distributions and win/loss* are REQUIRED for BOTH periods, whereas deeper **why-failed** studies of each trade's subsequent 1/5/10/20-session trajectory and stop/excursion mechanisms are only for 2025–2026. The latter must not silently run on development or become a parameter selection process. The first stage should IMPORT valid 2021–2024 reports and RECOMPUTE only standard missing measures, not revive an old development failure research campaign.

**Dates/account populations:** Development **2021-01-04–2024-12-31** (1,005 XNYS sessions per original R3 run). Later **2025-01-02–2026-03-31** continuous funded account, with cash, inventory, borrow, signed actions and collateral carried across December 31. Also **2026-01-02–2026-03-31 fresh-start** independently funded accounts, with empty initial inventory and initial NAV $100k, as SECONDARY different account populations. Separate 2025 and Q1 carried returns from one continuous 15-month NAV path, and show Q1 fresh in a separate comparison. Never splice fresh into the continuous path; never double-count carried Q1. Confirm exact sessions/frontier in source manifest, not inferred from prompt. Development and later books are distinct independently funded $100k portfolios, not one 2021–2026 trading account. Each of the five strategies has its OWN independent account in each account population; summing five $100k profits and calling it one $100k portfolio is prohibited.

## B. Immutable FINAL five — source freeze supersedes any numbers here

Locate, hash and honor the **actual successful R3 36→10→120→five freeze** (`NEW_FIVE_FREEZE.json` and `NEW_FIVE_REPLICATION_SPEC.md`), plus account scorecards and receipts. The five exact new identities are:

1. `R07_W2-B_J1` — R07 native, W2 cadence, B exit, J1 intervention.
2. `BN-D04_W2-B_L2` — BN-D04 native, W2 cadence, B exit, L2 intervention.
3. `M05_F4-B_J1` — M05 native, F4 cadence, B exit, J1 intervention.
4. `M06_F4-B_L2` — M06 native, F4 cadence, B exit, L2 intervention.
5. `BN-M02_F4-B_L2` — BN-M02 native, F4 cadence, B exit, L2 intervention.

**These are NOT the earlier set of five** (`BN-D04_W1-C_S1`, `M05_F4-B_J1`, `MICRO-CROSS-60_W2-B_L2`, `M04_F4-B_BASE`, `BN-D05_F4-B_H1`). Only one account ID overlaps the old set. In particular the BN-D04 cadence and exits have changed. Older reports/plots/ZIPs may offer diagnostic methodology and code templates, **but their old-five economics MUST NOT be copied into the new-five scorecards or presented as R3 results**. Also do not take the archived original-R0/R2 2021–2024 account NAV as the new R3 development baseline. The **new R3 funded account paths** are authoritative for BOTH periods.

S2-C LSTM forecasts **absolute endpoint log-return magnitude over 240 scheduled XNYS trading minutes**, *never signed direction*. Native price/volume scores choose long/short; frozen original model, forecast receipts, stock/slot/fold reference `b`, floor, `q=clip(b/max(m_hat,m_floor),0.5,1.5)` choose within-stock size. Exits follow actual B/variant/cost/risk/physical engine. R3 is one frozen causal quality hierarchy: `EXACT_ORIGINAL → EXACT_RECOVERED_ASOF → OBSERVED_DAY_PROXY (R2) → STAT_ATR_PROXY and EXIT-ONLY neutral M fallback (R3) → MISSING_UNSAFE`; statistical or neutral exit fallback may **never** fabricate genuine signed entry momentum, native signal, confirmation, price/fill or model forecast. Preserve the historically as-of fitted proxy coefficients in 2021–2024, and pre-2025 locked coefficients in 2025–2026. No retroactive future calibration.

**Anchor totals for detection, not replacements for ledgers** (actual sourced receipts have priority):

| Policy | R3 2021–24 net | R3 dev Sharpe | R3 dev max DD | 2025 net | 2026 Q1 carried net | Q1 fresh net | Continuous 15-mo net | 15-mo Sharpe | 15-mo max DD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R07_W2-B_J1 | +$4,253 | .79 | 1.7% | +$610 | +$59 | $0 | +$669 | .38 | 1.0% |
| BN-D04_W2-B_L2 | +$10,563 | .77 | 3.9% | -$720 | +$318 | +$26 | -$401 | -.07 | 3.6% |
| M05_F4-B_J1 | +$13,401 | .63 | 6.4% | -$4,220 | -$1,108 | -$1,858 | -$5,328 | -.97 | 7.8% |
| M06_F4-B_L2 | +$8,850 | .60 | 8.0% | +$97 | -$48 | -$707 | +$49 | .03 | 3.3% |
| BN-M02_F4-B_L2 | +$10,204 | .55 | 7.8% | -$1,291 | +$2,765 | +$506 | +$1,474 | .28 | 4.4% |

The continuous later five accounts recorded **860 opening episodes** and costs/financial bridges per existing reports. Their source-coverage CSV was reported to show **71/1,028 (6.9%) later entry attempts first-rejected for missing data** (56 missing genuine momentum, 14 missing required six-hour confirmation source, one missing q/fresh price, zero ATR after R3). These counts are validation anchors only: independently query the actual R3 five-account `FEATURE_AND_ENTRY_COVERAGE.csv` and confirm exact denominator, account population and first-rejection classification; do not confuse unfilled submissions, no-signal timepoints, source flags and genuine attempted entries.

## C. Source inventory, prior work and reuse FIRST

Read repository `AGENTS.md` and local instructions, then use a fast filename/path search; do NOT assume these paths exist simply because they appear in an old prompt. Locate actual newest successful run using manifests/hashes rather than lexicographic directory name. Expected source family:

- `runs/hf20_r3_full_reselection_36_120_five_later_v1_0/` (or actual manifest-proven successful equivalent): `NEW_FIVE_FREEZE.json`, `NEW_FIVE_REPLICATION_SPEC.md`, `DEVELOPMENT_RESULTS.md`, `EXECUTIVE_SUMMARY.md`, `QA_AND_CAUSALITY.md`, `REPRODUCE.md`, `SCREEN_216_ACCOUNT_SCORES.csv`, `VARIANT_120_ACCOUNT_SCORES.csv`, `VARIANT_PROMOTION_AUDIT.csv`, `SCREEN_DAILY_NAV.parquet`, `VARIANT_DAILY_NAV.parquet`, `REPLAY_2025_Q1_2026_ACCOUNT_SCORES.csv`, `REPLAY_ANNUAL_QUARTER.csv`, `REPLAY_DAILY_NAV.parquet`, `REPLAY_SIDE_COST_EXPOSURE.csv`, `FEATURE_AND_ENTRY_COVERAGE.csv`, order/fill/position/episode events and finance QA. **Use the actual files that exist, not a promised artifact name.**
- `runs/hf20_pit_feature_repair_2021_2026_v2_0/` (or manifest-proven equivalent): R3 immutable feature store, quality codes, repair approximation audits, legal availability assumptions and calibration-vintage receipts.
- Earlier presentation/diagnostic prompts (methodology only; carefully adapt to NEW five and R3): `HF20_Final_Five_Development_vs_OOS_Presentation_and_Failure_Diagnostics_Codex_Prompt_v1.0_2026-11-19.md`, `HF20_Final_Five_Presentation_Trading_and_LSTM_Forecast_Diagnostics_Codex_Prompt_v1.1_2026-11-19.md`. A previous diagnostics folder or `hf20_final_five_presentation_and_lstm_diagnostics_v1_1.zip` may exist; if so **copy only legitimate reusable template/definitions and optionally an archival reference**, never misattribute its old-account numbers.
- Root research/financial source rules: `HF20_Hybrid_Trading_Methodology_and_Frozen_Parameters_v0.2_2026-11-12.md`, the R3 full-reselection master execution prompt, the point-in-time repair prompt, frozen original S2-C forecast/validation manifests and original 2021–2024 F21–F24 model outputs.

**Archive prior useful results INTO the new ONE folder:** For each of the five NEW identities, bring all extant correct **R3 2021–2024** account summaries, R3 annual returns, R3 standard long/short side tables, costs, source coverage, episode counts, existing NAV/drawdowns/curves and original QA receipts into `source_snapshots/` as **byte-for-byte copies**, or use a hard/symlink **only if portable and explicitly marked**; prefer copying small scorecards and reports, not entire multi-gigabyte market stores. Also copy relevant new-five **2025–26** evaluation reports/metrics/manifest for self-contained reference. Maintain `SOURCE_COPY_MANIFEST.csv` with exact origin, sha256, copied path, account IDs, feature view, data period, schema and whether used for a report. For huge raw Parquet or immutable market source, leave in place and include a full path/hash/read command in manifest; *single folder of all DELIVERABLES*, not duplication of the whole data lake. Do not copy old-five reports as “new five” records. Optionally keep a small old-five methodology folder clearly labeled `reference_only_OLD_five_not_R3_final/` or link to external originals through inventory. Duplicated summaries must have documented precedence; chart/data used should derive from one canonical account ledger per account and period.

**Explicit objective:** Even if the 2021–2024 account results exist scattered across prior locations, the new folder must contain the COMPLETE ordinary historical analysis for the NEW five (reused or re-created), not only external links. The reader should be able to browse one folder and find both periods' comparable economic tables, NAV curves, drawdowns, ordinary trade statistics, source coverage, LSTM sizing/forecast descriptive summaries, methodology, and figures. Preserve machine-readable chart series and scripts for later course slides.

Do not silently ignore absent source tables; inventory with `FOUND/RECONSTRUCTABLE/UNOBSERVABLE_AT_SAVED_GRAIN/HOLD`, exact file paths, size, model/feature vintage, period, account ID, keys, row counts, actual timestamps and digest. Do not auto-retrain S2-C, refit any proxy, re-create 216/120/648 accounts, or construct an unrun portfolio from selected account returns. If standard tables for a chosen new-five development account were not persisted, extract that account's actual R3 path from 216/120 archived paths, or perform ONLY a precise, frozen **same-account diagnostic replay** with exact order/NAV parity. Likewise later account event details: extract existing ledger first, exact-parity replay of ONLY the five if needed. Do not modify prior results or economic rules to make parity pass.

## D. Permanent SINGLE output directory and project organization

Create an unambiguous new folder under repo root:

`runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0/`

If it already exists from a partial SAME contract, resume/checkpoint safely; if it contains a different contract, create a versioned next suffix and document. **All new outputs and copied small source reports must be INSIDE this directory.** It is the permanent landing area for further diagnostics: any future run must use a **new `extensions/YYYY-MM-DD_<topic>_vN/` subdirectory** and update the root indices/manifests without altering prior immutable stage snapshots. Do not scatter new `.md`, CSV, figures, PDF, or scripts across other folders. If code cannot run within `code/`, place a thin packaged runner there and use existing modules read-only through imports; a targeted additive path outside the folder is allowed only if absolutely required and must be documented, diff-tested, and must not affect frozen strategy semantics. Do not Git commit, push, deploy or call a broker.

Suggested COMPLETE directory (names may be extended, but not silently omitted):

```text
runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0/
  README_START_HERE.md
  EXECUTIVE_SUMMARY.md
  METRIC_DICTIONARY.md
  METHODS_AND_LIMITATIONS.md
  CROSS_PERIOD_COMPARISON.md
  FINAL_FIVE_STRATEGY_RULES.md
  LSTM_MODEL_VS_TRADING.md
  LATER_FAILURE_MECHANISMS.md
  PRESENTATION_STORYBOARD.md
  FIGURE_INDEX.md
  REPRODUCE.md
  INPUT_INVENTORY.md
  SOURCE_COPY_MANIFEST.csv
  OUTPUT_MANIFEST.json
  STAGE_STATUS.json
  QA_AND_RECONCILIATION.json
  source_snapshots/          # byte-for-byte copies of valid relevant EXISTING R3 results
    original_freeze_and_receipts/
    repaired_feature_provenance/
    development_2021_2024/
    later_2025_2026/
    methodology_references/
  standard_analytics/        # both periods; one canonical table per metric
    tables/
      FUNDED_ACCOUNT_PERIOD_SCORECARD.csv
      NAV_DAILY.csv or NAV_DAILY.parquet
      NAV_MONTH_END.csv
      MONTHLY_QUARTERLY_ANNUAL_RETURNS.csv
      ACCOUNT_RISK_STATS.csv
      DRAWDOWN_SERIES.csv
      DRAWDOWN_EPISODES.csv
      LONG_SHORT_SIDE_ATTRIBUTION.csv
      LONG_SHORT_TRADE_STATS.csv
      CLOSED_EPISODE_STATS.csv
      CLOSED_EPISODES.parquet            # if genuine grain; otherwise source-linked digest
      HOLD_DURATION_STATS.csv
      OPEN_POSITIONS_AND_CENSORING.csv
      TOP_BOTTOM_TRADES.csv             # when trustworthy net per-episode
      STOCK_SECTOR_CONTRIBUTION.csv
      FEES_AND_BORROW.csv
      TURNOVER_AND_EXPOSURE.csv
      POSITION_SIZING_Q_AND_CAPS.csv
      ENTRY_EXIT_COVERAGE.csv
      DATA_QUALITY_AND_FALLBACK_USAGE.csv
      FORECAST_MAGNITUDE_SKILL.csv       # common standard model metric, if source supported
      FORECAST_CALIBRATION_AND_BASELINES.csv
      BENCHMARK_CONTEXT.csv             # only supported genuine benchmark, otherwise HOLD
      PERIOD_COMPARISON_MATRIX.csv
    figures/
      individual_NAV_and_drawdown_*.png/.svg
      aligned_cross_period_*.png/.svg
      monthly_annual_returns_*.png/.svg
      long_short_costs_exposure_*.png/.svg
      win_rate_average_win_loss_*.png/.svg
      histograms_duration_concentration_*.png/.svg
      source_coverage_fallback_*.png/.svg
      forecast_skill_q_*.png/.svg
    profiles/
      R07_W2-B_J1.md
      BN-D04_W2-B_L2.md
      M05_F4-B_J1.md
      M06_F4-B_L2.md
      BN-M02_F4-B_L2.md
  later_mechanism_diagnostics/  # ONLY R3 2025–2026-03-31 continuous + separately tagged fresh
    README_SCOPE.md
    ENTRY_AND_EXIT_EVENT_STUDY.md
    LONG_SIDE_FAILURES.md
    SHORT_SIDE_FAILURES.md
    STOP_BEHAVIOR_AND_EXCURSIONS.md
    MARKET_REGIME_AND_SIGNAL.md
    SIGNAL_VS_SIZING_VS_FRICTION.md
    SOURCE_AVAILABILITY.md
    FAILURE_EVIDENCE_MATRIX.md
    tables/
      LATER_EPISODE_EVENTS.parquet
      ENTRY_RETURNS_1_5_10_20_SESSIONS.csv
      POST_EXIT_RETURNS_5_10_20_SESSIONS.csv
      WRONG_SIGN_AND_CENSORING.csv
      PREMATURE_VS_PROTECTIVE_EXITS.csv
      MINUTE_CLOSE_MAE_MFE.csv
      STOP_SUBMISSION_AND_FILL.csv
      LATER_CONDITIONAL_MARKET_STATES.csv
      LATER_LOSS_CONTRIBUTOR_MATRIX.csv
      LATER_MISSING_FIRST_REJECTIONS.csv
      LATER_CAP_AND_SIZING_DECISION_TRACES.csv
    figures/
      later_trade_paths_*.png/.svg
      later_wrong_sign_exit_*.png/.svg
      later_regime_conditional_*.png/.svg
  presentation_assets/
    CHART_DATA_INDEX.md
    slide_tables/
    slide_figures/
  code/
    run_diagnostics.py
    test_diagnostics.py
    requirements_or_environment.md
  extensions/                # reserved future topic-specific diagnostic passes
```

Use portable relative paths in Markdown, titles and units on charts, and emit PNG (high-resolution readable) + SVG where practical. Do **not** generate the `.pptx` itself. Every figure should link to a raw machine-readable table; its caption must name period, account population, strategy, metric definition, denominator, and limitations. No manufactured zero rows for missing years/trades; show `N=0 / UNDEFINED`, not a fabricated Sharpe, win rate or average loss. Prefer concise plots that support course slides, rather than decorative repetitions. All five profiles in the same folder should link to both their standard and later-specific mechanism outputs.

## E. Stage gates — execute in order, with resumability and proof

### G0 — Authority, freeze and source QA

1. Find successful R3 run freeze and financial traces; verify five exact IDs against freeze; record SHA256 of code, configs, features, forecast and inputs, run IDs, source receipts and calendar dates in `INPUT_INVENTORY.md`. If unresolved discrepancies in policy identity, stop and report—not silently swap to old-five files.
2. Verify per-account start NAV $100k, development account 1,005 XNYS sessions, continuous later and fresh Q1 identity, source frontier, all applicable QA; look for original `AGENTS.md`. Record the fact both periods were previously examined and the survivor universe is selected.
3. Build a task matrix for every output file: `copied_verified`, `recomputed_exact_parity`, `computed_from_original_events`, `not_observable` or `blocked`. Preserve same source provenance in `SOURCE_COPY_MANIFEST.csv`/`OUTPUT_MANIFEST.json`.
4. Copy or register correct R3 past reports upfront, including **2021–2024** account base and intervention receipts + previous long/short/performance reports *only where those names/feature vintage match*. Begin `STAGE_STATUS.json` so restarts do not overwrite good outputs.

### G1 — Canonical ordinary result series, BOTH periods

Reconcile exact saved funded account daily NAV/cash/stock/claims and monthly/annual reports before visualization. For each of five policies produce:

- Separate development `2021`, `2022`, `2023`, `2024`, whole 4-year; later `2025`, `2026 Q1 carried`, whole `2025–2026 Q1 continuous`; `2026 Q1 fresh` separate and explicitly not in the continuous 15-month sum. Additionally 2023–2024 zoom for readability if useful.
- **Equity/NAV curves**, both raw $100k-start NAV and normalized index (each account's *own* start=100) with precise x-axis and period breaks; independent 2021–2024 and 2025–2026 panels, not connected as a single account. Show 2025–Q1 carried continuous; fresh Q1 as an independent secondary panel; per-algorithm and five-algorithm comparison facets. Show cash-only days correctly and no missing days interpolated as gains.
- **Daily drawdown curves** (from actual whole-account high-water marks), max DD % and dates, longest underwater duration, worst drawdown episodes and recovery status, daily loss tails, annualized daily volatility, annualized Sharpe and Sortino and conditional VaR/ES if sample supports. Do not annualize 2026 Q1 P&L as if it were a full year without labeling estimator and sample uncertainty.
- **Net $ return, cumulative %, CAGR and simple dollar/year profitability** over exact calendar time (prefer trading-day exponent `252/N` for annualized geometric return when stated; ensure consistent 2021–24 and 15-month conventions), year and quarter/month returns from true period boundary NAV, gross/notional-normalized context, median/mean daily return, positive/negative day counts, return concentration, best/worst days. Explicitly distinguish cumulative %, CAGR %, annualized average P&L USD/year (not a CAGR-dollar). For Sharpe include risk-free rate convention (zero or sourced) and annualization basis `sqrt(252)`; no mismatched sample populations.
- **Long and short separately** for each policy/period/year: closed episodes, openings, holdings, long vs short mean/median gross dollars, signed exposures and dollar-years, turnover, realized/unrealized inventory, booked **price attribution + signed corporate actions - commissions/spread/impact - borrow**, gross and net attributed P&L, costs per side, source provenance. The long/short totals should reconcile with total funded net at compatible ending marks. Side attribution is NOT a standalone long-only/short-only $100k account; do not claim a simulated hedge performance from simple subtraction.
- **Trade/episode win statistics** on BOTH periods: N opened, N closed, right-censored, profitable %, losing %, flat count, mean winning *net* dollars, mean losing *net* dollars, median, payoff ratio, profit factor, expectancy per completed episode, max winner/loser, average/median P&L per episode, win/loss hold durations; group long/short, stock/sector, calendar year, policy. Defend episode definition: continuous single-direction ticker inventory; resizes, splits and partial fills are same episode, not separate wins/trades; only close on flat or sign reversal as actual engine dictates. If reliable net per episode cannot be assigned, **separate** a legally reconstructed *signed entry→exit price* win-rate column from funded net attribution, mark `NET_EPISODE_UNOBSERVABLE` explicitly. Never distribute aggregate borrow/cost uniformly to fake episode accounting. Unclosed positions are censored (marked in NAV, not labeled winning trades).
- Actual **hold duration** (completed XNYS session intervals and elapsed hours) by side/year/closed-win status; P10/P50/P90/P95 and holding-age distributions. Distinguish F4/W2 selection from holding period; time-in-inventory and time-varying portfolio exposure.
- Stock and sector winner/loser concentration; ticker/sector contribution, share of total positive gains, single-name dependence, contribution of best/worst 5 or 10 days, top/bottom real episode trades **only when genuine per-episode attributable net is available**. One-stock dominated policy must be flagged.
- Trading economics: spread 5 bps per side, impact 5 bps per side, commission `$0.005/share` with cumulative `$1` physical order minimum, assumed short borrow 2% ACT/365, adverse rounding, gross-vs-net P&L bridge, costs as fraction of traded notional, daily average/peak gross/long/short/net exposure, inventory, capital utilization, securities/day, order submission vs fill, turnover; margin/collateral and cap binding, risk breaker and resizes as source-supported. Risk limits not equal to marked exposure after price moves.
- **Data availability** and quality for both periods: per-strategy/per-side first rejection reasons divided by **attempts**, source-available vs attempted distinction, missing ATR, missing genuine momentum, missing relative peer confirmation, missing q/fresh execution price, ticket/capital/hard-cap veto, submitted/opened; R3 `EXACT`, R2 observed-day, R3 statistical ATR and neutral stop fallback with proper denominators. Show old R0 failure rates only as optional **clearly separate historical context**, not as a replacement for repaired R3 counts. Do not mix the 36-screen or 120-variant coverage population with the five finalized account outcomes.
- **Frozen LSTM forecast standard analytics, if underlying scored/realized endpoint data available:** original F21–F24 historical OOS magnitude forecasts and 2025/Q1 2026 frozen checkpoint predictions with legal issuances; absolute endpoint return labels after their maturity; transformed and raw MSE/MAE, calibration bias, rank/Spearman magnitude IC, stock- and slot-matched trailing risk baselines, n/scoring support by year, distribution of q and clipping/floor, model gating, forecast magnitude vs realized volatility proxies. Distinguish 2021–24 DIFFERENT fold OOS checkpoints from 2025+ frozen F24 transfer. **Do not compute deep episode-level 'why failed' labels for 2021–2024.** Ordinary forecast quality and standard q distribution may be compared across periods. No directional claims from unsigned LSTM magnitude forecasts; none of this may retrain or recalibrate the model.
- Genuine benchmark context if already legally available (e.g., market/panel proxy) in matched time periods, clearly label different market risk and exposure; avoid claiming outperformance by comparison of leveraged/short/low-gross funded accounts to unadjusted fully-invested passive index. If a benchmark feed is absent, report `BENCHMARK_UNAVAILABLE`; do not fetch or fit one.

Make charts for at least: (i) five-account NAV curves separated by period; (ii) each policy NAV and underwater drawdown; (iii) annual + month/quarter waterfall or heatmap; (iv) Sharpe, CAGR, maxDD cross-period scorecard; (v) long/short attributed P&L plus breakdown costs; (vi) per-side win rate + average winner/loser + N; (vii) trade P&L histogram with 0/mean/median and sample caveat; (viii) exposure/turnover and cap usage; (ix) top/bottom stock concentration; (x) feature availability/rejection waterfall; (xi) S2-C sizing / standard forecast quality if source-supported. Normalize apples-to-apples by year/session counts, show Q1 is only 3 months, and do not hide sparse R07 (later **8** episodes and ~**1.8%** gross exposure).

### G2 — STANDARD cross-period interpretation, BOTH periods; NO mechanism event study in development

Produce `CROSS_PERIOD_COMPARISON.md` and `PERIOD_COMPARISON_MATRIX.csv` with each strategy's 2021–24 vs 2025+ standard metrics, actual net return/annualized return/Sharpe/maxDD/exposure/turnover/trade rate/win rate/gain-loss costs, each year's profile and sample sizes. Include 2025 vs Q1 carried vs Q1 fresh separately; no fresh duplication. For different-length windows show per-year or per-100-XNYS-session rates, with denominators. Compare long- vs short-side profits and actual q/exposure usage to identify observed **components** of deterioration; label any explanation inferred from these aggregates as descriptive, not demonstrated causal.

### G3 — DEEP entry/exit failure analysis, LATER ONLY (2025–2026-03-31)

Only after G1 and G2 and confirmation of actual later episode/source-event trace parity. Analyze **both long and short**, for each of the new five (no development event study). Use exact genuine R3 source signal decision and fill timestamps, split-consistent price basis, true received features, stop updates, and closure reasons. If saved grain insufficient, narrowly replay ONLY frozen five later books to export bounded actual events and require order digest + NAV + daily accounting parity. A proposed historical later-price path is a diagnostic observation, **not** an executable alternative backtest.

1. **Entry correctness/forward outcomes:** For each actually opened flat→long/short episode at trading session `d` calculate genuine signed adjusted-price endpoint log return at exactly **1, 5, 10, 20 completed XNYS sessions after `d`**, conditional on valid available prices within **2026-03-31**. Long: `log(P[d+h]/P_entry)`; short: `-log(P[d+h]/P_entry)`. Also calculate (when supported) outcome from actual exit to closes after 5/10/20 additional sessions, not necessarily the entry horizon. Strictly separate entry-to-fixed-future (can extend after actual exit) from actual exit realized return. Record N matured vs censored for each horizon and year; no prices from April 2026 or after. No same-day future signals in entry decisions. A stock split and dividends require consistent return conventions; choose split-adjusted close for diagnostic price move, separately report dividend/corporate action and borrow in physical accounting.
2. **Wrong-sign / weak edge:** fraction and distribution of nonpositive signed forward returns by `h`, strategy, entry side, ticker, year/quarter, age, native signal-strength quintile if bins have support. Do not treat overlapping trade outcomes as independent samples or read the reported ex-post event label back into the strategy.
3. **Stop execution and exit quality:** classify **possible premature exit** (actual early stop at a signed-price loss, later positive fixed-entry horizon), **possible protective exit** (underlying continues adversely after exit), **late/insufficient protection** (large adverse path before lawful next hourly stop/check/order/fill), **neutral or uncertain/censored**; include thresholds/observation rules and counts. Explicitly: the price coming back after exit DOES NOT PROVE widening stops would have earned it. Track original stop level, favorable peak/trough, 14-completed-day ATR and source quality, momentum, q, stop reason and ratchet updates, actual hourly evaluation, submitted order, first lawful delayed fill, partial fills, broker-like price proxy, gap loss. No perfect-tick/stop-touch imaginary fills; source only observed minute-close excursions.
4. **MAE/MFE and path behavior:** per episode max *observed minute-close* adverse and favorable excursion from real entry to actual exit, and separately the 1/5/10/20-session ex-post windows where mature; entry/exit return, drawdown-from-favorable peak and post-exit movement. Keep right-censored/open positions distinct; never replace trade liquidation with ex-post best-price hindsight. Build 3–5 representative episode timelines per meaningful policy/side and show readable entry, stop checks, actual exit and later observed price evolution, explicitly diagnostic only.
5. **Long vs short failure mechanisms:** side-specific net attribution by price/action/borrow/commissions/spread/impact and exposure-normalized loss, bad-entry versus stop timing versus cost dominance, sign accuracy and hold-time dependence. Include outcomes for short side even when small or zero; **R07 later short side had zero mean short exposure**, so report `N=0` rather than make a short-side Sharpe. No unfunded long-only/short-only counterfactual.
6. **Signals, market environment and dates:** per-year/quarter breakdown, market/panel contemporaneous realized returns (diagnostic ex post), 20-session *pre-entry* trend as lawful context, realized panel volatility/trend/chop after entry as a **future label**, historical 60-session beta/factor residual only if easily source-verifiable with pre-specified support and never fitted using future information at entry. Distinguish regime correlations from a proven regime cause. Identify clustered bad dates, stock/sector and signal families, 2025 vs Q1 2026 conditional patterns. No new data purchase or market index required.
7. **LSTM–direction–sizing disentanglement:** native signal correctness versus frozen model magnitude calibration at same lawful origin, `q` clipping and quantity/cap constraints; link poor P&L to forecast **error** versus directional edge versus size/exposure versus friction only with documented comparable observations; use descriptive tables and appropriately conditional statements, not a hypothetical strategy substituted into the executed ledger. Explain whether LSTM output looked unusually optimistic/pessimistic on risk while native sign failed. The same 240-minute magnitude horizon is NOT the same target as multi-session directional sign or stop-out maximum.
8. **Data quality/gate mechanism:** exact first missingness reasons per strategy/year/side and attempted candidate from original coverage (G1), later time-of-day source readiness, ATR/peer-momentum availability, R3 proxy usage and mean consequence *descriptively*; compare outcomes of accepted proxy vs exact-entry episodes **with selection confounding clearly stated**. Avoid R2/R3 oracle choice by profitability. Exit neutral fallback use and stop lineage should be checked; genuine six-hour entry confirmations must never be replaced with neutral data. If source fallback usage appears in 2025–26 losses, show counts and conditioned economics without claiming proxies caused losses.
9. **Sample support / limitations:** number of trades (especially R07), open-inventory censoring, overlapping horizons, stock/year clustering, serial dependence and multiple testing; descriptive confidence bands or cluster-robust uncertainty only if defensibly computable without new parametric fitting/parameter search. Never claim calibrated statistical significance from many correlated event tests. Label small samples and missing source fields.

Produce `later_mechanism_diagnostics/` reports and figures + one evidence table with **fact, supporting rows/plot, N/denominator, severity, strength of evidence, alternative explanations and `UNOBSERVABLE` if applicable** for EACH of five policies. Do not generalize a single ticker loss into a strategy-wide failure if concentration is large.

### G4 — Economic reconciliation / scientific checks, ALL outputs

- 2021–24 development R3 account net/Sharpe/DD and 2025+ continuous scores must match authoritative R3 receipts within exact reported numeric tolerance; no fake initial year reset, annual cash bridge, open positions, or side double-count. For reconstructed later events, aggregate episodes must bridge to annual, side, cash/action and NAV figures on compatible accounting basis, preserving marked open positions.
- Daily NAV, cash, physical signed inventory, collateral, signed corporate actions and 2% ACT/365 borrow must reconcile. Preserve `5bp spread +5bp impact per side`, order commission cumulative minimum and share rounding; maximum marked exposures may depart temporarily after market moves. Stop monotonicity and source receipt timing as originally audited. Do not alter receipt assumptions (bar end + two minutes) or claim actual provider vintage/locate/NBBO.
- Standard 2021–24 historical event **aggregate tables** are allowed where necessary for win rates and holding period but no 1/5/10/20 post-event diagnostics there. Assertions about a win rate must say `closed-net episode` or `price-only episode` and display N; calculate meaningful average win/loss only when matched data exist.
- Forecast evaluation comparison must use a **source-legal endpoint label** at +240 scheduled trading minutes, correct target scaling (log1p transformed objective if relevant), matched baseline support, future endpoint censoring and immutable checkpoint vintage. Correctly disambiguate model quality from trading outcomes.
- If later exact per-episode net cannot be recovered without arbitrary cost allocation, expose `NET_EPISODE_UNOBSERVABLE` plus actual side-level reconciled amounts; never fabricate true distribution from aggregate totals. If some charts need unavailable data, publish a clearly labeled NA in `OUTPUT_MANIFEST.json`, not fictitious zero lines.
- Financial QA must be tested after any exact-parity replay, not assumed. Fail closed on policy mismatch or financial accounting break. Missing optional slide figure does not cancel all other valid work; keep partial outputs with explicit status.

### G5 — Presentation and future research handoff (NO future work executed)

Produce **clear, slide-ready** figures with accessible labels and source citations: all five strategy names, 2021–24 vs 2025 vs Q1 2026, consistent dollar/% axes, meaningful signal/long/short legends, risk and costs, R3 availability. Keep approx **30–60 nonredundant primary plots**, per-policy equity and underwater curves particularly important; charts can be one combined figure with facets where cleaner. Use SVG + PNG as available. Add a **12–18-slide `PRESENTATION_STORYBOARD.md`** with actual linked graphs and one numerical take-away per slide, plus source/limitations footnotes; DO NOT create slides. Suggest course presentation flow: five rule definitions; LSTM magnitude semantics; dataset/repair; independent funding & costs; selection/overfitting provenance; dev equity + DD; 2025–26 equity + DD; risk/exposure; long/short by strategy; win% and avg winner/loser; market/year concentration; entry rejection and R3 quality; trade examples and stop timelines (later only); model magnitude quality; root-cause evidence matrix (later only); conclusions. Make one slide table with **same metrics and conventions** in dev and later periods and a readable caption about unequal time lengths and previously inspected dates.

Create concise **five profiles** with a section for standard R3 development metrics, standard later metrics, long/short wins/losses and costs, paired equity/drawdown plots, stock concentration, later-only failure mechanisms and uncertainty. `README_START_HERE.md` should make the repository output discoverable quickly and prioritize `EXECUTIVE_SUMMARY.md`, `CROSS_PERIOD_COMPARISON.md`, and `PRESENTATION_STORYBOARD.md`. `REPRODUCE.md` must state exact environment commands, file input digests, source code commit if available, deterministic steps, tests, output hash ledger and stale/cached validity. `OUTPUT_MANIFEST.json` maps every produced figure to CSV/Parquet, period, policies, source/calc dependencies and status. Create `FIGURE_INDEX.md` and an index of copy provenance. Include limits: repeated 2021–24 screening/120 variants, previously inspected 2025–26, 20-stock survivor panel, historical archived source vendor-vintage unverifiable beyond receipt assumption, proxy uncertainty, estimated fill costs, no NBBO/real fills/borrow locates, correlations and small trade counts.

**Bounded resource use:** Prefer reuse: read archived R3 CSV/Parquet, side/cost/NAV/reconciliation first, then limited extract/replay only missing event details. Do not rerun 216 screens, 120 interventions, or 648 controls, and do not repeat R3 feature repair. Avoid entire minute × all accounts rescans and duplicate giant input files; use original keyed indexes. Keep new persistent outputs ideally 30–80 MB excluding required small source copies, soft cap 100 MB unless genuinely justified by complete audit/slide deliverables; limit scratch intelligently, use compressed parquet, omit thousands of redundant figures. Record measured runtime, peak RAM if measurable, output bytes, source hashes, actual tests. A difficult but nonessential metric should be `HOLD` and not trigger a huge rebuild; preserve completed diagnostics.

**Completion contract:** Don't stop at an outline. Execute G0→G5, produce all reliable outputs and indexes, and finish with a concise handoff: exact one-folder path, source lock verified, count of completed standard-period scores/profiles, count of valid later mechanism tables/plots, strongest findings supported by numbered evidence, failures/unsupported fields, QA gates, and three to five recommended existing figures for course slides. Never present a proposed test as completed or label old-five R0 charts as new-five R3. Do not start further experiments or change the final five.
