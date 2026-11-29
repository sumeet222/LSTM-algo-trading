# HF20 Track 2 — High-exposure long/short strategies designed to test S2-C sizing

**Version:** Strategy design v1.0 — 2026-11-11  
**Status:** **PROPOSAL ONLY.** No implementation prompt, new backtest, model inference, parameter tuning, or performance claim is included.  
**Next deliverable (separate conversation):** a Codex implementation/evaluation prompt.  
**Primary scientific objective:** Find out whether the frozen **original S2-C LSTM absolute-return forecasts** improve the portfolio outcomes of a *fixed, actively invested directional strategy* when compared with equal-dollar, rolling-risk, and EWMA-risk sizing. **The underlying directional strategy is not required to be profitable**, provided its costs and drawdowns remain economically interpretable. We are testing **incremental value from the LSTM**, not proving that the LSTM generates directional alpha.

---

## 1. Motivation and changes from the prior 18-strategy campaign

The prior campaign screened **all 18** directional families: M01–M09 (micro/intraday) and R01–R09 (retail/daily-to-multiday). It ultimately examined a subset more deeply, but **the three previously highlighted algorithms are not the constraint for this new design**. Lessons from the *entire* campaign should inform the new baselines:

1. **Sparse event entry caused very low invested exposure.** The final R07-PERSIST / S2C matched book averaged about **1.597% regular-session gross exposure**, even though some of its risk-adjusted metrics were positive. This is not a suitable default portfolio for testing a *continuously usable* volatility/magnitude forecast.
2. **Early liquidation, strict entry triggers and overlapping cohort mechanics reduced realized holding periods.** A 10-session maximum was not a minimum. The new designs will use **continuously held baskets**, not rare-entry independent lots as their primary unit of portfolio construction.
3. **Excessive orders and retail minimum commissions destroyed economics in the old V5.** A high-exposure design must not be confused with *high turnover*. It should be persistently invested and rebalance only on a predefined schedule with turnover controls.
4. **The entire 18-strategy catalog matters.** M01/M02 (continuation/reversal), M03–M05 (gap/range), M06 (residual cross-sectional momentum), M07–M09 (same-clock/volume/overnight effects), R01/R02 (medium-term momentum/trend), R03/R07 (breakouts), R04/R06 (reversals/residuals), R05 (pairs) and R08/R09 (overnight/volume) are all useful as prior hypotheses. **We should not blend all 18 into an opaque tuned signal**, however. Two simple new baselines, preselected here, will be more informative.
5. **Lull/non-extreme forecasting is the hypothesis.** S2-C has shown useful magnitude discrimination in earlier work; here we ask whether a low predicted *next-240-scheduled-minute absolute move* helps allocate capital to less risky stocks **without going to cash**. Its output is *not a return sign*, conditional variance, instantaneous IV, or multiweek volatility forecast.

**Important correction to a tempting intuition:** Long one stock and short another is **not automatically profitable**. Ignoring costs, a pair approximately earns `w_long × r_long − w_short × r_short`. A long–short portfolio can lose if the short outperforms the long, even if both stocks rise or both fall. Dollar neutrality reduces some broad-market exposure, not sector, factor, dispersion, borrow, squeeze, or execution risks.

### What “high exposure” will mean

- Each portfolio has its own initial **$100,000** equity and maintains an intended **100% gross notional** during eligible trading periods: **50% long / 50% short**, measured relative to contemporaneous NAV. Net **dollar** exposure target is 0%; *beta* exposure need not be 0.
- Target at least **80% mean realized RTH gross exposure** for the intraday strategy (equivalently, `gross notional / NAV` ≥0.80 on average over actual regular-session marks) and **90% for the multiday strategy**, absent data/inventory/financing disruptions. These are *design diagnostics, not guarantees or selection filters*. Report time at zero exposure and target shortfall instead of manufacturing trades to hit targets.
- Maintain **five longs and five shorts** whenever at least ten eligible distinct stocks and executable/borrowable names exist; never treat an unborrowable short as filled. For other universes use `K = min(5, floor(N_eligible/2))`, requiring **at least four per side** under the proposed name cap; otherwise mark a **capacity failure**, hold a safe permitted previous book or cash under the same rule for every sizing arm. No fabricated short locates.
- **Per-name absolute notional ≤15% NAV**, no intentional gross leverage above 100%, and no recycling restricted short-sale proceeds into long buying power. A 50% long/50% short book requires a margin/stock-loan arrangement; absence of confirmed borrow and margin must be disclosed. Count **gross** exposure, not 100% long plus 100% short (=200%).
- Primary comparison fixes the **target gross budget** identically in all four arms. This is crucial: otherwise a smaller S2-C loss may merely mean less exposure. Execution and cash constraints can cause realized deviations, which must be reported.

---

## 2. Data, timing and universal protocol

**Historical scope for an initial reuse study:** existing HF20 20-stock universe and 2021–2024 original out-of-sample accounts/forecasts; no new neural training. The universe is a **survivor-selected panel**, so this remains exploratory. Adaptation to another universe is a **separate validation** needing temporally appropriate forecasts or a newly trained model, not a claim that the existing 20-stock network can be applied blindly.

**Directional inputs:** split-consistent **signal-only** historical stock returns from completed, causally received market observations; minute OHLCV for micro, completed daily closes for multiday. Physical simulated fills/accounting always use **raw-share** prices plus actual corporate-action ledger treatment, never adjusted-price changes as directly tradeable P&L. Use the actual XNYS calendar and schedule-aware 240-minute horizon. Preserve original receipt lag (base **2 minutes**) and next-valid-bar entry/exit rules, bounded order lifetime, **≤1% previously observed minute volume participation** where applicable, and conservative shorts/borrow handling.

**No hindsight:** A stock/date may be selected based on *past* data, not a future realized move, an eventual complete label, later options data, a profitable backtest segment, or future dividends. Compute signals for all sizing arms from the **same eligible cross-section**. The *direction* and stock membership are fixed **before** consulting S2-C magnitude predictions; a missing control/model forecast must be handled by common-universe matching, not by allowing S2-C to dodge a bad outcome.

**Account continuity:** Independent four-arm books, each $100k initially, one continuous NAV over the full evaluation; no annual reset; corporate actions, dividends-in-lieu, borrow, commissions, spread and impact tracked. Never infer a short fill or borrow permission from historical price history.

---

## 3. Strategy I — MICRO-CROSS: Continuously held intraday cross-sectional residual momentum

**Purpose:** A high-duty-cycle *intraday* long/short portfolio that remains invested for most regular market hours and turns over far less often than seven independent four-hour-entry cohorts per day.

### 3.1 Baseline directional signal — entirely independent of LSTM

At each **10:30 ET** and **13:30 ET** signal decision on an ordinary open market session, after all referenced minute bars are complete and the assumed receipt delay has passed:

1. Calculate each eligible stock's **last 60 *scheduled in-session* trading-minute log return**
   \[
   R^{60}_{i,t}=\log\!\left(P_{i,t}/P_{i,t-60\,\mathrm{trading\ minutes}}\right).
   \]
   On early-close days, form the window only where 60 completed scheduled minutes exist; otherwise do not invent it.
2. Calculate the cross-sectional **leave-one-out** contemporaneous return reference `B^60_{−i,t}` as the simple median of valid peers' 60-minute returns (require at least 8 peers other than `i`). Define
   \[
   A_{i,t}=R^{60}_{i,t}-B^{60}_{-i,t}.
   \]
   Median is used for robustness; there is **no lookahead regression**.
3. Rank valid stocks by `A`: **long the five highest** and **short the five lowest**. There is **no sign or magnitude threshold**, except completeness, liquidity and shortability constraints. Thus weak-signal days still produce a basket; the resulting weak directional performance is acceptable as the benchmark against which sizing is tested.
4. If one of the proposed five shorts is not eligible to be shorted, replace it with the next-lowest ranked currently eligible name. Similarly replace unavailable longs with the next-highest. Maintain the same eligibility decisions for all arms.

**Motivation from the 18-strategy menu:** Uses M01/M06 continuation and M02 reversal as an explicit *unselected opposing hypothesis*. M04/M05 gap and range predictors are not required for exposure; they can be recorded as contextual diagnostics, **not added as extra optimized entry gates**. M07/M08/M09 inform same-clock, liquidity and overnight sensitivity checks, not a fitted directional ensemble.

**Primary direction is *continuation* of cross-sectional intraday residual ranks** (not reversal). A **single, separately labeled fixed-direction negative control** reverses all signs on identical timestamps and costs if a control is affordable; it is not an alternative to select post hoc as the winner.

### 3.2 Holding, exposure and turnover rules

- **Open:** First funded entry immediately after the **10:30 ET** eligible signal is received, using the next eligible raw minute bar. No simultaneous fill at a bar whose close or volume was used to decide.
- **Intraday reassessment:** At **13:30 ET**, form a fresh causal rank and change membership only if a currently held long falls **below rank 8** or a currently held short rises **above rank `N−7`** in the long-to-short score order, or a forced risk/borrow event occurs. Replacements come from the current top/bottom eligible list. This **three-rank hysteresis** keeps more positions open despite small score fluctuations. (For 20 names: top 5 longs, bottom 5 shorts; rank 1 best and rank 20 worst; a short is replaced if it rises to rank ≤13.)
- **S2-C weight refresh:** At the two scheduled decision times, rebalance *weights* only if a stock's target-vs-actual notional deviation exceeds **20% of that stock's current notional AND $1,000**. Membership replacements and risk emergencies are exceptions. Do not generate small churn simply because a forecast moved.
- **Exit:** Reduce all remaining positions to flat beginning **15:45 ET** (or **15 minutes before an early close**), with ordinary verified execution rules. No planned overnight risk in this **primary** intraday specification. If exit cannot be executed before close, preserve the live overnight position, charges and risk honestly; no fabricated end-of-day fill.
- **Base holding:** Approximately **2–5 hours** for most cohorts opened at 10:30. A membership change may close one earlier. **No strategy-defined stop loss or automatic profit-taking** in the primary test: such early stops were part of the earlier occupancy problem. Global legal/borrow/solvency stops remain.
- **Exposure expectation:** 10:30–15:45 is **315 of 390 scheduled minutes = ~80.8% of RTH** on a standard full day, before receipt/fill delays. A realized average **≥75%** is a plausible operating target; the formal goal is ≥80%, and any shortfall must be disclosed. The strategy cannot be called *all-day invested* when it is flat before 10:30 and overnight.

**One potential issue:** after a 13:30 re-rank, the exact 240-minute S2-C forecast extends beyond the 15:45 intraday exit (possibly into the next session). This is a **known horizon mismatch**. It is still a near-term *magnitude rank/proxy*, not a forecast for the precisely remaining 135 minutes. Report outcomes for the actual holding window separately from 240-minute forecast calibration; do not relabel them as identical.

### 3.3 Micro cost and financing assumptions

- MICRO_PRO base commission **$0.002/share, no minimum** (hypothetical institutional-style pricing, not a documented broker entitlement).
- Primary cost proxy: **3 bps effective half-spread concession + 3 bps impact per side**, with a separate more expensive **5+5 bps per side** stress. If using raw trade prints, avoid automatically treating a midpoint-derived spread as a second charged spread; make pricing reference and cost semantics explicit. Both proxy levels are assumptions, not observed historical NBBO.
- **2% annual ACT/365 borrow** for physical short inventory (1% and 5% robustness descriptions). Corporate-action treatment per original engine. Enforce 1% of previously observed minute volume and $1,000 minimum target weight-change order; do not invent liquidity.
- Count entries, exits and turnover separately; persistent gross exposure is not enough if daily round trips consume the gross expected return.

---

## 4. Strategy II — LONG-HORIZON-CROSS: Persistent weekly intermediate-momentum long/short portfolio

**Purpose:** Keep a diversified long/short equity book deployed across **weeks**, with relatively few *membership* trades, so that S2-C can repeatedly make near-term *weight* decisions without relying on rare breakout entry triggers.

### 4.1 Baseline directional score — no LSTM

At **10:30 ET on the first full XNYS session of each week**, using only **previously completed** daily adjusted-for-signal closes:

1. Compute intermediate **six-minus-one-month momentum** (from the old R01 family):
   \[
   J_i(d)=\log\!\left(\frac{C_{i,d-22}}{C_{i,d-126}}\right),
   \]
   with at least 126 valid past sessions. `d` is current decision session; `d−1` is last completed close. This deliberately excludes the most recent month.
2. Rank eligible names by `J`; **long the top five and short the bottom five** with **no requirement that `J` be positive or negative**. This avoids reverting to the prior low-exposure trigger system. Stocks on the short side need valid shortability.
3. **Weekly persistence buffer:** Retain an existing long until its current momentum rank falls **below 8**, and retain an existing short until its momentum rank rises **above `N−7`** (for a 20-name panel, rank ≤13). Replace exited members with the best unheld eligible candidates from the corresponding extreme. At initialization, simply use top/bottom five.
4. **Minimum normal tenure: 10 completed sessions**, unless a forced corporate-action/borrow/solvency event occurs. On an ordinary weekly review, a name that has not completed 10 sessions remains held unless legally unholdable. After the minimum, apply the buffer. This is an actual holding commitment, unlike a 10-session *maximum*. There is **no automatic 10-session maximum**; a name may remain for months if its rank persists.

**Why this simple baseline?** The whole 18-strategy search informs the design, but R01/R02 provide the most natural persistent directional *families*. R04/R06 reversals, R05 pairs and R03/R07 breakouts are valuable as *independent sensitivity hypotheses*; adding their event gates would again force most capital to cash. R08/R09 are diagnostics for exposure to overnight and unusual-volume effects, not additional triggers.

**No guarantee:** Six-minus-one momentum can experience sharp reversals, momentum crashes and short squeezes. Long winners/short losers can be a loss-making strategy even when invested nearly continuously.

### 4.2 Holding and rebalance policy

- **Invested window:** Continuous, including overnight/weekends, barring unavailable markets/borrowing and risk shutdown. No daily liquidation.
- **Membership reassessment:** **Once weekly at 10:30 ET**, using only prior completed daily prices. Nonmembership days have no new directional rankings or replacements except mandatory risk/borrow/corporate-action handling.
- **Weight reassessment:** **Once every full trading day at 10:30 ET**, using the latest available 240-minute S2-C forecast (and same-clock classical controls). **Do not change direction or membership at these daily weight updates.** Rebalance a holding only if target-vs-executed notional deviation exceeds **20% of current notional AND $1,000**. Reinvest proceeds without exceeding shared cash, long/short, stock and volume limits.
- **Risk proxy interpretation:** S2-C predicts a **next-240-scheduled-trading-minute** endpoint absolute move. It may guide **one-day/near-term risk reweighting**, but **cannot be called a 2–8-week risk forecast**. Daily repeated updates may help near-term exposure allocation while the longer-horizon *direction* remains fixed. Measure daily weight-churn and assess if benefits survive its costs.
- **Exposure expectation:** Target 100% gross continuously (50/50). Target ≥90% realized mean gross and ≥90% nonzero invested sessions. Overnight exposure and short borrow are explicit economic costs, not benefits of neutralizing dollars.

### 4.3 Long-horizon cost and financing assumptions

- RETAIL_CONSERVATIVE base commission **$0.005/share, $1 minimum per actual external order**.
- Base proxy **5 bps half-spread + 5 bps impact per side**, as in prior V5 retail economic assumptions. Clearly distinguish hypothesized concession from observed raw minute trade prints; **do not double charge the same spread**.
- **2% ACT/365 short borrow** baseline. Preserve dividends and short payment-in-lieu. No assumption of confirmed locate availability, margin funding or survivorship-free stock universe.
- Order minimum **$2,000** for *discretionary* incremental rebalance where feasible, plus the 20% band, to avoid high minimum-ticket costs. An unavoidable forced liquidation can be smaller. No fixed weekly count cap artificially restricts replacements; the main turnover controls are the 10-session minimum, weekly review, hysteresis and daily size band.

---

## 5. The LSTM overlay — identical mathematical comparison for BOTH strategies

**Crucial experiment design:** The *stock membership, directional signs, signal decision schedule and gross-notional budget* do not depend on the model. The LSTM changes **only how the fixed long-side and short-side budgets are distributed among the already selected names**. All four arms receive identical directional opportunity lists and common eligibility restrictions.

### 5.1 Frozen model identity and timing

Use **original** HF20 S2-C calibrated output **C-A FT16/CLOCK/C3**, not Phase2 independent replica and not a signed auxiliary training head. For stock `i` at its eligible origin `t` it outputs

\[
\widehat m_{i,t}\approx \mathbb E\!\left[\left|\log\frac{P_{i,e(t)}}{P_{i,t}}\right|\,\middle|\,\mathcal F_t\right],
\]

where `e(t)` is **240 scheduled XNYS trading minutes later**, and the model measures an *endpoint* absolute return. Forecasts are strictly origin/ticker/timestamp joined; they must be available before the simulated sizing decision and order submission.

When a planned micro decision (e.g. 13:30) and S2-C's original eligible seven on-the-hour origin slots align, use the **same** origin with receipt allowance. When the daily long-horizon sizing update runs at 10:30, use only that corresponding valid frozen 10:30-origin forecast. A forecast is not interpolated between origins or backfilled from the future.

### 5.2 Four arms

Let `L_t`, `S_t` be the **same prespecified five long and five short names** for every arm, and let gross-budget target `G_t=1.00` of contemporaneous NAV. Set long-side budget `+G_t/2`, short-side budget `−G_t/2`.

For each selected stock define a **positive allocation multiplier** `q_{i,t}`:

- **EQUAL:** `q = 1`.
- **ROLLING_RISK:** use the **already frozen historical** 60 same-slot matured 240-minute endpoint absolute-return values, require **at least 40 prior matured observations**, form the specified median risk scale and its prefix-only floor/reference; compute inverse-risk multiplier clipped **[0.5, 1.5]**.
- **EWMA_RISK:** use the same matured endpoint observations with the established RMS EWMA decay **λ = 0.94**, original initialization/support/floor/reference, inverse-risk multiplier clipped **[0.5, 1.5]**.
- **S2C_RISK:** use the **frozen original** C3 calibrated endpoint absolute return `m_hat` and the original causal per-fold/per-stock/per-slot reference `b_{fold,i,slot}` and floor `m_floor_{fold,i,slot}`:
  \[
  q_{i,t}^{\rm S2C}=\operatorname{clip}\!\left(
  \frac{b_{\mathrm{fold},i,\mathrm{slot}}}{\max(\widehat m_{i,t},m_{\mathrm{floor},i,\mathrm{slot}})},\;0.5,\;1.5\right).
  \]
  These `b`/floor parameters come from the historical model/sizing protocol. They are **not fitted to this portfolio's P&L**. This keeps consistency with the prior Track 2 size policy, rather than inventing an entirely new learned overlay.

**Portfolio normalization** (new design's required constant gross): for `i` in either side `A_t = L_t` or `S_t`, compute unbounded proportional side weight

\[
 u_{i,t}=\frac{q_{i,t}}{\sum_{j\in A_t}q_{j,t}},
 \qquad w^{*}_{i,t}=\begin{cases}
 +(G_t/2)u_{i,t},&i\in L_t,\\
 -(G_t/2)u_{i,t},&i\in S_t.
 \end{cases}
\]

Apply the **15%-of-NAV per-name cap**, redistributing any excess *within the same side* across uncapped eligible names (water-filling) while preserving 50% long and 50% short when feasible. No side is permitted to absorb the other's unfilled budget, and realized gross and net drifts must be recorded.

**Meaning of the hypothesized “lull benefit”:** If S2-C forecasts a lower near-term absolute movement for an already-selected long or short, it receives a relatively larger allocation **within its side**. If it forecasts a higher movement, it receives less. Because **gross is held equal**, we can ask whether risk, drawdown and cost improvements reflect *which stocks were weighted*, not merely more cash. **Low predicted absolute movement does not imply positive expected return**; this is a risk allocation, not a directional or implied-volatility prediction.

### 5.3 Fairness, feasibility and missing data

- Fix the **same candidate times and signed holdings** before comparing sizes. Do not opportunistically drop a name only in S2-C because its prediction is missing, or retain it only because it later made money.
- **Primary matched universe:** At every planned sizing event, eligibility requires the necessary causal S2-C and classical input values for **each of the selected names**. If that fails, follow one *common* predeclared fallback for **every arm**: retain the prior positions/weights until the next eligible update (with actual mark-to-market and risk accounting), or if opening a new book, defer that entire common book. Record all such missing-opportunity events. Do not silently use future data.
- **Secondary attainable universe:** May show each arm independently on its own naturally attainable inputs, but label it **UNPAIRED** and never use it to claim an incremental S2-C advantage.
- **Per-name cap, rounding, min-ticket, volume constraints and required shortability** must apply identically to all arms. Failed physical orders can make realized books diverge; quantify this rather than pretending all positions are matched after execution.
- **Exposure matching is necessary but not sufficient**: log realized long/short gross, net exposure, stock concentration, turnover and total time deployed, and provide a nonexecuted exposure-normalized attribution. Costs must be charged on the actual incremental physical orders.

### 5.4 Two prespecified comparison layers

**Primary — constant-gross allocation improvement (both strategies):** Four arms with the exact `G_t=100%`, equal 50/50 side budgets, equal stock identities and equal entry/exit/membership rules. LSTM's value is measured against **each** EQUAL, ROLLING and EWMA. Report loss reduction even where all four arms lose; do not require profit as the success criterion.

**Secondary — optional *dynamic gross* lull allocation experiment (must be labeled separately):** Because S2-C may be better at identifying *market-wide* lull periods, a constant-gross test might miss a time-varying opportunity. If pursued, set a new **predeclared gross band [80%, 100%]**, using a causal robust aggregate of each arm's own near-term risk proxies to map low risk to 100% and high risk to 80%; use **the same functional mapping and reference calibration discipline across rolling, EWMA, S2-C**, plus a fixed-gross EQUAL benchmark. **Do not merge** this with the primary test, and attribute any advantage between (a) market timing/cash allocation, (b) within-side stock allocation, and (c) differences in turnover/cost. Parameters must be fixed before evaluating results; the present document does **not** optimize a dynamic gross mapping. The primary constant-gross test remains the first scientific result.

---

## 6. How to decide whether S2-C improved a strategy

**Primary paired questions**, per strategy and versus *all three* controls:

1. **Net economic outcome:** cumulative compounded NAV/P&L, net daily arithmetic/log returns, annual return, net improvement in USD and basis points of average gross exposure. A **smaller loss counts as an improvement**, provided the comparison is genuinely matched and not just a lower capital budget.
2. **Risk-adjusted performance:** Sharpe and Sortino calculated from the identical daily NAV calendar; annualized realized vol; maximum drawdown **size and duration**; downside semideviation; worst-day and worst-week losses; 95%/99% expected shortfall, acknowledging noisy extreme tails.
3. **Capital and liquidity efficiency:** average observed gross and net exposure, deployment ratio, sessions with zero exposure, number of simultaneous long/short positions, turnover, cash balance, borrow-utilization and exposure-normalized P&L. The stated **80% / 90%** exposure targets are diagnostic expectations.
4. **Attribution of improvement:** raw stock-price P&L, signed corporate-action/dividend P&L, commissions, spread/impact, borrow and funding, contributions by ticker, side, time-of-day and year. Distinguish exits generated by signal/membership, scheduled end, forced short availability and capital events.
5. **Specific lull-state test:** Using **only forecasts available before trading**, label below-median and below-20th-percentile **predicted** magnitude (thresholds frozen from prior permitted prefix), then *afterward* examine realized movement, drawdown contributions and the S2-C-versus-classical sizing differential in those bins. This is descriptive conditional validation, not ex-post trading eligibility; low realized volatility must never determine which orders got placed.
6. **Robustness:** Do not overstate a +$100 difference driven by a single corporate action or one stock. Show by-year results, top-two-winner removal as explicitly **arithmetic descriptive** (not funded counterfactual), 1.5× assumed frictions, concentration and missingness. Use dependence-aware uncertainty if cheap; no naive independent-trade t-test.

**Important safeguards against manufactured LSTM improvement:**

- Do **not** choose long/short signs, signal thresholds, rebalance times or model-side gross targets after observing which one favors S2-C.
- Do **not** screen 18 candidates and then report only a positive-looking one as if it were a preregistered test. This new design is motivated by prior repeated research and still uses a **repeatedly inspected 2021–2024 sample**. Treat any improvement as **exploratory** until prospectively tested.
- Distinguish a true **change in cross-sectional allocation** from simple lower realized gross exposure, no-trade periods or slightly different fill eligibility.
- Ensure there is no *same-trading-bar* fill using information not yet received, no lookahead matured endpoint controls, no overcounted short-sale proceeds and no dividend or split credit independent of associated raw-price changes.
- Do not call a better mean Sharpe proof of statistical superiority without block/cluster uncertainty, an untouched period, and an independent audit.

### Suggested qualitative scorecard (not a numerical optimization objective)

| Assessment | Meaning |
|---|---|
| `S2C_INCREMENTAL_POSITIVE` | Better net outcome **and** at least one material risk/efficiency benefit versus a specified control, without meaningfully lower gross exposure; disclose all other worsened metrics. |
| `S2C_LOSS_REDUCTION_ONLY` | Smaller loss on matched capital, but no robust drawdown/tail improvement or still worse than other classical methods. |
| `S2C_RISK_BENEFIT_ONLY` | Worse net outcome, but lower drawdown/tail loss or higher risk-adjusted efficiency; costs and exposure accounted for. |
| `S2C_NO_BENEFIT` | No meaningful improvement, or benefits vanish once input/exposure/cost differences are reconciled. |
| `HOLD` | Missing original forecasts, irreconcilable books, data gaps or short-execution rights prevent valid interpretation. |

These are **descriptive labels**, not significance tests. Every pair comparison remains visible, including contrary classical-risk outcomes.

---

## 7. Frozen first-pass parameters / strategy-only decision record

| Design axis | MICRO-CROSS | LONG-HORIZON-CROSS |
|---|---|---|
| Signal | Last 60-scheduled-minute leave-one-out residual return; top 5 long / bottom 5 short | 6-minus-1-month momentum `log(C[d−22]/C[d−126])`; top 5 long / bottom 5 short |
| Initial active decision | Daily **10:30 ET** | First full XNYS session each week **10:30 ET** |
| Direction/membership reviews | Daily 10:30 and 13:30 | Weekly 10:30; 10-session normal minimum tenure |
| Exit | Scheduled 15:45 closeout; no overnight plan | No fixed expiry; weekly buffered rank exit; natural multiday/week holds |
| Sizing refresh | 10:30 and 13:30 | Each full trading session at 10:30, membership fixed between weekly reviews |
| Rank hysteresis | Exit long if rank >8 / exit short if rank ≤N−7 | Same; plus 10 completed sessions normal minimum tenure |
| Target gross / sides | **100% / 50% long + 50% short** | **100% / 50% long + 50% short** |
| Per-name cap | **15% NAV** | **15% NAV** |
| No-trade size band | Change >20% of held notional **and** >$1,000 | Change >20% of held notional **and** >$1,000; preferred minimum new discretionary ticket $2,000 |
| Expected occupancy | ~81% of full-session scheduled time before delays; **target ≥80% mean RTH gross** | Continuous holding; **target ≥90% mean gross** |
| Execution costs | $0.002/share no minimum + assumed **3+3 bps per side**; stress 5+5 | $0.005/share $1/order minimum + assumed **5+5 bps per side** |
| Borrow | 2% ACT/365, subject to actual shortability/margin caveat | Same |
| LSTM function | Causal original 240-minute **absolute-return magnitude**; within-side inverse-magnitude weights | Same near-term magnitude proxy; **not** a multiday variance forecast |
| Main four-arm evaluation | EQUAL, ROLLING_RISK, EWMA_RISK, S2C_RISK with identical gross and stock directions | Same |
| Secondary research | Reversed residual-direction control (fixed), friction stress; optional model-wide lull timing separate | Friction stress, concentration and duration checks; optional model-wide lull timing separate |

**One intentional adaptation from the old implementation:** The new constant-gross, persistently held portfolio with periodic rebalancing is **not the frozen V5/V3 virtual-cohort algorithm**. The previous simulator and ledgers are the economic/audit reference, but these two books are *new proposals*. The next Codex prompt must not call them an exact replication of the old accounts.

**What constitutes a useful outcome even if unprofitable?** Suppose all arms are modestly loss-making after realistic costs but S2-C loses materially less, improves paired Sharpe or left-tail behavior, maintains similar actual gross exposure, and does not merely benefit from an isolated action credit. That is evidence of **incremental model-based allocation value**, not a proven trading alpha. Conversely, if classical EWMA does equally well at the same exposure, S2-C has not demonstrated a unique benefit.

**Do not optimize or implement anything on the basis of this document alone.** This document freezes two candidate designs and their comparison logic for a subsequent implementation prompt.
