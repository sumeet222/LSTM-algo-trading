# CODEX ADD-ON EXECUTION PROMPT — HF20 R3 Frozen Five: LSTM Sizing vs Classical Controls, 2025–March 2026

**Protocol:** `HF20-R3-COURSE-DIAGNOSTICS-BASELINES-v1.0`  
**Date:** 2026-11-25  
**Execution location:** ROOT of the existing HF20 repository  
**Authorization:** Run this *additional diagnostic control comparison* end-to-end, reusing the exact existing R3 repaired-data store, trading engine and final-five freeze. This is **not another strategy search or optimization**. Do not tune any arm after viewing its outcomes. **All deliverables MUST be placed inside the same existing final-course diagnostics folder**; do not create a competing top-level results project.

## 0. Immediate objective and folder contract

We have already frozen five LSTM-S2-C-sized long/short trading policies, evaluated on repaired R3 data. We now need to determine whether **the frozen LSTM magnitude-based position sizing improves funded trading outcomes relative to EQUAL, ROLLING_RISK and EWMA_RISK sizing** when **the directional strategy, timing, exit, source eligibility, fills, costs and funding rules are unchanged**. The primary period is **2025-01-02 through 2026-03-31**. Include both:

1. **Continuous later account:** $100,000 start on 2025-01-02; maintain physical inventory, short borrowing, cash and collateral through 2025-12-31 and 2026-03-31, with no January 2026 reset. Report 2025, Q1 2026 *carried*, and the single continuous 15-month period.
2. **Independent Q1 fresh-start control:** $100,000 and empty inventory on 2026-01-02; evaluate through 2026-03-31. Keep separate from carried Q1; do not append or add this result to 15-month returns.

**Existing diagnostics destination** (find and verify actual successful directory and its manifest):

`runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0/`

Under that SAME directory, create the append-only add-on:

`extensions/lstm_vs_sizing_baselines_2025_2026_v1_0/`

If the existing diagnostics manifest proves a slightly different actual folder spelling, use its true path **rather than creating a second final-course folder**. Update the parent `README_START_HERE.md` and its output index with a short relative link to this extension only **if these updates preserve older content**. Do not overwrite any original plots/reports, and do not put new artifacts outside the existing diagnostics folder except minimal additive, reusable engine/CLI code (if unavoidable and justified). Record every new code path in the extension manifest. No Git commit/push.

**Note on scope:** These are new *counterfactual sizing-control funded accounts* for evaluation, **not new trade signals, candidate strategies or hyperparameter optimization**. They may be computed because the rules were already independently defined and frozen in the original historical sizing-baseline study. No deep 1/5/10/20-session entry/exit failure event study is requested for these control arms. Focus on full ordinary finance, risk and sizing diagnostics.

## 1. Authority, exact policies, and integrity gate (G0)

Before economic output, read and SHA256:

- Existing final-course diagnostics master prompt `HF20_R3_Frozen_Five_Final_Course_Diagnostics_Master_Codex_Prompt_v1.0_2026-11-25.md` and completed folder manifest/results.
- Successful R3 36→10→120→5 reselection: its **actual** `NEW_FIVE_FREEZE.json`, `NEW_FIVE_FREEZE_SHA256.txt` (if present), `NEW_FIVE_REPLICATION_SPEC.md`, funded daily NAV, order/fill, corporate-action, cost, side and coverage ledgers, QA receipts and `REPRODUCE.md`. Find actual verified run folder, rather than guessing a path.
- `HF20_Hybrid_36_Algorithms_Three_Sizing_Baselines_BC_Codex_Prompt_v1.0_2026-11-13.md` (original baseline experiment), `HF20_Hybrid_Trading_Methodology_and_Frozen_Parameters_v0.2_2026-11-12.md`, `HF20_Track2_Twenty_LongShort_Strategy_Design_60pct_Lull_Focused_v3_2026-11-11.md` §7, and original successful 648 classical-control run receipts/code/artifacts. The *executed source-backed baseline implementation* takes precedence over a brief synopsis in this prompt.
- The authoritative R3 repair contract/source hierarchy, actual R3 view identity/hashes, original frozen S2-C forecasts, `b`/floors/eligibility, original 240-minute risk history derivatives, provider receipt assumptions, XNYS session clock, corporate actions and execution engine.

**ONLY these five policies (all use B exits, including unchanged intervention-specific modifications):**

| Frozen final account ID | Native + schedule + exit + intervention |
|---|---|
| `R07_W2-B_J1` | R07 / W2 / B / J1 |
| `BN-D04_W2-B_L2` | BN-D04 / W2 / B / L2 |
| `M05_F4-B_J1` | M05 / F4 / B / J1 |
| `M06_F4-B_L2` | M06 / F4 / B / L2 |
| `BN-M02_F4-B_L2` | BN-M02 / F4 / B / L2 |

The earlier five-policy roster is **NOT** the target. All 5 have original frozen `S2C_RISK` accounts. Locate/reuse their **actual saved** 2025–26 continuous and Q1 fresh NAV/account records as the primary comparator; do not simulate and silently replace them with a nonmatching run. If a precise parity replay is needed, it must match saved order identities, fill and cash/NAV/cost/borrow results within source-approved tolerances and be audited before proceeding.

The target-size amount in the original plain BASE path is `NAV × min(0.10, 0.06 × q)`. **For S1/J1, retain the final frozen long-specific base-notional alteration and all H1/H2/L2 parts identically in EVERY sizing arm**: only the risk multiplier `q` is exchanged. Do NOT mistakenly revert J1's increased tentative long notional to 0.06. Read frozen executable code for precise coefficients, priority and rounding. Keep actual native 10:35 trade directions, cadence, 10:35 daily resize, stop chronology, no mandatory time exit, R3 feature gating, peer confirmation, cap/risk/short/funding/corporate-action rules, adverse physical fills, costs, and receipt delays. **Method B exits are independent of LSTM relative-magnitude rank**; this provides a cleaner sizing-only comparison than original mixed B/C controls. Confirm this from executed code.

Stop with an explicit `HOLD_BASELINE_SOURCE` if genuine original baseline risk control definitions, matured historical risk observations, or correct frozen-policy integration cannot be recovered. Do not invent a proxy baseline merely to finish.

## 2. The sole intervention: replace the frozen sizing multiplier q

For each of the 5 frozen policies, run four independently funded accounts (`S2C_RISK` existing reference; THREE additional controls):

| Arm | q definition — retain original verified semantics |
|---|---|
| `S2C_RISK` | Original frozen S2-C 240-**scheduled-trading-minute** endpoint absolute-return magnitude prediction: `q = clip(b_{fold,stock,slot} / max(mhat, m_floor), 0.5, 1.5)`. Original C-A FT16/CLOCK/C3 forecast, issued/received at legal timestamp. No retraining, recalibration, reinference or target change. |
| `EQUAL` | `q=1` for each **otherwise common-admissible** review/stock. This is equal *target-notional risk scalar*, not a new long/short direction score or a forced 50/50 book. |
| `ROLLING_RISK` | Original source-verified past-only, stock/slot-matched 240-minute endpoint **absolute-return** rolling risk comparator: last **60 legally matured** relevant observations, at least **40 actually finite** with authentic corrected support/maturity rules, original median-based positive risk scale, original reference/floor/clip `[0.5,1.5]`. Use verified executed historic implementation and contract, not a newly designed moving volatility formula. |
| `EWMA_RISK` | Original source-verified **RMS EWMA** endpoint magnitude risk comparator with **decay λ=0.94**, executed historical support/initialization, positive reference/floor/clip `[0.5,1.5]`. Respect original 40-of-60 support when applicable. Do not replace with daily volatility or ATR. |

**Fixed historical constants versus causal online updating:** Frozen `b`, floors, reference scales, normalizers and any trained/fitted calibration must follow the original scheme; **do not estimate or refit them from 2025/Q1 trading profits or future realized labels**. Rolling/EWMA risk itself may update sequentially using only endpoint labels that have genuinely matured and been received *before each decision* during 2025–26, following the original proven code. Continue the legitimate pre-2025 risk histories across the Jan 2025 boundary; do not reset to empty or precompute a retrospective full-window 2025 value. Q1 fresh *account cash/inventory* resets; its **as-of feature/risk warmup histories** do NOT reset unless the original executed protocol explicitly requires it. Honor DST, early close, missing endpoints and archived 2-minute availability convention; do not claim independent provider-vintage proof.

**Fair common opportunities:** The source/native signal/entry-clock and frozen LSTM input-only forecast-admissibility frontier (including any missing q/price veto) must be common to all four arms **before their portfolio paths diverge**. An EQUAL or classical control must not be allowed to enter a ticker solely because it ignores a missing frozen-LSTM forecast. This matches the earlier 648-control methodology. For rolling/EWMA source gaps, use the original honest hold logic and report affected dates/opportunities. Distinguish:

1. `COMMON_S2C_ADMISSIBLE` all arms may consider same candidate;
2. `CONTROL_NOT_READY` rolling/EWMA insufficient legally matured observations;
3. `FOUR_WAY_COMMON_SUPPORT` stricter intersection of all four readiness masks;
4. funded account-specific differences due to prior holdings, NAV, risk caps, cash, borrow and order/sizing thresholds.

Do not manufacture identical fills/holdings once independently funded paths diverge. If a **strictly matched all-four source cohort** comparison is feasible without altering historical economic account paths, report it as a **supplementary descriptive source-cohort analysis**; do not present a post-hoc edited trade ledger or path-spliced NAV as an independently funded account. For an actual same-opportunity funded common-support sensitivity, use a separately named, clearly defined **predeclared one-off 20-book replay** only if justified and inexpensive; otherwise mark `NOT_RUN`, retain honest original-arm results and quantify mismatch. No ad-hoc alternatives.

## 3. Execute minimal exact funded comparisons (G1)

Use the existing engine and cached R3 price/source/forecast/risk tapes. Expected account population if no already valid baseline results exist:

- **5 × 3 = 15 NEW independent $100k baseline accounts** covering *continuous* Jan 2025–Mar 2026.
- **5 × 3 = 15 NEW independent $100k baseline accounts** covering *fresh-start* Jan–Mar 2026.
- **5 + 5 = 10 SAVED frozen S2-C reference accounts** for those populations, not new trading experiments.

If exact historical R3 baseline controls for these five policies already exist, **validate account identity and hashes and reuse rather than rerun**. No 216/648/120 reruns; no other strategies, no new 2021–2024 baseline backtest unless a source-integrity invariant requires a narrowly bounded old-control fixture. Development-period baseline data from 2021–2024 can be included as labeled reference **only when exact R3 new-final-five policies and source/control definitions match**; do not use old-R0 or old-five baselines as if they were repaired R3 controls. The objective is principally later 2025–2026 comparison.

**G1 checks:** original five S2-C account NAV/order/cost/coverage parity; first legal risk origin and finite history support; no future endpoint for rolling/EWMA; original q 0.5/1.5 clips; S1/J1 long notional preserved across arms; zero change in native directions and signal trigger before funding; exits unchanged except indirect altered position paths; physical debit/credit/claims/borrow/collateral bridge; min order cumulative commission, 5bps spread and 5bps impact per side, 2% ACT/365 borrow; submission/filled caps and actual marked exposure exceptions; separate physical account states and original $100k seed; terminal boundary and Q1 carry vs fresh. Where differences are inevitable from sizing, explain them rather than failing an equality test.

## 4. Standard quantitative comparison (G2) — comprehensive and presentation-ready

For each of **5 policies × 4 sizing arms** produce independent-account comparisons for:

- **2025**, **2026 Q1 carried**, **2025–2026 Q1 15-month continuous**, **2026 Q1 fresh** (separately) with no double counting.
- **Funded net P&L $**, starting/ending NAV, cumulative total return %, **CAGR** or mathematically appropriate **annualized return** (for short Q1 clearly indicate that a 3-month CAGR extrapolation is unstable and never substitute it for realized Q1 profit), annualized full-calendar Sharpe, Sortino, annualized volatility, downside volatility, max drawdown, Calmar (if defined), historical ES95 (with sample count), positive/negative months, worst day, and number of all calendar sessions including no-trade days.
- Equity curves (same $100k start) and drawdown/underwater curves; aggregate month-by-month/daily comparison. Show a separate *2026 fresh* chart and avoid making a false single 2025–26 curve from fresh quarters.
- **Long/short** actual allocated price/action P&L, commission/spread/impact/borrow, annual and Q1 side deltas, average/peak gross and net exposure, long/short gross, dollar-years of exposure, distinct stocks held, sector, max name and sector cap utilization, risk breaker/forced exits.
- Trade/episode counts by side (entry versus closure), turnover ($ and % NAV), annualized turnover, mean and median holding sessions, win rate %, number of resolved profitable/loss-making episodes, average winner, average loser, payoff ratio, profit factor, trade expectancy and distribution of net economic trade returns **only where genuinely attributable**. Clearly mark open-end right censoring, corporate-action effects and unavailable per-episode fee attribution. Do not label partial orders as independent trades.
- Actual **q distributions**, median/mean, proportion clipped at 0.5/1.5, average intended notional vs filled and held notional, number/fraction blocked by cost-aware resizing/ticket/capital constraints, missing-control holds, source-availability mismatch, number of physical fills, volume participation / delayed fill counts when source supports. **EQUAL q=1** by definition; exposure need not match other arms.
- **Source- and risk-matched contrasts**: for each policy compare `S2C_RISK` minus each control on net P&L, total return, annualized Sharpe, maxDD, ES95, average gross, turnover, cost drag, short drag and hold counts. Display wins across **5 policies**, but emphasize only 5 related policies, not statistically independent tests. Provide explicit **gross-exposure/volatility-normalized descriptive measures** (e.g. realized net P&L / observed gross-dollar-year, Sharpe or return per mean gross where numerically stable, and realized risk/ES). Do not imply these recover a true causal matched-gross comparison: sizing changes positions, stops, costs, capital constraints and timing.
- **Matched-calendar paired daily return differences** between S2-C and each control. Optional simple moving-block bootstrap / HAC uncertainty for mean paired difference, using account daily returns and predeclared block length (e.g. 10 exchange sessions), **if computationally cheap** and implemented honestly. Treat repeated strategies, overlapping positions and prior model/search reuse as dependence; call all inference exploratory, and give N and multiple-comparison caveats. Never optimize strategy/prompt based on p-values.
- Attribute, when source-backed, whether differences come from **trading frequency / source-eligibility, capital utilization, long/short exposures, holdings drift, round-trip friction, or q weighting**. Avoid pretending one causal component can be determined from aggregate totals alone.

**Absolute priority:** Compare **risk-adjusted performance fairly**. Do not declare “LSTM beats the baseline” because it has lower DD while it also uses materially less exposure; do not claim its forecast predicts directional sign. Distinguish equal q from equal realized gross exposure. If EWMA beats S2-C, show it fully. Report losses and non-trading R07 without hiding small N or sparse short side. Annualized Sharpe over Q1 must be flagged unstable; never convert dollar P&L of a 15-month book into an unlabelled annual return.

## 5. Charting and one-folder deliverables (G3)

Write ALL new diagnostic outputs under:

`<verified_existing_diagnostics_folder>/extensions/lstm_vs_sizing_baselines_2025_2026_v1_0/`

Required:

```text
README.md                                    # clear 1–3 page summary; precise yes/no to does LSTM sizing improve each account?
SOURCE_AND_POLICY_MANIFEST.csv               # exact old/new sources, SHA256, lineage, policy/frozen R3 and account status
BASELINE_REPRODUCTION_AND_QA.md              # exact commands, source readiness, parity and independent-finance checks
BASELINE_CONTROL_SPEC_AND_FAIRNESS.md        # mathematically precise q, freezes, support/clock/fairness caveats
ACCOUNT_PERIOD_SCORECARD.csv                 # 20 policy × arm continuous IDs + 20 corresponding fresh IDs, period breakdowns
BASELINE_VS_S2C_PAIRED_DELTAS.csv            # 5 × 3 comparator x period with risk, economics, sample sizes
ANNUAL_QUARTER_MONTHLY_RESULTS.csv           # careful year/Q1/quarter/month support
DAILY_NAV_ALL_ARMS.parquet                   # one daily marked NAV path per actual funded account, return, cash/cost/exposure if possible
LONG_SHORT_COST_ATTRIBUTION.csv              # sides and cost bridges by policy/arm/period
TRADE_EPISODE_DISTRIBUTIONS.csv              # observed win/loss, duration, censoring, profits if supported
SOURCE_READINESS_AND_Q_COVERAGE.csv          # source/control source states, q clip and first-rejection counts
SIZING_EXPOSURE_TURNOVER.csv                 # q, notional, gross, side, turnover, caps
METHODS_AND_LIMITATIONS.md                  # multiple selection, 20-stock survivor, as-of receipt assumptions, cost model
SLIDE_READY_FINDINGS.md                     # concise fair comparisons, headlines, counterexamples and chart captions
FIGURES_INDEX.csv                           # source CSV/Parquet for every figure, title/caption, exact account IDs
figures/
  01_equity_curves_continuous_by_strategy.png
  02_underwater_drawdowns_by_strategy.png
  03_net_return_sharpe_dd_comparison.png
  04_sizing_q_and_gross_exposure.png
  05_long_short_PnL_and_cost_drag.png
  06_monthly_relative_performance.png
  07_q1_fresh_equity_curves.png
  ...other compact legible PNG/SVG charts where helpful
code_or_commands/                           # self-contained incremental script/notebook/readme; reuse installed repo code
QA_RECEIPTS.json                            # exact checks, failures and confidence/coverage gates
OUTPUT_HASHES_SHA256.txt                     # all extension deliverables, excluding this checksum file
```

If any metric is unavailable from saved event grain, record `UNOBSERVABLE_AT_SAVED_GRAIN` with a count and reason; never fill missing values with zeros. If metrics or sources are not reproducible, use `HOLD_*` rather than fabricated output. Only include graphics and tables actually generated from verified series. Don't duplicate the large raw minute/hour data lake under diagnostics.

Extend parent README/index with the path and one-sentence summary, **preserving** all previous diagnostics and references for later course slides. If the parent folder does not exist or is incomplete, stop and report the true path/status rather than manufacture a new one or overwrite it.

## 6. Final QA, interpretation and response (G4)

Require, for **each continuous and fresh arm**:

1. Unique account ID, correct policy/variant/B exit, correct q arm, R3 feature/forecast source, same historical legal directional signal input and initial cash, preserved proper 2025 or Q1 boundary.
2. Full cash + signed holdings/claims + financing/corporate action + collateral reconciliation to daily NAV; sum of periodic P&Ls and components to 15-month final net; total drag = actual fees/spread/impact/borrow without double counting. Any known original engine's financial tolerances govern; note rounding residues and report actual max discrepancy. Ordinary price moves may exceed submission caps on marks, which is not an automatic source violation.
3. Source-at-decision as-of gate: for every risk value, full 240-trading-minute endpoint maturity and assumed legal receipt preceding decision; R3 repair exact→observed-day→stat proxy rules, exit-only neutral momentum fallback, genuine entry confirmations and raw fills unchanged.
4. **S2-C reference parity:** cached original S2C funded NAV/Sharpe/DD/year and Q1 fresh/daily orders match new S2C reference output. Do not substitute reported prose approximations for actual ledgers.
5. **Baseline identity parity:** equal/rolling/EWMA q logic validated against independently executed historic control fixtures (where available); no baseline receives future labels or a new fitted 2025 parameter.
6. Review source eligibility mismatches and avoid claiming all comparisons perfectly matched if rolling/EWMA histories lack sufficient finite matured observations.
7. Freeze audit: original five, R3 view, model forecasts, strategy/risk code and previous diagnostic outputs byte-for-byte unchanged; any additive new engine changes are documented/tested and do not change old economic results.
8. Preserve truthful evaluation labels: **retrospective exploratory backtest**, 2025/2026 previously inspected, many related interventions/arms, original 20-stock survivor universe, approximate bar-end +2 min publication convention, no independently verified live NBBO/locates/borrow.

**Final Codex response:** Show (i) verified preexisting diagnostics directory and exact extension path; (ii) 15 continuous + 15 fresh baseline account completions versus saved S2C (or precise HOLD counts); (iii) a 5-row table of 15-month S2-C versus EQUAL/ROLLING/EWMA net %, Sharpe and max DD; (iv) brief source mismatch/reconciliation status; (v) where to find figures and slide-ready text; (vi) explicit warning if control comparison does not identify incremental neural risk skill independent of gross exposure.

**Begin now. Do not ask for confirmation unless source/freeze ambiguity is genuinely unresolvable. Do not stop after planning or a partial screen; execute the bounded control diagnostic comparison using established code and repaired data.**
