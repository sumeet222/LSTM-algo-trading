# CODEX EXECUTION PROMPT — HF20 Track 2: three gated stages, then 20-strategy incremental-S2C screen

**Date:** 2026-11-12  
**Execution:** One authorized end-to-end Codex task, with sequential validation gates. Implement, run, check, and report; do not stop after writing a plan.  
**Research objective (highest priority):** **Identify directional strategies for which the ORIGINAL FROZEN S2-C LSTM improves position-sizing performance relative to EQUAL, ROLLING_RISK, and EWMA_RISK.** This is **not** a contest for the largest absolute portfolio P&L. A negative-return strategy with a **reproducible, fairly exposed, cost-aware reduction in losses or improvement in risk** may be shortlisted. Do not retune strategy parameters to find a winner.

## 0. Read and freeze the authoritative sources first

The owner will place this design document at the repository root:

`HF20_Track2_Twenty_LongShort_Strategy_Design_60pct_Lull_Focused_v3_2026-11-11.md`

Read the **entire** document. It is authoritative for the 20 distinct signal formulas, direction-ranking lookbacks, 5-long/5-short basket, tenure/buffer rules, intraday versus weekly/daily decision schedules, fills, costs, source clocks, and four sizing arms. Also locate/read the **corrected Stage B 60%-gross eight-book run** and its `SCIENTIFIC_INTERPRETATION.md`, source provenance/coverage, `FUNNEL_AND_EXPOSURE_REASONS`, `YEARLY_RESULTS_AND_EXPOSURE`, `FILL_COMPLETION_FUNNEL`, `ORDER_KIND_FRICTION_AND_TURNOVER`, `FORECAST_BIN_PNL` caveat, QA and manifest. Identify the *actual* Stage B code/config/run ID from files, not a filename guess. Review the prior fast 20-strategy screening prompt, original model/Track 2 design and original causal S2-C risk references only as needed.

Before editing code, write a **small machine-readable research contract** with source filenames, SHA256, source versions, calendar/forecast IDs, strategy enumeration, risk/control versions, execution assumptions, fixed thresholds, QA gates and the ranking algorithm below. This contract must be created **before reading any new 20-strategy performance results**. Record the Git state and any previously failed/incomplete runs. Do not silently reinterpret earlier results or cherry-pick prior variants.

**Frozen original model:** original F21–F24 S2-C **C-A FT16/CLOCK/C3**, calibrated **absolute log return at the 240-scheduled-XNYS-minute endpoint**; original forecasts, fold/stock/slot reference `b`, floor, and clipping. No Phase2 replica, retraining, inference, signed auxiliary head, inferred direction or use as 5–30-day variance. Use exact archived ticker/origin/fold/receipt identities; never interpolate or manufacture forecasts. No post-2024 price use.

**Historical interpretation:** 2021–2024, 1,005 XNYS sessions if the source calendar matches, 20-survivor equity panel, repeatedly studied. Any screening winner is exploratory **candidate discovery**, not independent OOS confirmation, statistical significance or tradable alpha. Conditional short locates, assumed receipt/volume fills, raw-price cost concessions and retrospective corporate actions remain caveats. Stage 6 is separate.

**Never modify:** original model weights, features, predictions, source archives, cached F21–F24 files, previous two-strategy 100%-gross runs, corrected Stage B 60%-gross accounts, original final-three results or existing financial ledgers. Make new versioned derived code, small tests and output run directory. Preserve and hash-check originals.

## 1. Mandatory strategy and economic scope

Execute the following **20 separate policies** unless a true blocking integrity gate fails. For each, create four **independently funded, matched-opportunity** $100,000 accounts with continuous NAV from 2021 through 2024:

- `MICRO-CROSS-60`, `LONG-HORIZON-CROSS-60`;
- `BN-M01`–`BN-M05`, `BN-D01`–`BN-D05`;
- `LULL-M01`–`LULL-M04`, `LULL-D01`–`LULL-D04`.

Total **80 account identities**, **60 S2C-minus-control comparisons**. An account with an honest source hold, zero fill or missing data **stays in the roster** with explicit status/denominators; never call an unrun account completed. Do **not** substitute original 100%-gross results for the two renamed 60%-gross designs.

Four sizing arms for each strategy: `EQUAL`, `ROLLING_RISK`, `EWMA_RISK`, `S2C_RISK`.

- **Direction**: strictly strategy-specified causal stock rankings, always select the five highest long and five lowest short among a common ≥10-name eligible pool when feasible; independent of S2-C predictions and sizing method. If fewer than ten eligible, use the frozen same-for-all hold/defer fallback; do not pick symbols by future availability. Preserve stable ties, no fake locates.
- **Targets**: total **60% gross** / **+30% long −30% short**, 9% of NAV maximum per name, capped proportional redistribution **within side**. EQUAL is 6% NAV/name on a full basket. Same intended directional selections and gross budgets across all four arms; report actual differences in physical fills, gross, costs and turnover.
- **Risk inputs**: use the **corrected, distinctly versioned Stage B finite-support derivative** for classical controls—last 60 matured same-slot endpoints, minimum 40 genuine observations, correct rolling/EWMA methods and original b/floor where relevant. Do not switch to the old all-60 strict derivative. Preserve support age, missingness/ESS, original archival input provenance. **Supplemental reconstructed historical endpoints remain `PIT_HOLD`** absent independent historical delivery/revision proof; never promote them merely because recovered later. Do not recalibrate based on the screened P&L.
- **Execution**: preserve Stage B causal engine (source clocks, XNYS/DST/early closes, receipt chronology, next-valid-raw-minute opens, original 2-minute assumption and 10-minute expiry, ≤1% *previously observed* minute-volume participation, integer sizing, 20%/$1,000 ordinary rebalance bands if those are the executed Stage B contract, mandatory hard-cap trims, 150% short-collateral guard, realized cash constraints, corporate actions, split identities, ACT/365 2% short borrow, physical fill and cash/NAV checks). Use **the exact v3** intraday versus multiday assumptions where specified; surface discrepancies with Stage B *before* economic results and select documented authoritative contract, never by performance.
- **Micro**: decisions at **10:35 and 13:35 ET**, with lawful 10:30/13:30 original forecasts, ordinary flat intention at **15:45 ET** or relative early close, no synthetic overnight liquidation of unfilled orders. **Micro costs** $0.002/share, no commission minimum, assumed 3bps half-spread + 3bps impact on each side unless an explicit v3 superseding parameter is verified.
- **Multiday**: weekly direction/membership 10:35 ET with previous completed daily information, daily 10:35 sizing, strategy-specific minimum tenure and rank hysteresis, holding positions through valid non-review periods; don't freeze an unfunded startup basket. **Multiday costs** $0.005/share and $1/order minimum, assumed 5bps half-spread + 5bps impact each side; do not incorrectly assume 240-minute predictions forecast full multiweek risk.
- Keep the eligible signed-opportunity membership and source-clock identities **common before the four arms diverge through their actual sizes/fills**. Report asymmetric logical orders as explained by bands, rounding, cap reductions or actual fill failures, not as separate opportunities.

## 2. Three-stage execution with scientific gates

### STAGE 1 — Freeze and validate the repaired source/execution framework (no new economic results yet)

**Purpose:** transfer genuine Stage B corrections without reopening the earlier data-availability failure, and ensure that the 20-policy screen will actually test funded portfolios rather than idle accounts.

1. Inventory stage-B final code, derived 40-of-60 RMS/rolling and EWMA controls, original archived forecast joins, source `available_at` constraints, source-clock mapping, contract/membership/tenure logic and historical action rules. Capture source and test hashes and compare with the corrected Stage B manifest.
2. Replay **only the minimal fixed Stage B fixtures/source waterfalls** (do not rerun the complete old eight-book economics) to verify known source repair invariants: approximately `MICRO 1,900/2,003`, `LONG 901/998` Stage B admissions **for the specific Stage B strategies**; true first funding `2021-01-04`; no old January-2021 frozen basket; original predictions not fabricated; strictly timed source joins. If counts differ because the implementation path changed, explain and gate rather than force these exact counts onto different BN/LULL policies.
3. Verify 60%-gross sizing (30/30, cap 9%), common eligible 5+5 source ranking, historical source maturity, band logic and physical accounting against short targeted Stage B scenarios. Verify at least one gap, DST/early-close, split/distribution, long vs short dividend-in-lieu, partial order, zero fill, stale held marks, signed cash/collateral, forced trims and end-boundary open inventory.
4. Precompute each candidate policy's **source/signal readiness and intended time-bound maximum exposure** without reading returns of the newly screened accounts. Differentiate `scheduled → signal_rankable → common_5+5 → source_ready → membership_review → submitted → filled` with overlapping and exclusive reason labels. For intraday the full-RTH clock-only ceiling is ~47.653%, while Stage B source-admissible ceiling was ~45.332%; these are **nonexecuted upper bounds**, not proof of physical funding. Full-session 45% was narrowly missed by Stage B MICRO (43.79%); do not change 10:35/13:35/15:45 or quietly redefine that success threshold. **Policy-specific source readiness may differ.**
5. Establish in the manifest *before the new economics*: primary matched-population rules, forecast-covered versus full invested exposure, source coverage by origin/year, micro-specific attainable clock ceiling, and an occupancy **feasibility** diagnostic. Reuse prior reference goals (**micro ≥45% mean RTH gross, multiday ≥54% and ≥90% sessions nonzero**) **as descriptive reference thresholds**, not an automatic retrospective rejection of a correctly funded micro strategy 1.2pp below its near-ceiling. Flag `OCCUPANCY_BELOW_REFERENCE`, and separately `SOURCE_TOO_SPARSE` where forecast-covered opportunities are genuinely too few for a meaningful sizing comparison. Do **not** lower the threshold or exclude zero-exposure days to create an artificial pass.
6. If any strategy has ambiguous signal definitions or missing required raw inputs, make a narrow, documented deterministic pre-outcome implementation choice consistent with v3, or mark that policy `SPEC_BLOCKER`. Never fill gaps with guesses or choose a variant by P&L. Distinguish a per-policy source blocker from a systemic accounting/causality blocker.

**Gate G1 (hard):** verified causal source/provenance/clock behavior, fixed directional identity across sizing arms, financial mechanics and versioning must PASS. Any systemic failure → **HOLD THE ENTIRE ECONOMIC SCREEN**, supply fix location/tests. A single policy-specific unresolvable signal source can be individually `HOLD_SPEC` without inventing fills while other correctly defined strategies remain eligible; disclose it and do not misstate 80 complete. Exposure *reference shortfall alone* does not constitute a system failure.

### STAGE 2 — Repair forecast-bin borrow timing and verify total-account invariance

**Known error from Stage B:** active forecast bins were changed *before* flushing borrow accrued on the prior interval. Thus `FORECAST_BIN_PNL`, `LULL_PAIRED_DIFFERENCES`, `actual_marked_hold_PnL_last_accepted_bin` and related **per-bin NET** buckets can misattribute borrow even though total book NAV and total borrow reconcile. We need to analyze lull-state model effects without misleading bin attribution.

1. Locate actual bin-state transition, clock receipt, accrual and flush sequence; document old versus new accounting with a tiny trace. Fix the **instrumentation attribution order**: allocate/accrue/flush ordinary borrow for the completed interval to the **old active bin**, then switch to the newly accepted forecast bin at the lawful event timestamp. Use the original accrual calendar and short exposure/time: do not charge borrow twice, create a fabricated quote, change cash availability, defer an actual economic borrow event, or alter execution logic. If the engine's accrual and financial cash flows are intertwined, isolate a **diagnostic attribution-only ledger** from booked economics instead of changing funding timing; full-account results must remain identical.
2. Verify attribution of all related components (raw-price mark/change, signed dividends/actions, commissions, spread/impact and carry) at interval boundaries. Do not claim precise ticker/bin attribution where physical provenance/order-to-lot identity is absent. Label ordinary vs special actions, stale marks, censored positions and out-of-horizon holdings. Preserve exact old bin on band-suppressed review until the legitimate state update rule; evaluate forecast-bin changes by archived **current origin** rather than previous-stale proxy.
3. Add independently calculated unit fixtures: short inventory spanning two different bins with a boundary-date borrow accrual, band-suppressed sizing, no inventory, month/year rollover, split/dividend-in-lieu near a bin switch, missing 240-min forecast, DST/early close, partial order and end-2024 open inventory. Assert no stale-book interval is assigned to a later bin.
4. **Invariance gate:** for a bounded Stage B fixture and, where feasible, a light audit replay of saved Stage B ledgers, full-account net P&L, daily cash/NAV, cumulative borrow/cost, orders and signed actions must equal the frozen economics within original Decimal/tolerance precision; do **not** modify frozen Stage B accounts or use this patch to relabel their old per-bin outputs as corrected. If accounting-only regrouping cannot reproduce some historical per-bin components from saved grain, mark them `UNATTRIBUTABLE` and restrict bin conclusions to validated quantities.
5. For lull-related diagnostics, use only source-justified historical per-fold/stock/slot 20th/80th percentile thresholds. **Stage B reported original prefix-median available but original prefix-20th percentile missing**. Do not retroactively create an “original predeclared low-20% bin” from evaluation outcomes. Either derive/freeze a **distinctly versioned causal pre-evaluation reference** from genuine historical prefix data before examining new strategy P&L, with full lookback/provenance disclosure, or use the legitimate original median/continuous forecast as the primary descriptive state variable and label non-causal/pooled quantile bins `POST_HOC_DESCRIPTIVE`. **No bin-dependent trade decisions, gross switches, threshold search or fitted labels.**
6. Output a compact `BIN_ATTRIBUTION_BRIDGE`: source total account net and component totals, reconstructed sum of bin components, residual/unknown fraction, by-year sample counts and forecast-covered exposure. An accounted total bridge does **not** by itself certify a causal bin classification if the economic association is ambiguous.

**Gate G2 (hard):** account economics identical; bin timing/source provenance correct; all covered attribution tests pass. If net-attribution repair is incomplete or unidentifiable, **do not issue per-bin NET benefit claims**. If total-account accounting remains verified and only isolated net-bin categorization cannot be audited, **the 20-account screen may proceed for total-account primary improvement**, but set `BIN_NET_DIAGNOSTIC_HOLD` and suppress per-bin P&L/shortlist input. If the fix changes total NAV/fills/order timing or produces unbounded unexplained discrepancies → HOLD THE SCREEN until resolved. No hidden new strategy iteration.

### STAGE 3 — Fast, compact, faithful primary screen of all 20 × 4 arms

Run only after G1 and the core G2 economic-invariance gate pass.

**Preflight and compute strategy:**

1. Run tiny fixed smoke of one micro and one multiday strategy × all four arms, with a real overnight boundary and at least one dividend/split fixture; then mixed ~10–20 session smoke spanning **all 20 strategies**, verify causal signals, source/funded joins and reconciliation. Include a budget/throughput sample; if physical accounting cannot be maintained by the proposed shortcut, use the verified slower mechanism rather than sacrifice correctness.
2. Share aligned raw-price **read-only** references, XNYS calendar, action schedules, original S2-C prediction/control lookup and precomputed completed-time scores across policy/arm accounts. Compute stock-feature arrays once for overlapping lookbacks and signal families; vectorize deterministic rankings; keep small event caches in memory. Stream account updates chronologically. Where it is safe, batch four arms through one shared signal event loop. Do **not** generate replicated minute-bar copies, full audit journals for all 80 books, per-minute × book Parquet, V5-style 24 scenarios, new neural inference, graphic dashboard or web data acquisition.
3. Maintain **economically faithful** fill, cash/short collateral, borrow, price/action treatment, partial orders, mandatory caps/late exits and NAV. A speed optimization may change computational representation, **not what trade would execute**. Do not approximate returns by multiplying factor weights by future prices, fill missing bars at stale marks, treat short proceeds as free cash, ignore cancelled orders, or remove unfavorable friction to speed up.
4. Execute deterministic full 2021–2024 chronological books with **the full common matched candidate population for each strategy**; each policy uses its own pool, but its four arms share the identical eligible directional opportunities. Keep all 20 in the manifest, including any `HOLD_SPEC`/`NO_VALID_INPUT` policy. If an account is not actually run, record status `NOT_RUN` and do not invent metrics. Do not use an attractive result to choose a repair, parameter, threshold, clock, rank convention, cost schedule or subset.
5. Confirm 1,005 dates per completed account, continuous annual NAV, exact daily bridge and end inventory (including unsettled special actions and unliquidated holdings at 2024 boundary), source hash parity and cost/turnover audit. Compare each S2-C account with three corresponding classical/equal funded arms, not the old parent/ATTAINABLE accounts. No implicit end-2024 liquidation if unpriced.

#### Primary selection target: **incremental LSTM benefit**, not total profit

For every strategy `s` and classical control `c`, compute matched-account differences:

`ΔNet(s,c) = Net_USD(S2C_s) − Net_USD(c_s)`;
`ΔSharpe = Sharpe(S2C_s) − Sharpe(c_s)`;
`ΔSortino = Sortino(S2C_s) − Sortino(c_s)`;
`ΔDD_improve = MaxDD_loss(c_s) − MaxDD_loss(S2C_s)`;
`ΔES95_improve = ES95_loss(c_s) − ES95_loss(S2C_s)`;
`ΔCost_saving = Cost(c_s) − Cost(S2C_s)`;
`ΔGross = mean_RTH_gross(S2C_s) − mean_RTH_gross(c_s)`.

**Important:** lower dollar loss qualifies as `ΔNet>0` even if both books lose money. A highly profitable baseline does **not** score better merely because its net P&L is larger; selection is based on **within-strategy S2-C improvement**. Report negative and positive differences, do not turn negative signed metrics into wins by mistake. Similar total gross may still hide asymmetric risk, concentration and fill differences—check those as well.

For **all 80 completed accounts**, preserve at minimum: net and annual net, Sharpe, Sortino, annualized vol, max drawdown and duration, worst day, ES95 and optionally ES99 when adequately supported, daily NAV continuity, price/action/borrow/commission/concession/impact bridge, orders/turnover, long/short/cash/collateral average and peaks, full-RTH gross including zero intervals, forecast-horizon-covered gross, sessions nonzero and year-wise funding, concentration by top names/side, missed/partial fills and source-admission reasons. Keep numeric precision in compact files; no misleading 0 for unavailable metrics.

For **all 60 paired comparisons** preserve absolute control and S2-C metrics plus deltas, current-forecast coverage, count/year of common eligible and executed sizing events, annual `ΔNet` and `ΔSharpe` where defined, and flags for: `GROSS_MISMATCH`, `NOT_ENOUGH_FORECAST_COVERAGE`, `COST_DRIVEN`, `ACTION_DRIVEN`, `TOP_NAMES_CONCENTRATED`, `LULL_BIN_NET_UNAVAILABLE`, `SPEC_BLOCKER`, `ACCOUNTING_HOLD`, `SOURCE_HOLD`, `OCCUPANCY_BELOW_REFERENCE`. Compute per-arm/source coverage and realized risk, not only screened winners.

**Primary exposure comparability:** Treat `|ΔGross| ≤ 2 percentage points` **and** `|ΔGross|/max(mean_gross_control, small_positive_floor) ≤ 5%` as a default **screening comparability check** (not sufficient for causality), plus matched directional source opportunities. If the ratio denominator is near zero, mark `NONCOMPARABLE_SPARSE` rather than divide by a cosmetic epsilon. Deviations beyond either threshold get `GROSS_MISMATCH`, never silently exposure-normalize to declare a real funded win. Report a nonexecuted constant-gross normalization only as a sensitivity, never as a new trading account. The numerical check is a pragmatic **new proposed screening gate**, not a verified pre-existing finance standard; freeze it before looking at returns.

**Secondary stable-benefit evidence (all predeclared; no claims of significance):**

- For each control: improvements in net, Sharpe/Sortino, max DD, ES95; reveal any metric that worsens. The important result is whether S2-C beats **EQUAL as well as at least one classical risk model**, or consistently beats both classical risk models even if EQUAL remains strongest. Report the exact full three-control pattern.
- Annual `ΔNet` sign and size across all four OOS research years, not just 2024; independent annual partitions are descriptive and years were repeatedly inspected. Flag a >50% share of cumulative positive `ΔNet` from one year as `YEAR_CONCENTRATED` if calculable. Do not fabricate independent statistical tests.
- Distinguish price P&L differences from signed corporate actions and costs; a positive `ΔNet` derived only from extra signed-action credit, lower turnover at reduced trading or a few stocks is weaker evidence of model allocation. Keep the complete physical order/fill assumptions.
- Test whether positive effects occur for **original S2-C forecast states** supported by archived causal thresholds, including predicted low/moderate magnitudes versus high. Decompose **q/weights and forecast-covered opportunity counts** even if reliable per-bin net cannot be provided. Do not use 240-minute endpoint labels as tradable predictors or confuse full-hold P&L with that endpoint.
- Concise by-year / by-side / by-stock attribution and one fixed *analytical* 1.5× cost add-back for clearly labeled unchanged orders; this is **NONEXECUTABLE** if changed fees would alter fills/cash/rebalancing. If budget is tight, prioritize original-cost accounts and source/financial validity over such optional robustness.

#### Deterministic, *exploratory* shortlist — freeze before results

Output **all twenty policies**, ranked by a transparent priority, and **up to five** promising candidates. No requirement that any qualify; never drop or re-run an unfavored candidate. At minimum label three evidence tiers:

- `TIER_A_MULTI_CONTROL`: `ΔNet>0` against **at least two of three controls**, matching direction/opportunity and exposure screens pass, plus `ΔSharpe>0` or `ΔDD_improve>0` against at least one of the same beaten controls; no accounting/source hold. Baseline absolute net P&L may be negative.
- `TIER_B_SINGLE_CONTROL`: positive `ΔNet` for **exactly one** control, with at least one positive risk-adjusted metric against that control and passing comparability; weaker but worth keeping visible.
- `TIER_C_NO_ECONOMIC_NET_BENEFIT`: no positive net delta; keep negative/interesting risk-only observations visible, but don't relabel them universal LSTM improvement. An account with impossible-to-evaluate economics gets `HOLD` rather than a tier.

Within tiers, rank **first by number of positive-net controls** (3 then 2 then 1), then by number of positive-Sharpe controls, then by **median of three** `ΔNet` values normalized by a fixed common **initial $100,000** (rather than by strategy's absolute net), then by number of years with positive `ΔNet` against EQUAL, then lexical strategy ID. This is a **candidate-discovery heuristic**, not a statistical objective or license to pick later weights. Report positive and negative DD/ES and `ΔCost` as independent veto/concern flags, not silently optimized coefficients.

Shortlist up to five **Tier A** candidates first; if fewer than three Tier A, include eligible Tier B to reach at most five for *future* study, clearly labeled weak evidence. Do not force three winners if none qualify. If one or more candidates have a catastrophic drawdown/account failure/large unverified friction, retain their tier but mark `SAFETY_OR_EXECUTION_HOLD` and don't recommend them for further financed study until checked. **Do not select on absolute net P&L.** Report variety across families descriptively without adding post-result diversity tie-breaks or altering ranks. Treat 20-policy family searching and prior historical inspection as severe selection-bias limitations.

**Important objective integrity:** Risk-only improvement (e.g. Sharpe up but dollars more negative) is a real descriptive change, but must be called `RISK_ONLY`, not a net trading gain; if a loss-making strategy loses less, show the exact dollar difference and the exposures/costs that produced it. Do not let the shortlist hide mixed comparisons such as S2-C beating ROLLING but losing against EQUAL/EWMA.

### Gate G3 — final economic QA and interpretation

Before publishing a ranked shortlist, validate:

- All 20 policies registered; exactly 4 sizing arms per attempted policy and 3 S2-C paired comparators; completion statuses and unmatched missingness reported, not masked.
- Every genuinely completed account reconciles cumulative order/mark/action/borrow/cash to terminal NAV and daily closes within the repo's explicit financial tolerance; no forced zero residuals; per-policy audit across representative unusual actions and order size divergence.
- All forecast identities, fold/clock/source support/receipt times, price-to-order timing, corporate actions and short collateral checks PASS; sampled late receipt, missing price, partial fill and hard-cap examples documented. All book timestamps bounded to 2021–2024, frozen sources unchanged.
- Physically measured gross/occupancy and **fresh-model-horizon-covered gross** provided separately. Report actual RTH-minute denominator, stale-mark minutes and unmeasurable intervals. LONG may have high total gross but limited model coverage; don't misinterpret it as LSTM sizing on every minute.
- Paired deltas trace to 4-arm accounting/physical turns and a common eligible opportunity population; large fill divergences and action-driven tiny wins flagged.
- No failing fatal accounting/causal gate is downgraded for a high-ranked candidate. If a global fatal issue arises, mark the entire screen `HOLD`; if policy-specific, isolate failures and report incomplete 80-account coverage truthfully. **Do not silently rerun with softer risk/cost/clocks.**

## 3. Lightweight engineering and resource controls

**Efficiency matters, but do not sacrifice the essential analyses and checks.** Use the existing project `.venv` and working stack; no new UI, external services, databases, screenshots, vendor downloads, giant row-level journaling, model training or separate architecture research.

- Precompute shared calendar, source eligibility and risk tables **once**, cache 20 deterministic rank streams compactly, and compute four arms per policy in a synchronized event stream. Keep the raw minute OHLCV original on disk only (read-only); use thin arrays and source window indices, not 80 copies of bars. Avoid Python object-per-minute-per-stock when vectorized operations suffice.
- One small preflight and **one** planned full 80-account run. No grid searches, multiple revised cost specifications, reranking weights, repeated full reruns for leaderboard improvement, optional 24-scenario stress branches or rebuilding the dashboard. Rerun only to correct a verified technical fault with an immutable receipt of failed attempt, unchanged economic rules and new run ID.
- **Storage target:** ≤30 MB of new persisted compact outputs; **hard ceiling 75 MB** excluding read-only original archives and OS/venv caches. Monitor actual new bytes; save numeric precision in small compressed Parquet/CSV and SHA manifests. Full row-level order/interval detail can be streamed and reduced with bounded trace samples and reconciliation totals, but do not discard data *essential to proving* accounting or meaningful paired differences. If the ceiling conflicts with necessary financial evidence, **stop and report specifically what cannot be audited** rather than claim validation based only on summary rows.
- **Runtime:** target a fast preflight and full run, record wall time/peak resident memory/stage timings. Do **not** set a hard runtime that suppresses hard tests; evaluate cost and completeness first. Avoid needless performance micro-optimization that adds fragility.
- Isolate the entire experiment in a single versioned `runs/` subdirectory; Git-ignore caches/derived outputs and preserve code/tests/reports as appropriate. No mutation of source datasets or previous runs. Rebuild from a single documented command with deterministic seeds/tie rules.

## 4. Deliverables: produce actual results, not just code

Use a fresh run folder such as `runs/hf20_20strategy_60pct_incremental_s2c_screen_v1/` (or repo-consistent equivalent). Provide **small** stable files or equivalents:

| Deliverable | Required information |
|---|---|
| `RUN_CONTRACT.json`, `SOURCE_MANIFEST.json`, `COMMANDS_AND_RESOURCES.md` | Exact initial immutable specs, run IDs, SHA/source derivations, executed commands, timing, measured disk/RSS, 2021–2024 calendar and recipe versions. |
| `STAGE1_SOURCE_AND_OCCUPANCY_PREFLIGHT.md` + compact source funnel | Confirm corrected finite40-of-last60 controls, forecast exact keys, macro eligibility and intended timing ceilings, outstanding source/membership/partial-fill blockers; G1 PASS/HOLD. |
| `STAGE2_BIN_ACCOUNTING_FIX.md`, `BIN_ATTRIBUTION_BRIDGE.csv`, `BIN_FIX_QA.json` | Old/new attribution ordering, genuine supported vs unknown bin components, account-level economics invariance and hold status if exact net bin not identifiable; G2 PASS/HOLD. |
| `QA_AND_GATES.json`, `ACCOUNTING_RECONCILIATION.csv` | Focused tests, model/market/action/short chronology, source hash parity, account financial checks, exceptions, G1/G2/G3 and original Stage 6 HOLD. |
| `ALL_80_ACCOUNTS.csv` | For every ID, run/completion status plus net, Sharpe/Sortino/vol/DD/ES, gross long/short/net and horizon-covered gross, costs/turnover, year breakdown or keyed link, action/price P&L and missingness. |
| `ALL_60_PAIRED_S2C_COMPARISONS.csv` | Three controls × twenty, `ΔNet`, `ΔSharpe`, `ΔSortino`, `ΔDD`, `ΔES95`, `ΔCost`, `ΔGross`, forecast coverage, common opportunity and physical-fill comparability, positive/negative and status flags. |
| `DAILY_80_BOOK_NAV.parquet`, `YEARLY_METRICS.csv` | Dense daily NAV over 1,005 sessions for completed books; cash/portfolio returns, daily gross and forecast-covered exposure and cumulative costs, annual economics. |
| `COMPACT_ORDER_AND_SOURCE_FUNNELS.csv`, `PAIRED_ALLOCATION_SUMMARY.parquet` | Per-strategy/year counts, orders/fills/zero/partial, caps/bands, common opportunities, forecast bins/weights. Sample bounded exceptional traces only. |
| `FORECAST_LULL_DIAGNOSTICS.md` + bounded tables | Observed q/weight and forecast-state bins by strategy, genuine endpoints only when mature, corrected causal bin P&L **only if proven**; otherwise explicit HOLD and safe alternative. |
| `SHORTLIST_INCREMENTAL_S2C.md` + `STRATEGY_RANKING.csv` | All 20 ranked by the frozen *incremental improvement* rule; ≤5 follow-up candidates, full three-control caveats, years/exposure/risk/fees, no absolute-P&L ranking or claims of statistical significance. |
| `SCIENTIFIC_INTERPRETATION.md` | What S2-C improved/worsened, strategy-level/lull limitations, cost-driven or corporate-action effects, full-year survivor/multiple-testing caveats, conditional shorts, Stage 6 status and a separate future untouched confirmation proposal (NOT run). |

Consolidate files if it reduces disk without hiding essential evidence. Every metric must be traceable to a specific account/source version and exact daily denominator; unobservable entries must be `UNAVAILABLE`/`HOLD`, never zero invented from missing data. Original Stage B should remain unchanged.

## 5. Mandatory final Codex response

Run the work now under these instructions, without unnecessary clarification. Do not declare a prospective plan complete before actually executing it. Give:

1. **G1/G2/G3 status** (pass, hold and exact causes) and whether **20 × 4** accounts actually completed; per-strategy blocker if any.
2. A **compact table for all 20** with `S2C ΔNet vs EQUAL / ROLLING / EWMA`, at least one risk improvement metric, gross/model coverage, and tier.
3. The shortlist (0–5), selected **by incremental S2-C advantage only**, plus costs/exposure caveats and why seemingly favorable cases may be weak.
4. Full-history/annual and bin attribution coverage, whether Stage 6 remains HOLD, exact location of reports and measured run time/disk use.
5. If stopped at a gate, give the **useful completed diagnostics** and minimal technical remedy; **never invent results** for stages not run.

**Non-negotiable:** We are testing whether S2-C *improves a fixed trading algorithm against the controls*, **not** whether the directional strategy itself makes money. Retain and display all losses, worsened metrics and all unpromising candidates. Do not optimize 2021–2024 again after viewing this screen.
