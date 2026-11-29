# HF20 Track 2 — Paper-verified trading algorithms using return magnitude and volatility

**Research audit and strategy-selection memo | 12 November 2026 | Literature review, not an implementation prompt**

## Executive assessment

The literature reviewed here contains **18 distinct referenced papers** across (i) sign/absolute-return decomposition, (ii) classification and threshold trading, (iii) volatility-managed positions and factors, (iv) downside-risk and covariance weighting, (v) options relative-value strategies, and (vi) critical studies of after-cost performance. Every paper recommended in the preceding conversation has been covered, rather than just the two or three initially highlighted. Two additional closely connected decomposition papers are included: Anatolyev–Gospodinov (2010) and Brou–Luger (2026).

**Verdict:** The strongest *distinct* mechanisms for future HF20 experiments are **(A) magnitude-conditioned hold/rebalance decisions**, **(B) a separately trained sign-plus-magnitude return forecasting system**, and **(C) whole-portfolio volatility-targeting with explicit turnover control**. A **four-class magnitude/direction classifier** and **downside-risk comparator** are secondary candidates. **Goyal–Saretto options dispersion trades should be deferred** until legitimate historical option quote coverage is available. Multiple foundational papers are important baselines or cautions, **not additional trading algorithms**.

None of the references demonstrates that an LSTM estimate of expected *endpoint* absolute log return by itself has positive expected return, reveals trade direction, forecasts option implied volatility, or predicts full multiday variance. Some papers work with entire conditional distributions, sign forecasts, factor variance or option surfaces. Those inputs are **not already supplied** by the frozen original S2-C model.

### Verification convention

- **F = primary full text actually examined:** mathematical or trading rule and section/table verified in an accessible paper, preprint or author-hosted text. This does *not* mean identical data, economic assumptions, or software are available.
- **P = primary publisher abstract/accessible article sections:** credible for statements literally appearing there; detailed parameters not verified unless expressly labeled.
- **U = not fully verified:** exact executable trading subrules cannot be asserted, even if the abstract mentions trading strategies. Use conditional proposals, never a claimed faithful replication.
- **PAPER:** original authors' methods and their original market, frequency, and experiment. **ADAPTATION:** a *new* HF20 design proposed here; it is not the published algorithm.

### Comparison to our already-executed HF20 research

The prior 20-policy experiment uses five long / five short stocks, around **60% target gross exposure (30%/30%)**, cross-sectional intraday and multiday price/volume signals, and EQUAL / rolling-risk / EWMA-risk / frozen **S2-C** sizing. The S2-C model predicts **expected absolute log-return at the endpoint 240 scheduled XNYS trading minutes ahead**; it is trained on a 48×16 own-stock input plus ten clock features and does not supply trade sign. Current sizing normalizes the multiplier

\[
q_{i,t}=\operatorname{clip}\!\left(\frac{b_{i,s}}{\max\{\widehat m_{i,t},m_{\mathrm{floor},i,s}\}},\;0.5,\;1.5\right)
\]

into fixed per-side budgets, with capital, position, partial-fill and rebalance-band constraints. Existing 20 policies already cover residual reversal, intraday residual continuation, opening-gap momentum, VWAP reversion, time-of-day trend, volume confirmation, compression channels, intermediate/shorter-term momentum, cross-sectional reversal, and lull-preferring **directional** definitions. **Do not recommend a paper as novel just because it adds a moving average or another momentum lookback.**

The 80-account 2021–2024 screen found 19/60 S2-C net advantages across baselines; four intraday candidates beat all three on net, but with $50k–$70k modeled friction and very large drawdowns. Long-horizon sizing lost versus rolling and EWMA in all ten cases and near-term model-horizon coverage was materially below held gross exposure. All 2021–2024 findings are retrospective, survivor-universe and repeatedly selected. These conditions motivate **cost-aware state retention and genuinely independent follow-up**, not another winner-finding pass on the same data.

---

## I. Decision table — which genuinely new algorithms are worth exploring?

| Research direction | Paper-specific mechanism verified | Not already done? | Can use frozen S2-C without retraining? | Priority and feasibility |
|---|---|---|---|---|
| **1. Magnitude-conditioned state switching / retention** | Arain–Snudden: signed forecasts control a long/short policy in below-threshold states; large signed forecasts revert to passive long. Nevasalmi: bearish class triggers sell/stay-out; middle and bullish classes trigger buy/hold. | **Yes**: changes whether to trade or preserve inventory, not merely continuous inverse-risk weights or a fixed 20%/$1,000 order band. | **Partly**: S2-C determines state, but an *independent direction* is needed. Original class thresholds cannot be copied from Bitcoin or daily index equities. | **High investigation priority; medium implementation**. Most directly addresses high turnover and lull-state hypothesis. |
| **2. Joint sign–magnitude expected-return signal** | Anatolyev et al.: joint sign/absolute-magnitude model forecasts signed carry returns; Brou–Luger: sign conditional on magnitude, monthly market-timing switch. | **Yes**: earlier 20 methods infer direction solely from lagged market features rather than a learned conditional sign/magnitude joint model. | **No, not faithfully**: frozen mean magnitude alone does not yield the required conditional joint distribution or signed direction. | **High scientific priority; medium/high implementation**. Separate training and independent validation required. |
| **3. Four-class magnitude-sensitive direction** | Lohrmann–Luukka: RF classifies S&P500 intraday returns into strong+/weak+/weak−/strong− and tests four strategies. | **Yes** as a *new forecast/classifier*; not just changing a magnitude-based weight. | **No** for original four-class probability estimates; can use magnitude as a feature of a new classifier only. | **Medium priority**. Precise four strategies not recovered from full text; paper replication **HOLD** until secured. |
| **4. Portfolio-level volatility timing / constrained 60% cap** | Moreira–Muir inverse variance; Barroso–Santa-Clara volatility-targeted momentum; Harvey et al. asset/portfolio volatility targeting. | **Yes**: existing four arms largely reshuffle **within** fixed gross; these schemes alter *total gross*. | **Yes as an experimental proxy**, but S2-C 240m expected absolute return needs an independently validated portfolio-risk aggregation and matched conventional control. | **Medium priority**; fast to prototype, **not** a fair fixed-gross sizing comparison unless split into its own estimand. |
| **5. Downside-volatility-managed benchmark** | Wang–Yan: conditional scaling by past downside volatility, plus fixed blends with unmanaged factor. | **Yes**: existing control uses rolling/EWMA total magnitude, not downside semivariance. | **A classical control yes; S2-C does not directly forecast downside risk.** | **Medium/high priority as comparator**, not proof of LSTM advantage. |
| **6. Risk-contribution allocation** | Maillard et al.: equal marginal contributions to total covariance risk. | **Yes** as an allocation control incorporating stock correlations. | **Only with new assumptions** linking S2-C magnitude to diagonal covariance and a historical correlation matrix. | **Lower priority** due risk estimation, turnover and only ten positions. |
| **7. Market-price time-series momentum with inverse vol** | Moskowitz et al.: own-asset return sign and inverse-EWMA-vol scaling. | **Partly**: stock-selection differs from the 5/5 cross-sectional rank, but trend/momentum family already explored. | Yes, as a separate comparison, with a completely different construction. | **Lower priority for S2-C**, good benchmark and ablation. |
| **8. HV–IV options-straddle relative value** | Goyal–Saretto: options sorted by historical minus implied volatility; long expensive/cheap side defined by sign of gap, with short options in opposite decile. | **Yes** vs earlier *long-only model-priced* HF20 straddle pilot. | **Not directly**: 240m endpoint magnitude is not 1mo IV/realized variance. | **DEFER** until observed quotes/contract resolution/hedging and horizon mapping. |

**Important qualification:** A paper's original backtest result cannot be imported as an HF20 return expectation. Even the most promising ideas are proposed **exploratory hypotheses** until tested with new, suitably independent data and costs.

---

## II. Primary return-magnitude and sign/magnitude literature: detailed, faithful extraction

### A1 — Anatolyev, Gospodinov, Jamali & Liu (2017): FX predictability and carry-trade decomposition [F]

**Exact paper:** *Foreign exchange predictability and the carry trade: A decomposition approach*, **Journal of Empirical Finance 42 (2017), pp. 199–211**, DOI **10.1016/j.jempfin.2017.03.005**. [Full published article, institutional repository](https://scholarworks.aub.edu.lb/server/api/core/bitstreams/3126a2e8-780e-4115-8741-1cf0f5015db8/content).

**Where verified:** §2.2 (general decomposition and component models); §4.2.1 (active individual-currency strategy); §4.2.2 / Table 5 (currency portfolio); Tables 4–5, printed pp. 207–209.

**PAPER construction:** The authors factor return into sign times absolute magnitude:

\[
r_{t+1}=\mathrm{sign}(r_{t+1})\,|r_{t+1}|,
\qquad \mathbb E_t[r_{t+1}]
=\mathbb E_t[\mathrm{sign}(r_{t+1})|r_{t+1}|].
\]

They use a binary model of sign, a **multiplicative-error model** for nonnegative magnitude, and a **joint dependence/copula** construction; the expected **signed** future return comes from their joint conditional distribution. They forecast the risky currency component, incorporate interest differential to form predicted carry return, then go **long or short currencies based on the sign of predicted carry return**. The paper also builds equally weighted cross-currency portfolios from those signs. This is not solely a magnitude-sizing study, and not necessarily `E[sign] × E[|return|]` (that equality needs conditional independence, which the copula explicitly relaxes).

**Actual reported economic exercise:** 2004–2016 FX out-of-sample; Table 5 reports end wealth **$155.15** per $100 and Sharpe **0.64** for decomposition-signed currency portfolio vs $79.95 and Sharpe −0.29 for linear comparator, using paper-specific costs and interest data. Do not transfer those numbers to US equities or an LSTM.

**Different from HF20?** **Yes.** We have numerous heuristic directional strategies and an independently trained absolute-return LSTM, but no verified *joint* sign/magnitude model feeding an expected signed return. Original S2-C's auxiliary training heads are not authorized out-of-sample directional predictors.

**HF20 ADAPTATION (not the paper's algorithm):** Fit a separate causal 240-minute sign model with `p_{i,t}=P(R>0|F_t)`, then (a) test a **conditional-independence approximation** `\hat\mu=(2p-1)\hat m` as a deliberately simplified baseline, and (b) if data and sample permit, estimate `P(sign|m,F)` or a conditional joint distribution. Contrast against signed-only and frozen S2-C-only size policies; test gross price P&L *and* net costs. Need no overlap/leakage from 240-minute labels. **Feasibility:** medium/high; **not a quick drop-in trading rule**.

### A2 — Brou & Luger (2026): condition sign on magnitude [F]

**Exact paper:** *A new decomposition approach to modeling financial returns: Conditioning sign on magnitude*, **Journal of Banking & Finance 189 (2026), 107716**, DOI **10.1016/j.jbankfin.2026.107716**. [Complete 76-page arXiv version](https://arxiv.org/pdf/2606.04153); [published summary](https://www.sciencedirect.com/science/article/abs/pii/S0378426626000907).

**Where verified:** methodological decomposition in §2; forecasting §3.1; **economic strategy §3.2, PDF pp. 28–31**, Table 6, utility Tables 7–8.

**PAPER construction:** Construct a marginal model for nonnegative magnitude and a **sign distribution conditional on contemporaneous magnitude**, so that large versus small future movements may carry different directional probabilities. This is conceptually different from presuming sign and magnitude are independent. Tests **monthly US aggregate stock-market excess returns**, not intraday individual stock allocation. §3.2 executes a **long-stock-market / risk-free-asset** switch each month: buy market for next month if *forecasted excess return* is positive; otherwise hold risk-free asset. Charges **10 bps whenever switching**. Evaluates total wealth, return, Sharpe, MDD, utility and compared momentum switching. Example Table 6 at a three-variable configuration reports CSM terminal wealth about $181.68 for $1 initial vs buyhold $104.63 over May 1981–Dec 2021. This is a model-specific historical result, **not** a 240-minute equity forecast result.

**Different from HF20?** **Yes** for the conditional-sign architecture, but only a partial match for portfolio execution: market/cash monthly switching is not our 5-long/5-short continuous stock-universe strategy.

**HF20 ADAPTATION:** Use archived S2-C *mean magnitude as one predictor* in a newly trained conditional sign probability model. To replicate the **paper's** joint-distribution expectation, must also estimate a **magnitude distribution**, not just the S2-C conditional mean. Alternative cheaper research test (plain `P(sign|mhat,other states)`) must be labeled **HF20-inspired**, not a Brou–Luger replication. Distinct question: are signs more reliable conditional on the magnitude estimate? Cost and multiple-testing sensitivity central. **High scientific interest; medium/high implementation.**

### A3 — Arain & Snudden (2026): below-forecast-threshold trading [F]

**Exact paper:** *When Are Statistical Forecast Gains Economically Relevant? Evidence From Bitcoin Returns*, **Journal of Forecasting**, online Dec 2025 / 2026 publication, DOI **10.1002/for.70077**. [Open complete article](https://onlinelibrary.wiley.com/doi/full/10.1002/for.70077).

**Where verified:** §4.4 *Threshold Trading Strategies*, formula and **Table 4**; §4.4.1 *Trading Fees*, **Table 5**; supporting information for alternative thresholds.

**PAPER construction (important nuance):** A VAR produces a **signed** daily Bitcoin return forecast `\widehat r_{t+1|t}`. The real-time threshold `\sigma_t` is the **expanding-window standard deviation of earlier one-step-ahead signed forecasts**, initialized with one pre-evaluation year of OOS forecasts. The strategy's contribution on a day is

\[
 r^{\mathrm{state}}_{t+1}=\begin{cases}
  \mathrm{sign}(\widehat r_{t+1|t})r_{t+1},&|\widehat r_{t+1|t}|\le\sigma_t,\\
  r_{t+1},&|\widehat r_{t+1|t}|>\sigma_t.
 \end{cases}
\]

It trades **signed LONG/SHORT** when forecasts are relatively moderate; it is **PASSIVE LONG BTC** when signed forecasts lie above the absolute cutoff — **not flat/cash** and not an absolute-return-only forecast. This matters: our earlier high-level description of “skip extreme” is insufficient to replicate the paper. The paper uses an ex ante **forecast-dispersion** threshold, not sample hindsight actual-return magnitude. Table 4 shows heterogeneous predictor outcomes, not a universal improvement. Table 5 applies a **0.2% trading fee per active day**; with USD-index predictive input, paper reports 146 threshold trade days compared with 305 regular long/short trade days and net outcomes 200% vs 140%, under its own simplifying accounting conventions. This cannot be extrapolated to equity shares or our costs.

**Different from HF20?** **Yes.** Our low-volatility candidate names are based on past movement patterns, and S2-C currently changes weights continuously; it has **not** implemented a magnitude-conditional *discrete change in trade policy* with an always-available passive state.

**HF20 ADAPTATION:** Use `\widehat m_{i,t}/b_{i,s}` and an **ex ante fixed threshold** from preselection data or an authorized subsequent validation sample to classify predicted magnitude as low/normal/high. Keep direction from an existing independent price signal. In low predicted magnitude states, compare (a) retaining existing positions instead of rebalancing, (b) allowing only strong, after-cost directional trades, (c) classical rolling/EWMA magnitude-based versions. For high magnitude states prescribe a **causal passive base allocation** or a predeclared no-new-risk policy; do **not** copy the BTC passive long into a 30/30 market-neutral book without designing that different benchmark. Keep separate gross exposure/turnover effects and equal-activity diagnostics. If 2021–24 bins are used to pick a threshold, evidence is exploratory, not independent validation. **High priority, medium feasibility, no new LSTM training required but signed baseline needed.**

### A4 — Nevasalmi (2020): multinomial prediction with explicit hold state [F]

**Exact paper:** *Forecasting multinomial stock returns using machine learning methods*, **Journal of Finance and Data Science 6 (2020), pp. 86–106**, DOI **10.1016/j.jfds.2020.09.001**. [Full open PDF](https://www.utupub.fi/server/api/core/bitstreams/11f01149-0bfe-49d7-8ccb-39d919b65775/content).

**Where verified:** Eq. (3), pp. 88–90, training-set return-quartile thresholds; §4.3 and **Table 5 printed p. 101** (strategy transition matrix); Table 6 on p. 101 (trading results).

**PAPER construction:** Predict one of **three classes** for a daily S&P500 equity-index excess return: **lower-quartile / middle / upper-quartile** (the cutoffs computed on **training** returns). Class `1` is the bearish tail; classes `2` and `3` are middle/positive. The paper's exact **previous-position-dependent** trading table is:

| Newly predicted class | Previously out of market (previous class 1) | Previously invested (previous class 2 or 3) |
|---|---|---|
| 1 (lower-tail return) | **STAY OUT** | **SELL** |
| 2 (middle return) | **BUY** | **HOLD** |
| 3 (upper-tail return) | **BUY** | **HOLD** |

This is **index long-or-cash**, not 5-long/5-short. The explicit HOLD state avoids needless repeated orders. The paper compares kNN, gradient boosting, RF, ANN, SVM; uses an assumed **0.1%** transaction cost. Table 6 terminal wealth $351.54 for its gradient-boosting model vs paper buy-and-hold $195.86 from initial $100, with paper-specific sample and assumptions. A separate short-selling exercise is discussed but the **primary Table 5 is without shorting**.

**Different from HF20?** **Yes.** A rule that actively preserves inventory under intermediate *predicted outcome classes* is different from a generic dollar/relative trade-size band. **BUT** S2-C alone cannot identify the bearish class because it forecasts absolute return only.

**HF20 ADAPTATION:** Build a separate signed class model; or, for a cheaper frozen-LSTM-only trial, use the magnitude estimate as a **state-dependent hold/resize permission** while retaining a fixed directional strategy. The latter is **not** Nevasalmi's class labels or a faithful replication. Evaluate 5/5 inventory coverage, opportunity cost and actual order savings; do not equate turnover reduction with forecast alpha. **High priority as cost/occupancy mechanism, medium if sign classifier required.**

### A5 — Lohrmann & Luukka (2019): four-class strong/weak intraday index prediction [P/U]

**Exact paper:** *Classification of intraday S&P500 returns with a Random Forest*, **International Journal of Forecasting 35(1) (2019), pp. 390–407**, DOI **10.1016/j.ijforecast.2018.08.004**. [Publisher full record/accessible abstract](https://www.sciencedirect.com/science/article/pii/S0169207018301481); [LUT University publication metadata](https://research.lut.fi/converis/portal/detail/Publication/11649150).

**What the PRIMARY publisher confirms:** The *S&P500 open-to-close return*, rather than a stock's 240-minute endpoint movement, is classified into **strong positive / slight positive / slight negative / strong negative** by RF; paper compares **four trading strategies** with buy-and-hold; prediction of the stronger absolute-move classes contributes the most on average. The publisher text confirms RSI/MACD/Bollinger features are transformed rather than simply used raw.

**What is NOT VERIFIED:** Exact bin thresholds, exact definitions/payouts of the four trading strategies, execution/slippage assumptions, and specific threshold-based capital allocations. The accessible publisher record was not the complete trading-method paper. **Do not fabricate Strategy 1–4 algorithms or claim we can replicate them.** University catalog lists a parallel archived copy, but its linked item could not be accessed during this audit.

**Different from HF20?** **Yes** at the predictive target/classification layer. Our existing directional strategies lack four-class probabilities and execute based on heuristics; our S2-C is only a conditional absolute mean. **ADAPTATION:** a separately trained 240-minute four-outcome classifier could be combined with S2-C magnitude forecasts; choose strong-class probability-based confidence *before* test-period P&L is examined. **Medium priority pending actual full text; exact paper replication HOLD.**

### A6 — Goyal & Saretto (2009): HV–IV-ranked options spreads [F]

**Exact paper:** *Cross-section of option returns and volatility*, **Journal of Financial Economics 94 (2009), pp. 310–326**, DOI **10.1016/j.jfineco.2009.01.001**. [Full working paper](https://www.ruf.rice.edu/~jgsfss/goyal_041808.pdf).

**Where verified:** §2 data/volatility construction; **§3.1–3.2** decile sorts, option returns, printed working-paper pp. 7–10 and empirical tables.

**PAPER construction:** Estimate a stock's historical volatility from past daily prices and ATM option IV from bid/ask-derived calls/puts. Rank stocks by **`log(HV)-log(IV)`** monthly. High-HV relative to IV indicates options apparently **cheap**; low-HV relative to IV indicates relatively **expensive** options. Compare high/low decile call/put and **straddle** returns; take long and short volatility-side option exposures with options close to ATM and near one-month life. Trades are initiated the **Tuesday after monthly expiration Friday**, i.e. deliberately one day after the signal to mitigate stale-quote bias; initial price midpoint of closing bid/ask, terminal payoff at expiration. The paper admits American early exercise simplifications and shows bid/ask-style costs materially reduce excess returns. This is not “buy a straddle whenever predicted absolute return is high.”

**Different from HF20?** **Yes**, but our previous option pilot had incomplete historical trade exits and no historical NBBO; synthetic option pricer did not establish executable trades. Moreover, `\widehat E|\log(P_{t+240}/P_t)|` cannot legitimately be plugged in for a **one-month integrated realized variance forecast** or option IV. **HF20 ADAPTATION:** only with genuinely matched-horizon forecast, actual historical contract **bid/ask at entry/exit**, dividends/exercise/expiry, short option risk and spreads. Until then **defer**, no model-price P&L promotion.

### A7 — Granger & Sin (2000): forecastable absolute returns, not a trading rule [P]

**Exact paper:** *Modelling the absolute returns of different stock indices: Exploring the forecastability of an alternative measure of risk*, **Journal of Forecasting 19 (2000), pp. 277–298**, DOI **10.1002/1099-131X(200007)19:4<277::AID-FOR774>3.0.CO;2-5**. [Publisher abstract](https://onlinelibrary.wiley.com/doi/abs/10.1002/1099-131X%28200007%2919%3A4%3C277%3A%3AAID-FOR774%3E3.0.CO%3B2-5); [university repository](https://escholarship.org/uc/item/48r4781r).

**Verified:** Contrasts an **AR-like process for observed absolute return** with **Asymmetric Power ARCH** on Hang Seng, Nikkei and S&P500; forecasts absolute returns as a risk observable and investigates distribution tails. **No buy/sell/position-sizing backtest is established by the available paper evidence.** Useful direct **magnitude forecasting baseline** or residual diagnostics, not a candidate trading algorithm. 

### A8 — Anatolyev & Gospodinov (2010): original sign–magnitude theory [P]

**Exact paper:** *Modeling Financial Return Dynamics via Decomposition*, **Journal of Business & Economic Statistics 28 (2010), pp. 232–245**, DOI **10.1198/jbes.2010.07017**. [Author working PDF](https://pages.nes.ru/sanatoly/Papers/Decomp.pdf), [publisher/abstract](https://doi.org/10.1198/jbes.2010.07017).

**Verified scope:** Sign and absolute-magnitude component dynamics motivate the 2017 paper's combined forecast. The 2017 paper explicitly applies the original decomposition to traded currencies. **We do not assert an independent 2010 HF20-ready execution recipe or infer precise trading P&L from the 2010 framework** without extracting its own relevant tables. Its role is **modeling reference**, subsumed under proposal A1/A2.

---
## III. Volatility-based algorithmic position-sizing and portfolio papers

The papers in this section **mostly do not trade absolute returns directly**. They use lagged realized variance, standard deviation, downside risk or portfolio covariance to determine scale or factor exposure. They are relevant because our S2-C predicted *absolute endpoint movement* is being deployed as a risk-sizing proxy, and because the comparison to existing rolling/EWMA controls should reflect strong classical benchmarks rather than weak straw men.

### V1 — Moskowitz, Ooi & Pedersen (2012): time-series momentum and inverse volatility [F]

**Paper:** *Time Series Momentum*, **Journal of Financial Economics 104 (2012), pp. 228–250**, DOI **10.1016/j.jfineco.2011.11.003**. [Full author/course-hosted PDF](https://fairmodel.econ.yale.edu/ec439/mosk.pdf).

**Verified:** §3.2 and §4.1. For instrument `s`, direction follows the **sign of that instrument's own past k-month excess return**; go long if positive, short if negative. Positions held `h` months in their research design. Weight `\propto 1/\hat\sigma_{s,t}`, where `\hat\sigma` uses **exponentially weighted lagged squared daily returns**. Their illustrative 12-month sign, one-month holding TSMOM strategy targets **40% ex ante volatility per contract** before averaging many futures positions. This is **not** a stock-only fixed 30/30 five-long/five-short portfolio and is **not** simply cross-sectional ranking of the best/worst five. Empirical paper covers diversified futures across asset classes.

**Novel relative to HF20?** Somewhat: **time-series sign** differs from relative cross-sectional selection, but direction/volatility scaling is already conceptually close to our momentum and EWMA arms. **Use mainly as a methodological baseline**, not priority 1. Additional important implementation control: independently compute scaled **buy-and-hold/always-long** and scaled momentum performance (Kim–Tse–Wald below).

### V2 — Moreira & Muir (2017): scale entire portfolio by inverse variance [F]

**Paper:** *Volatility-Managed Portfolios*, **Journal of Finance (2017)**, DOI **10.1111/jofi.12513**. [Full PDF](https://law.yale.edu/sites/default/files/area/workshop/leo/leo17_moreira.pdf).

**Verified:** original design Eq. (1), theoretical §III. Rather than recomputing each stock's share within a fixed gross budget, the managed factor excess return is proportional to

\[
 R^{VM}_{p,t+1}=\frac{c}{\widehat\sigma_{p,t}^{\,2}}\,R_{p,t+1},
\]

where the original application relies on **lagged factor-level realized variance**, typically previous month, and `c` normalizes unconditional exposure. The paper reports favorable alphas and Sharpe performance for several equity factors. **The factor's sign/constituents already exist**; the mechanism scales exposure to the whole factor.

**Novel relative to HF20?** **Yes as portfolio-level gross sizing**, since HF20 ordinarily maintains 60% gross and only reallocates 30%/30% *within* sides. However, **HF20 S2-C is not itself a factor variance model**. Any S2-C-inspired `\widehat\sigma_p` requires a documented distribution/covariance mapping and validation; naive summing of asset `E|R|` is not portfolio volatility. If allowing total gross to vary, compare LSTM vs historical variance under **identical gross cap, capital, borrow, turnover and dynamic-budget rules**, and separately display return per invested dollar. **Medium distinct priority**.

### V3 — Barroso & Santa-Clara (2015): volatility-targeted momentum [P]

**Paper:** *Momentum Has Its Moments*, **Journal of Financial Economics 116 (2015), pp. 111–120**, DOI **10.1016/j.jfineco.2014.11.010**. [Published article summary](https://www.sciencedirect.com/science/article/pii/S0304405X14002566); [SSRN working version](https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID2536226_code1607404.pdf?abstractid=2041429&mirid=1).

**Verified mechanism:** Existing cross-sectional winner-minus-loser **momentum factor** is volatility-managed, using **recent (roughly six-month) historical momentum return volatility** to vary the momentum portfolio's scale. Aimed particularly at reducing severe momentum crashes. The paper reports roughly doubled Sharpe of their momentum factor under historical assumptions. The original formula should be taken from the full version before attempting literal mechanical replication; this memo does **not** claim a paper-prescribed 5-long/5-short or a 240-minute schedule.

**Novel relative to HF20?** **Yes only at factor-gross target level**, not at directional strategy level, since our LONG-HORIZON-CROSS and other BN-D strategies already use momentum. Might be cheaper/lower-turnover than frequent S2-C resizing; compare portfolio-level scale and membership effects separately. **Medium priority**.

### V4 — Daniel & Moskowitz (2016): momentum-crash-aware dynamic weight [P/sections]

**Paper:** *Momentum Crashes*, **Journal of Financial Economics 122 (2016), pp. 221–247**, DOI **10.1016/j.jfineco.2015.12.002**. [Open published article](https://doi.org/10.1016/j.jfineco.2015.12.002); [NBER paper](https://www.nber.org/papers/w20439).

**Verified:** Momentum crashes are associated with **panic states after market declines and high market volatility**, especially subsequent rebound episodes. Their §4 dynamically weights winner-minus-loser momentum based on conditional **expected momentum return** `\mu_t` **and** conditional variance `\sigma^2_t`; an optimal mean/variance-style weight is proportional to `\mu_t/\sigma_t^2` (with specific paper normalization). Reported out-of-sample gains are for their market, signal and horizon.

**Novel relative to HF20?** Not just a low-volatility weighting scheme. To apply **faithfully**, need a **signed expected strategy return** as well as variance for the momentum basket; S2-C alone supplies neither. A cheaper HF20 state-risk override based on historical drawdown/market volatility is **inspired by**, not a Daniel–Moskowitz replication. Could use the strategy for a **stress-control diagnostic**, but it changes gross exposure and may conceal incremental S2-C contribution. **Secondary priority**.

### V5 — Harvey et al. (2018): asset- and portfolio-level volatility targeting [F]

**Paper:** Harvey, Hoyle, Korgaonkar, Rattray, Sargaison & Van Hemert, *The Impact of Volatility Targeting*, **Journal of Portfolio Management 45(1) (2018), pp. 14–33**, DOI **10.3905/jpm.2018.45.1.014**. [Full PDF](https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf).

**Verified:** Evaluates volatility targeting across a broad set of markets and distinguishes how scaling **assets vs diversified portfolios** changes tails, drawdowns and turnover. Rather than a new buy/sell alpha, this is a **choice of risk budget**: exposure tends to fall after realized volatility rises and rise during calm states. Useful for setting **gross exposure caps**, drawdown risk and turnover-aware risk control. **Not a new directional signal** beyond our twenty. Pair with Moreira–Muir to avoid confusing portfolio-level scaling and within-side cross-sectional weighting.

### V6 — Wang & Yan (2021): downside-volatility management [P/sections]

**Paper:** Feifei Wang & Xuemin (Sterling) Yan, *Downside Risk and the Performance of Volatility-Managed Portfolios*, **Journal of Banking & Finance 131 (2021), 106198**, DOI **10.1016/j.jbankfin.2021.106198**. [Publisher record and accessible sections](https://www.sciencedirect.com/science/article/pii/S0378426621001576).

**Verified:** Use **previous downside volatility** to scale factors, instead of total-volatility measure; show favorable comparisons for nine equity factors and 94 anomaly portfolios. Also investigate **fixed-blend** portfolio (managed + unmanaged) to avoid optimizing unimplementable full-sample regression weights. The publisher's detailed text reports downside-managed outperformance in more test strategies than corresponding total-volatility management, although real-time performance depends on estimator and fixed blend.

**Novel relative to HF20?** **Yes as an important classical control**, especially if our S2-C expected |R| inadequately distinguishes adverse negative moves from benign positive moves. Define downside-volatility from **past observed negative returns**, using strictly causal windows, and fix the blend ex ante. **S2-C's absolute forecast alone is symmetric in sign**, so label the study a comparator or hybrid with an added sign model, never “S2-C predicts downside variance”. **High importance as benchmark, medium priority as new research arm.**

### V7 — Maillard, Roncalli & Teïletche (2010): equal risk-contribution portfolios [P/full available]

**Paper:** *On the Properties of Equally-Weighted Risk Contributions Portfolios*, **Journal of Portfolio Management 36(4) (2010)**, DOI **10.3905/jpm.2010.36.4.060**. [Working full PDF](https://www.thierry-roncalli.com/download/erc.pdf); [research abstract](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1271972).

**Verified construction:** Estimate covariance `\widehat\Sigma` and choose weights with approximately **equal absolute/percentage contributions to portfolio risk**, instead of equal cash notional. For standard unconstrained portfolio variance `w^T\Sigma w`, volatility contribution is `w_i(\Sigma w)_i/\sqrt{w^T\Sigma w}`. Practical long/short equity risk budgeting needs explicit side/covariance/short constraints; one cannot assume a long-only ERC solution survives in a zero-net 5/5 book. **HF20 ADAPTATION:** compare covariance-aware equal-risk contributions against current per-stock rolling/EWMA vs LSTM, or use LSTM absolute-magnitude forecasts only as covariance-diagonal proxies *after* a justified conversion. New estimation overhead and near-term cross-correlations make this **low-medium priority**, not a simple direct absolute-return trading strategy.

### V8 — Cederburg, O'Doherty, Wang & Yan (2020): real-time volatility management can fail [P/full available]

**Paper:** *On the Performance of Volatility-Managed Portfolios*, **Journal of Financial Economics 138 (2020), pp. 95–117**, DOI **10.1016/j.jfineco.2020.04.015**. [Published paper PDF](https://www.lehigh.edu/~xuy219/research/COWY.pdf); [publisher record](https://www.sciencedirect.com/science/article/abs/pii/S0304405X2030132X).

**Verified:** Analyses **103 equity strategies**. Positive factor-regression alpha does **not** imply direct improvement in **implementable, real-time** managed portfolios; direct comparisons and certainty-equivalent/Sharpe frequently deteriorate. Structural instability in estimated regression strategy weights matters. This is a **negative control / evaluation protocol**, not an algorithm we should add as a 21st strategy. **Action for HF20:** rank **actual paired funded net accounts**, not simulated cost-free alphas, and keep exposure comparability and frozen parameters.

### V9 — Barroso & Detzel (2021): friction can overwhelm volatility timing [P/sections]

**Paper:** *Do Limits to Arbitrage Explain the Benefits of Volatility-Managed Portfolios?*, **Journal of Financial Economics 140 (2021), pp. 744–767**, DOI **10.1016/j.jfineco.2021.02.009**. [Publisher accessible sections](https://www.sciencedirect.com/science/article/pii/S0304405X21000775); [SSRN manuscript](https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID3789166_code1536992.pdf?abstractid=3088828).

**Verified:** Investigates turnover, short-sale impediments, actual equity factor transaction costs. For most equity-factor volatility-managed strategies, abnormal returns disappear and Sharpe ratios worsen **after friction**; publisher text describes monthly turnover increases up to **15×**. Several cost-mitigation designs are tested. Important exception in their evidence: a **six-month historical-volatility momentum scaling with small caps excluded** survives better than faster-reacting designs. Specific mitigation-study counts vary across early working versions versus published article; rely on published version for exact numbers.

**HF20 relevance:** Extremely high. The existing **60% gross intraday policies incur modeled $50k–$70k on $100k** across 2021–24, dwarfing sub-$1,200 incremental S2-C gains. Thus a new model that rebalances faster is **not automatically worth testing**; prefer signal-strength/turnover/hysteresis strategies and assess *after costs*. This paper supplies a **warning**, not a new ready-made magnitude trigger.

### V10 — Kim, Tse & Wald (2016): volatility scaling versus momentum signal [P]

**Paper:** *Time Series Momentum and Volatility Scaling*, **Journal of Financial Markets 30 (2016), pp. 103–124**, DOI **10.1016/j.finmar.2016.05.003**. [Publisher abstract and highlights](https://www.sciencedirect.com/science/article/abs/pii/S1386418116301379).

**Verified:** Authors find much of the apparent alpha of **time-series momentum futures** is attributable to **volatility scaling**, not to incremental predictive power of past-return sign. Scaled buy-and-hold and scaled time-series momentum have similar alpha in their sample, while unscaled comparisons are weaker. **HF20 relevance:** implement ablation **identical directional decisions without S2-C**, **classical scaling with identical trade opportunities**, and **LSTM sizing with identical capital/cost contract**. Pure volatility timing cannot be labeled model-based directional alpha. This is a strong **control-design paper**.

---

## IV. Concrete HF20 candidate experiments: what would be *different* from the twenty tested strategies?

The following are **proposals** informed by specific papers; they are **not claimed to be exact paper replications**. They deliberately separate model-side new work from simple execution-policy changes.

### Candidate T1 — LSTM-conditioned no-trade / hold state (Nevasalmi + Arain inspiration)

**Research question:** Can accurate *low-to-moderate* endpoint movement forecasts reduce costly churn while **preserving** baseline directional inventory, rather than continuously resizing every eligible stock?

- Fix an existing 5-long/5-short directional algorithm and historical signal ranking **before** evaluation (for example BN-M02 or LULL-M01, selected for scientific mechanism only; previous ranking selection is retrospective). Use a 240-minute-matched review origin. Preserve the original S2-C predictions and stock membership candidates.
- Define a causal magnitude state from `\widehat m_{i,t}` relative to frozen 2019 `b_{i,s}` or from a separately **predeclared** historical distribution. Do not choose a new low/high cutoff because it maximized net 2021–2024.
- Control = original **always-review** strategy with EQUAL, ROLLING, EWMA and S2-C. New mechanism = in a prespecified forecast state, keep existing position/no change order; in another state, permit the same fixed directional-risk update if expected size change clears the original financial band. A separate option explicitly *skips new signals*, subject to gross-budget comparison. This resembles Nevasalmi's **HOLD** and Arain's **state-dependent policy**, but S2-C has no bearish class nor signed Bitcoin forecast, so is not a faithful replication of either.
- **Primary estimands:** S2-C-driven state switching's *incremental net* against (i) always-review S2-C, (ii) rolling-/EWMA-state switching with exactly the same state function, and (iii) EQUAL turnover-matched retention control. Decompose difference into raw price P&L, executed fees, foregone profitable signals, gross/side occupancy, average order count, exposed and quote-unknown intervals.
- **Critical identification:** A cheaper book can appear “better” with no information advantage. Keep a matched-trade-count placebo **defined ex ante** (not optimized), plus sign/side and gross comparisons. Report all rejected/retained signals and shadow markouts without turning a shadow signal into an executable fill.
- **Priority:** high given huge actual costs. **Feasibility:** medium: original q and historical updates exist; activity-path engine changes need audit. **Needs new market sample** for independent evidence.

### Candidate T2 — Joint signed return using original S2-C magnitude (Anatolyev 2017; Brou–Luger 2026)

**Research question:** Does `\widehat m` make a *new* direction predictor materially better at predicting large positive vs large negative 240-minute moves, and does that improve expected **signed** returns after costs?

- Fit `p_{i,t}=P(R_{i,t:t+240}>0|F_t,\widehat m_{i,t},Z_{i,t})` on **chronological training only**, where `Z` can include the frozen directional-signal scores. Use cross-fitting/out-of-fold predicted magnitude when fitting dependent sign models to avoid errors-in-variables/leakage. Ensure original model trained-era vs new-era separation; don't reuse 2021–24 as both model development and claimed untouched validation.
- Simpler baseline: `\widehat\mu_{\rm independent}=\widehat m(2p-1)` **only if** treating sign and *future magnitude* as conditionally independent (or knowingly as a misspecified benchmark). Stronger conditional model must estimate `P(sign|m,F)` **and** conditional magnitude distribution, integrating `m(2P(+|m,F)-1)` over `m`. The mean `\widehat m` is insufficient by itself.
- PAPER reference signal: 2017 **signed expected carry returns** and 2026 **signed expected aggregate market excess returns**, not any LSTM “buy if big |R|” threshold. HF20 may rank stocks by estimated signed edge, or preserve 5/5 baseline signs and scale only when signed edge is independently validated.
- Compare against sign-only model, magnitude-only S2-C sizing, and identical capacity/cost/turnover strategies. Evaluate directional calibration, conditional EV/realized 240m markouts, raw price vs net, and *non-extreme-state* reliability.
- **Priority:** high scientific novelty, **requires new training and robust untouched OOS**. **Not an immediate drop-in for the frozen original 2021–24 accounts.**

### Candidate T3 — Four-class probabilistic 240-minute strategy (Lohrmann–Luukka inspiration)

**Research question:** Is identifying **strong positive and strong negative** moves more useful than a binary direction signal, and can S2-C improve the classifier or trade sizing?

- Train a 4-class predictor on returns over a **matched 240-minute endpoint horizon**, using **training-only** class thresholds and class-probability calibration. Separate high+/small+/small−/high−. The original paper's horizon is S&P500 open-to-close, so this is an **HF20 adaptation**. Do not assign paper-specific trading rules until full 2019 article is obtained.
- Decide ex ante whether strong-class confidence opens/trims positions, weaker states preserve positions, or low edge means cash. Compare to sign-only and equal-activity controls; all cash exposure changes explicitly reported.
- **Priority:** medium; needs a **new** sign-class prediction model and more data; exact Lohrmann replication currently **unverified**.

### Candidate T4 — Portfolio-volatility-timed overlay with constrained gross (Moreira–Muir; Barroso–Santa-Clara; Harvey)

**Research question:** Does the neural magnitude model improve *portfolio-wide* exposure timing beyond a strong historical-variance estimate, without allowing high turnover or artificial leverage?

- Build a predeclared risk forecast for the **same directional base basket** from classical trailing returns/covariance; if S2-C is used, map `E|R|` into an asset risk proxy with justified assumptions and use a separate pre-period correlation matrix. **Do not** call `\widehat m^2` a calibrated conditional variance.
- Variant A: **fixed 60% gross**, compare within-side S2-C versus classical on matched opportunities as before (mechanism null/reference).
- Variant B: **variable gross** under an identical predeclared cap and collateral, where scaling is a monotone function of portfolio forecast risk; apply one formula and same max/min/circuit-breakers to S2-C and classical risk estimate. This tests a **different estimand** because invested capital changes. Report return at matched average gross and absolute risk, plus turnover/cost exposure and objective target violations.
- Evaluation should preserve no-leverage-gain promise; under S2-C 240m estimates, restrict performance attribution to supported horizon, not full weekly variance.
- **Priority:** medium due mechanistic difference; potential lower implementation cost than training a sign model, but **literature reports major cost caveats**.

### Candidate T5 — Downside-risk benchmark / fixed blend (Wang–Yan)

**Research question:** Is **downside** realized-volatility sizing a stronger reference than total rolling/EWMA for the same policies?

- Construct **historical negative-return semivolatility** causally on matched endpoints; no future realized endpoint input to execution.
- Compare with S2-C and the three existing baselines under the same gross/side budget, bands, costs and source coverage. As a separate test, freeze a predetermined **blend of risk-managed and unmanaged portfolio**; do not optimize weights using the outcome years.
- **Distinct contribution:** a meaningful competing risk measure, *not* a new LSTM architecture and not proof that unconditional absolute magnitude predicts adverse tails.
- **Priority:** medium/high as **rigorous baseline**; easier than new signed-model training.

### Candidate T6 — Options HV–IV risk premium (Goyal–Saretto)

Do not implement until there is rights-permitted historical matched bid/ask, American exercise/stock actions, expiry, short locate/margin and option timestamp access. A verified pilot would first reproduce the **HV–IV monthly spread sort** independently of S2-C; a separately predeclared **matching-horizon** S2-C option model is a *different hypothesis*. The earlier synthetic straddle/strangle loss is **not** evidence of true historical fill economics.

---

## V. Scientific evaluation protocol before new testing

1. **Freeze the objective and research family first.** Separate “Does S2-C add incremental risk information?” from “Do we have a profitable directional stock-selection algorithm?” Both can be researched, but do not promote a model because the bare baseline net is high. A loss-maker can improve on a control without being economically viable.
2. **Use an independent period or predeclared different universe.** 2021–2024 20-stock survivor results were repeatedly searched for promising strategies; rerunning the same period to choose magnitude thresholds is **not** independent evidence. If a wholly new sample is infeasible, label everything **mechanism/proof-of-concept only**, with no statistical superiority claim.
3. **Match forecast and trade horizon.** Frozen S2-C is `E|log(P_{t+240}/P_t)|` over 240 scheduled minutes; **not** intraday high-low range, integrated variance over the path, implied volatility, signed alpha or monthlong conditional variance. Wrong-horizon causal validation invalidates a “useful volatility signal” claim.
4. **Preserve lawful origin identity.** Use exact ticker, source clock, original archive key, b/floor/calibration, input availability and raw-price execution identity. Never backfill missing forecasts, reassign later-origin predictions or use realized 240m target to determine live state.
5. **Write down the action map.** Distinguish: *stock membership*, *side*, *per-name size*, *whole-portfolio gross*, *entry permission*, *exit permission*, and *rebalancing frequency*. Papers alter different maps; a “paper-based strategy” without a specified action is non-reproducible.
6. **Quantify incremental value after costs and comparable exposure.** Against EQUAL, rolling, EWMA, no model/persistence controls, and ideally downside-risk and matched-turnover baselines, evaluate paired net P&L, Sharpe, Sortino, max DD, ES95, directional price P&L, action credits, commissions, concession, impact, borrow, order count, gross/side, stale/unknown and forecast-horizon-covered inventory. Keep same source availability, sample and capital; actual fills may differ and must be traced.
7. **Safety gates remain mandatory.** Existing research excluded financed follow-ups for 50% drawdown or >=$50k modeled execution friction **in any arm**. Do not silently drop this gate simply because a model loses *slightly less*. Short locates, NBBO fills and Stage 6 remain unverified.
8. **Class/state stability and inference.** Performance in quiet states must be defined **causally** by forecasts or historical known proxies; ex post endpoint magnitude is for diagnostics only. Current **net P&L by exact S2-C bins remains accounting HOLD**, even after ordinary borrow bucket correction; do not present bin-net alpha without a new validated lot/mark attribution contract. Use proper dependence-aware block/bootstrap and correction for many correlated hypotheses on untouched data, not independent trade t-tests.
9. **Synthetic pricing and dynamic-gross controls.** When changing portfolio gross or allowing cash states, independent static-gross outcomes are not enough; provide matched economic risk/capital efficiency and separately disclose cost-driven gains. Modeled option premiums or unchanged-order “fees removed” are not executable profits.
10. **Engineering discipline.** Reuse shared price and original forecasts, keep outputs compact, but retain complete accounting reconciliations, source manifests and causal test evidence. Efficiency is subordinate to essential integrity.

### Suggested sequence (for a *future*, separately authorized experiment)

- **First:** Scientific design review of **T1** and **T5** using no new LSTM training. These address our strongest operational finding: churn and missing downside comparators. Freeze before touching new returns.
- **Second:** If new training and truly independent data are available, run **T2** (2017 + 2026 decomposition) with a signed model and conditional dependence checks. This is the paper cluster most faithful to our interest in magnitude *as predictive information rather than merely risk scale*.
- **Third:** **T4** as a secondary portfolio-level risk-targeting research branch; segregate it from 60%-gross stock-weight tests.
- **Fourth:** **T3** only after obtaining Lohrmann–Luukka's full trading strategies. **T6** only after actual historical options quotes/contract-resolution access.

Do **not** run six new strategies on the previously inspected 2021–2024 set and then label the best one independently verified. All proposals here are designs pending authorization, not new results.

---

## VI. Complete bibliography and disposition ledger (18 papers)

| # | Study, original market / frequency | Source checked | Trading-rule status | HF20 disposition |
|---:|---|---|---|---|
| 1 | **Granger & Sin (2000)**, Asian/US equity indices, absolute-return forecasts | [Publisher abstract](https://onlinelibrary.wiley.com/doi/abs/10.1002/1099-131X%28200007%2919%3A4%3C277%3A%3AAID-FOR774%3E3.0.CO%3B2-5) | **P**; forecast, not proven trading | Risk forecast baseline; **not strategy** |
| 2 | **Anatolyev & Gospodinov (2010)**, sign/magnitude decomposition | [Working article](https://pages.nes.ru/sanatoly/Papers/Decomp.pdf) | **P**; theory/decomposition | Foundations for #3/#8 |
| 3 | **Anatolyev, Gospodinov, Jamali & Liu (2017)**, currency forwards/carry | [Full published PDF](https://scholarworks.aub.edu.lb/server/api/core/bitstreams/3126a2e8-780e-4115-8741-1cf0f5015db8/content) | **F**; §4.2, Tables 4–5 | **High** new joint sign–magnitude model |
| 4 | **Lohrmann & Luukka (2019)**, S&P500 open-to-close RF four classes | [Publisher record](https://www.sciencedirect.com/science/article/pii/S0169207018301481) | **P/U**; four actual strategies not read | **Medium**, hold exact replication |
| 5 | **Nevasalmi (2020)**, S&P500 daily three classes, long/cash | [Full PDF](https://www.utupub.fi/server/api/core/bitstreams/11f01149-0bfe-49d7-8ccb-39d919b65775/content) | **F**; Table 5 trade actions | **High** retention/hold state adaptation |
| 6 | **Arain & Snudden (2026)**, daily BTC thresholded signed forecast | [Full HTML](https://onlinelibrary.wiley.com/doi/full/10.1002/for.70077) | **F**; §4.4/Table 4, §4.4.1/Table 5 | **High** magnitude-conditioned policy |
| 7 | **Goyal & Saretto (2009)**, monthly option volatility spread | [Full PDF](https://www.ruf.rice.edu/~jgsfss/goyal_041808.pdf) | **F**; §3, quotes/expiry | **Defer** until legitimate quote data |
| 8 | **Brou & Luger (2026)**, monthly US excess return, sign conditioned on magnitude | [Full arXiv](https://arxiv.org/pdf/2606.04153) | **F**; §3.2 monthly market/cash switch | **High** new conditional sign model |
| 9 | **Moskowitz, Ooi & Pedersen (2012)**, multi-asset futures time-series momentum | [Full PDF](https://fairmodel.econ.yale.edu/ec439/mosk.pdf) | **F**; §3.2/4.1 | Secondary signed benchmark/inverse-vol control |
| 10 | **Moreira & Muir (2017)**, monthly equity-factor portfolios | [Full PDF](https://law.yale.edu/sites/default/files/area/workshop/leo/leo17_moreira.pdf) | **F**; inverse factor variance exposure | **Medium** dynamic gross exposure branch |
| 11 | **Barroso & Santa-Clara (2015)**, momentum factor volatility scaling | [Publisher record](https://www.sciencedirect.com/science/article/pii/S0304405X14002566) | **P**; momentum-risk scale | Medium portfolio scale, not new stock selection |
| 12 | **Daniel & Moskowitz (2016)**, momentum panics and dynamic mean/variance risk | [Published article](https://doi.org/10.1016/j.jfineco.2015.12.002) | **P/sections**; strategy §4 | Secondary panic-aware risk test |
| 13 | **Harvey et al. (2018)**, multiasset vol targeting | [Full PDF](https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf) | **F**; targeting and tail analysis | Risk-budget method, not directional alpha |
| 14 | **Wang & Yan (2021)**, downside vol across equity factors | [Publisher accessible sections](https://www.sciencedirect.com/science/article/pii/S0378426621001576) | **P/sections**; down-vol targeting | **Medium/high** classical comparator |
| 15 | **Maillard, Roncalli & Teïletche (2010)**, covariance ERC | [Full working PDF](https://www.thierry-roncalli.com/download/erc.pdf) | **P/full available**; covariance allocation | Lower-priority covariance-aware control |
| 16 | **Cederburg et al. (2020)**, 103 factor/anomaly strategies | [Published PDF](https://www.lehigh.edu/~xuy219/research/COWY.pdf) | **P/full available**; negative implementability evidence | Essential **caution**, not new strategy |
| 17 | **Barroso & Detzel (2021)**, equity factor frictions | [Publisher](https://www.sciencedirect.com/science/article/pii/S0304405X21000775) | **P/sections**; turnover cost sensitivity | Essential **caution** for high churn |
| 18 | **Kim, Tse & Wald (2016)**, futures scaling and momentum ablation | [Publisher](https://www.sciencedirect.com/science/article/abs/pii/S1386418116301379) | **P**; ablation finding | Essential **control**, not new algorithm |

### Paper and source-accuracy notes

- Review used accessible published texts, author/working full PDFs, publisher abstracts and primary publisher article sections. Precise status is labeled per study. A paper's DOI or abstract availability is not equivalent to having inspected its full strategy appendix.
- In particular **Lohrmann–Luukka's four exact trading strategies remain unverified**; no numerical entry thresholds or claimed profits have been invented for them.
- In **Arain–Snudden**, the threshold is on an independently forecast **signed** return, not the LSTM's absolute value. The high-forecast alternative is a **passive long** position; there is no claim that the strategy always exits in extreme states.
- In **Brou–Luger**, the sign is conditional on latent future magnitude and the paper trades the **monthly stock-market index vs risk-free**, not individual 240-minute equity stocks. S2-C's mean magnitude alone is not a complete marginal distribution.
- In **Nevasalmi**, the *middle* class triggers **BUY if currently out**, not simply “do nothing on near-zero forecast.” A supposed paper-faithful rule “middle ⇒ cash” would be incorrect.
- **Goyal–Saretto** is a cross-sectional **option implied/historical volatility spread** study with real option observations. Our incomplete historical options experiment does not replicate it.
- The positive economic results in these papers are from their historical samples, not forecasts of HF20 results. The negative cost papers are especially important because our existing net-gain magnitudes are small compared with the cost model.

**Bottom line:** Of the published mechanisms, the two most useful *new* HF20 trading questions are **“does S2-C predict when to leave positions alone?”** and **“does S2-C magnitude improve a separately estimated signed return forecast?”** Strong supporting controls are **downside-risk sizing** and **whole-portfolio volatility targeting**, not more variations of the same twenty technical signals. The question is scientifically interesting, but no new economic result has yet been obtained or independently validated.
