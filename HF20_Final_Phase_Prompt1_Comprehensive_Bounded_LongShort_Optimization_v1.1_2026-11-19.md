# CODEX EXECUTION PROMPT — HF20 Final Research Phase, Prompt 1
## Short- and long-side diagnoses, bounded entry / exit / sizing improvements, and five frozen finalists

**Protocol ID:** `HF20-FINAL-P1-v1.1`  
**Supersedes:** `HF20-FINAL-P1-v1.0` (November 19, 2026); do not execute both as independent development tasks.  
**Prepared:** 2026-11-19  
**Owner authorization represented by this prompt:** Execute **Prompt 1 only**: inspect the completed 2021–2024 research, diagnose **both** long- and short-side entry/exit/sizing behavior, test a bounded set of one-change-at-a-time hypotheses and **one predeclared integrated hypothesis** on a fixed ten-algorithm shortlist, and freeze five long/short finalists for a *later, separately authorized* unseen-data evaluation. This revision broadens the *components examined* without permitting a parameter grid or result-driven sequential tuning.  
**Research status:** Prior outcomes are repeatedly inspected retrospective results, not independent confirmation. **Do not launch Prompt 2, touch 2025 equity prices/labels/results, or access the protected 2026 period.**  
**Project objective:** Deliver a mathematically well-specified, source-causal, LSTM-informed **long/short** algorithm for an academic trading project. Incremental superiority over classical position-sizing controls is **secondary**; never claim it without the required evidence. Preserve short selling as an allowed and genuinely evaluated side.

---

## 0. Nonnegotiable operating instructions

1. **Execute the bounded development task end-to-end** if all integrity gates pass; do not merely restate a plan. Work in a **new, versioned run namespace**, preserving every earlier run and source file byte-for-byte. No commit or push without explicit authorization.
2. **Do not retrain, recalibrate, fine-tune or re-infer the original S2-C LSTM.** Reuse the frozen original C-A FT16/CLOCK/C3 forecasts, issue timestamps, 240-scheduled-trading-minute endpoint absolute-magnitude semantics, original stock/slot/fold `b` and floor, and original accepted input-only eligibility. Its output does not forecast sign, multiweek variance, or path maximum adverse excursion.
3. **No new data or additional financial outcomes outside 2021-01-04 through 2024-12-31.** Do not read 2025 prices, returns, labels, portfolios, or model outcomes. Do not read protected 2026 material. At the 2024 boundary, observations needing 2025 are **right-censored**. Never cross this boundary to fill a diagnostic horizon.
4. **Keep the long/short policy:** longs and shorts are both possible. A diagnostic long-only comparison may be described as a future test, but **do not** replace final candidates with long-only algorithms or assume saved long-side contribution equals separately funded long-only performance.
5. No fixed holding period or automatic weekly flattening. Existing positions and protective stop states survive all 4-session/weekly/biweekly selection boundaries; actual exits require lawful hybrid stop events or mandatory risk/collateral actions. Existing position resizing must never reset/loosen its stop.
6. **No broad optimization** over 36 algorithms, stop grids, lookback lengths, LSTM coefficients, candidate families, or multiple cadences. Evaluate **long entry, long exit, long notional sizing, short entry, and short exit**, each with **one fixed research intervention**, plus **one predeclared integrated intervention**. This is coverage of the important *design dimensions*, **not exhaustive search across their combinations**. Freeze all rules and the promotion criterion **before any new funded outcome**; never update a parameter or choose a new combination in response to performance. These 2021–2024 dates were repeatedly inspected and are never untouched test data.
7. **Speed and resource constraints:** One shared source scan and cached features/forecast lookups, no copied minute-bar corpus, no new neural forward passes, no 216/648-book reruns. At most **120 new fully funded accounts** (ten IDs × two exits × six variants), plus 20 reused BASE references. Target ~30 MB new final artifact bundle and enforce **≤100 MB new persistent output** (excluding already-owned source archives); **≤350 MB concurrent derived scratch**; strive for peak RSS comparable to the successful ~1.06 GB prior pipeline, explain any material increase. Do not sacrifice lossless financial evidence to hit a preferred target. Use compact source-backed traces, not full tick/minute×account replicas.
8. Stop on a genuine systemic data/financial/causality blocker. A single candidate's unusable signal is held **per candidate** rather than inventing data or automatically blocking the entire project. If fewer than five source-valid finalists can be justified, issue `FIVE_FREEZE_BLOCKED` with evidence; do not fabricate five successes.

## 1. Required repository sources and precedence

The owner has previously placed these source documents in the repository root. Locate **actual paths**, read fully, capture SHA-256 and source version, and honor `AGENTS.md` where present:

**Controlling new hybrid specifications**

- `HF20_Hybrid_Trading_Methodology_and_Frozen_Parameters_v0.2_2026-11-12.md`
- `HF20_Hybrid_40_Signal_Source_Registry_v0.2_2026-11-12.md`
- `HF20_Hybrid_G0_HOLD_Fix_and_Continue_Codex_Prompt_v1.1_2026-11-12.md` — preserve the successful six-document G0 amendment; do **not** reintroduce the previously fixed unnecessary seventh-document global blocker.
- `HF20_Hybrid_240_Account_Rapid_Screen_Codex_Prompt_v1.0_2026-11-12.md`
- `HF20_Hybrid_36_Algorithms_Three_Sizing_Baselines_BC_Codex_Prompt_v1.0_2026-11-13.md`

**Underlying native-signal provenance**

- `HF20_Track2_Directional_Strategy_Research_Menu_Micro_and_Retail_2026-11-10.md`
- `HF20_Track2_Twenty_LongShort_Strategy_Design_60pct_Lull_Focused_v3_2026-11-11.md`
- `HF20_Track2_Three_Final_Trading_Strategies_Partner_Replication_Spec_2026-11-11.md`, **supplementary** for R01/M04/R07; source code/config/receipts are authoritative where a portable replication description lacks details.

**Executed research, rather than research proposals, is the source of truth for historical economics.** Find the real successful hybrid v0.2 and three-sizing-baselines run directories and their manifests. Verify the stored files by actual paths/hash and consult, as available:

- Successful 216-book run: `FROZEN_RUN_CONTRACT.json`, `LANE_STATUS.csv`, `SIGNAL_SOURCE_AUDIT.csv`, `ALL_ACCOUNT_SCORES.csv`, `ANNUAL_RESULTS.csv`, `EXPOSURE_COST_DIAGNOSTICS.csv`, `DAILY_NAV.parquet`, `END_2024_OPEN_BOOKS.csv`, `HANDOFF_QA.json`, `QUALIFIED_DIAGNOSTICS.md`, `LOSSLESS_STORAGE_REPACK.json`, `RUN_COMMANDS.md`.
- Successful 648-baseline run: actual final funded scorecard, full four-arm comparative tables, `GATES_AND_PARITY`, `CONTROL_SOURCE_QA`, `RESOURCE_AND_INTEGRITY`, `HANDOFF_QA`, exact run commands, source-availability and restart checks.
- `HF20_LSTM_Trading_CV_Accomplishments_and_Baseline_Handoff_2026-11-13.md` is a **summary**, not a replacement for financial receipts.
- Previous executed Track 2 source/strategy modules, split/dividend/spinoff handling, price-vintage and receipt contracts, short borrow/collateral treatment and source-verified 40-of-60 historical control derivatives.

**Do not demand an exact basename for a run report if the repository has an equivalent versioned artifact.** Locate its manifest and verify authenticity. The formerly missing partner-replication document is supplementary under the owner-authorized v1.1 amendment; keep it hashed if present, but never counterfeit original bytes or mark an old six-document gate as seven-file PASS.

**Historical benchmarks to verify from the files, not to refit:** 216 previously completed S2-C books, 648 classical/EQUAL books, 36 legal entry IDs, 1,005 2021–2024 sessions per complete book. Older `M09`, `R08` are `HOLD_TIME` and T2/T3 are `HOLD_MODEL`; do not backfill their absent models to enlarge the candidate pool. Previous best S2-C `BN-D04_W1-C` was approximately +$11,960.32 net, Sharpe 0.795, maximum DD 3.98%, mean RTH gross 27.21%; `MICRO-CROSS-60_W2-B` approximately +$10,914.26 net. The previously reported sizing-control evidence showed neither universal C-exit nor classical-control dominance. These facts are **context only**, not targets that optimization must reproduce or exceed.

Source facts and invariance tests take precedence over this prompt's summaries. This prompt changes **only new bounded diagnostic/variant experiments** and subsequent finalist selection; v0.2 remains authoritative for everything inherited.

## 2. Gate G0 — Reuse, integrity, source and baseline audit

Before creating a new economic result:

1. Identify hashes/versions of exact original S2-C forecasts, original risk references, data/calendar/actions, source-native signals, accepted eligible decision timestamps and existing engine. Confirm no archived source/models/prior account economics have changed.
2. Load prior **saved summaries and financial tables only** to establish the 216+648 account roster, valid status rows, full-period/annual net, Sharpe, DD, gross/net, long/short **attributed net**, commissions/spread/impact/borrow, ticker and year concentration, and open-inventory censoring. Do not reconstruct proprietary granular per-lot/bin net attribution that was not saved.
3. Report the prior known caveats: (a) 2021–2024 is repeatedly reused, (b) fixed 20 surviving stocks, (c) conditional locates and simulated print concession/borrow, (d) saved `mean_forecast_context_gross` is **not** confirmed fresh 240-minute q-binding exposure, (e) `C_MINUS_B_LOCKED_LEVEL_CHANGED` is **unverified local hypothetical counter**, and (f) EQUAL is exactly source-matched but ROLLING/EWMA have three AVGO 2024 39/60-support source gaps and are **not fully source matched**.
4. Reuse genuine account-linked side/ticker totals. Side attribution is **not** independently funded side-only return. Do not infer hypothetical long-only NAV or claim matched-exposure LSTM skill from unequal-gross books.
5. Write a small `PRE_DEVELOPMENT_CONTRACT.json` with source/hash roster, shortlisted IDs and cadences, fixed diagnostic horizon definitions, five one-axis interventions plus one integrated intervention, their precise tests, source-price basis, costs, caps, artifact budget, and the **predeclared** five-finalist selection rule. Record it **before reading any new variant performance**.

**G0 PASS:** histories, source legality, source-specific signal identity, cost/cash invariants, prior receipts, immutable scope, and no 2025/2026 access verified. Do not manufacture a complete pass from summary text alone.

## 3. Fixed candidate roster: ten *algorithm identities*, one cadence each

The owner explicitly wants a final **small development round**. Do not rerun the full 36×3×2×4 panel. Pre-register the following ten **distinct executed native entry algorithms** and the **one preselected cadence for each**. These are already selected from repeatedly inspected 2021–2024 performance and are **not independent finalists**.

| # | Native algorithm ID | Fixed selection cadence | Why retain for limited study |
|---:|---|---|---|
| 1 | `BN-D04` | `W1` | Highest prior LSTM-sized net/Sharpe combination; slow price-channel persistence |
| 2 | `MICRO-CROSS-60` | `W2` | Prior high absolute net and different intraday residual continuation hypothesis |
| 3 | `BN-D05` | `F4` | Profitable older F4 signal; overnight/intraday divergence alternative |
| 4 | `BN-M05` | `F4` | Profitable volume-conditioned relative intraday trend |
| 5 | `M06` | `F4` | Sparse cross-sectional residual continuation and different native eligibility |
| 6 | `M04` | `F4` | Gap continuation after first-hour confirmation; short-side results merit inspection |
| 7 | `M05` | `F4` | Opening-range breakout, distinct event-driven selection |
| 8 | `R07` | `W1` | Sparse compression/channel breakout; may have `LOW_EVIDENCE`, preserve limitations |
| 9 | `R03` | `W2` | Price-channel breakout; prior positive and S2-C classical-control comparisons |
| 10 | `LULL-M04` | `F4` | Differing quiet opening-gap signal and previously favorable LSTM-relative diagnostic despite negative net |

For each ID, compare **B and C at this single cadence**. Their previously funded `S2C_RISK` v0.2 books are the baseline: up to **20 archived original accounts**, not new re-runs. Existing all-four-arm sizing control results are descriptive references and do **not** become additional tuning arms. Keep exact native directional rules; no sign inferred from S2-C magnitude, no forced 5/5 holdings, and no replacement of sparse event signals with standardized rank scores.

If an ID's executed native definition cannot be retrieved, mark that ID `HOLD_SOURCE` with source evidence. Do **not** replace it with a different ID based on observed P&L to maintain an arbitrary quota.

## 4. Gate G1 — Long- and short-side diagnosis: genuine historical episodes and ex-post event study

### 4.1 First pass: cheap descriptive population audit of both sides

Use already-saved full-account, annual, side/stock and cost records from all previously funded 216 S2-C books to summarize:

- How many accounts have profitable long-side versus short-side **allocated net**, and their gross-long/gross-short exposure. Do not interpret side totals as separate funded account returns.
- Which short-heavy signals/years/stocks lose most; price vs signed dividends/actions vs commissions, spread, impact, and actual ACT/365 borrow.
- Short-side contribution per **dollar-year of actual short exposure** when that denominator is observed; report both dollar loss and exposure-normalized descriptive quantity. Exclude unsupported lot-level or forecast-bin attribution claims.
- Original B versus C account outcomes only as **funded total-path comparisons**; C's unverified local locked-stop counter must be suppressed for causal interpretations.

### 4.2 Second pass: targeted source-backed short-entry event study

For the **ten predefined candidate algorithm/cadence configurations** use their **archived B accounts** for the primary short diagnosis; C accounts can be shown as a secondary separately identified set. Extract physical **flat→short stop episodes** from authentic saved event/order/position traces **if they exist at the required grain**. If they do not, run a bounded, deterministic replay of *only these already executed accounts*, with identical original parameters and original data, to emit narrowly scoped short-entry/exit references. Require exact order digest and financial/NAV parity against the saved original before trusting new traces; otherwise `SHORT_TRACE_HOLD` and **no invented episode evidence**. Do not replay 216 or 648 accounts merely for diagnostics.

For each eligible short episode, store: native algorithm and sign; security, lawfully observed signal/entry clock and actual entry fill; valid stop-episode identity and size; current received 6/24-hour features, ATR, S2-C magnitude and legal relative rank if available; entry reference and mark basis; event type that ended it (`STOP`, `MANDATORY_RISK`, etc.); original current/favorable/locked-stop path observable at the corresponding legal hourly checks, if genuinely reconstructible; actual stop order and delayed/partial exit/fill; price P&L, signed action and allocated episode costs **only if attributable from actual event grain**, otherwise mark per-episode net unavailable. Maintain full share/corporate-action consistency for signal and raw accounting units.

**Ex-post horizon diagnostics, not trade rules.** For each actually executed short entry at session `d`, for `h in {1, 5, 10, 20}` completed XNYS sessions strictly *after* the entry session, retrieve the genuine adjusted/split-consistent subsequent completed session close `P[d+h]` **only if its calendar date is no later than 2024-12-31**. Compute

\[
R^{\mathrm{short}}_{i,h}=-\log\!\left(\frac{P_{i,d+h}}{P_{i,\mathrm{entry}}}\right),\qquad
R^{\mathrm{short}}_{i,\mathrm{exit}}=-\log\!\left(\frac{P_{i,\mathrm{exit}}}{P_{i,\mathrm{entry}}}\right).
\]

The prices must share a consistent split-signal basis; actual realized financial P&L remains the archived raw-share ledger with separate actions and costs. For episodes with an executed exit, compute the observed **post-exit** signed movement from exit to the close after `h` *additional* sessions (same supported price basis). Do not relabel a future maximum favorable price as an executable exit, imply a guaranteed fill, or confuse stop updates with exchange-resting stops.

Store supporting counts and appropriately censored denominators for:

1. **Wrong-sign / insufficient signal:** `R_short[h] ≤ 0` at 1/5/10/20 sessions; conditional on entry signal, age, stock and calendar year.
2. **Potential premature exit:** executed short exit at signed-price loss *before ten sessions* but `R_short[10] > 0` at the fixed ex-post ten-session mark; additionally report post-exit 5/10/20-session continuation and intrahour check limitations. This pattern is suggestive, **not proof that a feasible wider-stop counterfactual would earn that gain**.
3. **Protective stop:** post-exit stock continues rising (negative future short return), indicating the exit may have prevented further price losses, without claiming an executable alternative path.
4. **Adverse/favorable excursions:** documented observed minute-close MAE/MFE from entry through actual exit, and **separately** through fixed 1/5/10/20-session diagnostic windows when history supports them; distinguish marks from actual fill prices and do not use future tick intraminute highs/lows as if known at stop decisions.
5. **Friction dominance:** exact physical aggregate short price P&L, signed cash actions, borrow, spread, impact, commission; per-episode allocated cost only if provably assigned; give contribution decomposition and entry-size distribution.
6. **Market/regime effect:** ex-post contemporaneous average return of the original 20-stock panel, pre-entry known 20-session market trend, and, where genuine historical pre-entry beta is estimated from a fixed predeclared 60-session window, a *descriptive* factor-residual signed outcome. No SPY/sector feed is required. Do not call an ex-post conditioned label a tradable entry signal.
7. **Stop mechanics:** fraction of eligible shorts with stop trigger, time in open inventory, legal mark-to-stop crossing and later actual fill, adverse gaps/partial fills, and hold/exit censoring. Do not use the previously disqualified hypothetical `C_MINUS_B_LOCKED_LEVEL_CHANGED` counter as verified evidence.

**No lookahead contamination:** Every horizon, excursion, post-exit trajectory and later market state is **diagnostic only**. The new live-rule variants in §5 may use only pre-entry, genuinely available return/volume/ATR/LSTM features. Retain 2024-right-censored observations as missing at each horizon, not zeros; do not read 2025 to score them. Report clustered-by-day and stock/year counts; overlapping episodes are **not independent tests**. Avoid new fitted predictive models and large bootstrap/permutation sweeps.

### 4.3 Parallel long-entry, long-exit and sizing diagnostics — no new trading results

Use the **same ten archived B accounts / limited exact-parity replays** as §4.2, recording true flat→long stop episodes without manufacturing unavailable per-lot P&L. For each stock/episode with legitimate observations through 2024:

- At actual long entry and actual exit, compute signed adjusted-price log returns \(R^L_{i,h}=\log(P_{i,d+h}/P_{i,entry})\), with **h = 1, 5, 10, 20 completed XNYS sessions**, and post-exit 5/10/20-session continuation. Label 2024 boundary censoring; *none* of these future prices may enter a trade decision.
- Categorize **wrong long direction** (nonpositive fixed-horizon signed return), **possible early long exit** (stop-out before a subsequent favorable fixed-horizon outcome, diagnostic only), **useful protective long exit** (price keeps falling after stop), and **late / insufficient protection** (large observed adverse excursion before lawful hourly stop and fill). Track legitimate minute-close MAE/MFE and precise source/receipt/fill timestamps. Do not claim that a future profitable mark would have been an executable trade.
- Compare account-linked long **price P&L**, signed cash actions, commissions, concession, impact, and *actual physical* costs by year, ticker, signal family and entry-strength bucket. Only report per-episode net where the original event grain makes cost attribution defensible. Show whether the long side's apparent profitability is dominated by TSLA/AMD, favorable general market state, or a few annual outliers.
- Audit **actual position sizing and allocation**: the distribution of original \(q=\operatorname{clip}(b/\max(\widehat m,m_{floor}),.5,1.5)\), especially 0.5 and 1.5 clipping frequency by year/stock/slot; actual long gross, target-vs-held notional, 10% name / 30% sector / 85% long / 100% gross cap binding, available-cash and collateral vetoes, rounded shares, 20% + $1,000 ordinary resize suppression, 35-bp round-trip cost screen, turnover per gross dollar-year and opportunity abstentions. Causal current forecast-context gross is **not** exact remaining 240-minute allocation-binding gross.
- From the **previously executed** EQUAL / ROLLING / EWMA / S2-C account tables, distinguish **different actual gross exposure and turnover** from distributional risk weighting. Do not synthesize matched-gross NAV, zero-short returns, or an unrun strategy simply by multiplying recorded profits. Do not change original \(b\), floors, LSTM weights, clock slots or clip thresholds based on these diagnostics.
- Provide aligned **long/short side exposure-normalized descriptions** and independent-account total returns separately. An accounting long-side net attribution is not a funded long-only backtest.

Use **fixed** diagnostics and the ten-source roster above; *do not* let a visually striking 2023/2024 outcome introduce an eleventh algorithm, a new horizon, or a third proposed stop coefficient. G1 summaries can justify the **already predeclared** variants below but cannot create additional ones. Preserve all negatives, censoring and source abstentions.

**G1 output:** `SHORT_SIDE_DIAGNOSTICS.md`, `LONG_SIDE_DIAGNOSTICS.md`, `SIZING_AND_ENTRY_EXIT_DIAGNOSTICS.md`, compact source-backed `SHORT_EPISODE_EVENT_STUDY.parquet` / `LONG_EPISODE_EVENT_STUDY.parquet` (or equivalent), `EPISODE_TRACE_PARITY.json`, `SHORT_FAILURE_CLASSIFICATION.csv`, `LONG_FAILURE_CLASSIFICATION.csv`, and explicit support/missingness tables. If granularity prevents a result, mark `UNOBSERVABLE_AT_SAVED_GRAIN` and do not fake it.

## 5. Gate G2 — Bounded optimization across **all five** material design dimensions

### 5.1 What is allowed, and what is not

**Five one-change-at-a-time interventions** cover **short entry (H1), short exit (H2), long entry (L1), long exit (L2), and long notional sizing (S1)**. Add **one predetermined integrated policy J1** to see whether coherent changes interact. These six alternatives are registered **before seeing any newly funded variant P&L**. There is **no factorial 2^5 grid**, no per-algorithm parameter fitting, and no subsequent adjustment of a proposed constant after inspecting outcomes. Report all hypotheses whether they help or hurt. Retain all inherited v0.2 rules unless a variant explicitly says otherwise.

Common inherited contracts: 14 prior completed full-session ATR; six/24 completed-hour momentum with 60/40 weights; B default long `k_L=2.50+0.40*tanh(M)` and short `k_S=1.80+0.25*tanh(M)`; C original `F=1+0.15*R*tanh(M)` applied to the uncapped side-specific dollar distance; original profit lock, stop percentage caps, continuous one-way stop, exact hourly event order, long/short funding, 10:35 selection, daily 10:35 discretionary sizing, same 20% and >$1,000 resize band, same estimated 35-bp round-trip cost/size screen and original physical retail costs/borrow. No fixed maximum holding period. **Every tested account uses the frozen original S2-C risk multiplier.** Neither B nor C is a no-neural sizing arm.

**Only one cadence per ten native algorithms**, fixed in §3; no more lookbacks, entry times, volatility estimators, direction-score thresholds, gross targets, short-sale prohibitions, commission changes, model fits, S2-C coefficient changes, or 2025/2026 observations. A new entry filter acts **after** native sign/eligibility; it never changes or reverse-engineers the native trading signal. If a variant is inapplicable or indistinguishable for an ID, retain the funded row and report `INAPPLICABLE`/`SAME_RULE`, never substitute an unrelated variant.

### 5.2 H1 — `SHORT_REL6_ENTRY_CONFIRM`

At a lawful **10:35** scheduled selection after the source-native short gate passes, calculate only genuinely completed and received full-hour prices:

\[
r^{(6)}_{i,t}=\log(P^h_{i,t}/P^h_{i,t-6}),\quad
\Delta^{rel6}_{i,t}=r^{(6)}_{i,t}-\operatorname{median}_{j\ne i,\ j\ eligible}r^{(6)}_{j,t}.
\]

For a **new short episode only**, require `Δ_rel6 < 0` and **at least ten valid peer returns** excluding i. Otherwise record `SHORT_CONFIRM_FAIL` or `SHORT_CONFIRM_SOURCE_MISSING`; no backfilling missing peers. An existing short remains subject to its original stop and mandatory risk, even when current momentum would fail new-entry confirmation. This is a *veto*, not a new directional predictor, and can reject valid reversal shorts; report that tradeoff. Short ATR multiplier remains **1.80**, long rules remain unchanged. Keep existing pair-entry integrity if any pair is ever included.

### 5.3 H2 — `SHORT_STOP_ONE_DIRECTION`, a single diagnostic-locked hypothesis

**Before opening any new H2/J1 funded performance**, using **only G1 archived B short episode diagnostics**, define eligible losing-price, stop-closed short episodes with physical duration <10 completed XNYS sessions and valid h=10 **post-entry** diagnostic price before 2025. Let `n` be this count and `p` the fraction with `R_short[10]>0`.

- If **n ≥ 50 and p ≥ 0.50**, test exactly **one wider short distance**: `k_S=2.20+0.25*tanh(M)`.
- Otherwise, including inadequate evidence, test exactly **one tighter short distance**: `k_S=1.55+0.25*tanh(M)`; if inadequate evidence drives the choice, flag it explicitly.

Write `SHORT_H2_DIRECTION_LOCK.json` with the actual denominators/censoring and selection time **before** funding any new account. This is transparent within-development hypothesis choice, **not validation**. **Never test both 2.20 and 1.55**, choose them per algorithm, change the ±0.25 momentum term, or pick whichever earns more new P&L. All original short percentage clipping, one-way stop, real gaps/borrow and financial-risk overrides remain.

### 5.4 L1 — `LONG_REL6_ENTRY_CONFIRM`, source-family-appropriate long admission

Test one **causal, relative-six-hour** long confirmation, not a universal transform of all native signal meanings:

\[
\Delta^{rel6}_{i,t}=r^{(6)}_{i,t}-\operatorname{median}_{j\ne i,\ j\ eligible}r^{(6)}_{j,t}.
\]

For the **preclassified continuation / breakout long** IDs only:

`BN-D04`, `MICRO-CROSS-60`, `BN-M05`, `M06`, `M04`, `M05`, `R07`, `R03`,

require **Δ_rel6 > 0** using **≥10** genuine already-received peers for every *new native long*; otherwise abstain `LONG_CONFIRM_FAIL` / `LONG_CONFIRM_SOURCE_MISSING`. The native trigger/volume/price-range criteria must **still pass**, so this can only veto, never create a buy or reverse a short. For `BN-D05` (overnight/intraday divergence) and `LULL-M04` (opening-gap digestion/reversal), the additional trend confirmation is **NOT_APPLICABLE** because it could redefine the signed mechanism; preserve their existing native long entries and mark that distinction. No post-entry future return, today's future close or selected favorable clock is allowed. Existing longs and their protection continue independently of the new-entry check. Short rules and size/exit parameters remain unchanged.

This fixed applicability map is a scientific assumption—not a response to which L1 accounts happen to profit. Do not add other long-gating variants for slow trend versus micro classes after seeing economic outcomes.

### 5.5 L2 — `LONG_STOP_WIDER_SINGLE`, one long exit alternative

To test allowing favorable long trends more room to run, replace **only** the B long ATR coefficient:

\[
k^L_{L2}=\mathbf{2.85}+0.40\tanh(M),
\qquad \widetilde D^L_{L2}=\ell\,k^L_{L2}\,ATR_{14}.
\]

Compare to original **2.50**. C (when selected) still multiplies this **uncapped** distance by the **unchanged** `F=1+0.15*R*tanh(M)` and then applies the **same original** long distance cap `[2.5%, 20%]` of favorable peak mark. The actual long protective level remains monotone: *never decrease* the already locked stop after any update, partial resize, split or higher ATR. Shorts, profit-lock coefficient, ATR window and momentum lookbacks are unchanged. A wider threshold may increase drawdown and may **not** improve realized fills after gaps; verify empirically rather than claim guaranteed protection. **Do not try a tighter long stop or multiple ATR coefficients in this round.**

### 5.6 S1 — `LONG_BASE_NOTIONAL_7P5`, one conservative long allocation alternative

This is a **long-side capital-allocation experiment**, motivated by previously low actual gross utilization. Keep **the original frozen S2-C q, b, floor, clipping, and daily forecast availability**. Change only the *tentative absolute target for existing and newly opened longs*:

\[
q_{i,t}=\operatorname{clip}\left(\frac{b_{i,s}}{\max(\widehat m_{i,t},m_{floor,i,s})},0.5,1.5\right),
\]
\[
N^{*,S1}_{i,t}=NAV_t\,\min\bigl(0.10,\;\mathbf{0.075}\,q_{i,t}\bigr)\quad (\text{long}),
\]
\[
N^{*,S1}_{i,t}=NAV_t\,\min(0.10,0.06q_{i,t})\quad (\text{short; unchanged}).
\]

Original long rule was `0.06*q`. Thus this is **+25% to the unconstrained long base amount**, *not* a 25% guaranteed increase in actual exposure or profit. All cap/cash/sector/borrow checks, whole-share physical execution, minimum new-ticket, cost screen, 20% + $1,000 ordinary resize gate, no automatic gross target, and add-on near-stop prudence check stay unchanged. No instant rescaling of old inventory without a legal daily review and cost-justifying actual order. Do **not** reset or loosen the long stop when buying extra shares. A higher target can simply make a cap/cash constraint bind; log `requested → capacity-eligible → funded` amounts.

S1 **does not modify the relative q weights or prove the LSTM forecasts better risk**; higher dollar net can arise from increased long exposure and equity-market drift. Compare **risk, drawdown, actual gross/net, costs per gross dollar-year, and concentration**, not only funded P&L. No other long-budget coefficients, clip bounds, resize-band variants or gross-matched baseline reruns are allowed.

### 5.7 J1 — `PREDECLARED_INTEGRATED`, one combination without result-driven assembly

**Before any new intervention P&L is inspected**, define exactly this one coherent combined variant for every native ID:

- H1 short relative-six-hour entry confirmation;
- H2 short trailing stop, using the **single global locked multiplier** from §5.3;
- L1 long confirmation only for the eight predeclared continuation/breakout IDs (no gate for `BN-D05` / `LULL-M04`);
- L2 long ATR coefficient **2.85**;
- S1 long tentative base allocation **7.5% NAV × original S2-C q**, subject to original caps.

**No independently optimized per-algorithm mixture**. Specifically, do **not** choose H1 for one ID, H2 for another, L1 only on historically winning tickers, or a custom long budget because the individual arms looked favorable. The integrated intervention is **registered from source/mechanism hypotheses**, not mechanically assembled from whichever single-axis portfolios won in this run. It may perform worse than its parts: preserve that outcome. If H2 source support is inadequate and the branch is precautionarily tighter, J1 still uses the formally locked 1.55 and records the limitation. B and C each have their own fully funded J1 account. Pair-integrity requirements remain if a future scoped algorithm uses pairs.

### 5.8 Computational matrix and what each comparison means

| Arm | B and C exits at one preselected cadence per ID | New funded books (max) | Changes |
|---|---|---:|---|
| `BASE` | Original already archived original S2-C-sized books | **0** (20 reused) | none |
| `H1` | one B and one C | 20 | short entry |
| `H2` | one B and one C | 20 | short exit |
| `L1` | one B and one C | 20 | long entry (applicable IDs) |
| `L2` | one B and one C | 20 | long exit |
| `S1` | one B and one C | 20 | long target sizing |
| `J1` | one B and one C | 20 | fixed integrated change |
| **Total** | 10 native IDs × 2 exit methods × 6 new arms | **120 new**; **20 original** | **No factorial grid** |

The 20 original books and up to 120 genuinely funded new accounts each maintain **independent** $100,000 continuous cash, positions, borrow and stop state across 2021–2024. A lower share count, zero trades, source absence, limited exit overlap, unchanged outcome from an inapplicable L1 gate, or failed intervention is reported rather than deleted. Other archived EQUAL/ROLLING/EWMA books remain context, not additional arms. **Do not recalculate prior stored S2-C results, synthesize gross-matched outcomes, use unrealized future stop alternatives, or compare raw long/short ledger allocations as if they were separately funded accounts.**

### 5.9 Explicit anti-overfitting lock

Before computing **any new H1/H2/L1/L2/S1/J1 account P&L** write the complete `PRE_DEVELOPMENT_CONTRACT.json` and `VARIANT_LOCK.json` with: exact formulas/constants/applicability, which features must be known at 10:35, the H2 original short-diagnostic branch and its causally audited population, roster and cadences, technical parity tests, **the decision rule below**, all candidate-arm identities, and a SHA-256 digest. No redesign after viewing new profits, no parameter grids, no annual regime-specific multipliers, no ticker-specific breakpoints, and no second optimization iteration. All 2021–2024 data remain **reused development**; temporal splits below are stability diagnostics only and cannot be relabeled untouched validation.

**Candidate promotion is deliberately conservative:** start from the original `BASE` for each native ID, select B or C only according to the below predeclared materiality rule, and promote a changed configuration **only** if its funded total net improves by **≥$750**, its full-calendar annualized Sharpe improves by **≥0.05**, its absolute maximum drawdown worsens by **≤0.75 percentage points**, **at least two of four calendar-year net P&L changes versus the same BASE exit method are nonnegative**, and it satisfies identical source/finance and meaningful long/short participation checks. These thresholds are **fixed engineering materiality assumptions**, not sampling-theoretic significance or economically optimal levels. Any risk/cost deterioration or one-ticker dominance must be visible even if these thresholds pass. When no changed variant qualifies, retain BASE; **doing nothing is an acceptable optimization decision**. Do not loosen materiality post hoc.

To limit best-of-six effects, compare variants **hierarchically**, not as a sweep: (i) `BASE` vs the single predeclared `J1` as the **primary complete-system hypothesis**; (ii) H1/H2/L1/L2/S1 single-axis accounts diagnose the causes of any difference; (iii) a simpler single-axis arm may replace J1 only if **it independently passes all materiality conditions**, produces strictly greater full-period Sharpe than J1, and yields a meaningfully lower-complexity policy. If both J1 and any simpler arm qualify, prefer the **fewest changed mechanisms**, then lower drawdown, then higher Sharpe, then net P&L, then fixed arm name. If several single-axis arms pass, do not stack them into a new hybrid or invent a seventh funded arm. If BASE already compares B and C, retain the original higher-SHARPE exit only where net is nonnegative and DD difference ≤0.75pp; otherwise prefer B for parsimony; never infer C's neural influence from the unverified local locked-stop counter. Complete selection priority is specified in §7 and must be reproduced machine-readably.

**Do not use the above promotion thresholds to suppress the results of failing or low-evidence books.** Record all arms, years, gross/net exposure, short participation and source/status denominators. Separately show 2021–2022 vs 2023–2024 funded results as a **retrospective temporal stability check**, not a genuinely unexamined cross-validation split. A price result that comes from growing long exposure is an exposure effect until tested otherwise; do not label it incremental LSTM skill.

## 6. Gate G3 — Code, financial, and causal tests before new economics

Run the inherited verified tests plus **narrow new deterministic fixtures**, including:

- H1 and L1 relative-six-hour peer exclusion, ≥10 valid peer support, sign inequality, source maturity at 10:35, missing full-hour bars, DST/early-close and genuine native trigger order. **No same-bar use of future current-day prices.** For `BN-D05`/`LULL-M04` L1 is explicitly `NOT_APPLICABLE`, not secretly applied.
- Original native long/short signs, sparse/event candidate limits, volume and price-channel confirmations unchanged. New filters only veto; never manufacture candidate direction or add stock selection events.
- H2 locking criterion as a deterministic read-only function of archived B short-entry records, branch hash/time preceding any new funded economics; **no** reading new H2 or J1 P&L to choose direction.
- L2 original-vs-2.85 ATR coefficient and C's unchanged 0.15 relative-magnitude interaction, original `[2.5%,20%]` long / `[2%,15%]` short relative distance caps, split/share price basis and monotone locked-stop behavior under gaps, source dropout, incremental watermark, partial fills and corporate actions.
- S1 initial entry, daily 10:35 increasing/reducing an existing long, whole-share/cash/sector/name/gross limitations, confirmed near-existing-stop add-on guard, original strict 20%-and-$1,000 anti-churn gate, original 35bp ticket screen, original S2-C q parity, and **no reset/loosening** of a live long stop. Short sizing must remain unchanged.
- J1 both-side confirmation with both-side ATR changes and long sizing, correct event/order priority, `EXIT_PENDING` retry, existing survivors through selection dates and zero opposite-side fill. Separate independent funded accounts for BASE/H1/H2/L1/L2/S1/J1; no shared cash or state.
- Short collateral/cash restrictions, hard per-name/sector/gross/net exposure limits, absence of guaranteed stop fills, halts/missing bars, 25%-EOD breaker, once-only external physical commissions, spread/impact/borrow and signed cash-action treatment.
- At least one source-backed small replay with overnight long **and** short, partial entry/exit, dividend/split/spinoff and a year boundary; unchanged original archived BASE order digest and exact daily financial parity. Resume-versus-uninterrupted account state must agree.
- The complete 10×2×6 new-lane roster and SHA256 variant-lock proof must be frozen **before economic results**. A small source-backed pilot should measure resources; use shared feature arrays and event stream, not independent repeated raw market reads.

**G3 PASS:** new outputs are executable, causally timed and cash/price/action/cost reconciled to the inherited tolerances, and no old hashes/mtime changed. If not, hold affected new economics with a bounded cause/repair trace; do not soften gates to make profit.

## 7. Gate G4 — Conservative strategy selection and exactly five frozen native finalists

Use **only 2021–2024 reused development** economics. For all ten native IDs, both B/C exits and all original/new arms, report original full-period and **every-year** profit/loss, full-calendar Sharpe/Sortino, DD/ES95, realized/unrealized open-end inventory, RTH long/short/gross/net exposure, funded transaction/borrow costs, turnover per gross dollar-year, entry/veto/resize/stop event counts, source readiness, and top stock/year profit concentration. Preserve losers, unused capital and `LOW_EVIDENCE` warnings, with no removing zero-exposure sessions. Separate native-S2C direction from model-based q and C exits.

**Predeclared finalist selection; do not change after opening new funded results:**

1. **Financial/source admissibility:** one source-causal 10:35 native signal and valid independently funded account; reconciled NAV/cash/actions/costs; full documented cash/borrow/cap and stop source rules. An individually held algorithm remains held, not replaced after favorable later results.
2. **One representative policy per native ID:** start from its original BASE account. Apply §5.9 materiality thresholds and hierarchy exactly. The joint `J1` is the **predeclared full-system challenge**; one-axis accounts also serve as *diagnostic ablations*. Accept only the **one** permissible simple or joint change that wins under the locked hierarchy; otherwise keep BASE. Never mix components of different winning arms or run a newly chosen cross-product. Choose B vs C using the locked parsimony rule. Store the chosen policy/config and all rejected alternatives in `VARIANT_PROMOTION_AUDIT.csv`.
3. **Rank native representatives:** prioritise **positive full-funded net**, then non-`LOW_EVIDENCE` and less year/ticker concentration, then greater full-calendar Sharpe together with acceptable DD and ES95, then broader annual stability, adequate actual **both-side trading opportunities**, and less turnover/cost per gross dollar-year. No need to defeat EQUAL/rolling/EWMA in the course-project primary result; report prior baselines with their known source/gross mismatches for context. Do not claim any statistical significance or LSTM differential skill from this search.
4. **Choose five distinct native IDs, not five variations of the same signal**, with at most two from effectively the same mechanism unless distinctness is source-verified. Shorts must remain an actual permitted part of the frozen algorithm, with real historical short admission/attempt evidence. If a final candidate effectively never opens shorts, flag it and prefer an otherwise comparable meaningfully two-sided candidate; do not force trades or fabricate an artificially profitable short-only account. `FIVE_FREEZE_BLOCKED` if fewer than five justified source-valid identities remain; no added family search.
5. **If all available options are loss-making**, one may still freeze five research finalists but must label the negative outcomes; do not label the course project profitable by construction. Account for the **number of old and new research comparisons** and 20-survivor/date reuse in all evidence language.
6. Freeze one exact fully implementable configuration per selected ID: native source and code/config hashes, fixed cadence, B/C method, **base/H1/H2 short entry/exit**, **base/L1 long entry**, **base/L2 long ATR**, **base/S1 long target allocation**, any J1 fixed integrated changes, q/b/floor/clip, legal issue/receipt timing, every threshold, price basis, stop state and pending-order semantics, costs, borrow, portfolio caps and action constraints. Capture SHA256 and tests/deterministic run replay. Do not use words such as "best" or "optimized" to imply parameter optimality or independently validated out-of-sample gains.

**Machine-readable ranking audit:** include the source/finance validity and materiality booleans, **all** alternatives with their exact outcomes, number of full funded accounts, positive-calendar-year and source/short support counts, top-contributor shares, promotion decisions, qualitative diversity constraints, and deterministic tie-break (fewer modifications; then smaller max DD; then higher Sharpe; then higher funded net; then native ID ascending). If a practical judgment is unavoidable, record the exact reasoning and retain the unchosen alternatives transparently; no silent favorable rule overrides.

**Temporal and exposure stability diagnostics:** show the 2021–2022 and 2023–2024 partial results; no one can call 2023–24 fresh/untouched after repeated earlier experiments. For S1 and J1 distinguish increased long allocation from a return-improving LSTM forecasting mechanism: actual exposure and portfolio paths are endogenous, and adjusting a prior account's P&L by gross exposure is **not** a funded matched-exposure experiment. Existing EQUAL/ROLLING/EWMA comparisons retain the original tiny 2024 source mismatch caveat and may **not** be relabeled source-identical.

**Academic/CV interpretation:** primary is a mathematically specified, LSTM-informed, actual funded-simulation long/short algorithm; incremental LSTM versus classical sizing is secondary. Preserve original unsigned 240-scheduled-minute endpoint target semantics and do not call it a directional predictor, continuous path drawdown predictor, or multiweek variance estimator.

## 8. Required output files (all new, in one small versioned run folder)

1. `PRE_DEVELOPMENT_CONTRACT.json`, `VARIANT_LOCK.json` — hashes, ten IDs/cadences, fixed event-study horizons and cutoffs, **all six** variant formulas and applicability map, H2 original-short-diagnostic branch, selection materiality rules, source/maturity/price bases, cost/cap assumptions, artifact budget; evidence that lock precedes new funded outcomes.
2. `SOURCE_AND_RECEIPT_AUDIT.md` — provenance, prior G0 authorized amendment, source availability, all 216+648 saved account controls, 2025/2026 no-access proof and immutability digests.
3. `SHORT_SIDE_DIAGNOSTICS.md`, `LONG_SIDE_DIAGNOSTICS.md`, `SIZING_AND_ENTRY_EXIT_DIAGNOSTICS.md`, `SHORT_FAILURE_CLASSIFICATION.csv`, `LONG_FAILURE_CLASSIFICATION.csv` — price-vs-cost, actual exits, timing, pre-entry state, 1/5/10/20-session *diagnostic-only* outcomes, market-context and q/cap/turnover evidence with censored denominators.
4. `SHORT_EPISODE_EVENT_STUDY.parquet`, `LONG_EPISODE_EVENT_STUDY.parquet` — **bounded** source-backed snapshots; no raw-market replication, extrapolated price, or falsely allocated per-episode net.
5. `EPISODE_TRACE_PARITY.json`, `SHORT_H2_DIRECTION_LOCK.json`, `G3_TEST_AND_RESTART_PARITY.json` — authentic prior replay parity, stopped/partial position fixtures, single locked H2 choice and source-time validation.
6. `NEW_VARIANT_ACCOUNT_SCORES.csv`, `NEW_VARIANT_ANNUAL.csv`, compressed minimal `DAILY_NAV.parquet`, `VARIANT_ENTRY_EXIT_COUNTS.csv`, `SIDE_COSTS_AND_EXPOSURE.csv`, `FINANCIAL_RECONCILIATION.json` — **all 120 intended rows**, including any technical HOLD / inapplicable/same-rule statuses and all genuine funded outcomes; no negative performance omission.
7. `VARIANT_PROMOTION_AUDIT.csv`, `FINAL_FIVE_SELECTION_AUDIT.md` — original BASE and all six new arms, predeclared hierarchy/materiality, grouped 2021–22 and 2023–24 stability, mechanistic interpretation, all rejected variants, why each of five was chosen and counts/flags.
8. `FINAL_FIVE_FREEZE.json`, `FINAL_FIVE_REPLICATION_SPEC.md` — **exactly five** canonical, code-hashed, calendar-specific, reproducible long/short finalist contracts including long entry/exit/sizing and short entry/exit. If blocked, issue `FINAL_FIVE_FREEZE_BLOCKED.json` instead of fake complete.
9. `PROMPT2_PREREQUISITES.md` — sourced proposal for causally valid 2025 and later 2026 forecast production, training/calibration chronology without test leakage, data/history/receipt requirements; **do not access future observations or perform future inference in Prompt 1**.
10. `RUN_COMMANDS.md`, `HANDOFF_QA.json`, `EXECUTIVE_SUMMARY.md` — exact reproducible steps, source hashes, prior preservation, actual test count, time/RSS/derived scratch, per-arm funded count, new generated storage and block reasons.

Keep only the exact-grain source-linked rows necessary to recompute account financial bridges and prospective decision support. Use prior account references rather than copying already saved daily NAV or model forecasts. No per-minute × account matrix, new quote corpus, full raw-price copies, PDF, dashboard or neural model outputs. Keep detailed **precision-preserving** financial evidence even if preferred ~30 MB target is exceeded; hard **100 MB** new persistent and **350 MB** concurrent scratch budgets remain. If hard caps are at risk, batch and reuse shares of source preparation, compress only losslessly, or stop with resource diagnosis rather than discard losses or money-accounting proof.

## 9. Gate G5 — Final audit and human handoff (STOP here)

- Recompute NAV/net price/action/commission/spread/impact/borrow bridges, actual share/collateral/corporate-action invariants, original source/candidate selection parity, annual chain and end-2024 positions/censoring; verify actual tested accounts vs intended counts. Report independently which code/tests were run, inherited full-project editor errors versus new errors, and exact sources not verified.
- Confirm previous 216+648 account and source artifacts remain byte-for-byte immutable. For any replay, compare original archived orders/account-days before using newly generated diagnostic fields. No fabricated future price, filled order, NBBO, short locate, pre-2025 window or independent Stage 6 audit.
- Confirm B/C distinction and S2-C semantics. **Do not use unverified local hypothetical locked-stop counters as a causal identification of LSTM effects.** Method C's neural relative-risk interaction can modify the exit, but no standalone source-backed claim of unique incremental LSTM skill follows from selecting a winner on 2021–2024.
- Report complete final development findings, including unsuccessful **long-side entry/exit/sizing** and short-side interventions, any inapplicable hypotheses, all finalist weaknesses and exact repeated-inspection/multiple-selection caveats. If the final five have weak short evidence or no genuine benefit from extra complexity, say so.
- **STOP after producing the five frozen contracts and required QA. Do not launch 2025 testing, do not inspect 2025/2026 outcomes, and do not automatically initiate Prompt 2.** The owner must explicitly authorize the second independent-data prompt.

**Success criterion for Prompt 1:** source-valid diagnoses of **both long and short** entry/exit failures, long sizing/capital use and cost constraints; at most **120 new** fully funded bounded development accounts; a complete single-factor and integrated comparison with no parameter grid; and five distinctly named **frozen long/short S2-C strategy configurations** with honest in-sample selection caveats and reproducible contracts. **Not** a claim of proven new alpha, LSTM dominance over all baselines, or a deployment-ready system.
