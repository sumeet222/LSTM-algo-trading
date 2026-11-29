# CODEX EXECUTION PROMPT — HF20 Track 2, 20 strategies × 4 sizing arms: fast 60%-gross primary screen

**Version:** 1.0 — 2026-11-11  
**Task class:** Implement, execute, verify, and report in **one Codex run**.  
**Priority:** Fast and low-disk **primary candidate discovery**, *not* a detailed Stage 6 audit or a new model/strategy optimization exercise.  
**Status of strategies:** Proposed, not yet backtested under this new 60%-gross specification.

## 0. Read the root document first; it is authoritative

The user has placed this file at the repository root:

`HF20_Track2_Twenty_LongShort_Strategy_Design_60pct_Lull_Focused_v3_2026-11-11.md`

**Read it completely before coding.** Use its formulas, clock/frontier semantics, membership rules, costs, capital limits, missingness handling, and sizing definitions literally. This prompt governs **execution scope, computation/storage strategy, selection policy, QA, and delivery**; if a conflict about a strategy definition occurs, the v3 strategy design takes priority unless its rule is causally impossible or inconsistent with frozen evidence. In that case record a visible `SPEC_BLOCKER` or an explicitly justified **minimal implementation assumption** *before* evaluating returns; do not choose an assumption because it improves backtest results. Check for the original two-strategy fast implementation prompt and frozen original model/Track 2 records as supporting references, but **do not inherit their 100% exposure settings**.

Read/inspect relevant repo code, input manifests, original archived forecasts, historic benchmark risk controls, calendars, action histories, and the prior rapid screening engine. Reuse existing trustworthy components where economical. Do **not** launch the large V5 replay, 24 scenarios, high-volume checkpointing or the existing dashboard preparation. Leave all original inputs, model artifacts, old results, and active/incomplete 100%-gross runs untouched.

The full strategy roster **must** contain these 20 distinct 60%-gross policies:

| Group | Strategies | Count |
|---|---|---:|
| Respecified predecessors | `MICRO-CROSS-60`, `LONG-HORIZON-CROSS-60` | 2 |
| Existing broad-net intraday | `BN-M01`, `BN-M02`, `BN-M03`, `BN-M04`, `BN-M05` | 5 |
| Existing broad-net multiday | `BN-D01`, `BN-D02`, `BN-D03`, `BN-D04`, `BN-D05` | 5 |
| New lull-oriented intraday | `LULL-M01`, `LULL-M02`, `LULL-M03`, `LULL-M04` | 4 |
| New lull-oriented multiday | `LULL-D01`, `LULL-D02`, `LULL-D03`, `LULL-D04` | 4 |
| **Total** | **10 intraday + 10 multiday** | **20** |

For **each** policy, run exactly four separately funded **matched opportunity** sizing variants: `EQUAL`, `ROLLING_RISK`, `EWMA_RISK`, `S2C_RISK`. **80 accounts; 60 paired LSTM-minus-control comparisons**. One $100,000 continuously funded NAV path per account for **2021–2024**, 1,005 XNYS sessions if identical to the original research calendar; do not reset by year.

## 1. Primary goal and interpretation

Find **promising cases where the unchanged, original S2-C LSTM improves a fixed directional algorithm through position sizing**, compared with EQUAL and the two classical magnitude-risk approaches. Improvement can mean less net loss for a loss-making directional portfolio; *do not* require the underlying algorithm to be profitable. A smaller dollar loss **without materially lower exposure** is a useful primary signal. Also test Sharpe, Sortino, drawdown, downside-tail loss and costs, but **do not** pick a strategy by searching scores/thresholds or by changing its direction to favor the model.

This is a **screen of 20 pre-specified candidates on a historically reused, repeatedly inspected 2021–2024 survivor panel**, so selected results are **exploratory**, not fresh OOS confirmation, significance proof, or guaranteed tradable alpha. Do not retune after observing results. If all 20 fail, say so explicitly and retain all results.

## 2. Required economics (strict, consistent with v3)

1. **Direction is independent of all four risk methods.** Calculate each policy's ranks using only v3's causal stock/market signals; five disjoint LONG and five disjoint SHORT when ≥10 valid candidates, including weak/non-extreme periods. Apply exact time-of-day schedule, all signal lookbacks, rank buffer, minimum tenure, no ordinary day stops and no arbitrary long-hold expiry.
2. **Fixed target gross 60% NAV:** +30% long, −30% short, max 9% NAV absolute per stock; per-side capped proportional water filling. EQUAL nominal weight = 6% per held stock. Never swap to previous 100%/15%-cap policies. Actual gross may be below the target because of inability to trade or risk; do not make up trades to reach 60%.
3. **Identical directional basket and forecast/control eligibility gate** within each policy's four arms; same nominal decision frontier and same common action/borrow/corporate-action eligibility. Before any future information, freeze the v3 common hold/defer rule for missing aligned forecasts/control inputs. Orders/partial executions and resulting portfolios can differ after allocation because share quantities differ: measure these differences, not hide them.
4. **Original frozen S2-C** C-A FT16/CLOCK/C3 calibrated **240 scheduled XNYS minute endpoint absolute log return** at real permitted origin/receipt; no new feature generation or model fitting if saved original outputs are available, no Phase2 replica or training-only signed auxiliary head, no implied direction and no 5–30-day variance claim. Original b/reference/floor, clip `[0.5,1.5]` per model/stock/fold/slot. For `ROLLING_RISK` (last 60 matured magnitude labels, ≥40) and `EWMA_RISK` (RMS λ=.94), **use archived exact original causal floor/reference/initialization rules**; do not silently substitute invented risk multipliers. Do not recompute classical or forecast inputs from future price changes.
5. **Intraday** decisions at 10:35 and 13:35 ET using completed 10:30/13:30 observations and properly received inputs; flatten *intention* begins 15:45 or 15 minutes before early close; actual unfilled inventory persists. **Multiday** weekly membership first full session 10:35 using data through previous completed session; daily 10:35 *weights only*, respect 5- or 10-session minimum ordinary tenure and rank exit buffer. No micro overnight by intention; multiday carries overnight/weekends. Do not force fill at the closing signal bar.
6. **Executable screening economics:** Preserve historical next-valid-minute **raw-share** open fill after a 2-minute assumed receipt lag, 10-minute order validity, ≤1% *previously observed* minute volume participation, no same-bar fill, explicit inventory/cash/short-proceeds controls. The v3 intraday cost convention: **$0.002/share no minimum + 3bps half-spread + 3bps impact each side**; multiday: **$0.005/share, $1/order minimum + 5bps half-spread + 5bps impact each side**. ACT/365 short borrow 2%; handle signed dividends-in-lieu, actual splits/actions and trading halts/cash constraints. No double counting costs or retrospective action values as prediction skill. Actual OPRA/NBBO, short locates and receipt times are not certified.
7. **Rank choice and capacity:** deterministic ties and universe eligibility; handle fewer than 10 eligible names transparently; no retroactive survivorship correction or use of post-event signals/adjusted execution data. The current historical universe is an already-selected **20-stock survivor panel**; document it.
8. **Pre-decision model use:** for lull-focused algorithms, the **baseline** may contain *realized historic quietness* in its directional score exactly as v3 defines, but it must **not** use model forecast bins to select sides, choose days, abstain, vary market gross or trigger exits. All four arms receive the same selected names.

**Accuracy priority:** The screening engine may use **sparse decision/entry/exit snapshots and vectorized accounting** rather than full minute-by-minute cohort journals. But it may **not** fake continuous fills, cash, action treatment, impact, overnight valuation, post-exit ownership, risk liquidation, or execution timing. Explicitly label any necessary screening approximation and its likely bias, and enforce the identical rule for all four arms. If a source contract cannot be validated from actual archive/ledger, mark results `PROVISIONAL` or `UNPRICEABLE`, never silently give a neutral fill, zero realized return, or zero cost.

## 3. Implementation plan — speed first

### Phase A — inventory, hard freeze and a tiny test

- Locate the root v3 document and report its SHA256 in a compact run manifest. Determine reusable executed Track 2 libraries, frozen F21–F24 original S2-C forecast table, same-slot causal ROLLING/EWMA controls, XNYS calendar, raw OHLCV, action/event files and code/config versions. No web calls, no new vendor downloads and no model inference. Use existing `.venv`/installed dependencies if possible.
- Implement the smallest single runner, with clean pure functions for **20 vectorized causal rank series**, matched 4-arm weight targets, and one reusable lightweight event/accounting loop. Prefer pandas/NumPy/Parquet and standard library; avoid unnecessary database, UI, cloud service, frameworks, multiprocessing fanout or plotting.
- **Cache expensive work once**, especially price observations/fill lookup, calendar, action validation, historical fold/slot forecast-control lookup, causal signal windows, and same-clock historical features. Compute all rankings across all strategies from shared aligned arrays wherever possible. Iterate the 4 books of a strategy through a shared chronological event stream; batch across strategies without copying massive OHLCV tables.
- Run smoke test on **two sessions** including an overnight boundary, one micro and one multiday policy, all four arms. Then **10–20 mixed calendar sessions** with all 20 to check throughput and peak RSS. Add a few synthetic fixtures for split/dividend, prior-minute volume, DST/early-close, missing forecast, opposing signals, water-fill/cap, size bands and short-borrow. Do not launch a multi-hour full run before these checks pass.
- Freeze all assumptions and fast-screen diagnostics/selection thresholds in `SCREEN_CONFIG.json` **before reading full-period P&L**. If any material choice differs from v3, document it in `ASSUMPTIONS_AND_DEVIATIONS.md` with a causal/economic reason.

### Phase B — primary full-screen execution (do it in this same task)

- Run **all 20 strategies × 4 arms** over chronological F21–F24 using already cached inputs. Use one or a few shared scans over chronological events. Do not create 80 massive replicated minute-level price tables or full raw-event journals. Persist compact per-account **daily close NAV/equity and exposure** (maximum ~80×1,005 rows), small order/turnover aggregates, and only the essential reconciliation columns. Where an actual fill needs a raw minute, use an indexed/one-time lookup. Preserve trade events in compact in-memory aggregates; persist detailed lot samples only for diagnostics and limited spot-checks.
- Avoid `DataFrame.append`/inside-minute copying, repeated vendor archive decompressions per strategy, daily checkpoint exports, JSON-per-event logs, full prediction tensors per account, huge trace dumps and verbose terminal spam. Use columnar binary compressed `parquet` where installed; otherwise compressed CSV/NPZ. Use deterministic ordering and seed only when needed for tests; no random stochastic trading choices.
- Run primary matched book first. **Do not** run per-arm attainable/unmatched variants, secondary gross-timing experiments, options strategies, new direction families, many cost sensitivities, wide hyperparameter grid, or the original V5 machinery. One shared **1.5× cost** sensitivity is permitted **only for the provisional shortlist** and only if reusable ledgers/weight paths make it cheap; label any nonexecuted approximation.
- Do not rewrite, relabel or derive 60%-gross results from prior 100%-gross `MICRO-CROSS`/`LONG-HORIZON-CROSS` accounts. If those original runs are ongoing, isolate resource use, never terminate/overwrite them, and avoid runaway concurrency.

### Phase C — compact automated QA and diagnostics

Use **fail-closed scientific gates**:

**Causality / identity:** No features or forecast observed after decision; no immature 240-minute control outcomes; no shared close-bar execution; later actual fill time; correct fold/slot/ticker; no future-label filtering; no inferred sign from S2-C; same directional basket and common input mask across arms; no new forecast generation. Include deterministic rank/tie and bucket comparison tests.

**Weights and exposure:** Five longs and five shorts when eligible; positions distinct; side budgets ≤30% each and gross ≤60% at order targets; name ≤9% target; no accidental 120% exposure; no future-value normalization; no free short proceeds; same requested overall risk budget across arms. Separate **target** from **realized** exposure and list all deviations (fills, price drift, risk, capacity).

**Accounting:** Daily NAV continuity across all XNYS sessions (not only trading days with orders), assets−liabilities reconciliation with realized/unrealized price P&L and signed actions, cash, impact/spread/commission, borrow; actual shares and dates across splits; correct short dividend signs; no zero-cost phantom fills; no vanishing unfilled close inventory; no negative/NaN NAV silently dropped. **Spot-check a small deterministic sample** of 2 strategies (one micro, one multiday) × 4 arms at order ledger level using existing trusted helper/or independent arithmetic.

**Scientific:** No survivor re-selection on outcomes, no directional strategy retuning using S2-C forecasts, no post hoc search over cutoffs/holds, no eager 5% daily matched-comparison filtering based on future availability. Exclude any policy with failed core gates from quantitative ranking and report it as `INVALID` with reason. No claims of broker-executable fills or certified borrow locates.

## 4. Fast **primary-selection** diagnostics for every account and comparison

Produce a **single 80-row account scorecard** (20 strategies × four arms) and a **single 60-row paired comparison** (S2-C − each of the three controls). Keep the primary output small. The user wants **what improved under LSTM**, not an exhaustive second research project.

**Per account, at least**:

- Initial/terminal NAV and net P&L USD and %, yearly NAV returns (2021,22,23,24), daily NAV Sharpe and annualized volatility, Sortino, maximum drawdown and worst-day return; ES95 if reliable. Preserve fixed definition and daily frequency; no annual resets.
- Mean RTH gross, mean active-window gross, daily mean absolute net, mean signed long/short, zero-exposure share, percent of days below 45% (micro) or 54% (multiday) RTH/observed-gross diagnostic, mean long/short held, cap/fill/matching failures. For intraday don't compare a 60%-gross *active-window target* directly to a 60%-gross *whole-RTH average*.
- Total assumed commission, spread, impact, short borrow, signed corporate action total, raw-price P&L, total costs, total physical order count, aggregate dollar turnover, notional per gross-dollar-year and time out of market. All totals must reconcile or be explicitly missing.

**For each of the 60 pairings, at least**:

- Δ net USD (S2C − control), Δ Sharpe, Δ Sortino, **drawdown improvement** (DDloss_control−DDloss_S2C), ES95 improvement where available, Δ realized mean gross, Δ costs and Δ turnover; paired daily return correlation; number of calendar years with positive S2-C-minus-control net/return improvement; principal stock contribution if reliably attributable.
- A brief **lull diagnostic**: where v3's **pre-evaluation** forecast LOW/MID/HIGH percentiles are valid, report S2-C relative allocation and matched return/P&L contribution in LOW versus MID/HIGH bins, not a future-known volatility gate. Also provide low-forecast vs historical-control weight divergence. If calibrated pretest percentile boundaries are unavailable, report deciles descriptively and say `NO_CAUSAL_PRETEST_BINS`; do not invent boundaries or rank on them.
- A simple exposure explanation: report if apparent improvement coincides with substantially smaller realized gross (for triage flag e.g. >2 percentage points absolute) or different funded names/capacity; an equal-mean-gross scaled sensitivity **may** be included as clearly **NONEXECUTABLE** and must not replace the actual matched book.
- Show by-year S2-C-vs-control **paired daily** return differences or NAV changes, even when inconsistent with the full-period improvement; flag all period concentration and single name / action value concentration where supported.

Use code-defined helpers, not unverified rows or hand-copied numbers. Report **all 20** regardless of whether the model helped. Never restrict scorecard to profitable or selected strategies.

## 5. Preregistered transparent shortlist (do not select on hidden tuning)

The goal is to **recommend 3–6 promising directions** for subsequent independent, detailed examination, **not** to declare a confirmed positive strategy. Apply these labels after all valid full-period accounts are frozen:

1. `TIER_A_STRONG_SCREEN`: S2-C net improvement **≥$500 versus EQUAL and ≥$250 versus *each* ROLLING and EWMA** on a $100k original account; S2-C does not worsen max drawdown by >1.0 **percentage point** or ES95 loss by >0.10 percentage point relative to the *best net classical control*; positive annual net-vs-EQUAL difference in **at least 2 of 4 years**; realized mean gross within **2 percentage points** of that comparison control (or fully explained fill/cash divergence). All core QA passes. These are **triage thresholds**, not statistical significance or optimized parameters.
2. `TIER_B_POTENTIAL`: improves net **≥$500 versus EQUAL** and **>0 versus at least one** of ROLLING/EWMA, with improved Sharpe or drawdown versus EQUAL; no severe accounting/exposure failure; at least 2 favorable years vs EQUAL **or** a clearly identifiable, economically reasonable improvement in LOW forecast bins. Explicitly note if the other historical-risk method wins, or if tails worsen.
3. `MIXED_OR_NO_EDGE`: other valid strategies. Keep the full rank table and show cases where S2-C improves net only by reducing realized gross or accident of signed action credits.
4. `INVALID_OR_UNPRICEABLE`: failed source, causality, model alignment, corporate action, execution, accounting or capacity gates. These are not placed on the performance leaderboard.

**Order recommendations conservatively:** first tier, then **improvement over the best net classical benchmark** (`S2C_net−max(EQUAL_net,ROLLING_net,EWMA_net)`), then stability (annual pair signs and downside), then cost/turnover and different directional exposure. Include **best among micro and multiday** *if valid* for coverage, without automatically promoting an inferior strategy. Cap detailed candidate notes at **six**; if fewer pass, return fewer or **none**. Optionally include up to three clearly labeled `WATCHLIST` cases with scientifically interesting LOW-bin allocation despite net losses, but do not call them winners.

**Important:** This procedure screens many related hypotheses **on reused years**. Mark every shortlist entry **EXPLORATORY / MULTIPLE-STRATEGY-SELECTION**, and require a later untouched period/new universe or preregistered prospective evaluation plus stricter Stage 6 before claims of general superiority. Do not compute misleading iid trade-level p-values.

## 6. Time, memory, disk and engineering budgets

The objective is fast *enough to finish the screen now*, not maximal simulation fidelity at any resource cost.

- **Target new persistent output:** ≤**30 MB** compressed. **Hard budget:** ≤**75 MB** total for the screening job's new owned files (count cache + reports + logs; don't copy archival price data). Warn explicitly if a necessary exception makes this impossible; do not silently write gigabytes. Reuse existing market input files in place. Temporary extraction should be streaming/cleanup and not balloon the repository.
- **Runtime:** target full 80-account screen in **under ~20 minutes after shared source extraction** on the existing machine; treat this as an optimization target, not permission to fabricate/skip any result. Time smoke, preparation, feature computation, 80-account simulation and reporting separately. If too slow, first improve shared caching/indexing/batching and suppress heavy logs; do not widen research or wait for approval. If a hard infrastructure blocker prevents all 80, deliver exact partial completion counts and reasons, never claim success for unrun policies.
- **Memory:** target ≤**3 GB incremental RSS**, preferably lower; stream/column-prune wide minute history rather than load all archives × policies × arms. No GPU, model retraining, distributed jobs, Docker, giant dependency installations or visual dashboard.
- Limit logs to a few consolidated phase summaries; persist per-account **daily** NAV and compact pooled feature/decision audit samples. Do not generate per-minute per-account journals, 80 redundant signals files, hundreds of charts or oversized notebooks.
- Avoid writing into original experimental directories. Suggested own dir: `runs/hf20_20policy_screen_60pct_v1/` plus minimal code `research/hf20_20policy_screen/` (adapt to repo layout). Make output paths and cleanup explicit; only clean the job's own temporary outputs.

## 7. Deliverables — actual run, concise findings, and reproducibility

Produce these, with analogous names if repo style requires:

```text
runs/hf20_20policy_screen_60pct_v1/
  SCREEN_SUMMARY.md              # 1–3 page readable results and recommendation
  ACCOUNT_SCORECARD.csv          # exactly 80 rows (including invalid/status rows)
  S2C_PAIRWISE.csv               # exactly 60 rows (including invalid/status rows)
  SHORTLIST.csv                  # zero to six TIER_A/B selected, optional distinct watchlist
  PER_YEAR.csv                   # modest size, 20 x 4 x 4 year records or equivalents
  DAILY_NAV.parquet              # compact 80 x expected session rows, or compressed alternative
  FUNNEL_AND_QA.json             # 20-policy signal/missingness/capacity/causality gates
  COST_EXPOSURE_SUMMARY.csv      # matched execution/realized utilization summary
  SCREEN_CONFIG.json             # frozen risk/cost/gross/selection settings
  SOURCE_MANIFEST.json           # strategy-v3 SHA, code/input versions, original weights, time spans
  ASSUMPTIONS_AND_DEVIATIONS.md  # blockers, exact approximations, and not-run fields
  EXECUTION_TIMING.json          # prep/smoke/sim/report timings, peak memory, disk use
```

Omit redundant artifacts if the same information is present elsewhere, but keep full 80/60 status coverage and all key paired metrics. Check output bytes and report them. A 1–3-page `SCREEN_SUMMARY.md` should include:

- **Coverage:** how many of 20 strategies / 80 accounts and 60 pairs passed; which failed and why.
- **Leaderboard:** all policies ranked by S2-C Δ net vs the **best** classical sizing method, alongside Δ vs EQUAL, Sharpe, max DD, realized exposure and costs; preserve full numerical precision in CSV, round only in narrative.
- **Economics:** how much exposure was genuinely achieved versus target (for micro versus multiday), headline transaction-cost drag and regime/bin effects, including worst failures.
- **Shortlist:** at most six, with Tier A/B status and clear reasons or explicitly `NONE`; compare signs by year and note whether performance is merely less exposure or div/action credits.
- **Scientific verdict:** whether the unchanged S2-C improved any of the 20 matched baselines *descriptively*; no headline claiming proven alpha or replicable profits.
- **Next-stage handoff only:** what detailed audit to do **after** user chooses candidate(s); **do not automatically initiate further research/backtests**.

### Mandatory command-line completion report

At end of this **same** Codex task, say exactly:

1. Which commands you executed, with return status and whether full evaluation completed.
2. Counts: valid/invalid strategies, executed accounts, comparisons and trading dates.
3. Brief top three candidates **if any**, with S2-C and classical net USD and changes, main risk/cost/exposure warning; or clear no-promise verdict.
4. Runtime and disk output size.
5. Paths to `SCREEN_SUMMARY.md` and scorecard; outstanding scientific and data issues.

**Do not stop after writing an implementation plan or passing smoke tests.** The user asks for actual fast implementation **and** 20-policy primary selection in one run. Make reasonable documented engineering decisions without unnecessary interactive pauses. Only source-verified facts qualify as empirical findings; otherwise record exact blocker and useful partial results.

## 8. Guardrails and exclusions

- No fitting/tuning the S2-C model, recalibration, re-ranking with model sign, changing v3 directional scores, selecting the best exposure/cost/hold/threshold after seeing outcome, cherry-picking stocks, changing annual folds, or redefining historical market actions.
- No high-gross **100%** substitution or simultaneous comparison to old 100% books as if matched. No cash-timing gross reduction tied to LSTM, no forecast-driven stock selection or side change.
- No synthetic stock prices, phantom fill volume, missing quote assumptions labeled observed, realized-return-based entry filters, or favorable cost assumptions hidden in a winner score.
- No implied independent statistical confirmation from four reused OOS years, and no broad claims of real broker/short-locate executability.
- No giant retrospective strategy sweep, Stage 6 independent audit, dashboards, PDF reports, options experiments or full 1.5× friction grid over all 80 accounts in this initial screen.

**Start by reading the root v3 file, inspect the source contracts, implement the smallest correct reusable simulator, smoke-test, run all 80 accounts, verify, and report.**
