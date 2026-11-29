# CODEX EXECUTION PROMPT — HF20 Final Phase, Prompt 2
## Frozen five-policy later-period evaluation: 2025 and available 2026, with no post-freeze optimization

**Version:** v1.0 — 2026-11-19  
**Run ID:** `HF20-FINAL-P2-FROZEN-FIVE-v1.0`  
**Authorization:** Execute the **final evaluation**, including genuine 2025 data and subsequently available 2026 data, **only after sealing the five already-selected development policies**. Implement required **inference** and source extensions if necessary, but **do not retrain/refit/select the trading policies or tune their numerical parameters**. Complete the gated task in the current Codex run; do not stop after writing a plan unless a genuine source/financial/model blocker arises.  
**Academic question:** Can five frozen, causally executable, S2-C-LSTM-informed long/short stock-selection/trailing-stop systems retain reasonable net returns and risk behavior outside the multiply examined 2021–2024 development period? **Incremental superiority of LSTM over classical weights is secondary**; no such superiority may be asserted without matched comparisons.

### Non-negotiable interpretation

- **Development sample:** 2021-01-04 through 2024-12-31, repeatedly inspected, selected and used for bounded Prompt 1 optimization. It is not independent confirmation.
- **2025:** Later-period, **qualified** test. During a prior failed Prompt 1 execution, a qualitative 2025 market outcome was inadvertently displayed from a mixed-year source JSON. Preserve this incident disclosure. **Do not call 2025 completely untouched.** Do not use this observation, or any 2025 performance, to change policies, select a checkpoint by performance, or decide which accounts to show.
- **2026:** Open **only after all five policies, model/checkpoint/source rules, benchmarks, output schema and accounting tests have been sealed**. It is the stronger prospective-style confirmation conditional on the absence of other prior 2026 outcome access. **As of this prompt date, 2026 is incomplete**; use only genuinely available *completed* exchange sessions through the run-time as-of frontier, never synthetic future months. Report `2026_YTD`, not full-year results.
- **Original frozen S2-C** predicts the *unsigned* endpoint absolute log return **240 scheduled XNYS trading minutes** ahead; it is NOT a signed direction, stop-hit probability, next-month variance, or guarantee of performance. Direction comes from the native technical rules. This prompt may authorize deterministic model forward inference from an eligible frozen pre-2025 checkpoint, **not a fit or post-2024 calibration**.
- **No deployment claim:** Market data, receipt latency, short locate, true NBBO, adverse-print fill proxy, retrospective corporate-action and 20-survivor-universe limitations remain. Research simulation and actual tradability are not equivalent.

---

## 0. Read actual source of authority; seal it before accessing test outcomes

Read the following in the repository, locating by exact basename if not at root, **without replacing a missing source with a guessed document**:

1. **Primary frozen authority:** successful Prompt 1 `FINAL_FIVE_FREEZE.json`, `FINAL_FIVE_REPLICATION_SPEC.md`, `VARIANT_PROMOTION_AUDIT.csv`, `FINAL_FIVE_SELECTION_AUDIT.md`, `PROMPT2_PREREQUISITES.md`, success receipt/`HANDOFF_QA.json`, and `2025_INCIDENT_AND_SCOPE.md` (or their successful-run equivalent paths). Read `AGENTS.md`.
2. Existing `HF20_Final_Phase_Prompt1_Quick_Recovery_Bounded_Optimization_v1.2_2026-11-19.md`, its v1.1 governing prompt, `HF20_Hybrid_Trading_Methodology_and_Frozen_Parameters_v0.2_2026-11-12.md`, `HF20_Hybrid_40_Signal_Source_Registry_v0.2_2026-11-12.md`; read prior successful 216-S2-C and 648-classical-baseline receipts, canonical original forecast/b/floor source/feature factory, and the successful physical-accounting engine. Existing signal/execution code and run receipts take priority for old native identity and actual source mechanics; successful `FINAL_FIVE_FREEZE.json` governs new finalist overrides.
3. Existing (possibly indexed-text export) partner replication document is supplemental. **Never recreate a project-wide hard hold solely because a supplementary document's original raw-file hash is absent.** The five frozen policy JSON, source code/configs and verified receipts **are** mandatory. If those are unresolvable, hold affected accounts with evidence.

**The five exact frozen policy identities to check are below. They are not requests to search for a better policy.** If the actual frozen JSON disagrees materially with this user-provided record, report `FREEZE_CONFLICT` and stop *before opening any later-period outcomes*; do not choose the favorable version.

| Policy ID | Native signal | Cadence | Exit | Arm | Six-hour long confirmation | Six-hour short confirmation | Long ATR intercept | Short ATR intercept | Long NAV coefficient | Short NAV coefficient |
|---|---|---|---|---|---|---|---:|---:|---:|---:|
| `BN-D04_W1-C_S1` | `BN-D04` `daily_scores` output 4 | `W1` | `C` | `S1` | false | false | **2.50** | **1.80** | **0.075** | **0.060** |
| `M05_F4-B_J1` | `M05` opening-range event | `F4` | `B` | `J1` | **true** | **true** | **2.85** | **1.55** | **0.075** | **0.060** |
| `MICRO-CROSS-60_W2-B_L2` | `MICRO-CROSS-60` `micro_scores` output 0 | `W2` | `B` | `L2` | false | false | **2.85** | **1.80** | **0.060** | **0.060** |
| `M04_F4-B_BASE` | `M04` confirmed gap | `F4` | `B` | `BASE` | false | false | **2.50** | **1.80** | **0.060** | **0.060** |
| `BN-D05_F4-B_H1` | `BN-D05` `daily_scores` output 5 | `F4` | `B` | `H1` | false | **true** | **2.50** | **1.80** | **0.060** | **0.060** |

The **global H2 coefficient is 1.55** and is used in J1 as frozen; do not independently re-decide its direction. Source hashes reported at freeze:

- `src/lstm_data/trading/track2/incremental_s2c_screen_v1/signals.py`: `10326812aa4115aad2a499098d6a44d82d962167cb8c43ca4241a4371eece49e`.
- `src/lstm_data/trading/track2/rapid_v1/strategies.py`: `eb17466b06d9219fd9105b87b8a41ed47fe15b63f523f64659cf3e3f511fbf79`.

Verify actual repository hashes, paths and sealed source dependency chain; these pasted hashes are **witness values**, not a substitute for reading the frozen files. Do not silently run altered code under the old strategy label. A compatible new time/data adapter belongs in a separately versioned module and must preserve frozen source behavior. Do not overwrite prior results, checkpoints, freeze JSON, or receipts.

Create `P2_PRE_OUTCOME_LOCK.json` **before any 2025 or 2026 financial analysis** containing: exact five policy configs and file/code hashes, original model/feature/checkpoint identity, pre-2025 prefix risk references and calibrator, source vintages, allowed periods/as-of cutoff rule, broker and fill conventions, benchmark scope, no-retune rule, actual Git state, policy roster, financial tests and output schema. Preserve immutable copy/hash of source freeze and a pointer to the already completed Prompt 1 run. Record the incidental 2025 annotation explicitly; don't claim preexisting pristine 2025 isolation.

---

## 1. Reproduce the frozen native selection and account policy without modification

### 1.1 Native entry rules (do not replace these with a generic score)

- `BN-D04`: on a split-consistent basis using **20 prior completed** sessions, score `2 * clip((C_{d-1} - prior20_low)/(prior20_high - prior20_low),0,1) - 1`; all 20 daily highs/lows and positive range required. Select from native top/bottom 5; among >=10 finite names and positive cross-sectional MAD, new long requires robust z >= **0.50**, new short robust z <= **-0.85**.
- `BN-D05`: sum for **10 completed sessions** of `[log(open/previous_close) - log(close/open)]`, with each overnight and intraday pair genuinely present. Same native top/bottom and robust z gates.
- `MICRO-CROSS-60`: use first 60 completed regular-session minute bars, `log(last_close/session_open)` minus the median of >=8 other valid stocks' analogous return. Same native peer/MAD top/bottom entry gates as frozen.
- For those continuous score families: robust z denominator is `1.4826 * median(|S - median(S)|)` across eligible names, **positive and finite**; at least ten finite scores; deterministic original ticker tie-break and priority by `|z|`. Preserve native score clocks and source eligibility.
- `M05`: completed 09:30–10:00 opening range and original strictly positive v20 scale; long only if the *already received* price `> 1.0005 * high`, short only if `< 0.9995 * low`; original positive breakout-strength log ratio / v20 and priority. Do not act before the opening range is completed/received or fill at the triggering mark.
- `M04`: original gap z finite with `|gap_z|>=1`, gap sign agrees with received first-hour return (`gap * first_hour_return > 0`), received cumulative-volume ratio strictly >1 against previous 20 same-clock sessions, finite first-hour z. Direction is gap sign; strength `min(|gap_z|,|first_hour_z|)`. Original native source-eligible frame and ordering govern.
- When a policy's six-hour confirmation flag is true, require genuine completed price observations and >=10 legal contemporaneous peers; new long needs its six-hour return **strictly above** leave-one-out median, new short **strictly below**. A failure vetoes **new entry only**, not a continuing position. No false inverse sign from S2-C.

### 1.2 Schedules and money mechanics

- Exchange `XNYS`, `America/New_York`. **Selection at 10:35 ET** only, on F4 every fourth exchange session from `2021-01-04`; W1 first session of each exchange week; W2 alternating weeks from same frozen anchor. Keep original precise W2 week parity, calendar/DST and early-close handling from frozen code. A selection schedule is **not a holding-period limit**.
- Daily 10:35 target resize; hourly legal exit reviews at `09:35,10:35,11:35,12:35,13:35,14:35,15:35` if before exchange close. Existing positions persist across selections and year boundaries until a protective exit or mandatory risk action. Never force a 4-, 5-, 10-day or year-end liquidation. Price gaps may fill worse than protective stop.
- Tentative absolute notional target: `NAV * min(0.10, side_coefficient * q)`, where `q = clip(b/max(genuine_received_S2C_magnitude, frozen_floor), 0.5, 1.5)`. Missing received q: no new model-dependent entry or discretionary resize; continue protecting held positions. Original `b` and floor retain a point-in-time **pre-2025** lineage; no re-calibration from evaluated outcomes.
- Strict discretionary resize hurdle: `|delta_notional| > 0.20*|existing_notional|` **AND** `|delta_notional| > $1,000`; discretionary estimated round trip **strictly below 35bp**, **new ticket >=$2,000**, original actual-share cost/rounding rules, incremental addition requires remaining stop distance >= `max(0.5*ATR, 2*estimated_cost_ratio*reference_price)`; existing per-episode stop must not reset or loosen after adds/reductions.
- ATR: original simple 14 prior completed full-session true ranges in consistent share units. Momentum M: original **60/40** signed, scaled 6/24 completed-hour momentum, clipped to [-3,+3]. Side-dependent base ATR stop distance coefficient `k_L + 0.40*tanh(M)` and `k_S + 0.25*tanh(M)`, profit lock up to **10%** after **30%** favorable peak/trough movement, long distance caps **2.5–20%** of peak, short caps **2–15%** of trough. Long locked stop never decreases, short locked stop never increases. On each hourly check test mark against existing stop before computing fresh update; `EXIT_PENDING` persists after partial/unfillable exits until physically closed. Raw share split adjustment is mandatory; cash actions remain distinct.
- C **only** for BN-D04 W1: uncapped B distance multiplied by `1 + 0.15 * current_legal_relative_magnitude_rank * tanh(M)`, then common distance caps and monotone lock; if rank/peer context absent, **causal B fallback** with explicit count. None of the four B finalists silently uses this exit adjustment (although all five use S2-C q sizing).
- Caps and constraints: maximum gross/long/short exposure **100/85/40% NAV**, max per stock **10%**, sector **30%**, up to **14 stocks** (**10 long/6 short**), **150% short collateral**, **2% ACT/365** borrow, EOD 25%-from-peak marked-NAV breaker + 5 completed exchange-session new-entry pause. No free recycling of restricted short proceeds, no unrealized margin or forced minimum gross exposure.
- Execution: **$100,000 initial cash per funded account**, physical whole shares, original source receipt (+~2min assumption unless later actual source availability), order before next lawful *genuine raw one-minute open*, <=**1% previously observed minute volume**, **10-minute discretionary new-entry expiry**, mandatory exits retried, partial and zero fills, retail **$0.005/share and $1 minimum per physical external order**, **5bp spread + 5bp impact each way**, original adverse-cent rounding, once-only costs, actual signed dividends/splits/spinoffs and claims. Original engine is authoritative on event ordering, collateral, cash claims and accrued borrow.

**Every rule above is fixed.** No new filters, alternate stop coefficients, model architectures, per-ticker exclusions, long-only adaptation, broad-grid sensitivity, event masks, cost mode, or selection dates chosen after seeing 2025/2026 P&L.

---

## 2. Forecast feasibility gate — critical and distinct from the development experiment

**The archived original S2-C F21–F24 out-of-sample predictions are not automatically 2025/2026 trading forecasts.** Before testing, establish one **reproducible point-in-time legal 2025/2026 model path**:

1. Search existing repository archives first for **genuine saved 2025/2026 time-legal forecasts** produced by the same frozen original S2-C recipe, checkpoint, original FT16/CLOCK/C3 normalizations and original q reference. Verify actual score issuance/receipt and training/calibration vintage. Reject any cached series fitted, calibrated or selected using its evaluation outcomes.
2. If future forecasts are absent, deterministic **forward inference is authorized** on 2025/2026 *as-of* input-only price/volume data using **one authenticated original S2-C checkpoint entirely trained and calibrated before `2025-01-01`**, selected **before viewing later-period performance** by a source-documented chronological rule (prefer the latest eligible original checkpoint, not the best hindsight checkpoint). Reuse exact frozen 48x16 own-stock FT16 history, ten CLOCK features, year/slot issuance rules, original feature scale and C3 calibration. Compute future `q` and C peer ranks from causal future input features only. Store source provenance, checkpoint hashes, prediction timestamps and recipe parity. **Inference is allowed; model training, hyperparameter search, fitting post-2024 C3 or recomputing `b/floor` from 2025–26 labels are not.** Keep the *same pre-2025 checkpoint/calibration and b/floor rule through 2026* to avoid year-two hindsight model selection. If this is an explicit research transfer of an old annual-fold model to later years, say so rather than calling it an executed original fold.
3. Before using future outcomes, run tiny feature/checkpoint **parity on the original F24 historical overlap** where source inputs/known saved predictions are available, with exact or documented floating tolerances. Distinguish a parity test from invented new-year label coverage. Original forecast target's scheduled 240-minute endpoint is *never a feature eligibility condition*; never use future target availability as admission mask.
4. **No legal checkpoint or no exact original feature/calibration inference = `HOLD_FORECAST`, not counterfeit results.** Do not guess preprocessing, invent predictions, use a training-only signed head, or substitute a classical volatility forecast and label it S2-C. Keep meaningful completed source and accounting gates, and report the blocker without leaking later outcomes into a model-selection workaround.
5. If there is no complete 2026 price/source feed, evaluate only genuinely available completed sessions **up to the lesser of actual run-time frontier and `2026-11-19`** (the current project date). Never fill Dec 2026 or assume a full 2026. Keep a 20-session and 48-hour prior-history **warm-up** from legitimate earlier dates without trading prior to the relevant account start; opening any input history does not authorize tuning on its trading outcomes.

Record `FORECAST_READYNESS_AND_VINTAGE.json`, trained-through, calibrated-through, model version and feature timestamps, 2025/2026 review coverage by ticker/date, peer-rank legal support, missing-source holds. **Do not silently carry a stale 2024 evaluation prediction forward across 2025/2026 dates.**

---

## 3. New evaluation account design — fixed before 2025 results

**Primary live-continuity design:** Run **five independent $100,000 accounts**, one per frozen policy, from first eligible trading session of **2025** through the last valid complete session of **2026 YTD** (if data exists), preserving stop episodes, physical positions, cash/borrow/corporate actions, risk-breaker state and NAV **through the 2025→2026 transition**. There is no reset, forced year-end flattening, or deadline at first selection in 2026. Report a full 2025 return and a **2026 YTD return based on the *actual* 2025-12-31 marked NAV**, not an assumed fresh $100,000. State any 2025 open inventory carried into 2026.

**Separately useful 2026 validation:** Additionally run **five fresh-start $100,000 accounts** beginning on first eligible XNYS session of **2026**, from the *same already frozen policies*, with inherited historical signal lookbacks only and **no inherited live inventory**. This isolates 2026 performance from a prior 2025 portfolio state. Label these as `2026_FRESH_START_YTD`, not replacements for the five continuous accounts. Never select between continuous and fresh-start 2026 results according to which looks better; report **both**. The 2026 fresh-start results are the more directly comparable independent-year risk/P&L diagnostic, conditional on history-informed signal inputs.

**Secondary baseline context (non-blocking):** Since the course goal is the complete LSTM-based trading algorithm, **do not let classical baseline data gaps block the five main frozen policies**. If existing archived EQUAL/ROLLING_RISK/EWMA_RISK code can provide causally legitimate **2025–2026** controls with predeclared historical support (no new fitting and no chance to tune), run those same three sizing controls **for the same five frozen entry/exit policies and account-start conventions** using the identical financial engine; record eligibility mismatches and gross-exposure differences. This is at most 30 *additional* comparator account paths (5 policies × 3 baselines × [continuous + fresh-2026]). The four B policies isolate the S2-C sizing contrast more directly; BN-D04 C baseline arms still use S2-C in the **exit** formula and must be labeled accordingly. If baseline preparation is missing/expensive or retrospective outcome support differs, skip/hold **those comparator arms only** rather than silently changing their recipes. All baseline outputs are **secondary**, never grounds to select or modify the five finalists.

Expected maximum: **10 primary S2-C account paths** (5 continuous + 5 2026 fresh-start) plus **30 optional classical control paths**, not a new 36/216/648-policy grid. Record every intended path as `COMPLETE`, `NO_TRADE_SOURCE_VALID`, `HOLD_*`, or `NOT_REACHED`; never equate missing results to zero return.

### Evaluation chronology and no peeking between years

**G0 — Freeze / preflight (no 2025/2026 returns opened yet):** verify all five native algorithms, source hashes, checkpoint and legal forecast recipe, original account-event invariants, date/as-of eligibility, launch/account variants, outcome metrics and cost assumptions. Write hashed `P2_PRE_OUTCOME_LOCK.json`; leave prior Prompt 1 artifacts untouched. Synthetic and bounded original 2021–24 parity may be used for software correctness only, not retuning.

**G1 — 2025 qualified later-period evaluation:** execute all five frozen policies and feasible secondary controls on complete 2025 observations. Store raw quantitative results and mark an immutable intermediate checkpoint/receipt. **Do not alter rankings, coefficients, stop distances, model/calibrator, or implementation hypotheses after reading 2025 performance.** Fix genuine demonstrable mechanical bugs only with before/after tests, versioned traces, and matched rerun across *all* affected policies; an arbitrary performance improvement is not evidence of a bug.

**G2 — 2026 confirmation / YTD:** without changing any of the policies, observe dates through the fixed as-of frontier. Run the five continuing paths and the five predeclared fresh-start paths; run optional controls if preflight-valid. Preserve original 2025 results, no model update or parameter tweak, and no score-based policy re-selection. If source is incomplete, show coverage and right-censor terminal holdings. **This single prompt authorizes both G1 and G2; no intermediate strategy-selection decision is requested.**

**G3 — Financial/causal verification and publication:** independent account ledger reconciliation, source/feature/clock traces, exposure and risk statistics, exact 2025 / 2026-YTD figures, comparison to previous development outcomes (descriptive only), and compact project-ready final scientific report. Any failure is explicitly labeled, not silently patched with attractive assumptions.

---

## 4. Hard verification gates: accurate fast research, not a broad forensic rebuild

Reuse the existing successful fast shared-data engine, direct verified pricing and action/collateral modules, feature and original forecast caches; prepare 2025–26 source once, share ATR/momentum/model input arrays across policies and controls, and stream only lightweight account events chronologically. **Speed savings cannot change executions.** Required focused checks:

- **Policy invariance:** original five configs equal hashed freeze; all signs/strength/peer rules, exact close/clock selection, single selected arm and short participation; no unapproved six-variant or all-36 sweep.
- **Model provenance:** frozen original checkpoint before 2025; original FT16/CLOCK/C3 parity; `available_at` and actual receipt; time-legal as-of input only; no forecast from future endpoints/labels or model tuning after 2024.
- **Execution:** genuine next-valid-minute open only after order effective; observed-volume participation cap, missing bars, overnight gap, early-close/DST, zero/partial fills and mandatory pending exits; no oracle stop fill at an intrabar touch.
- **Stops and corporate actions:** long one-way nondecreasing, short one-way nonincreasing between action rescalings, episode persistence after resize, splits/share-basis consistency, MRK/OGN and other signed claims, no fake dividend credit.
- **Funding:** cash/short collateral, no short-proceeds recycling, 2% borrow ACT/365, commissions/minimum per external physical order, 5bp+5bp concession, 25% EOD breaker, cap constraints; exact Decimal money bridge and daily/annual chain.
- **Temporal reproducibility:** same freeze and deterministic initial conditions reproduce run/resume order digest and daily NAV on a short **2025** fixture; test fixtures and bug fixes must not choose performance-favorable parameters. Annual carryover and independent 2026 fresh-start semantics separate and named.
- **Closed-world evaluation:** no accidentally mixing 2021–24 development NAV with 2025 P&L, no use of 2026 observations in 2025 selection/calibration, no use of future 2026 beyond the genuine as-of frontier; do not use a 2026 year-end P&L not yet observed.

Fail closed for genuine **systemic leakage into model/trading decision, source timing or nonconserved NAV**. A previously disclosed *incidental 2025 annotation* alone is **not** a new stop rule; log it as a qualification. A single unavailable ticker/date is a visible `SOURCE_HOLD`, not an excuse for reconstructed price or unseen forecast. Avoid exhaustive re-audit of already validated 2021–24 engines; perform only bounded parity and new-year boundary checks.

---

## 5. Exact reporting and evaluation logic

For **each of the five**, without deleting weak or losing results, report:

1. **Economic results:** 2025 gross price P&L, signed corporate actions, commission, spread, impact, short borrow, funding/cash carry (**zero unless actually and lawfully modeled**), total net dollars/percent, end NAV including marked open inventory; 2026 YTD similarly for *continuous* and *fresh-start* accounts; plus 2025→2026 combined continuous-path result. Bridge every component to NAV.
2. **Risk/capital:** full-session daily annualized Sharpe/Sortino using explicit risk-free convention, realized volatility, maximum drawdown, 95% daily expected shortfall, mean RTH gross/long/short/net, max name and sector exposure, invested and zero-exposure days, return per gross dollar-year (descriptive), financing/collateral headroom, days hitting hard caps.
3. **Mechanism:** entry count by side, long/short net attributed cash+price−shared allocated costs (as aggregate **not separately funded portfolios**), stopped/censored episodes, median and tail holding times, exit pending/partial quantities, initial forecast binding versus current hourly context distinction, B/C only where naturally comparable (not a fabricated identical-path counterfactual), C fallback, source missingness and peer coverage.
4. **Robustness:** worst trading week/month (based on known supported daily data), P&L by stock/sector, top ticker and largest-period concentration, account mark gaps/stale minutes, transaction cost as fraction of turnover and gross dollar-years, drawdown-breaker events. No post-hoc stock exclusions or ex-post entry gates. Exact source and coverage QA for year, month, ticker, and venue/calendar.
5. **Context:** compare outcomes descriptively with **frozen 2021–2024 development** metrics (not evidence of independent selection), and with funded classical sizing controls if valid. For any passive SPY/T-bill comparison, use **verified timestamp-aligned total-return/risk-free observations** and label contextual benchmark distinctly, with cash/margin/borrow differences. Do not invent yield or benchmark returns. No false high gross-risk target and no unsupported conclusion that unused NAV is fully free investible interest-bearing cash.

**Primary research outcome:** Which of the **five fixed policies** has positive after-cost, reconciled **2025** performance and which remains positive on **2026 YTD**, including its drawdown, exposure and year consistency? **Do not pick a post-2025 winner to retune.** All five retain final-candidate identity whether they succeed or fail. Report 2026 fresh-start and 2025→2026 inherited account separately. Never portray `2026_YTD` as a full-year independent result.

**Secondary LSTM mechanism conclusion:** If EQUAL/ROLLING/EWMA are present, compare identical native policy/exit and truly matched information sets; report deviations in exposures/costs and unmatched source coverage. A larger dollar loss avoided solely because gross exposure falls is not demonstrated neural signal advantage. C exits contain neural ranks even with classical sizing. Strong model-specific inference requires separate matched-exposure and control analysis, **not authorized as a post-outcome optimization search** in this final run. Do not claim statistical significance from five selected correlated strategies.

**Final project report:** clear methodology and equations, four-year development and optimization history, five frozen rules, date-vintage and 2025 incidental-leakage qualification, 2025 versus 2026 YTD results, account mechanics/costs, empirical weaknesses, research-versus-live limitations, and conservative ready-to-use CV bullets. Make CV wording conditional on actual later-year findings; no guaranteed positive story or unsupported model superiority.

---

## 6. Bounded artifacts and final stop

Create a **new namespaced directory** `runs/hf20_final_p2_frozen_five_v1_0/` (or an unoccupied equivalent) with compact, versioned results. **Never overwrite development artifacts or the five-policy freeze.** Produce:

- `P2_PRE_OUTCOME_LOCK.json` / `INPUT_MODEL_SOURCE_AUDIT.json` / `FORECAST_READYNESS_AND_VINTAGE.json`: full immutability hashes, 2025/2026 as-of forecast source and model provenance, true pre-evaluation lock and preserved 2025 incident.
- `LANE_STATUS.csv`, `GATE_RESULTS.json`, `FIXTURE_RESTART_PARITY.json`, `FINANCIAL_RECONCILIATION.json`, `RUN_COMMANDS.md`: actual PASS/HOLD/NOT_REACHED, model parity, financial and source invariants, reproducibility.
- `FINAL_FIVE_2025_SCORES.csv`, `FINAL_FIVE_2026_YTD_SCORES.csv`, `FINAL_FIVE_2025_2026_CONTINUOUS_SCORES.csv`, `DAILY_NAV.parquet` (lossless), `ANNUAL_AND_MONTHLY.csv`, `LONG_SHORT_COST_EXPOSURE.csv`, `ENTRY_EXIT_COVERAGE.csv`, `END_OPEN_POSITIONS.csv`; optional baseline table(s) if truly run.
- `RESULTS_AND_LIMITATIONS.md`: all five accounted results, baseline context, exposure and drawdown, 2025 qualified status, 2026 last observed date, current limitations and whether confirmation was possible.
- `FINAL_HF20_COURSE_PROJECT_REPORT.md`: reproducible overview with frozen formulas and substantive empirical conclusions; `CV_INTERVIEW_RESULTS.md` with numerically exact, appropriately qualified accomplishments.
- `HANDOFF_QA.json` and brief `EXECUTIVE_SUMMARY.md`: account counts, held causes, source hashes, tests, total executed orders, measured elapsed/RSS/storage; links/paths to every output.

**Performance and size:** reuse shared raw market reads/caches and original neural components; do not generate copied price corpora, multi-GB journals, dashboards or neural training outputs. **~30 MB preferred new persistent results; 100 MB hard limit; 350 MB maximum concurrent derived scratch**, excluding immutable pre-existing source files. Keep exact Decimal accounting and required auditable daily data even if the soft target is exceeded. Report actual CPU/peak RSS/output bytes; do not promise runtime or falsify resource metrics.

**Final STOP:** finish Prompt 2, publish all eligible 2025 and 2026-YTD outcomes (including losses), preserve prior freeze, leave original model/algorithms unchanged, and **do not start another strategy optimization, another holdout, retraining, live trading, commit or push** without separate owner instruction. If a genuinely necessary forecast/source/accounting prerequisite fails, produce specific fail-closed HOLD evidence and all safe completed subresults; never invent performance, reset the financial contract, or substitute a guessed model.
