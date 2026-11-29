# HF20 Hybrid Trading System — Corrected Scientific and Economic Specification

**Version:** v0.2, 12 November 2026  
**Status:** **Pre-execution, single-parameter-set research protocol. No experiment has been run under this version.**  
**Role:** Companion 2 of 3. Candidate IDs/native signals: `HF20_Hybrid_40_Signal_Source_Registry_v0.2_2026-11-12.md`. Implementation and screening instructions: `HF20_Hybrid_240_Account_Rapid_Screen_Codex_Prompt_v1.0_2026-11-12.md`.

## 0. Purpose, precedence, and central scientific question

Investigate whether **existing directional stock-selection signals** can produce positive **funded net trading P&L** when positions are held continuously across periodic reviews, sized with the **original frozen S2-C four-trading-hour magnitude model**, and exited by hourly, one-way, asymmetric hybrid trailing stops. All historical performance is exploratory because the same 20 surviving equities and 2021–2024 observations have been studied many times.

- **Method B — single funded exit comparator:** historical volatility (ATR) + side-adjusted momentum + progressively protected profit. **Uses the identical S2-C q sizing** as C.
- **Method C — LSTM-conditioned exit:** everything in B, plus **one bounded interaction with the frozen S2-C *relative magnitude rank*** changing only the trailing-stop distance. The LSTM **does not predict trade direction**. B versus C tests incremental LSTM information in *exit decisions*, not the total value of LSTM sizing.
- **Only one fixed numerical parameter set.** No 4-day/weekly/biweekly holding-age liquidation, no B/C stop-parameter grid, no optimization against 2021–2024 P&L, no new model fitting, no 2025 price/labels, and no protected 2026 data.

For source identity: executed repository code/config/run receipts control the *old signal generation and original data/financial mechanics*. This v0.2 controls only *new* selection cadence, source-appropriate entry overlay, hourly stops, sizing/portfolio continuity, cost filter, risk caps and evaluation. Older strategies' stop/expiry/flat-at-close/5-5 dollar-neutral requirements are explicitly superseded for this new experiment. If verified source facts conflict with v0.2, fail closed with evidence; do not silently reinterpret either source.

## 1. Fixed schedule and account population

| Rule | Exact version-v0.2 decision |
|---|---|
| Universe | Original **20 HF20 U.S. survivors**; original signal/price identifiers, order and action policy |
| Historical study | 2021-01-04 to 2024-12-31 XNYS, full-session account continuity; original S2-C F21–F24; no 2025 market prices. T2/T3: independently funded accounts only 2022–24, with earlier 2021 context/training. |
| Selection time | **10:35 ET** on scheduled selection days, using genuinely received inputs only |
| F4 cadence | XNYS session indices 0,4,8,... from **2021-01-04** (early-close days count as sessions). No deferred review if input missing. |
| W1 cadence | First actual exchange session of each ISO week, **10:35 ET**; no delay to later day if missing source. |
| W2 cadence | First actual exchange session of every second ISO week, based on weeks elapsed since **ISO 2021-W01** (use local Monday dates across year change). |
| Daily target-size review | Each XNYS session at **10:35 ET**, if original input-only S2-C forecast/b/floor genuinely ready; may produce **no** order |
| Exit checks | **09:35, 10:35, 11:35, 12:35, 13:35, 14:35, 15:35 ET**, only strictly before scheduled session close; skip invalid early-close checkpoints |
| Maximum holding age | **NONE**; 4-day/weekly/biweekly are **stock-selection intervals only** |
| Starting NAV | **$100,000 per distinct algorithm × cadence × B/C**; continuous within supported OOS period, no annual reset |
| Max planned lanes | 40 × 3 × 2 = **240**; report HOLD/NO_TRADE for ineligible combinations, do not claim 240 funded if fewer ran |
| Initial sign model | **Original executed M/R/BN/LULL or saved T2/T3** signal; NEVER signed output inferred from S2-C's training-only auxiliary heads |

If a signal was designed specifically for late-day observation (notably original M09 and R08), require verifiable **existing** 10:35 native signal parity and source readiness. If absent, keep six `HOLD_TIME` roster rows. Do **not** move its 14:30/15:30 trigger to 10:35 or wait until later in the day to favor a backtest. All eligibility and `available_at` checks are based on when market/source information was actually usable under the inherited receipt assumption.

## 2. Stock selection versus held positions

At a scheduled selection, compute native signal candidates only if their genuine historical observation frontier has matured. The same native directional candidates are available to B and C at that decision *before* subsequent portfolio states diverge. Do not condition on future completeness, profit or filled exit.

1. **Currently held, same side still selected:** keep one continuous signed position; daily 10:35 cost-aware resize may increase/decrease its shares.
2. **Held stock flips to opposite side:** never automatically sell, reverse, or add simultaneous opposite exposure. Keep and independently monitor its existing signed position until **hybrid stop** or hard financial-risk exit. The opposite candidate is ineligible while that position is open.
3. **Held stock disappears from current selection:** keep it, with continuing hourly stop, financial obligations and optional 10:35 resizing only when valid model inputs remain. No mandatory end-of-week or end-of-month sale.
4. **New native selection while flat in that ticker:** consider opening subject to source/native eligibility, cost/size gate, cash, borrow, sector/name/portfolio caps and account order priority. Do not evict profitable survivors to fill five per side.
5. **Exited position:** flat when economically *all* shares have been filled closed, not merely when an exit signal is issued; no off-schedule immediate re-entry. Candidate may return only on the next calendar selection event.

### 2.1 Entry filters: **family-specific**, not one universal ranking threshold

A universal median/MAD gate is incorrect for sparse breakout, option-like event, pair and classifier signals (and could invent a negative trade from all-positive signed model forecasts). Keep **native source sign, gates, ranking and native eligible count** first; then:

- **Continuous cross-sectional BN/LULL/MICRO-style ranks only:** if ≥10 genuine valid candidate scores and \(MAD>0\), calculate \(Z_i=(S_i-\operatorname{median}_jS_j)/(1.4826\operatorname{median}_j|S_j-\operatorname{median}_kS_k|)\). For a native LONG candidate require \(Z_i\ge+0.50\); for native SHORT require \(Z_i\le-0.85\). No alternative score or future normalization if MAD is zero: abstain for that selection, retain old positions. This is a **new frozen activity filter**, not a result already verified in previous experiments.
- **Source-native event/signed models (M/R breakouts, thresholded returns, R05 pairs, T2/T3):** use the *executed native* source sign/threshold/action map; **no MAD gate**. Do not invent an extra binary-event strength test if the source cannot define it. Long/short asymmetry already enters the holding, risk and funding rules. Absent historical executed threshold/config, issue `HOLD_SPEC` rather than treating a suggestion from the research menu as a confirmed historical signal.
- Preserve original **sparse top-two** selection where applicable; the 20-signal v3 family may initially propose up to five native candidates per side. No requirement for exactly ten open positions.

Every selection must produce counts `source_rankable`, `native_entry_eligible`, `new_Z_pass`, `cost/size_pass`, `hard_cap_pass`, `submitted`, `filled`; use `NOT_APPLICABLE` rather than pretending an event signal passed a continuous Z test. Early-close and missing inputs remain in coverage denominators.

## 3. Original S2-C sizing, flexible budget, and cost filter

### 3.1 Same LSTM sizing in B and C

The **original**, frozen S2-C C-A FT16/CLOCK/C3 forecast \(\widehat m_{i,t}\) estimates the expected absolute *endpoint* log return over **240 scheduled XNYS trading minutes**. It is **not** signed alpha, expected stop-out loss, path maximum adverse excursion, conditional variance or multiweek volatility.

At daily lawful origin/slot \(s\), with archived fold/stock/slot historical reference \(b_{i,s}>0\) and original floor \(m_{\mathrm{floor},i,s}>0\):

\[
q_{i,t}=\operatorname{clip}\left(\frac{b_{i,s}}{\max(\widehat m_{i,t},m_{\mathrm{floor},i,s})},0.5,1.5\right),\qquad
N^*_{i,t}=NAV_t\min(0.10,0.06q_{i,t}).
\]

\(N^*\) is the tentative **absolute** target notional; the original held/native side determines sign. We do not renormalize to fixed 30%/30% books or force minimum gross exposure. At q=1, the tentative target is **6% NAV**. The original \(b\), floor and checkpoint are not fitted again. On a missing or late forecast: **no new entry and no discretionary resize** that requires that q; the existing position and its old stop continue, and mandatory actions still execute. The C *exit threshold* may separately fall back to B at its legal hour (see §5).

### 3.2 Transaction cost assumptions (same B and C)

Retain conservative **retail** cost convention for all new hybrid lanes to avoid artificially making an old micro signal look profitable through institutional fee assumptions:

- Per external physical order: **$0.005/share** commission, **$1 cumulative order minimum** across its partial fills; no fee on a merely internal virtual-cohort transfer.
- On each external traded side: **5 basis points** adverse-print spread/concession proxy **plus 5 bps** market-impact proxy, charged exactly once using the inherited raw-share price convention.
- Baseline physical short borrow: **2% annual**, ACT/365 on actually carried short inventory; 150% short-collateral guard; actual locates and true historic NBBO are **not independently verified**.
- Forecast receipt assumption ~**2 minutes** after nominal completed feature/price frontier when no better recorded vintage; any later actual `available_at` governs. Submission must precede the executable bar's start. **Next valid raw one-minute bar open**, **10-minute new-entry order expiry**, ≤**1% of previously observed minute volume** participation, deterministic whole-share rounding **toward zero**; partial fills, gaps and retries from original engine. Do not derive fill eligibility from future fill-minute volume.
- Different historical professional-cost micro results are background **only**; do not mix their commissions with these new retail-funded account results.

### 3.3 Fixed new-entry and ordinary-resize gates

**Non-optional source/credit and risk gates still apply.** When proposing new shares, compute **physically feasible integer shares** using the *last lawful reference price*, available cash/short collateral, explicit caps and whole-share floor: \(n=\lfloor |D_{\mathrm{requested}}|/P_{\mathrm{ref}}\rfloor\), then recompute the proposed notional \(D=nP_{\mathrm{ref}}\) and cost on actual physical external quantity. The reference price is not a guaranteed fill price.

For a proposed order of positive \(D\), the **screening-only** hypothetical round-trip cost is

\[
C_{\mathrm{rt}}(D,n)=2\left[\max(\$1,\$0.005n)+0.001D\right]+\mathbf 1_{\mathrm{new\ short}}\,0.02D\frac{5}{365}.
\]

The \(0.001D\) term is a **one-way 10-bp** sum of 5bp spread proxy and 5bp impact proxy. The short-borrow five-calendar-day assumption is **only an initial cost screen**, **not** a holding limit, expected holding-age estimate or bound on actual borrow charges. Real costs use actual fills/holding days, not this screening estimate. Even a bid/ask quote could be worse than assumed. The cost screen does not predict signed profit.

- **New entry:** \(D\ge\$2{,}000\) **and** \(C_{\mathrm{rt}}(D,n)/D<0.0035\) (strictly less than **35 bps**), plus native entry signal and all funding/caps. Do not claim passing predicts positive expected profit. Atomic R05 pair must pass both legs together; if one entry leg fails in actual physical execution, close an unpaired filled leg prospectively.
- **Discretionary resize:** \(|N^*_{i,t}-|V_{i,t}||>0.20|V_{i,t}|\) **AND** \(|N^*_{i,t}-|V_{i,t}||>\$1{,}000\), **AND** the executed integer external adjustment's estimated \(C_{\mathrm{rt}}/D<35\) bps. This supersedes v0.1's uncalibrated U-benefit ratios; it is a transparency/anti-churn test, **not proof that resize benefit exceeds trading costs**.
- **Additional same-side shares:** never reset the old stop episode. To avoid buying right on top of a nearly breached stop, require pre-trade distance from legal latest price to existing protective level \(\ge\max(0.50\,ATR_{14},\,2(C_{\mathrm{rt}}/D)P_{\mathrm{ref}})\). The 0.5×ATR guard is a fixed **new prudence assumption**, not tested optimization. This guard applies only to discretionary increases, not exits/reductions.
- **Mandatory stop/solvency/corporate-action/cap-driven reduction** is **NOT blocked** by dollar floor, 35-bp cost screen, 20% band or insufficient expected profit. If closing order cannot execute, retain actual shares and financial obligations pending later lawful attempts.

No general model-derived \(E[\Delta P]\) is estimated; **do not** call these screens an expected-benefit-vs-cost model. Record source/cost/resize rejection counts separately, as well as actual slippage/carry after execution.

## 4. Historical ATR, momentum, and profit protection

### 4.1 ATR: exactly 14 earlier completed ordinary/full sessions

On session \(d\), with consistent adjusted signal-price units, use the most recent **14 consecutive eligible, completed full XNYS sessions** preceding \(d\), excluding the currently open session and any short-day bar from a falsely full-day reference. For each historical full session \(u\),

\[
TR_{i,u}=\max(H_{i,u}-L_{i,u},|H_{i,u}-C_{i,u-1}|,|L_{i,u}-C_{i,u-1}|),\qquad ATR_{14,i,d}=\frac1{14}\sum_{u\in\mathcal H_{14}(d)}TR_{i,u}.
\]

A genuine early-close session may remain the *preceding close reference*, but is not one of the 14 full-session ATR sample bars. Do not compress missing full sessions into a different 14-day lookback. Any invalid/incompatible underlying price or prior close -> `ATR_MISSING`. ATR is then converted to current raw-share equivalent at actual action time; splits and corporate actions must not create artificial trailing gain.

### 4.2 Favorable 6/24 completed full-hour momentum

At hourly review \(t\), use the latest actually **completed and received full-hour signal close** \(P^h_{i,t}\), separated by 6 or 24 scheduled full-hour positions (not continuous wall time or last valid observed hours). Let \(s_i=+1\) for a held long and \(-1\) for a held short. Define

\[
\begin{aligned}
r^{(6)}_{i,t}&=\log(P^h_{i,t}/P^h_{i,t-6}),\quad r^{(24)}_{i,t}=\log(P^h_{i,t}/P^h_{i,t-24}),\\
a_{i,d}&=\max(ATR_{14,i,d}/C_{i,d-1},\,0.002),\\
M_{i,t}&=\operatorname{clip}\left[s_i\left(0.60\frac{r^{(6)}_{i,t}}{a_{i,d}}+0.40\frac{r^{(24)}_{i,t}}{2a_{i,d}}\right),-3,3\right].
\end{aligned}
\]

Positive \(M\) is momentum favorable to the *existing side*, even for a short. The factor 2 crudely scales a 24-hour return into comparable magnitude; this score is a **fixed heuristic**, not a conditional probability. Current incomplete hourly prices may update the observed mark/watermark but **not** be inserted as a fabricated completed full-hour momentum input. Missing 6/24 history: check the **existing locked stop and mandatory risk**, but do not invent new M; retain last lawful distance when updating is impossible.

### 4.3 Favorable high/low watermark and locked profit

A **stop episode** starts with the **first actual physical fill from flat to nonzero** for a given signed ticker, and ends only when physically flat. The episode stores original first-fill entry reference \(E_i\), favorable *historically received completed minute-close* peak \(H^*\) for longs or trough \(L^*\) for shorts, monotone stop, current shares and pending status. It tracks separate per-lot physical purchase prices/cash/NAV, so later additions never inherit fake unrealized gains from the initial lot.

Let \(g_t^L=\max(0,H^*_t/E_i-1)\), \(g_t^S=\max(0,1-L^*_t/E_i)\), and

\[
\ell_t=1-0.10\min(1,g_t^{\rm side}/0.30)\in[0.90,1].
\]

At a 30% favorable achieved move, the extra profit-lock multiplier has tightened trailing distance by 10% relative to its unadjusted value. This applies to **the episode's original entry reference**, not each subsequently bought share. Hourly stop never becomes *less protective* because of any resize, higher volatility, or a split; short stops follow the inverse direction. Use raw-share-compatible values for actual stop and price comparison.

## 5. Two hybrid exit methods — fixed B and C

### 5.1 B: ATR plus momentum

Set \(k_B^L=2.50+0.40\tanh(M_t)\), \(k_B^S=1.80+0.25\tanh(M_t)\). Favorable momentum permits greater short-term fluctuation; adverse momentum tightens the stop. Before clipping:

\[
\widetilde D_B^L=\ell_t k_B^L ATR_{14},\qquad \widetilde D_B^S=\ell_t k_B^S ATR_{14}.
\]

Stop *distance* caps in observed peak/trough price units:

\[
D_B^L=\operatorname{clip}(\widetilde D_B^L,\,0.025H^*_t,\,0.20H^*_t),\qquad
D_B^S=\operatorname{clip}(\widetilde D_B^S,\,0.02L^*_t,\,0.15L^*_t).
\]

Longs deliberately have wider default ATR multiples than shorts. Short loss remains theoretically unbounded across jumps; an observed stop level is *not* guaranteed execution.

### 5.2 C: identical B, plus relative S2-C magnitude ranking

On a legitimate hourly decision with an original **currently received** S2-C forecast \(\widehat m_{i,t}\) and original reference \(b_{i,s}>0\), form \(\rho_{i,t}=\widehat m_{i,t}/b_{i,s}\). Among **contemporaneously legal** peers of the original 20-name panel, ascending midrank \(r_{i,t}\) with \(n\ge10\) valid names yields

\[
R_{i,t}=2\frac{r_{i,t}-1}{n_t-1}-1\in[-1,1].
\]

This \(R\) is a *relative-to-own-history movement-risk rank*, **not** the published 0.331 raw-magnitude Rank IC and not a directional sign. Fix **exactly one** new factor:

\[
F_{i,t}=1+0.15\,R_{i,t}\tanh(M_{i,t}),\quad
D_C^{\rm side}=\operatorname{clip}\left(F_{i,t}\widetilde D_B^{\rm side},D_{\min}^{\rm side},D_{\max}^{\rm side}\right).
\]

The max adjustment before caps is ±15%. Keep the interaction sign as **one frozen, unvalidated scientific hypothesis**. In particular **negative R combined with adverse M can widen a stop**; this is a known deliberate caveat. Do not silently switch signs, omit negative R, or try alternative coefficients and report the best. Count all four sign combinations in preflight and per-year `C_MINUS_B_MECHANISM.csv` (legal peers, raw distance changed, after-clip distance changed, locked stop changed, actual exit timing changed, fallback frequency). If \(\rho\), \(b\), contemporaneous peers or valid clock are missing, **C falls back to the lawful B stop update at that checkpoint**; do not carry over a stale C rank or create a forecast. B and C still have independent physical accounts.

### 5.3 One-way trailing level and **exact hourly event order**

At first legal entry fill at price \(E\) and with last lawful method distance, initialize long \(B^L=E-D^L\), short \(B^S=E+D^S\). If neither ATR nor necessary base distance can be validly computed, the **new entry is held**; do not create an undefended position just for coverage.

At every legal hourly checkpoint, use the **latest genuinely received completed minute closing mark** \(P_t\), and the precomputed observed completed-minute-close maximum/minimum across the received period since the prior check. Apply this order:

1. Process earlier actual fills, signed cash/actions, borrow, collateral, mandatory breaker/cap/recall events and any pending exits as prescribed by economic chronology. A mandatory hard exit takes precedence over discretionary new orders.
2. Check **the previously locked stop** against the **current lawful latest mark**. If breached (long \(P_t\le B^L_{old}\), short \(P_t\ge B^S_{old}\)), mark `EXIT_PENDING` and place the exit *after* the check. **Do not** retroactively trigger because an unreviewed intrahour price touched the stop and recovered.
3. Otherwise update the favorable high-watermark/low-watermark with genuinely received completed minute closes since last check (not future high/low), compute current lawful B or C distance, and set
   \[
   B_t^L=\max(B_{t-1}^L,H_t^*-D_t^L),\qquad
   B_t^S=\min(B_{t-1}^S,L_t^*+D_t^S).
   \]
   A LONG stop can only rise; a SHORT stop can only fall. If the latest mark already violates the **newly raised/lowered** level, issue a new prospective exit order **after this checkpoint**, never at an earlier intrahour or trigger-bar price.
4. Execute an order only at a future qualifying original **raw minute bar open** for which the order was already active before the minute began. Respect genuine source delays, partial fills, order priority, short collateral, cash, volume participation and documented slippage. A triggered exit remains `EXIT_PENDING`; no new same-stock discretionary orders, and unfilled shares/carry remain in the account until actually closed. Retry required closing orders at subsequent valid opportunities, **without silently applying the ten-minute *entry* expiry to compulsory exits**.
5. Stop episodes survive intra-/overnight calendar transitions, DST, annual model changes, partial increases/reductions, missing price checks, restarts and corporate actions. When shares finally reach 0, mark episode CLOSED; later re-entry starts a new episode at the next scheduled selection, not a fictional same-minute reset.

A minute-high price *within* the hour may set a subsequent favorable watermark only if it is a **genuine completed minute-close observation** known by the check; that does **not** imply the trailing stop was active earlier in the interval. The check is **hourly**, not an exchange-resting stop. At most we can report retrospective missed-touch diagnostics; do not book those as executable exits.

### 5.4 Pair trading special state

R05 enters a predeclared two-leg pair only if both legs pass genuine price, short/credit, ticket and shared capital checks. If a physical fill of one leg occurs but the other never completes, close the unpaired leg prospectively (`PAIR_ENTRY_FAILED`), booking real costs. If one already open pair leg hits a stop or compulsory financial exit, initiate closure of its remaining partner prospectively (`PAIR_INTEGRITY_EXIT`); no phantom simultaneous fill, no automatically reversed new pair. Both sides retain real borrow/cash/action obligations until actually flat. This is a pair-integrity extension for the new hybrid, not a claim that a one-leg residual strategy was originally studied.

## 6. Portfolio funding, caps and exceptional exits

At **actual marked** \(NAV_t\), apply exactly these initial hard limits (hypotheses, not risk-optimal calibrations):

| Constraint | Frozen value |
|---|---:|
| Maximum total gross long+short | **100% NAV** |
| Maximum long gross | **85% NAV** |
| Maximum short gross | **40% NAV** |
| Absolute exposure per stock | **10% NAV** |
| Absolute exposure per sector | **30% NAV** using original sector map |
| Open ticker count | **≤14 total, ≤10 longs, ≤6 shorts** |
| Short collateral | **150%** inherited financial guard |
| Minimum gross exposure | **NONE** |
| Account funding | No leverage from short proceeds; short locates conditional, not verified |

When caps conflict, do **not** reduce existing winning holdings simply to add new names unless a *mandatory* cap or financial-risk rule requires reduction. Use current executable cash/collateral, pending-order reservations, whole shares and deterministic signal priority. A new long may receive genuine freed capital after a short closes, but no side must be filled to target. A stock cannot be simultaneously long and short in the same account.

**Portfolio drawdown breaker:** If observed **end-of-session marked NAV** drops **25% from its running highest prior EOD NAV**, enter `LIQUIDATE_PENDING` and send prospective liquidation orders at next lawful execution opportunities; pause discretionary new entries for the **following five completed XNYS sessions**, then wait for the *next scheduled selection* to re-enter. The 25% is an **EOD trigger**, not a guaranteed maximum loss or automatic fill level; stop/borrow/action/cash remain accounted through exit. Cash and NAV are not reset. This exceptional financial-risk exit is permitted even though there is no ordinary maximum holding period.

**Same-timestamp priority:** mandatory borrow/action/solvency/drawdown; existing `EXIT_PENDING`; newly triggered long/short stops; compulsory cap reductions; discretionary cost-qualified reductions; new native entry candidates within funding/caps; discretionary cost-qualified increases to remaining positions. Tie-break deterministically (existing obligation before newer candidate; then frozen source priority/strength and original ticker order). Do not choose priorities by future P&L.

## 7. Efficient but truthful experimental comparison

### 7.1 Exactly six prospective lanes per native signal

For each core ID with eligible source:

| Lane suffix | Selection | Exit | Position sizing |
|---|---|---|---|
| F4-B / F4-C | Every 4th exchange session | B / C | Original frozen S2-C q in both |
| W1-B / W1-C | First exchange session weekly | B / C | Same q |
| W2-B / W2-C | First exchange session every other ISO week | B / C | Same q |

There is **no P&L-based shortlist gate**: attempt all three selection cadences for every source-eligible signal. Only technical **source/time/model/financial** exclusions may prevent execution. **Maximum 240 accounts** and **120 B–C comparisons**, of which 12 lanes (2×6) at most are 2022–24 classifier-only rather than 2021–24; do not compute a single pooled 240-account four-year performance rank.

For B and C: same strategy entry scorer, raw sources and execution assumptions; same starting cash, day calendar and S2-C q. Different prior exit decisions **legitimately cause different later inventory, cash, missed entries, costs and exposure**—do not artificially align their filled-trade populations after divergence. The B-to-C difference is incremental **LSTM-dependent trailing-stop information**, conditional on both using neural q sizing; it is not a no-LSTM profit decomposition. The research objective is positive **net** profit, and reducing a large loss is not positive profit.

### 7.2 Reporting and limitations

For every attempted lane retain one status and, when executed, full-period and annual: ending marked NAV, **funded net total P&L and %**, realized/unrealized stock-price P&L, signed dividend/action P&L, commission/spread/impact/borrow/funding, daily NAV/returns, Sharpe, Sortino, max drawdown, loss tail/ES95, turnover and order/fill counts, pending exits, clock/feature/forecast coverage, long/short net, full-session mean gross/net exposure, fresh-240min-covered gross vs total gross, total new/closed/ongoing positions, duration, and profit by year, side, sector and largest contributors. Include failures, HOLDS and zero-trade accounts. C reports its B-fallback and stop-change counts. Include **positive-profit but LOW_EVIDENCE** labels for tiny exposure/very few completed round trips or heavy concentration; no minimum gross is required.

Distinct *historical* parent policies (e.g. R01-A) and cost regimes cannot be treated as new hybrid results. Final 2024 positions are **marked and carried**, not forcibly sold on Dec 31 because of a dataset boundary; record censored/open positions and remaining obligations rather than invent 2025 fill prices. A running account's total NAV return includes unrealized mark-to-market components; do not call open-lot mark profits realized cash gains.

Use the existing rapid causal engine and shared in-memory/cached feature/price streams. Precompute directional histories, ATR, hourly momentum, original S2-C forecasts/peer ranks, and completed-minute close maxima/minima **once**, not per book. Simulate separate actual cash/position/stop states for each of up to 240 books. Persist only compressed **daily account rows** (rough upper bound ~241,200), small trade/action/cost aggregates, compact selected sample traces and scored tables. No repeated OHLCV copies, neural inference/training, massive V5 journals, per-minute×account logs, dashboard/PDF render, 24-scenario grids or post-hoc threshold sweeps. Initial artifact target ≤30 MB; upper bound 100 MB; scratch ≤350 MB, excluding protected pre-existing caches, subject to a verified runtime/resource smoke.

**Evidence limits:** retained 20 surviving securities (survivorship bias), retrospective adjusted source/action vintage, assumed +2min receipt and print-price proxies, no verified actual NBBO/locates, 2021–24 repeatedly inspected. Independent Stage 6 audit not done, 2026 protected. No claims of independent significance or live tradability. Report complete screening roster and diagnostics to guard against cherry-picking. Keep separate 2022–24 classifier book results.

## 8. Mandatory pre-execution verification and hard blockers

Required gates before a full economic screen:

- `G_SOURCE_SIGNAL`: 40 core IDs and variants audited; exact native signal thresholds and real 10:35 availability, no invented M09/R08 hours, no new T2/T3 model fit.
- `G_CAUSAL`: correct issuer/origin/available-at/decision/next-minute execution; no future target missingness or data normalization; test new 09:35 opening and early close/DST cases.
- `G_COST`: real whole-share rounding, physical netting, one-time retail commission minimum, actual fees/spread/impact/borrow, <35bp *screen* not expected profit, pair entry/exit integrity.
- `G_STOP`: single continuous per-side ticker episode, legal watermark and dynamic stop, monotonicity after add/reduce/partial/split, B/C fallback, pending compulsory exits, portfolio breaker/cooldown.
- `G_FINANCE`: continuous cash/NAV and signed corp actions, 150% collateral, short proceeds, mandatory limits, compatible original Stage B financial facts.
- `G_RESOURCE`: actual pilot timing/RSS/new files and deterministic restart; preserve all source hashes and previous output. If resource target is breached, stream/batch without altering economic rules.
- `G_RESEARCH`: no 2025+/protected 2026, complete 40×6 status grid, honest 2022+ classifier coverage, full failure reporting, no claimed independent alpha.

Systemic financial/source/causal errors **HOLD full economic execution** until fixed and retested; one signal's absent source holds only its corresponding six lanes. A merely missing *bin-net attribution* diagnostic may be `BIN_NET_HOLD` while total-account economics proceed if fully reconciled. No user authorization to erase old ledgers, rerun protected periods, optimize threshold grid, create synthetic fills or live-trade.

## 9. Four original agreed design notes — now precise

1. **Asymmetric long/short:** tighter short stop multiplier/cap and possible stricter continuous short score entry; closing shorts may free real capital for new longs. Hard gross/name/sector/collateral caps remain, but **no minimum exposure** and no requirement for dollar neutrality.
2. **Three horizons are selection intervals:** every 4 XNYS sessions, weekly, biweekly, all 10:35 ET. **No maximum holding period**; a position can survive multiple periods while its locked stop holds.
3. **Hybrid stop:** hourly, one-way rising long / falling short threshold using ATR and favorable momentum; C adds fixed S2-C relative movement rank interaction. The model never supplies a signed forecast.
4. **Portfolio continuity and cost-aware rebalancing:** same side = hold and consider size changes; flipped/dropped stock = continue until stop/compulsory limit; new source-eligible stock = only trade when source/cash/risk/cost pass; resize only when >20% and >$1,000 and <35bp reference cost fraction, with no reset of stop episodes.

**Bottom line:** v0.2 is a precisely stated *first experiment*, not a claim of optimal parameters or evidence that 240 portfolio trials will be profitable. Freeze source and code identities, validate B/C physical execution, then run the entire feasible six-lane grid once; retain all failures.
