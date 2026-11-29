# CODEX EXECUTION PROMPT — HF20 hybrid v0.2: all 36 algorithms × three classical sizing baselines × B/C exits

**Prompt version:** `HYBRID-SIZE-36-v1.0`  
**Date:** 2026-11-13  
**Instruction:** **Implement, validate, execute and report** the complete *new sizing-baseline comparison*, provided the gates below pass. Do not stop after producing a plan. Do **not** optimize or revise any trading parameter after viewing economics.  
**Scope:** Retrospective 2021–2024 *exploratory* research only. **Do not open any 2025 equity-market outcomes or any protected 2026 material.** Do not conduct the proposed long-only, post-short lookahead, stop re-optimization or fresh-holdout studies in this task.

## 0. Objective and expected account counts

**Question:** For each of the **36 source-verified executable directional algorithms** from the successful HF20 hybrid v0.2 screen, does using the **original frozen S2-C LSTM for *position sizing*** improve funded net P&L, risk and/or cost-adjusted performance relative to the **three previously implemented sizing controls**?

- `S2C_RISK` — **already executed** in the hybrid screen, one B and one C account at each cadence for every valid algorithm. **Reuse the original 216 successful funded accounts and their signed, reconciled ledgers/results; do not overwrite or casually rerun them.**
- `EQUAL` — classical weight baseline 1.
- `ROLLING_RISK` — previously used mature-history rolling-magnitude risk baseline 2.
- `EWMA_RISK` — previously used mature-history EWMA-magnitude risk baseline 3.

**All else remains the new hybrid v0.2 methodology, not the obsolete 60%-gross/forced-5+5/flat-by-close/tenure policies.** In particular, retain the same source-native entry signals, selection cadences, positions surviving across selections, cost/capital constraints, cost-aware resize rules, dynamic trailing exits and *no maximum holding period*.

| Factor | Fixed choices | Accounts |
|---|---|---:|
| Source-valid entry algorithms | **36** completed core IDs from last successful source audit | 36 |
| Selection cadence | `F4` (4 XNYS sessions), `W1` (weekly), `W2` (alternate ISO weeks), each selection at **10:35 ET** | ×3 |
| Dynamic exit policy | `B` (ATR/momentum) and `C` (B plus frozen S2-C magnitude-rank interaction) | ×2 |
| **NEW** weighting/sizing methods | `EQUAL`, `ROLLING_RISK`, `EWMA_RISK` | ×3 |
| **Expected new independently funded accounts** | **36 × 3 × 2 × 3** | **648** |
| Existing original S2-C funded references | **36 × 3 × 2** | **216** |
| Combined comparable account identities, if all checks pass | 36 × 3 × 2 × 4 | **864** |
| Planned sizing contrasts | 216 existing S2-C lanes × 3 sizing controls | **648** |

These are *intended* counts, **not advance declarations of successful runs**. Each account starts at **$100,000** and carries true cash, physical signed inventory and liability state continuously through all 1,005 XNYS sessions, 2021–2024; no annual NAV resets. End-of-2024 holdings remain marked/censored, not artificially liquidated.

**The four excluded IDs remain on the historical roster:** `M09` and `R08` were `HOLD_TIME` (native late-day signal, not legal at 10:35); `T2-LITE-SIGN+MAG` and `T3-LITE-FOUR-CLASS` were `HOLD_MODEL` (no authenticated saved per-origin prediction panels). Do not reopen, train, infer, reconstruct, or fabricate any of them. For a full 40-ID × 3 × 2 × 4 status grid, there are **960 nominal identities**: the 864 expected supported book identities plus 96 inherited `HOLD_*` identities. Only **648 are new funded runs**. No fourth baseline, new strategy, new neural pass or parameter search is authorized.

## 1. Read the existing repository documents and executed research evidence

**Use the files already present in the repository root; do not ask the owner to re-supply them if present.** Locate these exact basenames; read them **fully** and record their SHA256:

1. `HF20_Hybrid_Trading_Methodology_and_Frozen_Parameters_v0.2_2026-11-12.md` — **authoritative new trading policy** (portfolio, stops, sizing form, costs and risk limits).
2. `HF20_Hybrid_40_Signal_Source_Registry_v0.2_2026-11-12.md` — **authoritative 40-ID signal roster**, of which 36 were previously executed.
3. `HF20_Hybrid_240_Account_Rapid_Screen_Codex_Prompt_v1.0_2026-11-12.md` — inherited source/account tests, speed, limits and reporting architecture.
4. `HF20_Hybrid_G0_HOLD_Fix_and_Continue_Codex_Prompt_v1.1_2026-11-12.md` — owner-approved **six-document G0 amendment** and source-provenance precedence. The successful previous G0 receipts govern how it was applied.
5. `HF20_Track2_Directional_Strategy_Research_Menu_Micro_and_Retail_2026-11-10.md` — historical M/R entry definitions, not permission to reintroduce old exits.
6. `HF20_Track2_Twenty_LongShort_Strategy_Design_60pct_Lull_Focused_v3_2026-11-11.md` — all 20 newer directional scores **and the previous four sizing baselines**. Read **§7** carefully for `EQUAL`, `ROLLING_RISK`, `EWMA_RISK`, S2-C and their source restrictions.
7. `HF20_Absolute_Magnitude_Trading_Literature_Strategy_Audit_2026-11-12.md` — supporting provenance/limits; not a source for inventing new strategies.

If present, also read `HF20_Track2_Three_Final_Trading_Strategies_Partner_Replication_Spec_2026-11-11.md` as **supplementary source identity only**. It is **not** newly mandatory under the successful six-document amendment. Preserve the original successful G0 interpretation and supplementary hashes; **do not create a new global HOLD because the old originally-missing seventh file has a different hash or provenance**. Code/config/executed receipts remain authoritative for native signal identity.

**Most importantly, locate the *actual successful* v0.2 hybrid run directory** (not a guessed filename) and read/verify these artifacts where present:

- `FROZEN_RUN_CONTRACT.json`, `LANE_STATUS.csv`, `SIGNAL_SOURCE_AUDIT.csv`, `ALL_ACCOUNT_SCORES.csv`, `ANNUAL_RESULTS.csv`, `EXPOSURE_COST_DIAGNOSTICS.csv`, `DAILY_NAV.parquet`, `END_2024_OPEN_BOOKS.csv`.
- `HANDOFF_QA.json`, `QUALIFIED_DIAGNOSTICS.md`, `LOSSLESS_STORAGE_REPACK.json`, relevant restart/financial-parity receipts, source/source-code hashes, exact successful commands and code-module paths (`RUN_COMMANDS.md`).
- Verify previous result facts **from saved files**: 216 `COMPLETE_EXPLORATORY`, 108 paired B/C cases, 1,005 full sessions, 217,080 account-day records, retained signed accounting bridge, approximately 48.7 MB last output bundle. Do not infer that every new control is ready simply because the previous neural accounts completed.

**Reuse the previously corrected Stage B/20-strategy control engine and genuine risk-history derivatives**, including *verified* historical source-maturity and 40-of-60 finite-support logic. Locate its actual code/configs, archived rolling and EWMA artifacts, corrected-risk and attribution provenance, test fixtures and previous account result receipts; record exact paths/hash/version. If a control is not reproducible from an existing authentic implementation/source recipe, it is `HOLD_CONTROL_SPEC` or `HOLD_CONTROL_SOURCE` until correctly resolved; **never guess its risk reference, floor, normalization, support definition, EWMA initialization or timestamp**.

### Source and protocol precedence

1. Previously executed source-price/corporate-action/calendar/forecast/risk-control code, config and verified run receipts for the **actual previous implementations and vintages**.
2. Hybrid methodology **v0.2** for all **new** position construction, no forced holds, stop, admission/resize and risk rules.
3. The prior successful v1.1 amended run contract for what the **216 original S2-C accounts actually did**, including source eligibility and account mechanics.
4. This prompt changes **only which q multiplier is supplied to that v0.2 position-size path**. It changes no signal, feature clock, spread/cost, execution, stop or risk parameter.

Preserve source, original risk derivations, all saved S2-C accounts, failed G0 receipts, old 18/20/final-three experiments and financial ledgers **byte-for-byte**. New code and outputs must live in versioned new files/namespace; no Git commit/push is requested.

## 2. The one permitted experimental change: target-size multiplier

For any new entry or discretionary resize, retain the **exact v0.2 target formula**

\[
N^*_{i,t}(a)=NAV_t\min\{0.10,\;0.06q^{(a)}_{i,t}\},
\]

where `a` is the sizing arm and the side/sign comes **only from the original source-native direction or the signed position already held**. At `q=1`, nominal absolute target is **6% NAV per name**, subject to the same hard caps, whole shares, cash, short collateral, buy/sell order priority and realistic fills. **Do not normalize to a 30% long + 30% short target, don't redistribute to use idle capital, don't enforce 5+5, and don't change the 10% name cap.**

| Sizing arm | Exact intended source of `q` |
|---|---|
| `S2C_RISK` **(archived)** | `clip(b_{fold,i,slot} / max(mhat_original_{i,t}, floor_{fold,i,slot}), 0.5, 1.5)` using the **original frozen C-A FT16/CLOCK/C3**, archived fold/stock/slot `b` and floor; no new forward pass. |
| `EQUAL` **(new)** | `q=1` for every otherwise admissible ticker, origin and review. Its decision remains conditional on the **same common opportunity/source-admissibility contract** as original accounts; this is an *equal-weight sizing control*, not an independently re-timed new entry strategy. |
| `ROLLING_RISK` **(new)** | Reuse the genuine previously implemented **past-only** 240-scheduled-minute **absolute endpoint return** risk control: most recent **60** correctly matured relevant stock/slot observations, **≥40 genuinely valid** according to the corrected source-backed finite-support recipe, original median-based positive scale and its **original** `b`/floor/reference/clip scheme. Use the *executed* corrected derivative, not a fresh unverified approximation. |
| `EWMA_RISK` **(new)** | Reuse the original correctly matured endpoint **RMS EWMA with decay `λ=0.94`**, its verified support/initialization/normalization, original permitted reference and floor, and original q clipping **`[0.5,1.5]`**. Honor the corrected Stage B availability and finite-support requirements when they apply. |

**Do not replace ROLLING/EWMA with ATR, standard deviation of daily returns, inverse 4-day risk, the last future-available 240m label or a new risk model.** The 240-minute endpoint's maturity **must precede** the sizing decision by the provider/assumed receipt contract; a record whose endpoint crosses a close/weekend is not eligible merely because its forecast origin is old. Respect the source's same-slot, fold boundary, support-age, prefix-only and fiscal-year handling. Do not use future OOS labels, a full-2021–24 pooled reference, test-period suffix information, backfilled successful label completeness, or 2025+ material. No recalibration from trading returns.

If code documents a significant discrepancy between the above *synopsis* and the **executed** original control definition, prefer the proven actual original recipe. Write the exact discrepancy and consequence **before viewing new account P&L**, ensure source availability, and obtain `HOLD_CONTROL_SPEC` for any material uncertainty rather than choosing the better-performing variant. Original old-control **weights within fixed ±30% side budgets are not transferable**; only the original **risk scalar** is reused here.

### 2.1 Shared eligibility, fair matching and saved-reference integrity

**Crucial:** This is a sizing experiment, not a strategy entry-timing experiment. At the same native source-clock decision, all four arms must begin from the **same legally eligible candidate intention before account/funding paths diverge**. Use the prior hybrid run's fixed signal/candidate and **original source/forecast-availability admission frontier** as the common candidate population. `EQUAL` and classical controls must **not** enter extra ticker-days excluded from the archived S2-C run because its input-only forecast was missing; otherwise a nominal S2C-versus-EQUAL difference is partly a different trading-opportunity set. No conditioning on subsequent realized 240m endpoint label success.

Build a **pre-economic** `CONTROL_SOURCE_READINESS.csv` or compact equivalent at each strategy/cadence/selection and daily sizing review with: original signal readiness; original S2C q readiness/source; equal ready; rolling ≥40/60 mature support and original risk source; EWMA admissibility; full four-way common readiness; reason/time/age for each hold. Distinguish missing controls from missing original q and from portfolio-dependent cash/order failures.

- If control forecasts are **fully available** on the actual common source-eligible decision calendar, retain the **original 216 S2-C account records as the primary reference** and run all 648 new accounts. Their *physical trades are not required to match* after q changes: NAV, cash, cap/headroom, stop episodes and later entries lawfully diverge.
- If a control-specific input is unavailable at some otherwise-original-eligible event, **do not silently impute it, reinterpret the archived S2C source mask, or declare an exactly matched 4-arm test**. Record the unilateral control hold. Prefer repairing access to the **previously verified causal** control history without any fit/forecast/market outcome leakage. When necessary for a strictly common-risk-ready sensitivity, run **separately labeled common-support replay(s) of the affected original S2-C lanes** with the identical predeclared source readiness mask and compare them to common-support control replays. This is a *new, additional matched-support analysis* and never replaces the archived 216 accounts. Budget such replays explicitly before execution; use actual matched intent rather than retrospective masking of completed P&L.
- If genuine full four-arm matching cannot be achieved, publish the available funded **attainable-population** results with transparent mismatch counts and `NOT_FULLY_MATCHED_INPUTS`, and **withhold causal incremental-sizing conclusions for affected contrasts**. A missing model/control cannot be called an actual zero-return account or magically paired to a different eligible source population. Systemic misdating/lookahead blocks the run; isolated control-source gaps can be per-control/per-lane `HOLD_CONTROL_SOURCE` with complete status rows.
- Historical **original S2-C forecast availability still constrains admission** even in `EQUAL` and `ROLLING/EWMA` for the *primary archived-reference comparison*. Method C additionally uses only genuinely available current original S2-C ranks for exit-distance adjustment; see below.

Do not call original observed decisions identical physical trades after account inventories diverge. Differences in later admission due to legitimate available capacity, stop exit, cost-based resizing, margin, stock counts or position state are *mediators*, not data-alignment failures. Report them separately.

## 3. What remains *exactly* the same across all four sizing arms

**Stock selection**: every fourth XNYS session from 2021-01-04, first session of every ISO week, first session of alternate ISO weeks anchored ISO 2021-W01; all **10:35 ET**. No rescheduling missing signals to later times. **Daily 10:35 ET** discretionary sizing; **hourly 09:35–15:35 ET** (only before actual close) dynamic exit checks; early-close, DST and completed-observation rules exactly as the successful v0.2 study. **No maximum holding period.** Existing positions survive dropped/changed rankings until their own stop or mandatory financial exit.

**Method B exit**: identical historical 14 completed full-session ATR, signed favorable 6/24 completed scheduled-hour momentum, fixed 60%/40% blend, original `2.50` long and `1.80` short base ATR multiples, profit-lock, side-specific bounds, one-way locked levels and mandatory exit state from v0.2. **No S2-C rank enters B's exit computation.**

**Method C exit**: **identical B exit computation and the same original, frozen S2-C relative-magnitude rank interaction**, coefficient `0.15`, original peer-support/fallback and legal arrival times. **Keep C's original S2-C model input even in `EQUAL`, `ROLLING_RISK`, and `EWMA_RISK` sizing accounts.** C never substitutes rolling/EWMA risk into its exit ranking. Therefore C/classical is **not an entirely non-neural strategy**, and classical-versus-S2C comparisons in C isolate **sizing conditional on the same neural exit method**. The cleanest *no-LSTM-in-exit* sizing assessment is **Method B**. Do not rename C/classical as fully neural-free.

**Position/stop mechanics**: one signed per-ticker stop episode, watermarks made from causally observed completed minute closes, one-way locked long/short stops, no reset/loosen on add/reduce/partial fills, no forced age closes, exit-pending reattempts until genuinely flat, pair-integrity handling for R05, actual split adjustments and separate cash/spinoff signed actions. The actual stop/exit path can legitimately diverge when sizing changes source cash, NAV, position additions or full closing/reentry. Do not equate local difference counters with funded causal exits.

**Execution and money**: original source-valid next raw-minute open after effective order time, original approximately +2min receipt convention where appropriate, ≤1% **previously observed** minute volume cap, 10-minute **new entry** expiry (not mandatory exit abandonment), deterministic whole-share rounding toward zero, partial/late/no fills, once-only physical order minimum, modeled commissions **$0.005/share/$1 minimum**, spread **5bps per side** + impact **5bps per side**, short carry **2% ACT/365**, verified cash/claims/action unit handling and 150% collateral. All four arms use the same cost mode and same **$2,000 minimum new ticket**, estimated round-trip **<35bps** screen, ordinary resize **strictly >20% existing abs notional AND >$1,000**, and inherited separate stop-risk distance/cost/credit checks. Mandatory risk reductions and stop exits are exempt from discretionary gates; hard constraints include total gross ≤100%, long ≤85%, short ≤40%, per-name ≤10%, sector ≤30%, ≤14 names/≤10 long/≤6 short, EOD 25% drawdown breaker + five complete-session cooldown. **No target minimum gross exposure.**

**Important:** The 35bp screening filter is a transaction-cost feasibility check, not a calibrated expected excess profit. Neither S2-C magnitude nor classical rolling volatility gives the sign of expected return. Do not modify these constraints to rescue baseline profits.

## 4. Gated implementation — reuse the completed production implementation

### G0 — Bind the successful prior run and classical-source proof **before computing new P&L**

1. Find and verify the actual successful original hybrid 216-account run. Identify its data/calendar/risk/signal cache paths and exact Python code/modules. Check stored hash/input/calendar/forecast evidence rather than relying on the pasted performance summary. Preserve the original failed G0 and successful amended G0/financial outputs unchanged.
2. Find the exact earlier Stage B/20-strategy **`EQUAL`, `ROLLING_RISK`, `EWMA_RISK`** code and corrected prefix/source-availability artifacts; verify true 240-minute endpoint maturity and the ≥40/60 rolling support condition, EWMA λ=0.94, b/floor/clip, original risk-control provenance and allowed `available_at`. Do not use copied report summaries as substitutes for data and code.
3. Freeze `FROZEN_BASELINE_CONTRACT.json` with **new prompt hash; root specification hashes; successful prior-run ID/contract/source/code hashes; original baseline risk artifact/code hashes; calendar/time period; 36 IDs and six lanes; 3 new q arms; fixed 10:35, hourly stops and all money/risk constants; source-readiness/compare rules; blocked-IDs and 2025/26 exclusion; report destinations**. Record Git state and previous failure/history. Decide any *non-P&L implementation-only* ambiguity before seeing output.
4. Enumerate `40×F4/W1/W2×B/C×{S2C,EQUAL,ROLLING,EWMA}` (**960 status identities**). Carry inherited 96 `HOLD_*` identities as absent economics; mark archived 216 `REFERENCE_ARCHIVED`, new 648 `NOT_RUN` initially (or source-supported per-control holds). If the successfully executed 36-ID set differs in actual receipt, gate on original evidence; do not substitute a new strategy.
5. Produce a source-readiness waterfall and the original-vs-classical input-contract bridge. **Hard G0 failure**: cannot verify the previous successful archived reference, cannot verify the original control definitions/vintages, any future-data contamination, or a contradictory source basis not resolved by authentic evidence. A single missing control risk input holds only that legitimately impacted control/period, with honest coverage and comparison labels.

### G1 — Minimal code adaptation and targeted verification

**Do not rebuild the backtester.** Add a narrowly scoped **versioned `q_provider`/risk-arm interface** to the *successfully tested* v0.2 account kernel, using original `EQUAL`/rolling/EWMA modules or saved derived history. Reuse the v0.2 source loading, feature/precompute, portfolio state machine, source-time/event queue, cost/borrow/signed-action accounting, and restart serializer. Source signal/ATR/momentum/LSTM-rank are **read-only shared inputs**. Each new baseline remains an independently funded physical account; do not simulate baseline returns by multiplying old S2-C trades by new weights.

Required fixed tests, with real source-backed controls where available:

- `EQUAL`: `q=1`, target nominal 6% of own NAV per eligible stock, no ±30% normalization, no implicit extra entries or transfers from restricted short proceeds.
- `ROLLING`: exact mature same-slot endpoint sequence, rolling support 39 vs 40 vs 60, prior-only calendar/receipt cutoff, median-based reference/floor, legacy corrected derivative parity, `[0.5,1.5]` clamp, no future complete-label selection.
- `EWMA`: original RMS λ=.94, exact initialization/normalization, prior-only endpoint maturity, stock/fold/slot boundaries and original floor/clip; compare several known old-source fixture rows to **identical** pre-existing outputs.
- Source date-boundary tests: first weeks of 2021, fold switch, source update latency, overnight/weekend 240-minute maturity, DST, half-session, missing stock data, stale mark and zero/insufficient support.
- Both exit arms across *each* sizing arm: C always gets the **unchanged original LSTM rank**, not the classical risk estimate; B has no rank change in exit; missing hourly C ranks follow original B-fallback logic, no hypothetical same-bar fill.
- Financial/state: identical native eligible candidates at each source decision; actual divergent sized orders/cash accounted; EOD/stop before resize; frozen native 36 algorithms; 20%/$1,000 strict bands, <35bp cost gate, share rounding, one-time retail fee, split/OGN/dividends, 150% collateral, short-borrow ACT/365, 25% EOD breaker, pending exits and pair integrity.
- Verify **S2-C historical parity on a bounded common interval** by replaying original q through the same kernel and comparing actual orders, daily Decimal NAV, signed components and stop-state digest to the original saved reference (within original tolerance, **no change to originals**). Run the existing 110-test v0.2 suite or its fully discovered equivalent, plus new q-specific tests; document counts and any pre-existing unrelated static errors.
- Deterministic checkpoint/restart equivalence for a baseline arm spanning a day/year boundary and partially executed order. Future-label mutation must not alter signals or risk-control values that were not genuinely mature at the decision.

**G1 hard hold** if any systemic causal, source-risk/forecast, physical money, stop, or observed-original S2-C replay parity invariant fails. No parameter tweaks to improve observed profits. A genuinely unsupported control derivative may be held individually, not represented as an evaluated $0 account.

### G2 — Source-backed pilot and actual resource measurement

Run a **fixed, P&L-blind 10–20 XNYS-session technical pilot** with all three new q arms × both exit methods × three cadences for **two distinct source-feasible algorithms**, preferably one continuous ranking method (`BN-D04` or `BN-M02`) and one sparse/different source mechanism (`M04` or `R07`, where signals actually occur). That is **36 baseline pilot paths**, not 36 independent full-period funded results. Include 2021 warmup risk readiness and at least one date with borrow, partial fill, split/action or explicitly identified bounded authentic-source fixture. Include deterministic restart versus uninterrupted execution and trace 10:35/09:35/15:35 time legality.

Measure source-readiness coverage, risk-cache reuse, actual elapsed time, peak RSS, scratch bytes and pilot output bytes. Verify account bridges and `S2C` comparison parity. Do not optimize any trading threshold from pilot returns or claim pilot is evidence of profitability.

**Resource constraints carried forward from the successful run:**

- **ONE shared read-only market-source pass** and memory-mapped/shared calendar, last-completed-minute marks, short/long watermark summaries, stock/slot rolling-risk endpoints, original forecasts, rank and native score computations. Avoid independent price scans and rolling-risk recomputation per account or per control.
- Stream chronologically at scheduled decision/physical-fill events; batch across accounts in one event loop where safe. **Keep separate physical positions, stops, short cash, corporate-action claims and order state** for every book. No fast vectorized weighted-future-return shortcut.
- **No model fitting/inference**, no 2025/2026 arrays, no copied data corpus, dashboards/PDFs or per-minute × account output. No full duplicate 216 S2C backtest unless the predeclared source-match/parity or restricted-support requirement makes specific replays necessary.
- **New-result bundle size:** preferred **≤30 MB**, hard **≤100 MB** excluding pre-existing immutable data/results; scratch target/ceiling **≤350 MB** excluding genuine shared existing cache, as in prior prompt. For 648 baseline accounts × 1,005 sessions = at most **651,240 new account-day rows**: keep required account precision and bridge fields but compress/partition efficiently (Parquet ZSTD/dictionaries/columns, exact monetary representation). Never alter financial values or drop required reconciliations merely to meet a size goal. Repack **losslessly** with before/after hash and per-column equality checks as in `LOSSLESS_STORAGE_REPACK.json`; report actual bytes and deviations explicitly. Avoid 648 separate files/graphs.
- Reuse demonstrated ~941 MB peak-RSS successful engine as **reference**, not a guaranteed ceiling. Prefer shared arrays over materialized per-arm stock series. If pilot memory or output extrapolation violates the hard constraints, first optimize storage, streaming, risk-cache and batch scheduling **without changing economic behavior**, then rerun the pilot and continue only after it passes; otherwise `HOLD_RESOURCE`, no truncated financial evidence.

### G3 — Full **all-36** funded baseline run, no P&L shortlist

Once G0/G1/G2 pass, run **all 36 actual source-verified algorithms × all three F4/W1/W2 selection cadences × both B/C stop methods × all three controls** = **648 new physical funded accounts** across the full supported 2021–2024 period. **Do not** run just the 48 historically profitable S2-C accounts; report all failures and all original 36×6 source-supported identities. All controls use conservative retail costs. Never reuse older control *portfolio P&L*, which came from a different 60%-gross/exit construction.

Maintain calendar continuity across the annual S2-C fold transitions, every share/action/cost/liability, prior pending exit and censored position at 2024 boundary. If a true per-control source gap emerges, apply the predeclared per-event/per-lane rules and publish the resulting coverage/hold facts; do not backfill from later labels, turn a missing trade into an instant fill, or invent 2025 liquidation. No P&L-dependent parameter rescue or sequential stopping of losing controls. Technical problems trigger a versioned repair, rerun affected tests and documented financial invariance; preserve failed attempts.

**Expected accounting population:** 216 original archived × 1,005 = **217,080 unchanged archived account-days**, plus at most 648 × 1,005 = **651,240 new account-days**, totaling **868,320** if all complete. The **960-row status registry** includes 96 inherited held identities. Distinguish *planned* versus *actually completed*.

### G4 — Audited paired analysis, economics and scientific limits

For each of the **216 algorithm × cadence × exit** groups, present `S2C` and the three *new actual funded* controls, with a transparent shared-input population label and source admission counts. Report exactly **648 S2C−baseline contrasts if all new controls complete**, with metrics:

- **Primary:** each account's 2021–2024 **net USD, net percentage/final NAV, annual net and end-2024 unrealized marked inventory**. S2C−control dollar delta and its sign; count wins/losses/ties, both dollar net profit and true cost components. **A smaller negative loss is not a positive net strategy.**
- **Risk-adjusted:** daily annualized Sharpe, Sortino, realized annualized vol, max drawdown, ES95/ES99, mean gross/net/long/short exposure, cost per gross-dollar-year, turnover, time invested, number of names and trade episodes. Identify `LOW_EVIDENCE` concentration/exposure and any drawdown/broker-eligibility warnings; use the previously locked evidence semantics.
- **Attribution:** separate raw-price and signed corporate-action components from actual once-only commissions, spread, impact, borrow and funding; net long and short contributions at *supported stock/side aggregate grain only*. Do not generate false per-lot/bin net P&L.
- **Comparability:** fixed source-native candidate intentions; actual physical-entry/resize/exit differences caused by capital and differing q; control-source coverage and potential source-driven unmatched events; never interpret a local `C_MINUS_B_LOCKED_LEVEL_CHANGED` hypothetical as a verified causal change. Keep `C_AFTER_CLIP_DISTANCE_CHANGED` as own-state only; C's original S2C rank contributes to exits in **all** C arms.
- **Specific diagnostics:** show full baseline table for the previously best `BN-D04 W1-C`, `MICRO-CROSS-60 W2-B` and `W2-C`, and `BN-D04 W1-B`, `W2-B`, `W2-C`, together with every **previously profitable original S2C account** and the complete 36-algorithm/6-lane population. Identify the number of original **48 positive S2C** accounts still positive *and* outperforming each control. Report source matching, gross/NAV exposure differences and stock-year concentration. Do not claim that comparing C to B is a **pure** LSTM sizing ablation; S2C/rolling weight comparisons *within fixed exit B or C* are the sizing comparisons.
- **Interpretation:** present by-algorithm/year/frequency matched improvement over equal, rolling and EWMA; changes in cash and exposure may explain net differences. Provide descriptive *gross-dollar-year-normalized* scores as **nonexecuted analyses**, not fictitious exposure-matched backtests or leverage-scaled earned profit. Keep 2021–2024 as previously inspected, fixed 20-survivor exploratory evidence; no multiple-trial significance/independent Stage 6 claim.

**No lookahead short-exit diagnosis or long-only funded rerun in this task**; those are separate future studies the owner has not yet authorized here. An optional **read-only diagnostics checklist** may note them without executing.

## 5. Minimal, compact, versioned outputs

Start a new, immutable subdirectory under the verified repository experiment-reports area, e.g. `reports/experiments/hf20_hybrid_36x6_3classical_weight_controls_<UTCSTAMP>/`. Save at minimum:

```text
FROZEN_BASELINE_CONTRACT.json        # inputs, hashes, versions, dates, 36 IDs, risk code/inputs, fixed arms
SOURCE_AND_CONTROL_READINESS.csv     # matched source-intent/forecast/control readiness with aggregate counts
GATES_AND_PARITY.md                  # G0-G4, source tests, old S2C replay, new risks and financial checks
SIZING_LANE_STATUS.csv               # all 960 nominal {40 IDs × 6 lanes × 4 arms}; HOLD != zero result
ALL_FOUR_ARM_ACCOUNT_SCORES.csv      # 216 original archived references + new funded accounts, provenance columns
PAIRED_S2C_VS_3_CONTROLS.csv         # 648 nominal comparisons; clear HOLD/MISMATCH and years
ANNUAL_SIZING_COMPARISONS.csv        # all four arm/year rows, no new-source year extensions
EXPOSURE_COST_SIZING.csv             # both sides, turnover, model/control support, cost and cap differences
DAILY_BASELINE_ACCOUNTS.parquet      # lossless compressed *new* account NAV/bridge at daily resolution
END_2024_BASELINE_OPEN_BOOKS.csv     # genuinely open and censored inventory, claims and marks
TECHNICAL_PARITY_TRACES.parquet      # SMALL immutable sample of original vs replay and new baseline stop/risks
LOSSLESS_STORAGE_REPACK.json         # if compression pass, prove row/column/value identity before/after
RESOURCE_AND_INTEGRITY.json          # runtime/scratch/RSS/final bytes, exact account/Decimal bridge summaries
BASELINE_SCREEN_SUMMARY.md           # verdict for all36 with best/worst, successes/failures, constraints
RUN_COMMANDS.md                     # exact executed and read-only replay commands, no speculative time estimates
```

Compact columns/files may be consolidated with an explicit schema mapping if lossless. Do not copy old 216 daily-NAV source blobs: reference exact immutable path/content hash, and use them for paired comparisons; keep `ALL_FOUR_ARM_ACCOUNT_SCORES` compact. For all daily baseline rows, save unrounded needed Decimal NAV/cash/position/action/cost bridge precision in a compact verifiable representation; reconcile from genuine funded state. Do **not** create 648 separate report directories or emit full per-minute×account traces. If a new-output hard storage bound cannot be met *without corrupting essential audit evidence*, report `HOLD_RESOURCE` rather than quietly discarding correctness.

**Accounting gates:** for **each** new funded account, `initial_NAV + raw_price_pnl + signed_action_pnl − actual_once_only_fees/spread/impact/borrow/funding = ending_NAV` under the successfully executed prior source/book convention, including true open positions and signed claims. Daily cash/positions/claim/NAV identities must be within the original verified Decimal tolerances; report maximum residual, not merely rounded sums. Verify by-year rows chain exactly and archived S2-C reference balances remain unchanged.

## 6. Mandatory final Codex user handoff

Report **only after work actually executes**:

1. Exact prior successful run ID and source/code/contract hashes, current Git status, all G0–G4 gate states and test counts; name all original classical risk source/derivative module identities.
2. Number of **new** completed accounts (out of 648), incomplete/HOLD, 216 archived references verified, intended 960 statuses, actually comparable 4-arm groups and exactly matched population coverage.
3. **Four-arm comparison table** for top prior profitable strategies and overall S2C sizing win rates against `EQUAL`, `ROLLING_RISK`, `EWMA_RISK`, separately within B and C. Include actual net after-cost results, Sharpe, drawdown, exposure and per-year support. Report negative evidence just as prominently.
4. Conservative cost/cash/collateral/corporate-action parity, realized market/source missingness, new baseline order counts, restart verification and supported versus unobservable diagnostics.
5. Runtime, peak RSS, source passes (aim **one**), final new output bytes against **30 MB target / 100 MB hard cap**, scratch relative to **350 MB**, whether any old dataset/forecast/account file changed (**must be zero**).
6. Paths to new `BASELINE_SCREEN_SUMMARY.md`, full scorecard, paired differences, readiness, and verification commands. **No new conclusions about 2025/2026, Stage 6 or live tradability.**

**Execute G0 → G1 → G2 → G3 → G4 in one authorized Codex task if all required gates pass.** A systemic causality or monetary error stops the experiment; an isolated source-impossible control is marked HOLD and does not invalidate unrelated controls. **Do not ask for new strategy parameters, do not run only previous winners, do not retrain S2-C or any classifier, and do not conduct the separate future diagnostics yet.**
