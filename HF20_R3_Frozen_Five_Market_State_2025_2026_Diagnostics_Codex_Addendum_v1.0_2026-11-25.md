# CODEX ADD-ON EXECUTION PROMPT — HF20 R3 Frozen Five: Market-State Dependence, 2025–March 2026

**Protocol:** `HF20-R3-COURSE-DIAGNOSTICS-MARKET-STATE-v1.0`  
**Prepared:** 2026-11-25  
**Execution location:** ROOT of the existing HF20 repository  
**Authorization:** Execute **this diagnostic study only**, end to end, using **2025-01-02 through 2026-03-31** for regime-conditioned trading outcomes. Read repository instructions first. Reuse existing code, repaired R3 inputs, immutable funded account ledgers, and frozen policy receipts. **Do not** optimize, refit, change, or reselect any trading model/strategy/stop/size, and **do not** build a new tradable market-state filter. The investigation is retrospective, exploratory, and for the course report/presentation.

## 0. Objective, unchangeable scope, single permanent destination

Answer, separately for each of the FIVE exact frozen S2-C-sized strategies and for **its longs and shorts separately**:

> In what *pre-existing observable market conditions* did this strategy generate positive or negative realized economic results? Are apparent effects explained by signal direction, time spent invested, exposure, trading costs, exit behavior, or a handful of trades/stock names? What findings are reliable enough to communicate, and which are unsupported by the small sample?

The final strategies are **exactly**:

1. `R07_W2-B_J1`
2. `BN-D04_W2-B_L2`
3. `M05_F4-B_J1`
4. `M06_F4-B_L2`
5. `BN-M02_F4-B_L2`

The trading arm for this **primary market-state study** is each account's **frozen original `S2C_RISK` LSTM magnitude sizing**, *not* newly created EQUAL, ROLLING or EWMA arms. B exits and J1/L2 intervention details remain unchanged. LSTM predicts **240-scheduled-trading-minute absolute endpoint return magnitude, never direction**. Neither regime classification nor its future outcome may enter model input, entry rules, sizing, exit orders, transaction costs, or funded outcomes.

- **Primary:** five **independent continuously funded** accounts from `2025-01-02` through `2026-03-31`. Their existing cash/inventory/collateral carry through Dec 2025 into Q1 2026. These are **five $100,000 accounts**, *not* one combined $100,000 portfolio.
- **Breakouts:** separate **calendar 2025** and **2026 Q1 carried** slices of those same continuous paths. Do not double-count Q1 in the 15-month result.
- **Supplementary only:** the five independently funded **2026 Q1 fresh-start** accounts, with $100,000 and empty inventory on Jan 2, 2026. Keep distinct and do not splice with carried Q1. If needed for presentation, analyze the same pre-fixed market regimes with fresh accounts but do not let them determine the primary narrative.
- **NO 2021–2024 regime-conditioned performance analysis**. Historical pre-2025 prices may be accessed solely for **legitimate as-of feature warm-up before Jan 2, 2025** and for source-validation/parity; they must not become additional outcomes, market-state performance samples or threshold-tuning observations. Never use 2025–2026 *future* prices to define a state known at an earlier decision.

**Destination:** Find and verify the existing parent diagnostics directory and manifest:

`runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0/`

All new files go under its new append-only extension:

`extensions/market_state_2025_2026_v1_0/`

If the actual successfully completed parent directory has another spelling, locate its real manifest and use that existing directory. Do **not** create another top-level course diagnostics folder. Do not overwrite earlier baseline-extension files or core diagnostics; add relative links to the root index/README and presentation index carefully. Do not commit/push, download a commercial dataset, change the trading engine, create a slide deck or run a broker. Future investigations can be appended as separate siblings under `extensions/`.

## 1. Mandatory discovery and evidence gates

Before analyzing outcomes:

1. Read `AGENTS.md` and relevant root instructions. Find actual successful R3 full-reselection, R3 feature-repair, frozen-five account and completed final-course diagnostics manifests by evidence/hash, **not assumed path strings**. Load `NEW_FIVE_FREEZE.json`, `NEW_FIVE_REPLICATION_SPEC.md`, replay account scorecards, 2025–26 funded daily NAV, side/account cash/stock/claims/cost ledgers, physical order/fill/trade/episode traces, coverage, and previous QA. Use existing `later_mechanism_diagnostics`, `standard_analytics`, and `extensions/lstm_vs_sizing_baselines_2025_2026_v1_0` if present, but do **not** claim the new regime analyses were already run unless their receipts show so.
2. Assert the exact five IDs, sizing arm, R3 vintage and account population. Independently reconcile canonical 15-month NAV/P&L and daily side attribution to existing receipts before joining regimes. Development P&L is **irrelevant** to this conditional study except as a referenced summary. Reject mismatched older five, R0/R2, control-arm, or mismatched fresh-run records.
3. Preserve original market prices and features and ledger economics. Prefer **read-only joins** and existing genuine event traces; if finer-grained events need a replay, run only *these five exact frozen accounts* under strict order/cash/NAV hash/parity checks, not a full 216/120 search. If trace parity fails, mark affected conclusions `HOLD_TRACE_PARITY`; keep any verified aggregate-only results clearly separated.
4. Establish exact XNYS calendar, U.S. Eastern timestamps, morning 10:35 selection, genuine feature/publication/receipt semantics and original **assumed bar-end+2-minute availability**. Archived bars have no independently proved provider first-publication/vintage audit. Prices for state classification must have been received before the *assigned state timestamp*. No after-close 2025 outcomes may label the preceding daytime market state.
5. Record in `PRE_ANALYSIS_CONTRACT.json` **before computing any regime-dependent trading performance**: market proxy choice and legal timestamps, immutable state thresholds below, state alignment, available data coverage/eligibility rules, account roster, statistical support and chart scope. SHA256 inputs/source code and note any legitimate source-specific incompatibility. Do not revise thresholds, bucket definitions or the chosen primary proxy after seeing results. If a required market proxy is not legally constructible, report `HOLD_MARKET_PROXY` and stop rather than reverse-engineering it from P&L.

## 2. Choose a single defensible **market-wide** proxy; avoid stock-level and future leakage

Prefer, in this order, **only sources already in the repository**:

1. The actual historically available broad U.S. equity market/index data used by HF20, preferably the original course `USA500`, if a **consistent previous-session closing series through March 2026** exists and has defensible source-timing and adjustment/provenance. Verify it is the *broad index*, not an equity or forecast synthesized from future labels.
2. Otherwise a genuine source-backed broad-market ETF/index series **already archived** (e.g. SPY) with mature previous-session closes; document any ETF-specific distribution/adjustment issues.
3. Otherwise construct a transparent **equal-weight daily log-return panel proxy** from the fixed 20-stock universe, with close-to-close component returns only from authentic observed completed sessions and at least **15 eligible individual stocks/day**. Use a **self-financing return-chained proxy** rather than averaging security price levels; record missing constituents and survivorship bias. No reconstructed extrema or future cross-sectional membership. This is a **20-stock survivor-panel proxy, not the S&P 500**.

Choose ONE primary series for the entire 2025–March 2026 run and record `MARKET_PROXY_MANIFEST.json` (definition, units, source/hash, date coverage, availability, fallback choice and material caveats). Do not choose the proxy by how well it explains or separates profits. Optionally compute a *separately labeled* robustness view under one alternative pre-existing proxy if already fully available and cheap; never cherry-pick its most favorable finding.

For each XNYS decision session `d`, assign a **frozen market state known before the 10:35 ET selection** using the market proxy's last completed and received daily close, generally `d-1`, and strictly earlier returns. A late-reported close must cause `UNKNOWN_SOURCE`, not a lookahead fill. For daily P&L attribution, use the state known **at the start of that trading session** (same prior-close rule), not a state retrospectively determined by that day's return. Define lag alignment explicitly in code and tests. Intraday live prices, today's final high/low/close, contemporaneous realized daily volatility, and ex-post regime labels are **not** inputs to the primary pre-entry regime classification.

A legitimate 2024 close/return lookback is allowed **only** as warm-up to make the first 2025 states causal; do not report or classify 2021–24 trading P&L. Do not recalibrate thresholds on completed 2025–26 outcomes. All features must be mathematically well-defined on actual sessions, with no interpolation across missing source observations.

## 3. PREDECLARE the market-state taxonomy — orthogonal axes, NOT an optimized latent model

Use a small, interpretable family based on **past-only market proxy daily log returns** `r_j = log(P_j/P_{j-1})`. Compute `R20(d)=sum_{k=1}^{20} r_{d-k}`, `sigma20(d)=sample_std(r_{d-20},...,r_{d-1})`, and `sigma60(d)` similarly over 60 completed sessions. The exact index convention must be source-tested: every term is from completed sessions **before** `d`. Require all 60 appropriate consecutive XNYS dates or explicitly audited complete observations; do not fill gaps with zero. `sigma60>0` and positive finite prices are required. All thresholds in this section are **fixed design conventions, not externally validated universal optimal cutoffs**.

### A. Primary direction: bullish / bearish / neutral (3 exhaustive states)

Set `Z20(d)=R20(d) / (sigma60(d)*sqrt(20))`.

- `BULLISH` if `Z20 >= +0.75`;
- `BEARISH` if `Z20 <= -0.75`;
- `NEUTRAL_DIRECTION` otherwise.

A market can be mildly up on the day while having a bearish 20-session state. This axis is **trailing risk-normalized market direction**, not a forecast or a claim that prices will rise/fall.

### B. Primary trend persistence: persistent / choppy / mixed (3 exhaustive states)

Use the standard price-path **efficiency ratio** over the same preceding 20 sessions:

`ER20(d) = abs(sum_{k=1}^{20} r_{d-k}) / sum_{k=1}^{20} abs(r_{d-k})`.

- `PERSISTENT_TREND` when `ER20 >= 0.40`;
- `CHOPPY_RANGE_LIKE` when `ER20 <= 0.20`;
- `MIXED_PERSISTENCE` otherwise.

For a zero total absolute movement, set `UNKNOWN_ZERO_DENOMINATOR`, not `CHOPPY`. **ER measures net directional efficiency, not formal mean reversion**. An apparently persistent state may still have low net return or change abruptly; keep the direction axis separate.

### C. Primary volatility: low / normal / elevated RELATIVE volatility (3 exhaustive states)

Set `Vratio(d) = sigma20(d) / sigma60(d)`:

- `ELEVATED_RELATIVE_VOL` if `Vratio >= 1.25`;
- `LOW_RELATIVE_VOL` if `Vratio <= 0.80`;
- `NORMAL_RELATIVE_VOL` otherwise.

Also store annualized trailing levels `sqrt(252)*sigma20` and `sqrt(252)*sigma60` as **continuous** descriptive values. The ratio distinguishes currently accelerated or dampened volatility relative to the recent 60-session background, **not necessarily historically low absolute risk**. Do not call a ratio=1 environment globally quiet. Keep the continuous vol levels for context and slides.

### D. Exploratory return-dependence tag: reversal-like / continuation-like / inconclusive

Compute the **sample lag-one autocorrelation** of the preceding 60 *completed market returns* with a genuine 60-observation window, correctly aligned overlapping pairs and no missing source days. Label:

- `REVERSAL_LIKE_ACF` when `rho1 <= -0.20`;
- `CONTINUATION_LIKE_ACF` when `rho1 >= +0.20`;
- `INCONCLUSIVE_ACF` otherwise.

This is an **exploratory weak proxy** for serial dependence, **not evidence that a market truly follows a statistically stable mean-reverting stochastic process**. With only 60 returns and overlapping market states, avoid strong significance claims. Present raw `rho1`, window size and eligibility. Do **not** equate `CHOPPY_RANGE_LIKE` with `REVERSAL_LIKE_ACF`; keep axes independent.

### E. Supplementary context: recent shock and market breadth

- **Prior-session large move:** `SHOCK_UP` if the immediately previous fully observed market daily return `r_{d-1} >= 2*sigma60(d)`; `SHOCK_DOWN` if `r_{d-1} <= -2*sigma60(d)`; else `NO_PRIOR_DAY_SHOCK`. Keep all as *known yesterday*, not today's shock discovered after the trade.
- **20-name panel breadth** only when authentic per-stock completed daily closes support it, whether the primary proxy is USA500, SPY or the panel: proportion of valid panel constituents with **positive previous 20-session stock return**. For at least 15 valid names, `BROADLY_POSITIVE` if proportion >=0.65, `BROADLY_NEGATIVE` if <=0.35, else `MIXED_BREADTH`; insufficient names => `UNKNOWN_BREADTH`. Note selection/survivor bias. This measures *breadth among our 20 stocks*, not market-wide NYSE breadth.

**Primary analysis is one axis at a time** (A/B/C); D/E are secondary explanatory checks. Do NOT blindly fit all `3×3×3×3×3...` intersections. Prespecified two-axis summaries are **direction × volatility** and **direction × persistence**, and only when adequate support; report all resulting cells with N even if empty. An optional presentation-friendly **exclusive composite label** may be created with a fixed hierarchy and stored rule *before outcomes*, but it MUST NOT replace independent axis results and MUST NOT be edited to maximize performance.

**All states get explicit `UNKNOWN_*` labels** whenever source support is invalid. Unknowns remain in population/coverage and financial bridges rather than silently disappearing. No HMM, hidden fit, clustering, regime prediction, response-derived threshold selection or mid-run taxonomy edits.

## 4. TWO non-interchangeable ways to condition genuine trading results on state

### View 1 — ENTRY-STATE EPISODE COHORT (what conditions accompanied entering a position?)

For each original funded **flat→long** and **flat→short** position episode, attach the state that was **known at its actual entry selection/fill time**. If an episode opened via resize/add, preserve the engine's genuine episode identity; do not count each fill as a new trade. Capture ticker, side, actual order submission and fill timestamps, entry/exit, market proxy and state timestamp, native entry signal, actual S2C q if logged, original/observed-repaired/statistical ATR source, exit reason, total duration, right-censoring, and genuine accounting/claims/cost links.

Report **separately by exact strategy × side × entry-state bucket**, for the 15-month continuous period and where supported 2025 versus carried Q1:

- `N` entry episodes, `N` closed/resolved, `N` still open or truncated at study frontier, distinct entry dates, distinct tickers; **entry frequency per market-state opportunity session** and share of episodes in that state.
- Closed-episode **actual gross signed price P&L and net physical economic P&L** only when reconstructed exactly from original source-trace/accounting grain, including dividends/splits, commission/spread/impact and short borrow as appropriate. If fees or mark allocations cannot be exactly assigned per episode, report supported **price-only** episode returns and separate aggregate accounting, label `PER_EPISODE_NET_UNOBSERVABLE`; never distribute pooled costs equally and call them exact.
- **Winning-episode percentage**, mean/median winner, mean/median loser, win-loss ratio, profit factor, realized payoff expectancy, median and distribution of holding time, percent closed by STOP vs mandatory risk/other, right-censoring fraction; all with proper *resolved-episode* denominators and N/A for absent losing/winning observations.
- Price-only trade signed log returns (long `log(P_exit/P_entry)`, short its negative) and position-weighted realized effects, separately from financed funded-account P&L; means with and without large outliers. Treat overnight gaps and delayed partial fills consistently.
- Where already present in the canonical later mechanism diagnostics, attach 1/5/10/20-session **ex-post** direction, wrong-sign, adverse/favorable excursion, premature/protective stop and post-exit continuation **by pre-entry market state**. Only reuse genuinely measured, calendar/right-censored source-backed event labels through Mar 31, 2026. If not already computed, derive them only for 2025–26 entry episodes; keep future labels diagnostically quarantined and leave right-censored values missing, never zero or presumed unsuccessful. These are **diagnostic**, not executable trading payoffs.
- **Avoid cohort duplication:** an entry-state cohort's total episode P&L can span many later states; it is NOT the same quantity as P&L **earned during** that state. Explicitly label the metric `ENTRY_STATE_COHORT`, not `IN_STATE_PROFIT`.

### View 2 — DAILY HELD-INVENTORY P&L BY PRE-OPEN STATE (when was profit/loss actually realized or marked?)

For each original **funded account-day** in continuous 2025–26, join the state determined from **previously completed market information at the start of that day**. From verified source side-account daily economic attribution, record:

- **Actual long-side and short-side daily allocated P&L separately** (price change, cash/signed actions, commissions, spread, impact, borrow) plus residual unassigned cash/ledger terms as explicitly named, so `LONG + SHORT + RESIDUAL = total funded NAV change` to recorded accounting precision. For periods when no side position exists, side exposure and side economic P&L should follow the actual ledger; do not manufacture side-only portfolios. If daily side attribution is impossible at saved grain, build it from exact share/position/fill/action event ledger with parity; otherwise mark `HOLD_DAILY_SIDE_ATTRIBUTION`, and limit analyses to what is truly observed.
- `N` market-state calendar days, `N` actively invested days per side, total/mean gross exposure long/short, beginning-of-day and daily exposure-dollar-days, drawdown and trading count context; no-trade days must be kept in calendars/denominators.
- **Actual net P&L dollars earned on days of each state** (per side and account total); *exposure-normalized* realized signed contribution, e.g. `252 * sum(side_daily_PnL) / sum(beginning_or_audited_average_abs_side_notional)` with USD-day denominator. Clearly call this *descriptive net P&L per gross exposure dollar-year*, **not funded side-only CAGR/Sharpe**. Show numerator, denominator, sign convention and N. If denominator is nearly zero (R07 short side, etc.), report `UNDEFINED_LOW_EXPOSURE` rather than an impressive unstable number.
- Funded-account daily return distributions conditional on previous-state bucket, average/median daily returns, proportion of positive invested days, cumulative **additive** state-attributed P&L bars, bad-day concentration, estimated drag by each cost class and activity. For side outcomes, NEVER call a side allocation return the return of an independently funded long-only/short-only account. Do not fabricate a continuous hypothetical regime-only equity curve by excluding disfavored states; use attributed P&L decomposition bars/timelines.
- Summing primary mutually exclusive direction buckets across **every date (including unknown)** must reproduce the same underlying account's total NAV delta, and likewise primary persistence and volatility axes. **Never add sums across different axes** (they overlap). Independent daily side attribution must reconcile to true full-account daily ledgers, including cash/dividends/borrow and nontrading days. Verify precise dates for entries, funding and attribution boundary.

For cross-state transition diagnostics, report how often a position **entered in state A but was held through state B**, with any witnessed resulting loss before exit. This is separate from entry-state win rate and from in-state daily P&L, and is descriptive only.

## 5. Analysis structure: each of five strategies × LONG and SHORT, and pooled descriptive overview

Mandatory reporting, first for the **continuous 15-month primary** and then for 2025 and Q1-carried breakdown when supported:

1. **Strategy-side matrix**: one table/plot containing all 5 names × long/short rows × direction/volatility/persistence state groups, with net in-state daily side P&L, gross exposure-dollar-years, normalized efficiency, invested day counts, and closed episode win% + N *in a separate entry-state column/view* (never mix interpretations).
2. **Per-strategy long and short profiles**, with exactly what helped/hurt, strongest/weakest *observed* state bins, absolute net vs normalized results, sample counts, major stock contributors, top loss days, fee drag and turnover, and where 2025 differs from Q1 2026. When one side had zero fills/exposure, explicitly say `NO EVIDENCE`; R07 had only ~8 overall later episodes in earlier account summary and should NOT produce confident regime claims.
3. **Directional alignment**: were profitable longs more common in `BULLISH`/`PERSISTENT_TREND`, or did shorts earn in `BEARISH`, `CHOPPY_RANGE_LIKE`, `ELEVATED_RELATIVE_VOL`? Do not presume yes. Contrast episode entry-state counts/win rates with *full market-state opportunity days*, so the conclusion isn't driven by simply trading more in one regime.
4. **Market-factor dependence:** alongside original actual P&L, report source-backed **descriptive** realized market proxy return during held sessions, signed market-direction alignment, and market-adjusted / beta-style interpretation if genuinely supportable using **fixed past-only pre-entry beta** without fitting to 2025–26 P&L. If unsupported, report `NOT_IDENTIFIABLE`; do not assign “alpha” based on raw net P&L vs the market.
5. **Volatility and costs:** compare actual per-side gross/net by state and cost components. Test whether apparent poor elevated-vol results are driven by big adverse moves, more frequent stops, execution frictions, short borrow, or concentration. Do not imply precise causal decomposition without a legitimate per-event accounting identity.
6. **Negative serial dependence / reversal-like tag:** report its `rho1` sample size and strategy/side conditional outcomes as a **secondary** view. Emphasize it is a noisy 60-day autocorrelation measure, not a proof of mean reversion. If the tag produces tiny cell sizes, include N and avoid conclusions.
7. **Shock/breadth:** optional secondary summaries for genuine enough exposure and episodes only. Any ratio small-denominator problems must be flagged, and all bars must retain unclassified days.
8. **State transitions and right censoring:** summarize episodes holding across regime changes, actual exit reasons and losses; list missing/unknown state coverage and terminal open positions.
9. **A small, predeclared sensitivity table** using continuous `Z20`, `ER20`, `Vratio` without re-labeling strategies, and optional one alternative legal market proxy, only to see whether threshold-specific takeaways are fragile. NO sweeping thresholds, machine-learning fit or optimization and no choosing a new "best regime" for trading.

### Statistical honesty and support thresholds

- Always print `N_entries`, `N_closed`, `N_distinct_entry_dates`, `N_active_days`, `N_state_days`, `N_distinct_stocks`, `dollar_exposure_days`, and missingness. Do not treat serially overlapping positions, repeated shares or the ten sides as independent observations.
- **Highlight only sufficiently supported descriptive slices**: normally require **>=20 resolved episodes AND >=20 distinct entry dates AND >=3 distinct stocks** for an episode-level conditional claim; for held-day interpretations require **>=20 invested side-days AND material nonzero exposure**. Otherwise label **`LOW_SUPPORT_EXPLORATORY`**, show figures without ranking them as reliable. With a mere ~15-month test period and state overlap, even meeting these counts is not proof of out-of-sample regime predictability.
- Use descriptive distributions and optional **one** documented calendar-day block bootstrap (e.g. fixed ten XNYS session blocks) for paired differences or uncertainty, only when computationally cheap and meaningful; label multiple slicing / multiple comparisons and unstable confidence intervals. **No data-driven p-value screening, significance-based threshold changes or cherry-picked lookbacks.** Unknown/unsupported cells are N/A, not zero return or zero win probability.
- Market states are intentionally **not mutually exclusive across different axes**; report axis-specific denominator totals and do not treat five strategy ledgers as independent stochastic replications.
- Distinguish **no opportunity, missing genuine feature, failed native signal, rejected position, flat cash, and actual traded loss**. A state with no trades is not a profitable abstention unless a separately funded counterfactual was run (none authorized).

## 6. Audit requirements and failure policy

Build a compact test suite for:

1. **No lookahead:** mutate any post-decision market observation in a small synthetic timeline; earlier assigned regime labels must remain identical. Same-day closing price must never affect 10:35 state. Check DST, weekends/holidays and early closes.
2. **Classification partition:** direction, persistence and vol each map every eligible day to one recognized category; unknown explicit. Calculated `R20`, `ER20`, `Vratio`, `rho1` agree with independently computed small fixtures; no missing/interpolated closes silently used as zeros.
3. **Five-ID and account parity:** frozen IDs, S2-C sizing and R3 source, original late funded daily NAV, orders, fills, costs, expenses and realized/marked P&L unchanged; no later baseline arm accidentally substituted. No new signals or stops.
4. **Two attribution views separated:** entry-regime cohorts count each genuine opening episode once, with source-backed closures/censoring; held-day state attribution counts each original daily NAV change **once per axis**, including nontrading/unknown days. Sum of side P&L plus residual equals funded account daily and cumulative P&L.
5. **No artificial side-only performance:** never report long/short as independent accounts, never sum five $100k accounts as a single one, never use a hypothetical fill to explain outcome.
6. **Source and support:** any first-day warmup from 2024 is used only as legal historical predictors, not as 2021–24 regime trading outcomes; missing proxy source surfaces explicitly; shock/breadth and any alternative proxy do not change main taxonomy based on profits.
7. **Cost/unit consistency:** exact commissions, 5 bps spread and 5 bps impact per side, ACT/365 2% short borrow and signed actions remain from original ledger; no new cost imputation. Annualization denominator 252 sessions only for descriptive per-dollar-year measures with nonzero exposure; report units.
8. **Presentation figures:** plotted values must reproduce saved CSV/parquet figures, visible N and labels, no misleading heatmap cell for unsupported sample. Confirm both 2025 and 2026 Q1 contribute to continuous scope exactly once.

Document `QA_AND_RECONCILIATION.md` and JSON tests/receipts. A genuine finance or state-timing mismatch is a HARD HOLD for affected conclusions. For an unavailable exact episode-net measure, keep legitimate supported price-only and daily allocated measures but prominently label `UNOBSERVABLE_AT_SAVED_GRAIN`. Never invent data to finish a deliverable. Do not auto-change strategy or state thresholds to overcome a blocker.

## 7. Single-folder extension deliverables — exhaustive and presentation-ready

Place everything here:

`<verified_existing_final_diagnostics_root>/extensions/market_state_2025_2026_v1_0/`

```text
README.md                                   # executive explanation: strongest/weakest states, five per-strategy summaries, limitations
PRE_ANALYSIS_CONTRACT.json                  # locked market proxy, state axes, thresholds, support rules before economic joins
MARKET_STATE_METHODS.md                    # exact formulas, index alignment, warm-up and illustrative examples
MARKET_PROXY_MANIFEST.json                  # actual source and rationale, 2025–Q1 coverage and dates/receipts
FINDINGS_BY_STRATEGY_LONG_SHORT.md           # 10 separate observed-side profiles plus comparison table
WHEN_WE_WON_WHEN_WE_LOST.md                  # evidence-weighted narrative for course slides, no new trading recommendations
QA_AND_RECONCILIATION.md                    # parity and causal-data checks
REPRODUCE.md                                # commands/dependencies, preexisting code modules, source receipts
PRESENTATION_GUIDE.md                       # which figures to use and how to word conclusions conservatively
INPUT_MANIFEST.csv                          # paths/hashes/period/ledger vintage/proxy provenance
OUTPUT_MANIFEST.json                        # path, schema, input hash, data lineage, stage completion, limits
STAGE_STATUS.json                           # restart safely without replacing validated outputs
code/
  run_market_state_diagnostics.py            # thin reusable wrapper over existing read-only logic
  test_market_state_diagnostics.py           # fixtures, causal timing, accounting and QA
  requirements_or_environment.md
state_tables/
  MARKET_PROXY_DAILY.csv                     # actual completed market proxy daily return and source support
  MARKET_STATES_ASOF_DAILY.csv               # one row/date, preopen state and continuous features
  MARKET_STATE_COVERAGE.csv                  # missing data, source condition, missing lookback, unknown reasons
  MARKET_STATE_OPPORTUNITY_DAYS.csv          # market-state days incl no-position days
  MARKET_STATE_TRANSITIONS.csv               # counts + optional long/short holding states
  CONTINUOUS_FEATURE_CONDITIONALS.csv        # Z20, ER20, Vratio, rho1 summaries; no fitting
account_tables/
  ACCOUNT_DAILY_PNL_JOINED_TO_STATES.parquet # original NAV, daily long/short cost/claims/economic components + state
  DAILY_SIDE_STATE_ATTRIBUTION.csv           # exact 5 accounts × 2 sides × state-axis/category sums
  ACCOUNT_TOTAL_STATE_BRIDGES.csv            # per-axis account NAV delta bridge incl unknown and residual
  ENTRY_EPISODES_WITH_ENTRY_STATES.parquet   # one genuine episode/side with enter timestamp, provenance, state, close/censor
  ENTRY_STATE_EPISODE_SCORECARD.csv          # resolved/total counts, win rate, avg gain/loss, costs when valid
  ENTRY_STATE_FORWARD_STUDIES.csv            # 2025–Mar26 only, 1/5/10/20 if legally observed and right-censored
  LONG_SHORT_BY_STATE_COMPARISON.csv          # five algo × two sides, state-by-state summary + all denominators
  STATE_CROSS_TABS.csv                       # direction×vol and direction×persistence, sufficient-support flags
  STOCK_AND_COST_CONCENTRATION_BY_STATE.csv  # native account attribution, not invented funded side books
  STATE_DEPENDENT_STOP_AND_EXIT.csv          # stopped/held, exit reasons and data support
  LOW_SUPPORT_AND_UNOBSERVABLE_CELLS.csv      # no evidence, right-censoring and missing exact grain
figures/
  01_MARKET_STATE_TIMELINE.png and .svg
  02_5_STRATEGIES_LONG_PNL_BY_DIRECTION.png and .svg
  03_5_STRATEGIES_SHORT_PNL_BY_DIRECTION.png and .svg
  04_LONG_SHORT_PNL_BY_VOLATILITY.png and .svg
  05_LONG_SHORT_PNL_BY_PERSISTENCE.png and .svg
  06_EXPOSURE_NORMALIZED_SIDE_RETURN_BY_STATE.png and .svg
  07_ENTRY_STATE_EPISODE_WINRATE_AND_N.png and .svg
  08_DIRECTION_X_VOLATILITY_WITH_SUPPORT.png and .svg
  09_STATE_ATTRIBUTION_2025_VS_2026Q1.png and .svg
  10_STATE_TO_STATE_HOLD_TRANSITIONS.png and .svg
  five_strategy_panels/                     # chart for each algorithm with two distinct long/short panels
presentation_assets/
  SLIDE_TABLES.csv
  SLIDE_FIGURE_INDEX.md
  slide_figures/                           # copies of best finished, self-contained PNG/SVG
```

Use one canonical machine-readable chart dataset for each graph, not a screenshot-only report. Produce attractive but restrained charts (clear period, $ and % units, definition of conditioned state, N or exposure, data source, side, and caveats); use 16:9-friendly layouts where helpful. If evidence is absent, make a readable support/coverage figure instead of a fake analysis. Prefer fewer high-quality figures over a giant gallery; preserve the planned numbering and explain missing/merged charts in `OUTPUT_MANIFEST.json`. Reuse existing figures only if they refer to the **same** five frozen R3 accounts and data period. Add relative links to extension from the parent diagnostics `README_START_HERE.md`, `FIGURE_INDEX.md`, and `PRESENTATION_STORYBOARD.md`, without overwriting any earlier analyses. Preserve append-only parent provenance.

## 8. Execution order, reporting, and completion

1. **G0 source/freeze/parity:** locate real run; verify five IDs, continuous and fresh populations, ledger and R3 source; record source hashes.
2. **G1 state contract/proxy:** choose ONE market-wide proxy; lock axes, formulas, source timing and support before economic joins; generate full as-of state calendar and no-lookahead tests.
3. **G2 daily account joins:** independently reconcile funded daily account/long/short attribution; produce full direction, persistence and volatility marginal tables with explicit unknown cells.
4. **G3 entry-episode joins:** state at authentic entry, closed win/loss and actual accounting where available; 2025–26-specific source-backed post-entry/post-exit studies and exit/state transitions.
5. **G4 secondary states:** report autocorrelation, shocks and breadth, then prespecified cross-tabs with sample support; no bucket tuning.
6. **G5 charts and course narrative:** make per-strategy, side-specific profiles, clear summary/limitations, figures with source tables, presentation guide and parent index updates.
7. **G6 QA:** leave completed auditable folders, stage status, commands, hashes, and proof of original five strategy-account P&L parity; report all holds and partial gaps honestly.

**Stop only for a genuine source/finance/causal blocker.** A missing optional plot or an unsupported narrow bucket should produce `N/A` and support disclosures, not an aborted entire extension. Do not seek further user permission for ordinary execution decisions. Use existing package/environment and avoid rebuilding the original 36/120 experiment population. Never let market-state diagnostics become a strategy redesign or an ex-post claim of tradable regime prediction. On completion, return the verified path and a concise factual summary for each of the five strategies, with LONG and SHORT separate, strongest/weakest *supported* states, coverage and caveats.

**Final principle:** Market-state labels must be determined from genuinely available **past** market information; trading performance may then be conditioned on those labels strictly **after the fact**. A profitable conditional pattern observed across one retrospectively examined 15-month sample does not establish a reliable strategy-timing rule.
