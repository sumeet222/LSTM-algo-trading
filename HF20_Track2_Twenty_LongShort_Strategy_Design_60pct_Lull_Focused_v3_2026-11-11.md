# HF20 Track 2 — Twenty 5-long / 5-short strategies at 60% gross exposure

**Strategy research specification v3.0 | 2026-11-11 | PROPOSED, NOT EXECUTED**

**Scope:** Replaces the prior 10-strategy broad-net menu *as a proposed strategy specification* and **adds** the two preexisting high-utilization algorithms plus eight new lull-oriented candidates. This is a **strategy-design document only**, not a Codex prompt or claim of verified trading performance. Any older empirical results belong to their original book/cost/exposure configuration.

**Primary research question:** Can **the original frozen HF20 S2-C LSTM**, when used *only* for position sizing within a fixed long/short basket, improve an algorithm relative to EQUAL, ROLLING_RISK, and EWMA_RISK, even when all four variants are modestly loss-making? A reduction in comparable net loss counts, but must not be confused with a positive alpha, statistical significance, or mere exposure reduction. Directional profits are not guaranteed by being long some names and short others.

## 1. Version control, exact scope, and scientific motivation

1. **All 20 strategies:** `MICRO-CROSS-60`, `LONG-HORIZON-CROSS-60`, `BN-M01`–`BN-M05`, `BN-D01`–`BN-D05`, `LULL-M01`–`LULL-M04`, and `LULL-D01`–`LULL-D04`. Each picks five long stocks and five short stocks whenever at least ten are eligible; none has an event gate requiring a rare breakout before investing.
2. **New common gross exposure:** **60% NAV target** = **30% long plus 30% short**. At five-per-side EQUAL weights, that is **6% NAV per name** (signed), with a **9% per-name cap** for tilted weights. Individual names cannot absorb the other side's unused allocation. Total target *net* dollar exposure is zero, **not** necessarily market-beta neutral.
3. **Original two strategies are being *re-specified*, not retroactively changed.** The earlier `MICRO-CROSS` and `LONG-HORIZON-CROSS` designs **and their previously issued Codex implementation prompt** targeted **100% gross = 50%/50%**, with **15% name caps**. Their ongoing/completed results must retain the label `100%-GROSS ORIGINAL`. A new run of `MICRO-CROSS-60` or `LONG-HORIZON-CROSS-60` is a **separately versioned 60%-gross portfolio**; never alter the 100%-gross run or represent its economics as 60%.
4. **The existing ten BN candidates:** Preserve **all ten scores, clocks, lookbacks, rank/tenure rules and cost assumptions verbatim** from `HF20_High_Exposure_Broad_Net_Ten_LongShort_Strategy_Design_v2_60pct_2026-11-11.md`, reproduced below. These already target 60% gross; no silent recipe changes.
5. **Eight new hypotheses:** Four intraday and four multiday rank-based strategies focus on quiet/contained price dynamics **without consulting LSTM forecasts for direction or selection**. Their formulas/parameters below are *new prespecified proposals*, not purported results of the previous 18-strategy campaign.
6. **Lull hypothesis ≠ established economic result:** Earlier magnitude forecasting suggested informative non-extreme/lull-state predictions, but we have **not shown** that emphasizing low predicted movement necessarily improves directional returns. Magnitude is an **absolute endpoint log return at 240 scheduled XNYS trading minutes**, *not* signed return, future full-hold variance, implied volatility, or a reliable extreme-event detector. A quiet forecast may coincide with low upside and still lose money.
7. **Exposure discipline:** Unlike older R07-PERSIST (~1.6% mean S2-C RTH gross), the new portfolios seek sustained exposure **within a risk-limited 60% budget**. Actual occupancy can be lower due to eligibility, participation, short availability, cash/margin or physical fills; **do not backfill orders or delete unprofitable non-fills**.
8. **Data reality:** These strategies are new hypotheses informed by the historical 18-family M01–M09 and R01–R09 campaign and previously inspected 2021–2024 HF20 survivors. Any later positive result on those years is **exploratory and selected from multiple tests**. No existing Stage 6 audit or untouched confirmation is implied.

### 1.1 Compact inventory and target role

| Family | ID | Independent direction hypothesis | Directional review / intended residence | What LSTM could hypothetically help |
|---|---|---|---|---|
| Existing, rescaled | MICRO-CROSS-60 | Last 60-minute leave-one-out residual continuation | 10:35/13:35 ET; flat by close | Allocate among simultaneous intraday winners/losers |
| Existing, rescaled | LONG-HORIZON-CROSS-60 | 6-minus-1-month momentum | Weekly; persistent weeks | Reduce near-term risk while retaining weekly direction |
| Broad-net micro | BN-M01 | 30-minute residual reversal | 10:35/13:35; same-day | Temper outsized transient reversals |
| Broad-net micro | BN-M02 | Opening gap × first-hour continuation | 10:35/13:35; same-day | Reduce exposure to violent open moves |
| Broad-net micro | BN-M03 | VWAP deviation fade | 10:35/13:35; same-day | Rank risk of intraday deviation holds |
| Broad-net micro | BN-M04 | Same-clock 30-minute seasonality | 10:35/13:35; same-day | Clock-aware magnitude weighting |
| Broad-net micro | BN-M05 | Volume-weighted relative momentum | 10:35/13:35; same-day | Temper high-activity, high-movement names |
| Broad-net multiday | BN-D01 | Five-session reversal | Weekly; ≥5-session ordinary tenure | Avoid reversal blowups |
| Broad-net multiday | BN-D02 | Five-session market-residual reversal | Weekly; ≥5-session tenure | Avoid large idiosyncratic swings |
| Broad-net multiday | BN-D03 | 20/60-session trend | Weekly; ≥10-session tenure | Position during near-term pullbacks |
| Broad-net multiday | BN-D04 | Price-channel location persistence | Weekly; ≥10-session tenure | Size trends during calm periods |
| Broad-net multiday | BN-D05 | Overnight–intraday divergence | Weekly; ≥5-session tenure | Weight gap-sensitive positions prudently |
| New lull micro | LULL-M01 | Vol-normalized dual-window relative drift | 10:35/13:35; same-day | Reweight quiet continuation |
| New lull micro | LULL-M02 | Low-activity VWAP deviation fade | 10:35/13:35; same-day | Contrast quiet vs informed trends |
| New lull micro | LULL-M03 | Compression-weighted 90-minute channel slope | 10:35/13:35; same-day | Manage breakout risk after compression |
| New lull micro | LULL-M04 | Quiet opening-gap digestion/reversal | 10:35/13:35; same-day | Caution against noisy overnight reversion |
| New lull multiday | LULL-D01 | Vol-adjusted 6–1 momentum | Weekly; ≥10-session tenure | Manage quiet relative trends |
| New lull multiday | LULL-D02 | Quiet-residual five-session reversal | Weekly; ≥5-session tenure | Size lower-noise reversions |
| New lull multiday | LULL-D03 | Smooth 20-session path persistence | Weekly; ≥10-session tenure | Weight gradual trends |
| New lull multiday | LULL-D04 | Compressed 20-session breakout drift | Weekly; ≥10-session tenure | Manage quiet channels and jump exposure |

**Capacity:** Twenty strategy × four sizing arms means **80 independent model accounts** if all are implemented. This document does not require that they all be run at once or specify an implementation plan. The old two-strategy 100%-gross run is separate and does not count as either new 60%-gross result.

## 2. Universal causality, portfolio construction and cost policy

### 2.1 Eligibility, market calendar and rank conventions

- Historical starting point (if reused): HF20 20 surviving US equities, chronological 2021–2024 original F21–F24 forecasts. Transfer to a different universe requires actual timely model inputs and forecasts; **no unverified model generalization**. Use XNYS calendar and timezone-aware US/Eastern timestamps, correct early closes and DST.
- A strategy ranks only names with required **causally completed** signal history, aligned original S2-C and classical control inputs for the primary matched test, raw tradable data, and evidence-compatible stock/short handling. Select **5 distinct highest-score LONG** and **5 distinct lowest-score SHORT**. Score sign is not a threshold; all-positive or all-negative scores still yield 5/5. Use stable tie-break `(score, ticker)` determined before outcomes. When eligibility reduces the list below 10, log capacity shortage and apply **one identical deterministic fallback** across arms; do not invent a short locate or a fill.
- Define `C_{i,d}` as **split-consistent signal-only daily close** for XNYS session `d`; `O,H,L` similarly for signal-only price and `V` for split-share-consistent observed volume. Execute/mark actual positions using **raw-share** historical OHLCV and explicit valid split/dividend/other-corporate-action accounting. Signal prices are not fill prices.
- Returns are **log returns** unless noted, with `r_{i,[a,b]}=log(P_{i,b}/P_{i,a})`. `d` is the current review session and `d−1` its prior *completed* session. `rank=1` is best (highest score), `rank=N` worst. For 5/5 with three-rank hysteresis, ordinary long exit after eligibility/tenure if rank `>8`; short exit if rank `≤ N−7`; keep-side membership disjoint. If the short boundary is confusing for a general `N`, use `rank ≤ N−7` as the canonical exit criterion.
- Historical minute data may be missing; never forward-fill OHLCV into executable data, fabricate volume, use same-bar-on-close fills, or interpolate LSTM forecasts across origin slots. Check the physical entry and exit receipt rules from the established Track 2 engine.

### 2.2 Shared decision/hold schedules — and a justified timing change

- **Intraday (one original MICRO + five BN-M + four LULL-M = ten total):** Decide and review at **10:35 ET and 13:35 ET** on full sessions; signals use only completed observations and already-received **10:30 / 13:30 S2-C forecasts**. Receive data with the existing **2-minute assumption** and place at the next permitted raw-minute open with **10-minute order expiry**. Flat intention begins **15:45 ET** (or 15 minutes before early close). These are **not** full-day or overnight positions by intent. Any unfilled close persists as a real marked/liability-carrying position.
- **Multiday (ten strategies):** First full session each week at **10:35 ET** set/review signed membership using only earlier completed daily price data. At **10:35 ET on every full session**, weight-only rebalance when size bands trigger; never use this daily step to change long/short direction. Initial member selection and subsequent normal weekly review incorporate minimum ordinary tenure + rank hysteresis. Hold overnight and on weekends; no arbitrary ten-day *maximum* expiry.
- **Clock change versus original two v1 strategies:** Their earlier rule said 10:30/13:30 nominal decisions and 100% gross. This 60%-gross version standardizes the **decision/order-planning clock to 10:35/13:35** to allow the 10:30/13:30 completed minute windows and original forecast receipt without lookahead. **That is an explicit additional change**, not claimed to be identical to their earlier implementation. BN v2 already uses 10:35/13:35.
- Price-based decision windows end no later than the specified observation time and must use only information mature at the decision time. If the original forecast is not causally available at the planned time, the entire primary matched action uses the **same predeclared hold/defer fallback** across all arms rather than pushing only S2-C to a favorable later bar.

### 2.3 Common 60% portfolio and funding rules

- Each strategy × arm receives its own **$100,000 independent continuous NAV** and target **`G=0.60`** notional: `+0.30 NAV` allocated among 5 longs and `−0.30 NAV` allocated among 5 shorts. No annual reset. **No intentional gross leverage >0.60**. Restricted short proceeds are **not free additional capital** and borrowing needs valid margin/locates. Dollar-neutral is not beta-neutral.
- **Per-name cap `|w_i|≤0.09 NAV`**, hard; if some names are capped redistribute on same side only, and if a side is not feasible leave uninvested/notionally light, documenting realized exposure (do not push the other side above 30%). Equal book starts at 6% absolute NAV/name.
- **Exposure expectations (diagnostic, not test filtering):** Intraday 10:35→15:45 intended 310/390≈79.5% of ordinary RTH, hence max time-weighted mean **~47.7% NAV** before execution/risk constraints; target **≥45% mean realized RTH gross**. Multiday target **≥54% mean observed gross** and ≥90% sessions with nonzero exposure. These are never achieved by inserting hypothetical fills. Do not confuse 60% intended-at-activity with 60% all-session intraday observed exposure.
- **Rank buffers and trading bands:** At micro 13:35 review, change member only after three-rank hysteresis or forced exit; at multiday weekly review, enforce a **5 completed-session normal minimum** for reversal/D05/LULL-D02 and **10 completed sessions** for trend/channel/LULL-D01/D03/D04 and LONG-HORIZON-CROSS-60. For membership replacements, consider stable eligible ranks; fill all available side slots when permitted. Resize any existing holding only if target-size absolute discrepancy is **>20% of existing position notional AND >$1,000**. For discretionary new multiday tickets, prefer **≥$2,000** (do not suppress required forced liquidations). Small notional deltas accrue as target tracking error, not free instantaneous weight changes.
- No ordinary micro stop-loss or take-profit triggers; emergency solvency/risk, action, borrow and stock-eligibility events can force earlier exits using same rules for every arm. Preserve real overnight carry if the close cannot be filled. No arbitrary multiday per-lot expiration.

### 2.4 Execution costs: assumptions, not observed NBBO

| Setting | Intraday (all 10) | Multiday (all 10) |
|---|---|---|
| Commission / external physical order | **$0.002/share**, no minimum | **$0.005/share**, **$1/order minimum** |
| Effective half-spread concession / side | **3 bps** | **5 bps** |
| Additional market impact / side | **3 bps** | **5 bps** |
| Explicit hypothesis stress | micro 5+5 bps / 1.5× costs | 1.5× assumed costs |
| Short borrowing | **2% annual ACT/365** on actual short holdings | Same |
| Participation | ≤**1%** of previously observed minute volume | Same when minute execution is modeled |
| Execution | next causally permitted raw minute open; bounded 10-minute validity | Same |

Include real commissions, spread/impact **once** under the chosen print-price convention, borrows, split share/price effects, dividends or short dividends-in-lieu and any verified financing ledger. Historical NBBO and actual borrow locates are not certified by these assumptions. For a different stock universe, minimum liquidity/corporate-action history requirements may reduce realized occupancy; keep this visible.

## 3. Two original high-utilization strategies — newly 60%-gross variants

### 3.1 MICRO-CROSS-60 — 60-minute cross-sectional residual continuation

**Derived from** `HF20_High_Exposure_LongShort_Micro_and_Multiday_Strategy_Design_v1_2026-11-11.md`, but the new explicit 60%/9%-cap sizing and 10:35/13:35 decisions are different from its earlier 100%-gross/10:30/13:30 nominal design. **Do not treat the old running algorithm as having used these newer settings.**

At each decision, let `t` be its **already-matured observation cut-off** (10:30 or 13:30). For each stock with 60 contiguous eligible scheduled trading minutes ending at `t`, set

\[
R_{i,t}^{60}=\log\!\left(\frac{P_{i,t}}{P_{i,t-60}}\right),\qquad
A_{i,t}=R^{60}_{i,t}-\operatorname{median}_{j\ne i}\big\{R^{60}_{j,t}\big\}.
\]

Require ≥8 valid **other** names for the leave-one-out median and at least ten names overall for 5/5. Long **top five** `A_i`, short **bottom five** `A_i` (continuation, not reversal), regardless of whether scores are all weak. Trade after receipt at 10:35, refresh ranks at 13:35; retain long while rank≤8 and short while rank>`N−7`, replenish vacant side slots from best eligible unheld names. Reweight at both decisions by four sizing arms (see §7), with no pure rebalance unless both size thresholds are crossed. Start ordinary closing at 15:45; no planned overnight. **Hypothesis:** residual intraday moves continue enough to make a directionally interpretable book, while near-term LSTM magnitude optimizes within-side risk exposure. **Risks:** noise, churn, same-day cost drag, momentum reversal and 240-minute forecast vs shorter actual hold.

### 3.2 LONG-HORIZON-CROSS-60 — persistent six-minus-one-month momentum

Weekly first full-session 10:35 directional review based on completed signal closes:

\[
S_{i,d}=\log\!\left(\frac{C_{i,d-22}}{C_{i,d-126}}\right).
\]

Require ≥126 valid historical completed sessions (not future adjusted data); omit recent ~one month deliberately. Long five highest `S`, short five lowest. Normal **minimum 10 completed sessions**; after tenure at weekly reviews, exit long only if rank>8, short only if rank≤`N−7`. No maximum holding duration. At 10:35 every full session update **weights only**, using same contemporaneously eligible forecasts/controls and cost-aware size bands. Overnight risk, dividends, borrow and trend reversals are real. **Hypothesis:** persistent intermediate momentum creates a sufficiently long-lived base to evaluate recurring LSTM near-term risk sizing without suppressing market participation. **Risk:** momentum crashes, close-to-open action events, repeated sizing turnover and mismatch between daily 240-minute magnitude and multiweek directional holding period.

**Exposure-specific supersession:** Both original two had `G=1.00`, `+0.50/−0.50`, cap15%, high occupancy targets ≥80%/≥90% *expressed as gross NAV*. New values for these *two new IDs* are the common `G=0.60`, `+0.30/−0.30`, cap9%, diagnostic full-session micro≥45% and multiday≥54%. **Neither is a simple renaming of results.**

## 4. Five established broad-net intraday strategies (BN-M01–BN-M05)

These are **alternative directional hypotheses**, not a tuned ensemble. First intraday decisions occur at **10:35** to ensure the 09:30–10:30 first-hour observations and 10:30 frozen forecast can have passed the two-minute receipt assumption; a second review is at **13:35** (when that time is within the XNYS session). They normally flatten at 15:45. The decision uses the **latest actually received observation frontier**, not a hypothetical 10:35/13:35 closing print. They are designed to remain invested during the active window rather than waiting for rare event triggers.

### BN-M01 — Cross-sectional short-term **residual reversal**

**Source family:** M02 (micro reversal), M06 (residualization), R06 (residual trading). This intentionally opposes the `MICRO-CROSS` continuation baseline already under implementation.

At each scheduled decision compute a *received* most-recent **30 scheduled in-session minutes** log return and its leave-one-out market-relative residual:

\[
 a_{i,t}^{30}=r_{i,30}(t)-\operatorname{median}_{j\ne i}r_{j,30}(t),\qquad
 S_{i,t}= -\frac{a_{i,t}^{30}}{\max(\sigma_{i,h,30},10^{-4})}.
\]

Long the five names with strongest **negative recent relative shocks**, short the five with strongest **positive relative shocks**. Do not require extreme residuals. All positions follow the common schedule and hysteresis. **Hypothesis:** liquidity-driven overreaction reverses over the remainder of the session; **risk:** bid/ask bounce and short-horizon reversal can disappear after real execution costs, especially with 2-minute latency. No assumption that the future 240-minute sign is predicted by S2-C.

### BN-M02 — **Gap plus first-hour follow-through**, always-populated ranking

**Source family:** M03 gap fade vs M04 gap continuation, M05 opening-range behavior. Unlike rare-gap M04-T480, this book does **not** demand a confirming trigger to enter.

At each scheduled decision (10:35/13:35), calculate the split-consistent overnight opening gap `g_i=log(O_i,d/C_i,d−1)` and the **first 60 completed session-minute** return `u_i=log[P_i(10:30 ET observation frontier)/O_i,d]`, strictly after its data have been received. Let `σ^g_i` and `σ^u_i` be strictly prior-20-session (minimum 15) corresponding same-clock scales. Rank by

\[
 S_{i,d}=\tfrac12\frac{g_i}{\max(\sigma^g_i,10^{-4})}+\tfrac12\frac{u_i}{\max(\sigma^u_i,10^{-4})}.
\]

**10:35 and 13:35 both rank the same frozen opening score**; no new daily opening information enters at 13:35, so the default 13:35 membership change is **none** except new eligibility or forced exits. This is deliberate low-turnover exposure. Highest score long, lowest score short. Opposing gap/first-hour signs cancel rather than force zero exposure. **Hypothesis:** sustained early-day relative pressure persists; **risk:** news-driven gappers reverse later; a high-volatility gap forecast may attract high transaction costs.

### BN-M03 — **Session VWAP deviation fade**

**Source family:** M02/M08 mean reversion, M05 opening-range context.

At 10:35/13:35, compute the *observed-only* regular-session typical-price VWAP over all fully received minute bars from open to decision (minute `vwap_price` or `H+L+C` divided by 3 weighted by observed volume; fix one convention throughout). Do not fill missing minute volumes; if session price/volume coverage is inadequate, declare unavailable. Set

\[
 D_{i,t}=\log[P_i(t)/VWAP_{i,d}(t)],\qquad
 S_{i,t}=-D_{i,t}/\max(\sigma^{VWAP}_{i,h},10^{-4}),
\]

where `σ^{VWAP}_{i,h}` is the standard deviation of prior **20 completed sessions'** same-clock log-price/VWAP deviations, with minimum 15. Long unusually **below-VWAP** names and short unusually **above-VWAP** names; never require a deviation threshold. **Hypothesis:** transient price pressure mean-reverts; **risk:** true informed intraday trends persist and the strategy fights them. This uses *observed VWAP*, not a backfilled full-session VWAP.

### BN-M04 — **Same-clock intraday seasonality / continuation**

**Source family:** M07 same-clock persistence, M01 continuation and M09 intraday/overnight timing.

For each decision at **10:35** or **13:35**, set the predeclared historical observation clock `h` to **10:30** or **13:30**, respectively. Calculate each stock's most recent **20 completed sessions'** in-session 30-minute returns ending at that **already-matured observation clock** `h`; require at least 15. Define

\[
 S_{i,h,d}=\frac{\operatorname{mean}_{k=1}^{20}r_{i,30}(h,d-k)}
 {\max(\operatorname{sd}_{k=1}^{20}r_{i,30}(h,d-k),10^{-4})}.
\]

Long five with strongest positive historical same-clock drift, short five most negative, updating at the two fixed times. No need to wait for a current-day breakout. **Hypothesis:** repeated clock-specific return patterns persist; **risk:** historical averages are noisy and prior-day pattern may concern a different forecast horizon. All past windows must have matured before the current session.

### BN-M05 — **Relative return × causal volume-pressure continuation**

**Source family:** M01/M06 continuation, M08 volume conditioning and R09 abnormal-volume phenomena.

Use current last-60-minute relative return `a_i=r_{i,60}−median_{j≠i}r_{j,60}` and current preceding-60-minute *observed* share volume `V_i(t)`; `V^{ref}_{i,h}` is the **median same-clock 60-minute volume** over prior 20 completed sessions (at least 15; split-share consistent). Score

\[
 S_{i,t}=\frac{a_i(t)}{\max(\sigma_{i,h,60},10^{-4})}\times
 \operatorname{clip}\!\left(\sqrt{\frac{V_i(t)}{\max(V^{ref}_{i,h},\epsilon_V)}},\;0.5,2\right).
\]

Require valid nonzero historical volume scale; no volume-trigger abstention. Long positive high-volume residual movers, short negative high-volume residual movers. **Hypothesis:** relative stock moves supported by activity carry more information; **risk:** abnormal volume can mark exhaustion/reversal and increases slippage. **Different from MICRO-CROSS:** this uses a deliberate activity-dependent score, not plain residual ranks; report how often membership actually differs.

## 5. Five established broad-net multiday strategies (BN-D01–BN-D05)

Weekly stock selection at 10:35 ET on the first full trading day of the week; signals use data through the **previous completed session**. Persistently hold baskets, no fixed expiry, daily *sizing-only* updates at 10:35, after receipt of the 10:30 frozen forecast when available. Five-session normal minimum tenure for BN-D01/D02/D05; ten-session minimum for BN-D03/D04, then rank-buffer exit. Avoid the old 240-minute forced holding rule for these longer directional positions. Evaluate genuine overnight, dividend and short-borrow risks.

### BN-D01 — **Five-session cross-sectional reversal**

**Source family:** R04 weekly loser/winner reversal, M02 reversal.

\[
 J_i^{(5)}(d)=\log\!\left(\frac{C_{i,d-1}}{C_{i,d-6}}\right),
 \qquad S_{i,d}=-J_i^{(5)}(d).
\]

Long prior-week relative losers and short prior-week winners, **five of each** with no return cutoff. Continue holds through at least five completed sessions; weekly re-rank after buffer. **Hypothesis:** temporary weekly price pressure reverses; **risk:** a falling name can fall further after genuine negative news. Compare its cash-use and turnover to old sparse R04 and to persistent momentum `LONG-HORIZON-CROSS` without switching between signs after viewing results.

### BN-D02 — **Market-residual five-session reversal**

**Source family:** R06 factor residual reversal and R05 statistical-arbitrage intuition, with no cointegration claim.

Before the week's decision, estimate `β_i` by OLS of daily log return of stock `i` on a contemporaneous **leave-one-out equal-weight market return** from prior completed sessions `d−65` through `d−6` (60 points if data permit; require ≥50 complete aligned observations). Treat beta fitting as prefix-only; exclude the five return sessions being scored to avoid in-window fit leakage. Let

\[
 E_i^{(5)}(d)=\sum_{k=1}^{5}
 \left[r_{i,d-k}-\widehat\beta_{i,d}\,r^{(-i)}_{m,d-k}\right],
 \qquad S_{i,d}=-E_i^{(5)}(d).
\]

Long five most negative residuals, short five most positive; held with five-session minimum and hysteresis. **Hypothesis:** idiosyncratic dislocations revert after market-wide movement is removed. **Risks:** beta instability, systematic sector exposure remains, and leave-one-out peer returns can be correlated with the selected stock. No claim of true factor neutrality or pair cointegration.

### BN-D03 — **20-versus-60-session trend persistence**

**Source family:** R02 trend plus R01 momentum, but different from six-minus-one-month `LONG-HORIZON-CROSS`.

Using valid split-consistent signal closes through `d−1`, form `SMA20_i` and `SMA60_i` over the prior 20/60 completed sessions. Let `σ^{daily}_{i,60}` be prior 60-session daily log-return standard deviation, requiring ≥50 valid returns. Define

\[
 S_{i,d}=\frac{\log(SMA20_{i,d-1}/SMA60_{i,d-1})}
 {\max(\sigma^{daily}_{i,60},10^{-4})}.
\]

Long five strongest uptrends, short five strongest downtrends; ten-session minimum ordinary tenure and buffered weekly exits. **Hypothesis:** intermediate trends continue; **risk:** sharp momentum reversals and slow-to-adapt trend signals. Does **not** force flat when all scores are positive or negative.

### BN-D04 — **20-session channel-location persistence**

**Source family:** R03/R07 price-channel breakout, M05 range behavior. Remove the rare breakout trigger but retain a continuous channel-strength rank.

Compute prior-20-completed-session `H_i=max High_i`, `L_i=min Low_i` (all through `d−1`). Set

\[
 S_{i,d}=2\,\operatorname{clip}\!\left(
 \frac{C_{i,d-1}-L_i}{H_i-L_i},0,1\right)-1.
\]

Reject flat/invalid channels (`H_i−L_i≤0`), rather than divide by zero or create data. Long names trading near the top of their completed channel; short near the bottom. Ten-session tenure and weekly buffer. **Hypothesis:** persistent relative trend location carries directional information; **risk:** top-of-range stocks can mean-revert and dynamic channel widths are not directly comparable. Use no threshold that turns the book off.

### BN-D05 — **Overnight versus intraday divergence**

**Source family:** R08, M09 and overnight/intraday decomposition literature hypotheses in the prior 18-menu.

For the most recent **10 completed sessions**, define split-consistent overnight return `ON_{i,k}=log(O_{i,k}/C_{i,k−1})` and same-session intraday `ID_{i,k}=log(C_{i,k}/O_{i,k})`. Rank by

\[
 S_{i,d}=\sum_{k=d-10}^{d-1}(ON_{i,k}-ID_{i,k}).
\]

Long names with strong overnight-vs-intraday divergence and short names with the opposite divergence. Five-session minimum tenure, weekly ranking and buffered exits. **Hypothesis:** differences between overnight and regular-session price formation persist or contain an informative relative-pressure component; **risk:** earnings/news gaps, corporate actions, weekend moves and short-squeeze events. This is an explicit directional heuristic, not a paper-validated forecast of the coming week.


## 6. Eight new lull-focused strategies (all 5-long / 5-short)

**Interpretation of “lull-focused”:** The eight *directions* are determined by ordinary causal realized-stock features; their definitions do **not** condition on S2-C being correct, an observed future low-volatility state, or a known future profit. They are designed to maintain 5/5 books while generating more heterogeneity in quiet vs volatile recent-path characteristics. S2-C is then used **only for independent sizing**. Historical-volatility modulation of a directional score is part of that *fixed baseline*, and all four arms share it. This does not imply the LSTM predicts quiet conditions perfectly.

For intraday scores, `t` means the most recent completed 10:30 or 13:30 observation. Define `B_{-i,t}^{k} = median_{j≠i} r_{j,t-k:t}` and `a_{i,t}^{k}=r_{i,t-k:t}−B_{-i,t}^{k}`. Define `σ_{i,k,20}^{clock}` as the standard deviation of 20 **previous completed sessions'** same-clock `k`-minute log returns (minimum 15), flooring at 0.0001; this is **not** a lookahead risk forecast and is **not** refitted on later P&L. `RV_{i,t}^{k} = sqrt( Σ_{u=t-k+1}^t r_{i,u}² )` from only observed scheduled minute closes. For same-clock reference quantities, use medians over **previous 20 completed sessions**, require ≥15. For a zero, negative, or undefined price/range or an invalid history, exclude the name uniformly for all arms. Clipping is fixed before outcomes. All new intraday ranks use 10:35/13:35 member review, 15:45 planned close, three-rank hysteresis, micro costs/participation and standard 60% gross.

### LULL-M01 — Volatility-normalized dual-window residual continuation

At each 10:35 / 13:35 decision, compute **contiguous, completed** 30- and 60-minute residual log returns. Use a fixed (not learned) 50/50 blend:

\[
S_{i,t}=\frac{0.5a_{i,t}^{30}+0.5a_{i,t}^{60}}
{\max\{0.5\sigma_{i,30,20}^{clock}+0.5\sigma_{i,60,20}^{clock},\ 10^{-4}\}}.
\]

Long five strongest positive *risk-standardized relative continuation* scores, short five weakest, without an absolute-signal threshold. Unlike `MICRO-CROSS-60` (plain 60-min residual) or `BN-M05` (volume amplification), this combines drift at two windows and scales it by **historical same-clock** variation. **Lull hypothesis:** a modest but persistent relative trend in historically calmer names may be preferable to an equally strong but noisy move. **Risk:** division by a small scale makes otherwise weak signals appear strong; 1e−4 floor and hard score winsorization `clip(S,−10,10)` bound this, with ticker tie breaks. S2-C then resizes names based on its separate next-240-minute forecast.

### LULL-M02 — Quiet-activity session VWAP fade

Calculate the session VWAP for stock `i` from **observed raw-share trade-compatible minute-bar prices and volumes** up to the completed cut-off, with split-consistent signal transform if a corporate action occurs. Use a strictly predeclared bar-price proxy (typical `H+L+C)/3`) times observed volume only; **do not claim observed trade-by-trade true VWAP**. Let `D_{i,t}=log(P_{i,t}/VWAP_{i,t})`. Let `U_{i,t}` be summed observed last-60-min share volume divided by median **prior-20-session same-clock** 60-min volume; require positive reference and at least 15 historical sessions. Define

\[
S_{i,t}=-\frac{D_{i,t}}{\max(\sigma_{i,60,20}^{clock},10^{-4})}
\operatorname{clip}\left(\frac{1}{\sqrt{\max(U_{i,t},0.25)}},\ 0.5,2\right).
\]

Long large negative VWAP deviations and short large positive deviations, preferentially when *relative activity is quieter*. Unlike `BN-M03` (plain VWAP deviation fade) this has a prespecified low-volume interaction. **Risk:** low activity can also mean low tradeability and exaggerated concessions; participation rules and missing-volume filters remain binding. When the 13:35 VWAP baseline includes data since open, acknowledge that it is a cumulative intraday measure, not only the latest 60-minute window.

### LULL-M03 — Range-compression-weighted channel slope

For the **last 90 completed in-session scheduled minutes** ending at the cut-off, compute the signal high `H_i^{90}`, low `L_i^{90}`, first close `P_i^{start}` and last close `P_i^{end}`. Require all 90 minutes present; compute `range_i=(H_i^{90}−L_i^{90})/P_i^{end}` and reference `range_ref_i` = median matched 90-minute same-clock range over ≥15 of the prior 20 sessions. Define

\[
S_{i,t}=\operatorname{clip}\!\left(\frac{\log(P_i^{end}/P_i^{start})}{\max(range_i,10^{-4})},-2,2\right)
\operatorname{clip}\!\left(\sqrt{\frac{range^{ref}_i}{\max(range_i,10^{-4})}},\ 0.5,2\right).
\]

Long strongest compressed upward-path slopes, short strongest downward. No hard breakout trigger, so a low-range session still makes a rank. **Important timing:** the 10:30 cut-off is only 60 minutes after the open; therefore a **90-minute in-session range is *not available* at 10:30**. **At 10:35 use a 60-minute** first-hour variant replacing every `90` above with `60` and its matched same-clock prior-session reference; at 13:35 use the 90-minute formula. This two-window rule is fixed ex ante, not chosen after results. **Risk:** compressed paths can precede large jumps, and unusually tiny ranges can amplify noise despite floors and clips. Preserve full features lineage and note that 10:35/13:35 scores use distinct windows.

### LULL-M04 — Quiet opening-gap digestion / reversal

At 10:30 observation, compute prior-close to current raw-open **split-consistent signal gap** `g_i=log(O_{i,d}/C_{i,d-1})`. Compute completed first-hour intraday return `h_i=log(P_{i,10:30}/O_{i,d})`; at 13:30 use gap `g_i` and completed open-to-13:30 `h_i` (not same horizon). Define peer-relative gap `\tilde g_i=g_i−median_{j≠i}g_j` and reference gap scale `gref_i` = std of prior 20 observed completed-session overnight gaps, require ≥15, floor 1e−4. Let `quiet_i = clip(1/[1+RV_{i,t}^{60}/max(σ_{i,60,20}^{clock},10^{-4})],0.25,1)` (both realized magnitudes and historical scales are dimensionless log-return units, although their aggregation windows differ). Define fixed **gap-fade residual**

\[
S_{i,t}=-\frac{\tilde g_i}{\max(gref_i,10^{-4})}\cdot quiet_i.
\]

Long the strongest negative residual gaps, short strongest positive, *with more score weight for quieter current follow-through*. `h_i` is **reported as a diagnostic** and is not fitted or multiplied into the score, preventing accidental gap/follow-through optimization. `BN-M02` trades gap continuation; `LULL-M04` tests the distinct reversal hypothesis. Risks include earnings-driven information gaps and short squeeze; no forced zero exposure after large gaps, but ordinary borrowing and liquidity rules apply. Historical split/merger events must not be mistaken for tradable price gaps.

### New multiday common cadence

For `LULL-D01`–`LULL-D04`: new directional names chosen first full trading session each week at 10:35 ET using *prior completed daily data only*; daily 10:35 S2-C/classical **sizing-only** update. No ordinary overnight flattening; weekly rank buffer and the listed 5/10-session minimum tenure. In the daily formula below, `d` is the decision session, so all score samples end on `d−1`. No price-dependent future outcomes may affect signals.

### LULL-D01 — Historically quiet 6-minus-1-month momentum

Reuse the `LONG-HORIZON-CROSS-60` six-minus-one-month directional return `J_i=log(C_{i,d−22}/C_{i,d−126})`. With trailing **60 completed daily log returns ending at `d−1`**, minimum 50, set `σ_{i,60}` (sample std, floor 1e−4). Score

\[
S_{i,d}=\operatorname{clip}\!\left(J_i/\max(\sigma_{i,60},10^{-4}),-20,20\right).
\]

Long highest, short lowest; 10-session ordinary minimum tenure. This targets **return per historical daily noise**, rather than raw six-minus-one momentum. It is a new *directional* baseline and **not** proof that cross-sectional risk scaling via S2-C adds information beyond this old-vol normalization; compare exactly against ROLLING/EWMA sizing. Risks: quiet-value or calm-trend sector biases, sigma lookback mismatch, and a momentum crash.

### LULL-D02 — Residual weekly reversal among calmer names

Use `BN-D02`'s *causal* 5-session residual `E_i^{(5)}` and prefix-only beta fit from prior `d−65` through `d−6`, requiring at least 50 aligned days. Also obtain training-period residuals `e_{i,k}=r_{i,k}−βhat_{i,d}r_{m,k}^{(−i)}` from the same 60-day beta-fit window and let `σ_i^e = sample_std(e_{i,k})` (floor1e−4). Form

\[
S_{i,d}=-\operatorname{clip}\!\left(\frac{E_i^{(5)}(d)}{\max(\sqrt{5}\,\sigma_i^e,10^{-4})},-10,10\right).
\]

Long the strongest standardized **negative** five-session residual dislocations, short the positive; five-session normal minimum tenure. By normalizing by *past residual instability*, it differs from BN-D02's raw residual rank. **Risk:** quietly drifting stock may have structural change or sector exposure; standardized reversal can magnify small noisy residual deviations. This is **not** a stationary cointegration or factor-neutrality guarantee.

### LULL-D03 — Smooth-return path persistence (20-session efficiency ratio)

For the 20 **prior completed daily close-to-close** log returns `r_{i,d−20},…,r_{i,d−1}` (each requires its prior close), define net `R_i^{20}=Σ r_i` and path length `A_i^{20}=Σ|r_i|`. Form

\[
S_{i,d}=\begin{cases}
R_i^{20}/A_i^{20},&A_i^{20}>10^{-6},\\
0,&A_i^{20}\le10^{-6}.
\end{cases}
\]

Long five with highest smooth upward price-path *efficiency*, short five with lowest, with 10-session normal minimum tenure. This differs from BN-D03 (20/60 moving-average spread) and D04 (channel position). **Quiet-state hypothesis:** sustained direction through small repeated steps can be more predictable near term than abrupt trends; the score by itself does **not** reject volatile daily jumps when they line up in one direction. Report realized prior-day path volatility separately as a falsification check. Risk: persistent trends can reverse abruptly; score magnitude saturates near ±1 even for low-total-return paths.

### LULL-D04 — Compressed daily channel trend continuation

Using **prior completed** 20-session highs/lows and close endpoints, set `R20_i = (max(H_{d−20:d−1})−min(L_{d−20:d−1}))/C_{i,d−1}`, require positive width and price. Set reference `Rref_i` = median of **five nonoverlapping 20-session ranges available from the prior 100 fully completed sessions** ending `d−1`; this includes the most recent 20 but no future session. Require all five nonoverlapping windows complete. Let `trend20_i=log(C_{i,d−1}/C_{i,d−21})`; define

\[
S_{i,d}=\operatorname{clip}\!\left(\frac{trend20_i}{\max(R20_i,10^{-4})},-2,2\right)
\operatorname{clip}\!\left(\sqrt{\frac{\max(Rref_i,10^{-4})}{\max(R20_i,10^{-4})}},0.5,2\right).
\]

Long relatively smooth compressing uptrends, short relatively smooth compressing downtrends, 10-session minimum ordinary tenure. `Rref` is a historical **100-session median of five 20-session ranges**, despite the mnemonic name; it is *not* a rolling 60-session range. Fixed 20/100 structure ensures coherent data use. Distinct from BN-D04 (current close's channel location only). **Risk:** compressed ranges often precede unpredictable jumps; LSTM downweighting high forecast magnitude could help or suppress profitable breakouts.

### Cross-strategy distinctions and caveat

The eight new signals were not checked on held-out returns when written. Some will be **highly correlated** with existing BN/MICRO signals, so the number of genuinely independent hypotheses is smaller than 20. This is a menu for disciplined comparison, **not** an invitation to run a large post-hoc grid search and quote only the best Sharpe. All names/directions chosen by signals independent of S2-C. Model *lull bins* may be used for **attribution after positions are defined**, not to drop high-predicted-magnitude names in the primary experiment.


## 7. Sizing comparison — identical primary question for **all 20**

The *sole* difference between the four matched accounts for any one strategy is allocation **within the same fixed five-long/five-short names**, subject to common executable constraints. Every arm gets its own continuous $100k NAV, same directional signal, same selection/refresh clocks, same gross target, same short-borrow, market-data and execution assumptions.

For selected stock `i` at eligible origin `t` the frozen **original C-A FT16/CLOCK/C3** calibrated S2-C estimates

\[
\widehat m_{i,t}\approx \mathbb E\!\left[\left|\log(P_{i,e(t)}/P_{i,t})\right|\mid\mathcal F_t\right],\quad e(t)=t+240\text{ scheduled XNYS trading minutes}.
\]

It is not signed alpha, conditional variance, or a multiday return-risk model. **Never use training-only signed heads or the Phase2 independent replica**. The required model forecast and classical controls must have been available at the intended sizing decision, matched by `(stock, origin, fold, slot)` and genuine receipt timestamp. Do not interpolate over missing slots or use the future realized absolute return.

| Sizing arm | Fixed positive multiplier for an already-selected name |
|---|---|
| `EQUAL` | `q_i=1` |
| `ROLLING_RISK` | Original prefix-only mature 240-minute absolute-endpoint history: most recent 60 observations, ≥40 valid, median-based positive risk scale, historical reference/floor, then inverse-risk multiplier clipped `[0.5,1.5]` |
| `EWMA_RISK` | Original prefix-only mature 240-minute absolute endpoint observations, RMS EWMA `λ=0.94`, positive historical scale/reference/floor, multiplier clipped `[0.5,1.5]` |
| `S2C_RISK` | `q_i=clip(b_{fold,i,slot}/max(m_hat_{i,t},m_floor_{fold,i,slot}), 0.5, 1.5)` with **original frozen causal** `b` and floor; never fit them on P&L of these portfolios |

**Important exactness requirement:** The full original rolling/EWMA floor/reference/initialization schemes are defined in the model/risk artifacts, not newly estimated in this strategy proposal. Reuse them exactly when implementing; `median inverse risk` and `RMS λ=0.94` alone are *not* an authorization to silently invent substitute controls.

For selected long set `L_t` and short set `S_t`, normalize **within each side**:

\[
w^*_{i,t}=\begin{cases}
+0.30\,\dfrac{q_{i,t}}{\sum_{j\in L_t}q_{j,t}},&i\in L_t,\\[3pt]
-0.30\,\dfrac{q_{i,t}}{\sum_{j\in S_t}q_{j,t}},&i\in S_t.
\end{cases}
\]

Cap absolute weight at `0.09 NAV`; redistribute excess within that same side by deterministic capped-proportional water filling, never funding one side using the opposite side's unfilled budget. The *target* is always gross0.60 / long+0.30 / short−0.30 / net0.00. Costs/borrow/capital/rounding/participation may force lower actual exposure; all differences recorded. Rebalancing applies shared size bands to executed holdings; **identical gross target does not imply identical turnover or fill exposure**. It is an actual paired-book test, not an algebraic weight-only spreadsheet that ignores money.

### 7.1 What “the model is good in lull states” means experimentally

1. **Predefine reference bins causally** from permissible pre-evaluation/history-only original calibrated forecast distribution: `LOW` below historical 20th percentile, `MID` 20th–80th, `HIGH` above 80th; optionally report below/above historical median. Percentile cutoffs must be **frozen per appropriate fold/stock/slot before test returns**. If no defensible historical reference exists, show raw continuous forecast deciles post hoc for diagnostics only, **not** a predeclared trading regime.
2. In the **primary** constant-gross test, do **not** use the bins to exclude stocks, flip directions, change gross, or move to cash. Bin assignments are diagnostic labels and the S2-C continuous sizing uses the original calibrated forecasts with its own causal reference/floor.
3. Report forecast calibration/ordinal discrimination for observed **matured** 240-minute endpoints, separate low/mid/high model states (only where realized endpoint is actually observed with no leakage). Compare subsequent *risk/return contributions* and within-side allocation shifts for those state labels, by policy and year. Separate forecaster's classification of low *absolute return* from per-position P&L and tail-event management.
4. Always test whether any advantage is reproduced by ordinary rolling/EWMA risk scales at same target gross. In quiet periods, LSTM may **overweight low-opportunity names** and reduce gross directional profits; negative outcomes are informative.
5. For multiweek holdings, forecast applies to the next 240-scheduled-minute **endpoint only**; it cannot be interpreted as 5–30-day risk or a proxy for stock loan risk. Repeated daily resizing is an empirical hypothesis with costs, not proof that short-horizon calibration transfers.

### 7.2 Missingness and matched opportunity identities

At any planned sizing event, the entire direction/membership opportunity must be common to all four arms **before** seeing outcomes. Require all necessary S2-C/classical inputs for the fixed selected names; otherwise use an identical predeclared previous-book-hold or defer-new-book fallback for all arms, and account for any existing positions daily. Maintain complete date-level NAV continuity and track opportunity funnel `candidate → fully causal → forecast/control matched → funded/failed → exited`. Do not filter on future label availability or later successful execution. Optional per-arm attainable accounts, if produced, are **unpaired** and separate from the primary comparison.

## 8. Prespecified diagnostics and interpretation (not tuning rules)

At minimum, for **all 20 × 4** arm outcomes and **all 20 × 3** S2-C-vs-control comparisons when executed, report:

- **Economics and risk:** net USD, annualized/cumulative return, daily NAV Sharpe/Sortino/volatility, max drawdown and duration, worst day/week, ES95/ES99, net-per-gross-dollar-year and any margin/cash distress, by year.
- **Exposure and equity usage:** target/realized gross/long/short/net/beta where defensible, full-session mean exposure versus 60% target, zero-exposure share, count of funded longs/shorts, concentration and age of positions, utilization versus prior ~1.6%-gross sparse R07 as context **not a matched performance claim**.
- **Execution and exits:** physical order counts, turnover and size bands, missed/late/partial fills, earlier-than-intended exits, actual durations, rank-driven membership churn, borrow availability, participation, and no accidental lookahead or liquidity creation.
- **Accounting attribution:** raw-stock-price P&L, **signed** corporate actions (cash and dividend-in-lieu), borrow/funding, commissions, effective spread/impact; don't count split adjustments as trading alpha. Show stock/side/clock/year/forecast-bin contributions; disclose if corporate-action credits cause tiny net differences despite worse raw-price P&L (as in earlier R07/rolling comparison).
- **Lull diagnostic:** calibrated predicted low/mid/high endpoint absolute movement and realized absolute endpoint where observed; risk/return impact of S2-C allocation in those bins; note low-magnitude forecasting is not signed direction. Compare the low-forecast subset's **relative weight** under all four arms, not just nominal P&L.
- **Paired comparison:** S2-C minus each control on matched days; exposure-normalization diagnostics (explicitly nonexecuted), Δ gross and turnover/cost; differences on controls' worst/best days are descriptive **retrospective date-conditioned** and not a real protective hedge. Cheap by-year/month panel and paired dependence-aware descriptive uncertainty if reliable, not naive iid trade t-tests.
- **Robustness and generalization:** one prespecified 1.5× cost sensitivity, single-stock/corporate-action concentration, directional diversity/overlap among 20 strategies, and a genuinely new period/universe for later confirmation. Historical 2021–2024 fixed-survivor research was repeatedly inspected; correct for portfolio-family search in any inference. **No leaderboard winner becomes a proven strategy.**

A smaller *matched* net loss is an improvement in dollars, but if it comes from less actual risk, less exposure, changed signed opportunity population, better accounting treatment of dividends or a tiny isolated event, say so. A modest negative baseline is **acceptable as an experimental control**, but large losses, unverified shorts, broken NAV or noncausal inputs are failure modes, not evidence.

### 8.1 Excluded secondary experiment (requires separate authorization)

A conditional common-gross market-risk approach could later vary target gross over `[48%, 60%]` on causally observed aggregate predicted magnitudes. It would be a **different cash-timing hypothesis**, requiring rolling/EWMA counterparts and explicit exposure-matched controls. **Not part of these 20 primary policies.** Do not optimize which 20%-predicted-magnitude bins to trade on this repeatedly inspected sample and then call it confirmation.

## 9. Change record and source fidelity

| Source | What is carried forward | What changed in this v3 design |
|---|---|---|
| `HF20_High_Exposure_LongShort_Micro_and_Multiday_Strategy_Design_v1_2026-11-11.md` | MICRO-CROSS residual 60min continuation, LONG-HORIZON-CROSS 6–1 momentum, buffer, no-micro-overnight, daily/multiday sizing, controls and cost assumptions | **Separate 60%-gross IDs**, name cap9%, standardized receipt-safe 10:35/13:35 decision clock. Old 100% results remain distinct |
| `HF20_High_Exposure_Broad_Net_Ten_LongShort_Strategy_Design_v2_60pct_2026-11-11.md` | All 10 BN score definitions, eligibility, clocks, five/tenure rules, 60% exposure, costs and original LSTM overlay | No formula or rule change; original BN strategy text reproduced in §§4–5 |
| `HF20_Track2_Directional_Strategy_Research_Menu_Micro_and_Retail_2026-11-10.md` and subsequent rapid/final-three reports | M01–M09/R01–R09 families, lessons about sparse entry, premature exits, commission drag and low utilization | 8 additional *hypotheses* built from themes rather than claimed identical copies |
| Original S2-C F21–F24 artifacts / model calibration | Frozen C-A FT16/CLOCK/C3 calibrated next-240-XNYS-minute absolute endpoint return; original b/floor and matched classical input protocol | No new fitting, no signed alpha, no post-test retuning |

**Document classification:** Proposed **20-strategy design**. No backtest or implementation has been run by writing this specification. The existing original two 100%-gross implementations cannot be silently replaced or relabeled. Any later Codex implementation prompt should explicitly read this v3 as the 60%-gross definition, run accounting/causality gates, keep results lightweight and report *every* strategy and control, including failure labels.
