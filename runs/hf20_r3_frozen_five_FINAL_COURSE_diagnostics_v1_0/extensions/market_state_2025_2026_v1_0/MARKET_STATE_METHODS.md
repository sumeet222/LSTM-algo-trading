# Market states and funded attribution

## Data available at the morning open

The archived course USA500 and Alpaca SPY both end in June 2025. The fixed HF20 panel supplies all 20 authentic adjacent closing-price pairs on each measured return day through March 31, 2026. This survivor panel has its own sector and name concentration. Its price index excludes dividend reinvestment. The actual funded trading ledgers include signed dividend entitlements and claims.

The R3 store records the preceding session close in decision-day raw-share units. Its forward effective-date split factor restores a consistent price basis. Receipt times identify the true preceding XNYS session. Each was checked against the scheduled close and terminal-bar coverage. The verified later market tape supplies the terminal close and independently matches all other 310 evaluation closes for all 20 names. Assume availability at scheduled close plus two minutes, including early closes. Vendor first publication and revision timing are unobserved.

The equal-dollar portfolio earns the mean of constituent simple returns. Its daily index log return is `log1p(mean(expm1(component_log_return)))`. Summing daily index log returns chains a self-financing, daily-rebalanced price index before costs. The unweighted mean component log return is also saved for comparison. Eligibility requires two authentic adjacent closes and at least 15 names. All 20 qualified on every return day. The October 1, 2024 close seeds the index at 100. Pre-2025 prices supply warm-up only.

## Six prior-close classifications

All windows end at the previous completed XNYS session. Each label is fixed by 09:30 Eastern before the 10:35 selection. A missing observation or late receipt leaves the affected window unknown. Direction, persistence and relative volatility require 60 valid prior returns and a positive 60-session sample standard deviation. Cutoffs include equality.

| Axis | Statistic | Lower bucket | Upper bucket | Middle |
|---|---|---|---|---|
| Direction | Sum of 20 log returns divided by (60-day SD × √20) | ≤ −0.75 bearish | ≥ 0.75 bullish | Neutral |
| Persistence | Absolute sum of 20 returns divided by sum of their absolute values | ≤ 0.20 choppy | ≥ 0.40 persistent | Mixed |
| Relative volatility | 20-day sample SD divided by 60-day sample SD | ≤ 0.80 low | ≥ 1.25 elevated | Normal |
| Serial dependence | Pearson correlation of the first 59 and last 59 elements of the same 60-return window | ≤ −0.20 reversal-like | ≥ 0.20 continuation-like | Inconclusive |
| Prior-session shock | Previous return divided by trailing 60-day SD | ≤ −2 down | ≥ 2 up | No shock |
| Panel breadth | Share of at least 15 names with positive cumulative 20-session log returns | ≤ 0.35 broadly negative | ≥ 0.65 broadly positive | Mixed |

A zero path-length denominator has an explicit unknown label. Annualized volatility levels use √252. Relative volatility compares two trailing windows. Autocorrelation measures serial dependence. Choppiness measures path efficiency.

On January 2, 2025 the latest allowed observation was the December 31 close, modeled as received at 16:02 Eastern. The prior 60 returns gave Z20 −0.366, ER20 0.103 and a volatility ratio of 1.172. The state was neutral, choppy and normal relative volatility. The 20-day annualized volatility level was 14.4%. July 7 used July 3's early close, received at 13:02 Eastern.

## Economics and denominators

Five continuous accounts each started with $100,000. The 250 sessions of 2025 and 61 carried Q1 sessions sum to 311. Separate fresh books begin Q1 without inventory. Additive contributions reconcile across the sides of one account and across states of one axis.

**Held-day view.** Difference each original cumulative side price, signed action and cost balance within the funded book. Net equals gross price movement plus signed actions less actual commission, spread, impact and borrow. The engine charges shorts 2% ACT/365 borrow and applies 5 bps each of spread and impact per side, with its original retail quote rounding. Daily reconciliation retains unassigned roundoff and flat sessions.

Each episode's end-of-day shares times actual closing mark, less previous marked inventory and that day's signed raw fill cash flow, reconstructs stock-level gross price movement. The held-state concentration table gives gross ticker P&L, actual fill costs and turnover. The entry-state ticker rows give lifetime net after actions, borrow and costs for resolved episodes. Funded drawdown uses the actual account high-water mark.

An active side held a position during any part of the session. Beginning exposure uses prior-close absolute side notional. An opening day can have positive P&L and zero beginning exposure. The daily table preserves end notional and the original intraday exposure-minute fields. Efficiency is 252 times side net divided by summed beginning notional in USD-days. Below $20,000 USD-days the result is undefined. Highlighting additionally requires 20 invested days. Side allocations have no independent funding or compounded return.

**Entry-cohort view.** A genuine flat-to-position event identifies one episode. Adds, resizes and partial fills retain its identity. The state belongs to the original selection session. All matched order decisions were at 10:35 Eastern before the first fill. Closed gross uses actual position sizes and raw basis. Net includes signed actions, fees and borrow. Signed price log returns use actual external entry and exit prices on a consistent split basis. Source-backed 1/5/10/20-session forward returns, minute-close excursions and 5/10/20-session post-exit labels are ex-post diagnostics. Openings per state session may exceed one. Mean episode payoffs weight each closing episode equally. Dollar sums retain physical sizes.

A December entry resolved in January is censored in the 2025 scorecard and eligible for the full 15-month scorecard. Carried Q1 includes its daily inventory P&L. The lifetime episode parquet retains full-window outcomes. Sliced cohort reports and forward studies enforce each period frontier. Possible premature/protective stop tags have their own eligible denominators. The 2025 excursion summaries use positions closed by December 31. Lifetime excursions include observations through March 31 for terminal open positions.

Episode comparisons require 20 closed episodes across 20 distinct resolved entry dates and three resolved names. Counts for all openings and censored episodes are reported separately. A trimmed price-log mean drops observations outside its cell's 5th/95th percentiles only with at least 20 closures. Rates with absent denominators are blank.

**Market alignment.** Same-day market returns are realized context. For complete overnight-to-close stock holds without fills, stock beta is fixed at entry using the prior 60 stock/panel log-return pairs. The diagnostic subtracts beta times the realized market log return from the stock log return, then applies the position sign. These equally weighted stock-episode-days overlap. Panel self-inclusion and exclusion of partial days limit interpretation. They do not establish alpha.

**Sensitivity.** Spearman correlations relate each continuous state feature to active daily side net. Only direction × volatility and direction × persistence are cross-tabulated. The historical window was previously inspected. The study used no threshold search, alternative proxy, bootstrap or significance screening.

[Locked contract](PRE_ANALYSIS_CONTRACT.json) · [Proxy sources](MARKET_PROXY_MANIFEST.json) · [Daily states](state_tables/MARKET_STATES_ASOF_DAILY.csv) · [Stock and cost concentration](account_tables/STOCK_AND_COST_CONCENTRATION_BY_STATE.csv)
