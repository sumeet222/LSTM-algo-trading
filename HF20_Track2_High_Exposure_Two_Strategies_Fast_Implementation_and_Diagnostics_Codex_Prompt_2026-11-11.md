# Codex execution prompt — HF20 Track 2 high-exposure long/short portfolios and frozen S2-C sizing

**Task authorization:** In **this one Codex task**, locate the already-existing original HF20/Track 2 repository inputs, implement the **two newly specified high-occupancy directional strategies**, execute their four **matched** sizing arms each, complete lightweight end-to-end QA and financial reconciliation, and deliver a concise scientific report plus compact machine-readable results. **Do not merely write an implementation plan.** Finish the runnable experiment when the required local data and safety gates permit it; otherwise complete all feasible independent work and mark the affected cases explicitly `HOLD` with exact blockers. Make reasonable, documented engineering decisions autonomously, **without changing the frozen economic strategy or selecting parameters to favor S2-C**.

## 0. Authoritative input, goal and prohibitions

The project owner will place this exact strategy-design source in the **repository root**:

`HF20_High_Exposure_LongShort_Micro_and_Multiday_Strategy_Design_v1_2026-11-11.md`

**Read that entire file first.** It is the normative strategy, signal, schedule, sizing and economics specification. Implement it faithfully; where this prompt adds execution/QA requirements, the design's numerical strategy parameters take priority. If a detail remains genuinely ambiguous, inspect the original Track 2 executed source/registries, choose the most conservative **pre-results** interpretation and record it in a sealed `IMPLEMENTATION_DECISIONS.md`. Do not quietly substitute indicators, trade rules, time windows, proxy forecasts, or later retrospective information. This prompt authorizes implementing the design despite the source document's previous “proposal only; future prompt” status.

**Primary research question:** Do **frozen original S2-C LSTM 240-XNYS-minute endpoint absolute-return forecasts** make an *already chosen* high-exposure directional strategy better through **within-side stock sizing** than (a) equal notional, (b) rolling historical magnitude sizing, and (c) EWMA historical magnitude sizing? **A loss-making strategy may still produce an informative smaller-loss or improved-risk result.** The goal is incremental LSTM value on **identical directional opportunities and ~identical gross deployment**, not finding a profitable directional winner.

Run **both** new strategies, with **all four arms** for each — **eight independent $100,000 continuous books**:

| New strategy | EQUAL | ROLLING_RISK | EWMA_RISK | S2C_RISK |
|---|---:|---:|---:|---:|
| `MICRO-CROSS` (intraday residual continuation) | required | required | required | required |
| `LONG-HORIZON-CROSS` (persistent intermediate momentum) | required | required | required | required |

The prior **M01–M09 / R01–R09 research history** informs these designs. **Do not rerun 18 algorithms, screen extra variants or recast these as the previous R01-A / M04 / R07 implementations.** The two new portfolios are *new continuously maintained books*, not V5's overlapping 240-minute virtual-lot replay. Source inspection may borrow tested components, never overwrite old experiments.

### Strict scope

- Reuse the **original** HF20 S2-C C-A, FT16/CLOCK/C3 historical calibrated forecasts for F21–F24 and the original causal references/floors and rolling/EWMA inputs. Prefer the existing original-source forecast cache (historically **131,111** forecasts over the wider opportunities); verify actual identities/counts. **No neural training, inference, recalibration, phase-2 surrogate or signed auxiliary-head use.** Do not infer direction from forecast magnitude.
- Use existing historical **2021-01-01 through 2024-12-31** data and permitted earlier warmups; **no 2025+ stock-price access** or new provider downloads by default. Preserve 20-name survivor-universe definition and exchange calendars. This is a **repeatedly inspected exploratory sample**, not a fresh out-of-sample proof.
- **No options, new alpha combinations, hyperparameter search, gross-timing overlays, expanding to a new universe, paper/live broker orders, or Stage 6 independent audit.** The optional dynamic-gross `[80%,100%]` experiment in the design is **not authorized in this run**. The primary fixed-gross experiment is enough.
- Preserve all original archives, checkpoints, action/claim records, source files, manifests and historical outputs. **Read-only** access to existing experiments; new code/results must be in a fresh additive namespace and a unique run ID. Never delete or “clean up” large historical artifacts, never force-replace previous runs, and do not commit vendor data.

## 1. Bounded read-only preflight (required before implementation)

Inspect the actual repository tree — **do not guess source-module paths**. Identify:

1. The original frozen annual S2-C forecast data, keyed by `ticker / fold / valid origin / availability`, the C3 calibration, original per-stock/per-slot `b` and floor, **same-clock** classical reference/rolling/EWMA machinery, and their immutable manifests.
2. Chronologically valid *signal-only* adjusted minute/daily stock series; **raw-share** one-minute OHLCV for executions/marks; original XNYS 2021–24 session/half-day calendar; OHLCV receipt-lag and 240-scheduled-minute clocks; missing-data masks and vendor rights.
3. Stage 0–5 and/or rapid backtest modules with vetted next-valid-raw-bar fills, bounded entry/exit orders, volume participation, corporate actions (including MRK/OGN and associated claims), commission/funding/borrow, cash/collateral and terminal liquidation/claims. Prefer pure testable components over heavyweight orchestration.
4. Prior small financial fixtures and parity tests, rapid-account reports, data-cleaning caveats, shortability assumptions and source hashes.
5. Existing `.venv` Python libraries and disk free space. Do not upgrade dependencies gratuitously.

Output a concise `REUSE_MAP.md` (existing exact component → new consumer → causality/financial validity → fallback → cost/storage), and `SOURCE_MANIFEST.json` (source paths, hashes, date bounds, counts, UTC/ET conversion, known missing fields). Hash-check immutable source files before and after; for very large files use preexisting authoritative manifests plus any low-cost checks available rather than laboriously rehashing terabytes.

**Hard source gate:** If the authentic original S2-C prediction provenance or the required raw-price/action accounting inputs cannot be established, do not manufacture substitutes or silently turn the exercise into a paper-only approximate backtest. Continue independent source/code/tests, label the affected arm or financial channel `HOLD`, and report the exact missing source. Unverified broker short locates can remain a clearly labeled **conditional simulated-short assumption**, as in prior Track 2, but must not be described as certified executable shorts.

## 2. Freeze the two baseline strategies exactly (direction is independent of model)

Common: $100,000 initial NAV per arm, **one continuous equity path across 2021–24 (no annual reset)**; target **100% gross / +50% long and −50% short** of contemporaneous NAV, not 200% gross; five different eligible names per side if possible, `K=min(5,floor(N_eligible/2))` with capacity-failure handling if fewer than four can be held per side; **15% NAV single-name absolute cap**, common stock and short eligibility, no reuse of restricted short-sale proceeds as buying power. When the desired 50% side budget cannot be filled, report the actual shortfall. All arms have identical directional membership decisions **before** sizing.

### 2A. `MICRO-CROSS` — high-duty-cycle intraday residual continuation

- **10:30 ET** initial daily signal and **13:30 ET** membership/weight review on valid full sessions; respect half days and actual feature reception. For each eligible stock: the **last 60 completed scheduled intraday minutes** of log return, minus the **median** same-window return of its *other* valid peers (at least eight peers), with the exact source design's causality constraints. Rank residual continuation score descending: **top five LONG / bottom five SHORT**; no positive-score, volatility, gap or breakout threshold.
- At 13:30, apply the design's **three-rank hysteresis**: long removed if rank `> 8`, short removed if rank `<= N−7` in descending rank; replace from side's best unheld eligible candidates. A common forced borrow/corporate-action/solvency event may override. Do **not** add a strategy stop-loss, take-profit or model-based close.
- **Normally flatten starting 15:45 ET**, or 15 minutes before an early close, through normal next-valid observed fills; an unfilled end-of-day exit remains an honest open/carrying position with financing, not a synthetic close. Primary book does **not** intentionally hold overnight.
- Size at both reviews; threshold for discretionary weight change: strictly **more than 20% of currently held notional AND $1,000** (replacement/risk exceptions). Use current executed/marked inventory, not requested shares.
- Base `MICRO_PRO` costs: **$0.002/share with no per-order minimum**, **3 bps half-spread + 3 bps impact for each side of each actual order**, **2% ACT/365 borrow**, ≤1% of **previously observed** minute volume, original receipt assumption **2 minutes**, next-valid raw minute bar and original bounded order lifetime. Record 5+5 bps/side as one later prespecified friction stress; never treat the cost proxy as measured NBBO.
- Target **≥80% mean *realized* RTH gross exposure**, but acknowledge the scheduled 10:30-to-15:45 active window itself is only about **80.8% of a full RTH session** before delays. If this target is missed, report it, don't fabricate fills or shift entries earlier.

### 2B. `LONG-HORIZON-CROSS` — persistently held intermediate momentum

- At **10:30 ET on the first full XNYS session of each week**, rank using *previously completed* daily **signal-adjusted** closes: `J_i(d)=log(C[i,d−22]/C[i,d−126])` (126 valid-session history). Long top five, short bottom five **regardless of absolute sign**.
- At each weekly review retain existing long until its score rank `> 8` and short until rank `<= N−7`, but an ordinary removal is allowed **only after at least 10 completed-session tenure**. Forced borrow/action/solvency events exempt. Replacements by best eligible not-yet-held names. No arbitrary maximum hold: positions can last weeks/months.
- **Do not flatten nightly.** Mark and carry real overnight/weekend positions. At **10:30 ET each full session** refresh sizing only, without reranking/removing directional members except at the scheduled weekly review or force event.
- Discretionary weight change strictly **>20% of held notional AND >$1,000**, with preferred **$2,000** minimum new discretionary target ticket; forced liquidation may be smaller. Keep both the 10-session minimum and weekly buffer; don't impose a daily turnover cap or create extra signal gates.
- Base `RETAIL_CONSERVATIVE`: **$0.005/share commission with $1/order minimum**, **5 bps half-spread + 5 bps impact per actual side**, **2% ACT/365 short borrow**, raw-share action/dividend accounting, identical causal fill and volume limits. Target **≥90% realized mean gross exposure and ≥90% sessions with nonzero exposure**; record failures.

**Timing ambiguity safety:** A nominal 10:30 or 13:30 origin does *not* authorize a 10:30/13:30 fill if the necessary bar or forecast was only known later. Inspect original origin/close/receipt semantics, calculate the *latest* dependency-availability timestamp, then place orders at the **next permissible observed raw minute open**, not an already observed or same-bar fill. A complete sixty-minute window at 10:30 may require a bar that closes at 10:30; signal generation must wait for its actual simulated receipt. Archive nominal and actual decision/fill timestamps separately. If an original forecast slot does not exist for a scheduled update, follow §4's common missing-data rule rather than interpolation or lookahead.

## 3. Frozen sizing — four arms, exact same stock/sign/side capital

For every sizing event define signed membership lists **without looking at the forecasts**. For each held name and each arm compute strictly causal, positive `q` and allocate **50% NAV separately to each side** by `q/sum(q on that side)` with **15%-NAV cap and within-side water-fill redistribution**. No side transfers another side's unspent allowance; never lever to compensate for missing names. Preserve exact current exposure when a tiny order is suppressed by the no-trade band. Report planned/actual budgets and bound any realized drift.

- `EQUAL`: `q_i=1`.
- `ROLLING_RISK`: **original** same-slot 240-minute absolute-return history, maximum **60** matured prior observations and minimum **40**, with original median-risk reference/floor/init and **inverse-risk `q` clipped to `[0.5,1.5]`**; no new full-sample risk estimation.
- `EWMA_RISK`: same matured historical endpoint magnitudes, RMS EWMA **λ=0.94**, **original** prefix-only initialization/reference/floor, inverse-risk `q` clipped to `[0.5,1.5]`.
- `S2C_RISK`: original **C-A FT16/CLOCK/C3** calibrated forecast of `|log(P_endpoint/P_origin)|` at 240 scheduled XNYS minutes; **not signed and not variance**. Exact original per-fold/ticker/origin-slot reference and floor:

  `q_i = clip( b[fold,i,slot] / max(mhat[fold,i,t], m_floor[fold,i,slot]), 0.5, 1.5 )`.

**Do not substitute the independent Phase2 replication**, recompute `b`/floor from 2021–24 outcomes, use an auxiliary training-only signed head, fill forecasts from future timestamps, calculate classical risk with unmatured future labels, or clip after selecting favorable historical returns. For the multiday book, explicitly note using daily repeated **near-term** forecast weights on a **multiday direction**, not forecasting multiday risk; for the intraday 13:30 refresh, the predicted 240-minute horizon extends beyond normal intraday close.

Implement an immutable per-decision **four-arm allocation intent record** (compact, no minute-level event ocean) containing stock identities, sign, causal feature/forecast availability, `q`, pre/post water-filled target, executed target/deviation, and any forced exceptions. Test mathematical side invariants: finite weights, no negative `q`, target 0.5 long / 0.5 short when capacity permits, per-name bound and cap-waterfill determinism.

## 4. One common *matched* opportunity universe, not four selectively sampled tests

At each scheduled decision, first determine the strategy's causal directional candidates and the **common** price/action/borrow/membership eligibility. For **primary matched** research require sufficient valid causal forecast and **both** historical control inputs for every selected name. Never allow S2-C to avoid an unfavorable forecast/missing row while EQUAL trades it.

Freeze this **single fallback before looking at results**:

1. If a previously established shared basket exists but one or more required `q` inputs are absent at a scheduled refresh, **do not change discretionary membership or weights in any of the four arms at that refresh**; continue actual marks, borrow, actions and mandatory risk processing; check again at the next normally scheduled update. Track distinct source reasons, stocks, folds and intended notional, and ensure *no arm* alone receives a missing-source benefit.
2. If no common funded basket yet exists (new launch/restart) and required selected-name inputs are absent, **defer opening the entire common basket** until the next valid scheduled event. Do not backfill nor invent a forecast. Apply the same action/short-capacity handling to all four arms.
3. **Forced liquidation** for loss of short eligibility/corporate-action/solvency can occur in all books according to their *actual* holdings even when discretionary sizing is blocked. Distinguish common-policy events from arm-specific realized-capital/fill divergence.

If the source design and existing original Track 2 code imply a materially different required matching interpretation, document the conflict **before** computing P&L; do not choose the interpretation based on better outcome. Optionally report attainable/unpaired studies only after finishing matched eight books, and only if nearly free; otherwise omit them. **Never use attainable P&L to support matched improvement.**

Apply causal observations, **same future-blind ranking**, same 20-name survivor universe, same fee rates, action rules, calendar and order sizing rules in each four-arm set. Realized physical fills can differ as size differs; quantify unmatched fills and residual exposure. Do not artificially force four arms to have identical realized share quantities.

## 5. Lightweight but faithful funded engine

**Reuse the rapid Track 2 engine** if its execution/accounting kernel safely handles these **continuous books** without V5's large cohort journaling. Otherwise add a small **sparse event-driven state machine**, retaining parity with existing executed economic rules on test fixtures. This design needs **eight** accounts, not 18×24 scenarios. Treat each stock's **signed net inventory** as the unit of accounting, not seven overlapping cohorts or daily standalone portfolios.

- Compute shared market features, eligibility, signal ranks and forecast joins **once**. Stream a single ordered timeline through all eight accounts; use columnar/vectorized prefix features and cached compact arrays wherever causally valid. Do not recalculate 20-stock minute returns eight times or deserialize raw minute archives separately for each book.
- Process *only required events* (scheduled rankings, weight refreshes, real order attempts/fills/expiries, action events, receipt/legal/risk events, daily marks, selected exposure intervals). **No full-minute NAV dump, per-minute checkpoint, all-price journal, 24-scenario or cross-product sweep.** Reuse raw minute data for bounded fill searches, signal windows and needed marks only.
- Use **actually observed raw-share bars** and next-valid eligible observed open **after** information arrival, with original bounded expiry and ≤1% of *previously observed* valid minute volume participation. No gap filling, future-volume sizing, same-bar fill, inferred quoted NBBO, fake short locate, or “last available” invented exit at the endpoint. Entries/exits and reallocations must be physical share-inventory operations with sensible opposing-order netting.
- No artificial headroom-driven early exit or name-vintage cap imported from old **V3 H85**: those rules were **not part of the new frozen strategy**. Enforce only explicitly specified gross, side, name, solvency, shortability, execution and corporate-action constraints. Avoid returning to the old zero-exposure failure mode by accident.
- Model two sided directional books with cash/collateral and restricted short-sale proceeds; track NAV, long and short market value, accrued borrow, unpaid actions/claims, cash and buying-power holds. No margin/locates are independently verified: results remain conditional. If mechanically impossible under conservative collateral rules, report `CAPITAL_OR_BORROW_HOLD` and do not silently allow leverage or all 50/50 intended exposures.
- Correctly treat **raw-price stock splits, dividends, stock-distribution/OGN events, short dividends in lieu and residual claims** using the existing financial contract. Signal-adjusted prices cannot be transacted as raw shares. Explicitly distinguish gross stock-price contribution from signed action value; don't count the same value twice. Price concessions already included in simulated execution prices must not be subtracted again as an independent fee.
- Keep outstanding orders, pending claims and any unexecuted year-end positions visible. Use the historical project-approved 2024 boundary treatment; don't access 2025 quotes to close them. A held multiday position at the end of the 2024 sample is **marked, not silently liquidated at a future price**.
- Seal deterministic execution ordering, stock ties, rounding, cap water-fill, order minimum commission application and rebalancing priority before performance. No capital condition may be allowed to improve S2-C by blocking only a loss-making fill retrospectively.

## 6. Fast gate sequence: implement, test, **run**, diagnose

Use the repository's existing `.venv`; prefer already-installed `numpy`, `pandas`, `pyarrow`, `pytest` etc. Add only the minimum needed files (suggested `src/.../high_exposure_v1/`, `tests/.../high_exposure_v1/`, and `trading/track2/high_exposure_v1/runs/<run_id>/`; adapt to actual conventions). A **small number of readable modules** is preferable to a framework rewrite.

### Gate A — source/contract and freeze

- Locate source model/artifacts/price/action/cost inputs; write `REUSE_MAP.md`, `SOURCE_MANIFEST.json`, `IMPLEMENTATION_DECISIONS.md`, sealed `CONFIG.json` and local run ID.
- Reconcile 10:30/13:30 original forecast availability with 60-minute signal receipts and daily 10:30 membership/sizing. For every update show `nominal_slot`, latest-known input, decision timestamp, earliest eligible raw fill. **No unauthorized forecast origin synthesis.**
- Assert the original S2-C data is exactly the intended original-source per-fold calibration; verify data interval boundaries; no post-2024 market-price read.

### Gate B — targeted synthetic/real-prefix tests before full run

Write/run small deterministic tests that specifically cover:

1. Correct 60-*trading-minute* residual, peer leave-one-out median, min 8 peers, price-gap/missing-bar handling and deterministic tie ranks.
2. Correct `d−22/d−126` completed daily adjusted-price momentum and weekly first-full-session rule, including holiday and early-close calendars.
3. Top/bottom selection, 13:30 intraday hysteresis, weekly long-term buffer and **at least 10 completed sessions** minimum, no daily membership refresh in long strategy.
4. Common all-four source/missingness gate, exact forecast `ticker/fold/slot/origin` identity, matured-only 60-window controls, EWMA `0.94` and original b/floor use; no post-2024 label leakage.
5. Per-side normalization + 15% cap with water-fill and feasible 50/50; unexpected insufficient names/capital produces a **visible deficit** not phantom leverage.
6. >20% **AND** >$1,000 discretion band, retail preferred $2,000 new ticket, and forced exception; no nuisance churn.
7. Two-minute receipt, exact chronology and next-valid-price rule; order expiry, partial/failure, **prior** minute volume cap; 15:45/early-close liquidation attempts with honest overnight carries.
8. Raw vs signal-adjusted share events, split/dividend (long and short), OGN-style action, collateral/borrow, min per physical order, overnight marks and the 2024 end boundary.
9. Sum of eight independent books; immutable source hashes; repeated run determinism; no large unrequested output.
10. Accounting (`NAV_t - NAV_{t−1}` equals signed raw price/action effects minus actually charged commissions, concession/impact, borrow/funding, plus any explicitly recorded residual mark components within tight currency tolerances).

Use a **five-session smoke per relevant year/fold** (include a normal day, a volatile day, half-day where present, an overnight carry and a known action if fixture coverage permits). Record smoke cost, fills, exposure and ledger reconciliation. If a true material financial or causality gate fails, repair and retest **before** executing 2021–24; never override a red test to generate nicer P&L.

### Gate C — one primary full-history execution

Once A and B pass, run exactly **both strategies × four arms** over 2021–24 with only the permitted pre-2021 causal warmup. One data/feature preparation pass, one economic configuration per mode, continuous $100k NAV for each arm. Execute **both** even if the first is unprofitable. Do not use one strategy's results to amend the other's frozen definition. Prefer daily compact account rows and aggregate order/rebalance summaries; no need to preserve 8×full-minute replay traces.

### Gate D — compact diagnostics, not a rerun grid

Produce the following for **all eight arms**, each strategy separately. Report missing denominators, failed/held episodes and economic caveats, not just successful cases:

**Core table:** net USD / terminal NAV; year-by-year + whole-period returns; CAGR; annualized return/volatility/Sharpe/Sortino (state `rf=0` convention, daily 252); max drawdown magnitude **and duration**; worst day/week; VaR95/99 and ES95/99 (state daily loss-sign convention); days with NAV/marks missing; commission, assumed half-spread, assumed impact, borrow/funding, signed action/claim P&L, raw stock-price P&L and arithmetic reconciliation residual.

**Deployment and turnover:** realized minute/time-weighted and daily-mark gross/net exposures, planned target vs realized long/short exposure, % RTH minutes with *any* positions, mean gross exposure, % zero-exposure sessions, sessions ≥80%/≥90% gross, number of distinct concurrent longs/shorts, actual days/weeks held, member survival distribution, replacements, discretionary vs mandatory rebalances, external order attempts/fills/expiries, shares and notional traded, turnover relative to NAV, costs per gross-dollar-year, average borrow, cash restrictions, margin/short conflicts, top implementation failures. **Make an explicit `EXPOSURE_TARGET_PASS / SHORTFALL / NOT_MEASURABLE` assessment** for the proposed ≥80% micro and ≥90% long-horizon goals, with exact denominators. Do not infer RTH minute exposure from only a few daily close marks without labeling it an approximation.

**Exactly SIX LSTM matched comparisons** (two strategies × three classical controls): `S2C_RISK − EQUAL`, `S2C_RISK − ROLLING_RISK`, and `S2C_RISK − EWMA_RISK`. For each show exact differences in net USD, yearly return, Sharpe, Sortino, realized volatility, drawdown loss, ES95/99, mean gross exposure, gross normalized profit, cost, turnover and net long/short deployed weights. Report the **control and S2-C absolute values**, not deltas alone. Keep the comparison valid if one book loses *less*, but do not call the baseline profitable.

**Allocation attribution:** show (a) gains/losses by side, ticker, quarter/year and selected time-of-day, (b) signed price P&L versus action-related value, (c) each cost channel, (d) shifts in S2-C weights vs classical under **identical** directions, (e) gross-drift and missed-fill mismatches, (f) top two profitable/losing ticker concentration, and (g) if cheap, a **descriptive only** arithmetic top-two-profit omission, not a funded counterfactual.

**Lull-state hypothesis diagnostic:** make bins of **predicted** near-term absolute magnitude (below causal reference median and below causal reference 20th percentile, where genuinely available) based on *past-only reference thresholds* or original permitted prefix; calculate ex-post realized endpoint magnitude, forecasts' calibration-by-bin, chosen exposure/weight and paired incremental P&L in those bins. **Do not use realized low-movement states to decide trades**, and do not call magnitudes probabilities/IV/variance. For the 13:30 micro refresh and for multiday holds, explicitly separate forecast 240-minute endpoint calibration from actual holding-window investment return. If causal quantile references are unavailable, report `LULL_BIN_UNAVAILABLE` rather than fitting quantiles on the full evaluation sample or creating a new optimized threshold.

**Predeclared minimal stress:** Only **one** friction stress with **1.5× commissions + assumed spread/impact** (keep borrow rate unchanged unless the original reference defines a particular stress), ideally as an **accounting recomputation of unchanged physical orders** if it can be interpreted faithfully. If fees would have changed fills/cash feasibility, mark the unchanged-path result **NONEXECUTABLE FRICTION ADD-BACK** or rerun only if very cheap. Do not add 24 scenarios. If the 3+3 vs 5+5 bps micro stress is demanded by the design, report it **once** as another labeled unchanged-execution sensitivity, not as a new trading-parameter search.

**Scientific diagnostics:** exact source coverage, model joins, forecast missingness by year and slot, common-gate skipped updates, reconciliation cases, missing price minutes, forced liquidations, sessions with no shorts, failed financing, changes in ending shareholder inventory, sensitivity to actions/TSLA/AMD or other large names. Include one paragraph per strategy about why gross deployment did/didn't reach target and whether LSTM changed allocation materially after caps/thresholds. No need to fabricate statistical tests; if a low-cost paired weekly block uncertainty calculation is added, label it **exploratory/descriptive** and preserve dependence.

### Gate E — integrity and reporting

Verify every one of the eight full-history books reconciles (daily and terminal financial identity, no negative inventory without a short event, no future signal dependencies), expected timeline and calendar, matching selection intent, common missingness, per-name caps, early/late fills, and numerical consistency of metric tables. **No S2-C "benefit" claim if comparison source or exposure is materially inconsistent.** Retest selected real signal/order/action traces without dumping the entire ledger. Preserve exact source hashes; report inherited repository-wide errors separately from new code errors. Do not claim independent Stage 6 completion.

## 7. Speed and storage contract

The previous V5 run reached ~15 GB due to repeated multi-scenario account/cohort journals; **do not repeat that architecture**. The work must be engineered for a **single primary run** and compact derived outputs.

- **Target total new run artifacts ≤30 MB; hard ceiling 100 MB** for new derived reports, tests, saved compact ledgers/caches combined, excluding existing read-only source archives. Store gzip/zstd CSV/Parquet of summary/account/day/order aggregates only; avoid copying raw OHLCV or individual 1-minute paths into the run directory.
- Keep independent account daily panels ~`1,005 sessions × 8 arms`, one small `opportunity_and_allocation` ledger per scheduled event, bounded sampled execution traces / compact order summaries, CSV result matrices and text reports. Use a few aggregate histograms rather than a full-price-event archive.
- Cache one shared causal 60-minute feature panel / completed daily signal ranks and once-per-origin forecast/control lookup if necessary, preferably read from existing caches. Cache only if it materially improves runtime and is materially smaller than raw source.
- No new web downloads, external SQL, GPU requirement, expensive GridSearch, full 18-algorithm reruns, daily heavy checkpoints, browser/UI, PDFs, notebook renders or standalone visualization app. No new training or repeated neural forward passes.
- Prefer reproducible CLI with `preflight`, `smoke`, `run`, `report`, `verify` commands and a `--root`/run-ID option, backed by existing `.venv`, but a simpler readable command sequence is fine. Make one executable `RUN_COMMANDS.md` with commands actually executed and their statuses.
- Track **measured** runtime, peak resident memory if easy, and on-disk size in `PERFORMANCE_BUDGET.md`. If a genuine runtime/storage obstacle arises, stop just that unit safely, retain verified partial results and describe a bounded next step; never replace missing outcomes with estimates or claim a full evaluation ran.

## 8. Required deliverables (new namespace only)

Create a clean run layout matching the repo's conventions; nominal deliverables:

```text
trading/track2/high_exposure_v1/
  REUSE_MAP.md
  IMPLEMENTATION_DECISIONS.md
  RUN_COMMANDS.md
  tests/ or pointer to targeted source tests
  runs/<immutable_run_id>/
    SEALED_CONFIG.json
    SOURCE_MANIFEST.json
    RESULTS_8_ARMS.csv
    S2C_VS_CONTROLS_6_PAIRS.csv
    YEARLY_METRICS.csv
    EXPOSURE_AND_TURNOVER.csv
    COST_AND_PNL_ATTRIBUTION.csv
    MISSINGNESS_AND_FAILURES.csv
    LULL_STATE_DIAGNOSTICS.csv            # or explicit unavailable status
    DAILY_NAV_EXPOSURE.parquet             # modest shared calendar + 8 arms
    RECONCILIATION_AND_QA.json
    PERFORMANCE_BUDGET.md
    FINDINGS_AND_VERDICT.md
```

Avoid empty filler reports. If exact detailed attribution cannot be reconstructed from compact ledgers, state `NOT_IDENTIFIABLE_FROM_SAVED_FIELDS` rather than guessing. Provide enough small auditable intermediate material to recompute all reported metrics **without repeating source feature construction or the entire backtest**.

`FINDINGS_AND_VERDICT.md` must start with a **two-row strategy summary** (each four arms in compact table), then six *paired* comparisons and a fair outcome narrative: **did S2-C improve net, Sharpe/Sortino, DD, left-tail or economic efficiency; is improvement merely less exposure, lower turnover or signed action value; where classical controls do better; is constant-gross realized; and what is unresolved?** Use the source design's descriptive categories (`S2C_INCREMENTAL_POSITIVE`, `S2C_LOSS_REDUCTION_ONLY`, `S2C_RISK_BENEFIT_ONLY`, `S2C_NO_BENEFIT`, `HOLD`) **per comparator**, not a cherry-picked global “winner.” Positive and negative findings are both successful research outcomes.

**Final Codex response (short):** State exact completed case count (`0–8/8`), QA/reconciliation status, whether each target mean exposure was reached, for each strategy the four net results + S2-C Sharpe/DD and its three paired P&L deltas, run size, paths to the report/source files, any `HOLD` reasons. Do not claim profitability or risk advantage without measured evidence. Remind the owner that 2021–2024, survivor stocks and retrospective action handling have been repeatedly examined and there is no Stage 6 independent audit. **Actually execute and report in this task; no follow-up prompt is needed to start the run.**
