# CODEX EXECUTION PROMPT — HF20 Hybrid Trailing-Stop Trading: 40 Signals × 3 Selection Cadences × B/C

**Version:** 1.0, 12 November 2026  
**Authorization:** The user authorizes a **bounded, retrospective, rapid implementation + technical preflight + economically faithful full screen** of every source-valid lane in the **40 × 3 × 2** matrix. This prompt is to be **executed by Codex in the existing local HF20 LSTM repository**; merely writing a plan or implementing a prototype is **not task completion**. No new model fit, web/vendor download, new price period or live/paper order is authorized.  
**Top objective:** Find genuinely **positive funded net profit after all stated costs** among existing directional signals with **no maximum holding age**, **S2-C daily sizing**, and **hourly dynamic exits**. Compare B and C as the single controlled incremental LSTM-exit study; retain all failures.

## 0. PREPARATION — read the seven root documents before editing anything

The user has been instructed to place these files at repository root **with exact filenames**:

**Three newly authored, mutually consistent v0.2 / v1.0 companions** (all required):

1. `HF20_Hybrid_40_Signal_Source_Registry_v0.2_2026-11-12.md` — complete core 40-ID roster, source-native directional signal adapters, historical variant identity audit, and supported years.
2. `HF20_Hybrid_Trading_Methodology_and_Frozen_Parameters_v0.2_2026-11-12.md` — **authoritative NEW economic methodology**, exact numeric parameters, B/C formulas, timing, stops, cost/funding/resize gates and exceptions.
3. `HF20_Hybrid_240_Account_Rapid_Screen_Codex_Prompt_v1.0_2026-11-12.md` — THIS execution, testing, resource and reporting contract.

**Original research/source documents** (must be at root or their *exact genuine unchanged copy* found in the repo and recorded before execution):

4. `HF20_Track2_Directional_Strategy_Research_Menu_Micro_and_Retail_2026-11-10.md` — original M01–M09 / R01–R09 source-menu proposals (not necessarily final executed parameters).
5. `HF20_Track2_Twenty_LongShort_Strategy_Design_60pct_Lull_Focused_v3_2026-11-11.md` — original twenty MICRO/LONG/BN/LULL directional score recipes; its old 5/5-60%-gross and tenure/exit framework is superseded for this task.
6. `HF20_Track2_Three_Final_Trading_Strategies_Partner_Replication_Spec_2026-11-11.md` — entry identity cross-check for R01-A/M04-T480/R07-PERSIST, including SOURCE-CHECK REQUIRED warnings.
7. `HF20_Absolute_Magnitude_Trading_Literature_Strategy_Audit_2026-11-12.md` — context on T2/T3 and distinction between studies and implementable paper-replication claims; **not** an executable classifier specification.

**Read every required document in full**. Confirm local filenames, SHA256, sizes and Git state. The methodology v0.2 explicitly supersedes earlier `HF20_Hybrid_Trading_System_Exact_Design_First_Draft_v0.1_2026-11-12.md`; do **not** accidentally execute its universal event MAD gate or its pseudo-dollar benefit ratios. The earlier methodology review is background, not an additional unresolved competing rule. If a required original text is absent at root, search the local repository for the identical document; bind the found path/hash. Do not invent or download a replacement.

Inspect actual local original source/strategy registries, existing rapid trading engine and Stage B source-gate repairs, frozen S2-C F21–F24 forecasts/`b`/floor/C3 identity, previous saved T2/T3 model output + run receipts, genuine adjusted-signal/raw-execution price data, price and action provenance, calendars, borrow/collateral/order/accounting rules, and prior final performance/QA records. **Executed code/config and immutable run receipts govern historical native signals.** A design menu may contain unchosen alternatives: source-verify exact executed parameters or record a specific HOLD. Do not fit a new model or select threshold/lag based on the screen's profit.

## 1. Define, freeze and account for exactly the intended trial population

**Core ID roster exactly**:

- M01–M09 (9), R01–R09 (9);
- MICRO-CROSS-60, LONG-HORIZON-CROSS-60 (2);
- BN-M01–BN-M05 (5), BN-D01–BN-D05 (5);
- LULL-M01–LULL-M04 (4), LULL-D01–LULL-D04 (4);
- T2-LITE-SIGN+MAG, T3-LITE-FOUR-CLASS (2).

**Total exactly 40 unique core IDs.** For each include all six intended lanes in a status ledger: `F4-B`, `F4-C`, `W1-B`, `W1-C`, `W2-B`, `W2-C`. Maximum **240** actual funded accounts and **120** B-to-C pairs, fewer if authentic source/time/model issues hold specific strategies. Neither replace missing data nor silently drop blocked roster entries. A core ID with real zero eligible trades still receives truthful `NO_TRADE`, not fake `COMPLETE_PROFITABLE`.

Audit historical **R01-A H85, M04-T480, R07-PERSIST** explicitly. Retain their verified native entry predicates inside the corresponding original R01/M04/R07 if and only if the sources show equivalence. Their historical H85/new-entry reserves, T480 age, two-daily-check *exit*, ten-day maximum and old exits do **NOT** enter the new hybrid. If a historical named variant has a genuinely distinct entry rule, report `VARIANT_DISTINCT_ENTRY` separately; do **not** add a 41st–43rd account family in this authorized **40-ID** grid without a separately frozen amendment. This prevents an old post-hoc winning *exit* from being misrepresented as a new entry signal.

**Time:** 2021-01-04–2024-12-31 XNYS for 38 original-signal IDs, with source-valid preceding history. **T2/T3: 2022–2024 only**; 2021 is model training/context, not a tradable OOS year for those two. Do not compare four-year native dollars to three-year classifier dollars as if they share years. No post-2024 equity market prices, no 2025 label, no protected 2026 evaluation data. Do not import new symbols, model weights, source repairs or quotations.

**Before new financial outcomes are read**, create and hash an immutable `FROZEN_RUN_CONTRACT.json` that binds: 7 root documents, source code hashes/source rights, 40 IDs, six lanes each, exact per-ID entry score/valid sign/10:35 eligibility and historical executed threshold, existing S2-C account-key/forecast reference, years, calendar anchors, 14-session ATR, 6/24-hour momentum, B/C stops/0.15 coefficient, risk caps, 35bp cost gate, $2,000 ticket floor, daily 10:35 resizing, all rule precedence, RNG seeds where needed, account start cash and output size ceilings. Follow a source-first **read-only** score/availability audit before P&L, and write `SIGNAL_SOURCE_AUDIT.csv` covering all 40 IDs, including hard holds. A genuine blocker must be explained, not bypassed to reach 240.

## 2. Financial/trading policy — implement v0.2 LITERALLY

The authoritative formulas are in the v0.2 methodology. Critical cross-checks:

**Selection** is at 10:35 ET: every fourth XNYS session from 2021-01-04; first session each ISO week; first session every second ISO week with weeks elapsed from ISO2021-W01. Missing source at the scheduled event means no re-timed selection. **Do not** implement four-day/five-day/ten-day forced exits; these are **selection frequencies**, not holding periods. Do not flatten intraday-native signals at the close merely because their old design did.

**Daily 10:35 sizing** uses **original frozen S2-C C-A FT16/CLOCK/C3** magnitude for both B and C:

`q = clip(b / max(m_hat, m_floor), 0.5, 1.5)`; `tentative_abs_notional = NAV * min(0.10, 0.06*q)`.

No signs are inferred from S2-C. B and C are both LSTM-sized. Native stock selection and existing held direction decide sign; existing position persists across rankings and selection flips until protective stop/hard risk. No fixed 30/30 or exactly five/five exposure, no minimum gross. Missing current original S2-C input blocks only discretionary new entry/size decision; existing stop/mandatory exits continue. **Original 2021–24 forecast evaluations may be outcome-score-selected**; use genuine *input-only causal trading* forecasts and timestamps, not future label-availability gates.

**New entry:** preserve native sign and event thresholds; only use the asymmetric robust `Z>=0.50` long / `Z<=−0.85` short overlay for valid continuous cross-sectional scores and positive MAD, never for sparse binary events or a signed classifier. Require actual feasible positive integer physical shares, submitted new external notional `>= $2,000`, and estimated *roundtrip* physical `cost / notional < 0.0035` (35bp), plus authentic data, available account capital and all caps. The cost budget is a **friction screen, not an expected-profit estimate**. No wholesale mandatory 5/5 membership replacement, no entry at a source price/bar that was only known after the order.

**Ordinary resize:** both `abs(target - current_abs_value) > .20*current_abs_value` **AND** `abs(target - current_abs_value) > $1,000`, plus the same <35bp screening cost and capital/stock-side constraints. Strict inequalities. Same side means resize, not liquidation/reopening. New same-side shares pass the new methodology's **distance-from-existing-stop** check; never loosen/reset the stop or retroactively lock the profit of those new shares. Mandatory closing/risk reductions are never canceled because they fail an entry-cost gate.

**Stops** check hourly at 09:35, 10:35, 11:35, 12:35, 13:35, 14:35, 15:35 ET where valid before actual close. Use latest genuinely received completed minute close and past completed-minute-close interval extrema for watermark **only at lawful review**. B uses 14 complete-session *historical* ATR; 6/24 genuine completed-hour favorable-side momentum `M` weighted .6/.4; long `k=2.50+0.40*tanh(M)`, short `k=1.80+0.25*tanh(M)`; profit lock `1-.10*min(1,favorable_gain/.30)`. Long distance cap 2.5%–20% of favorable high, short 2%–15% of favorable low. **C differs only by** `F=1+.15*R*tanh(M)` on the same uncapped distance with legitimate contemporaneous original S2-C `rho=m_hat/b` rank (>=10 genuine peer stocks); on no legitimate C rank, fallback **to that checkpoint's lawful B distance**, count it. The controversial low-R/adverse-M widening is intentionally disclosed and must not be silently fixed after results. Neither C nor B uses signed LSTM predictions.

**Lock state:** one signed, continuous per-ticker stop episode from real flat→nonzero first fill until physically flat; unique first-entry basis for profit protection; distinct per-lot financial bases. Long watermarked stop **never decreases**; short watermarked stop **never increases**. Resizing, partial fills, corporate actions, missing source, year roll and restarts preserve/convert equivalent stop state. At check: process lawful prior fills/mandatory events; check previous locked stop vs **current latest mark**; then if not breached update watermark, distance and monotone stop; check current mark vs new stop; only then send **prospective** exit if crossed. An intrahour dip that recovered before review is not a backdated fill. Once triggered, `EXIT_PENDING` until actual shares closed, with persistent prospective retries; **10-minute new-entry expiry does not cancel mandatory exits**. An R05 paired trade must close its companion leg if one leg closes; missing fills remain real funded risk.

**Hard risk**: total gross ≤100% NAV, long ≤85%, short ≤40%, abs individual name ≤10%, abs sector ≤30%, ≤14 tickers (≤10 long, ≤6 short), 150% short collateral, no recycled short proceeds, 25% running-peak *EOD* marked drawdown breaker (prospective exits, five following complete sessions' discretionary-entry pause), no minimum exposure and no fixed holding-age exit. Never claim 25% guaranteed loss bound or real locates.

**Costs:** conservative **retail** for all 40 hybrid families (old micro-professional results remain incomparable): $0.005/share, cumulative minimum $1/physical external order, adverse 5bp half-spread proxy +5bp impact **per external side**, 2% annual ACT/365 actual physical short borrow. Use the inherited causal +2-minute input availability assumption when no stronger receipt vintage exists; next valid genuine raw-minute opening only after order already stood; <=1% *previously observed* minute-volume participation; 10-minute **entry** expiry; exact partial-fills, split, dividend/short liability and MRK/OGN conditional action rules. Do not run V5 24-scenario stress grid again.

**Terminal 2024:** mark open positions, unpaid claims and liabilities at last lawful price; report unrealized vs realized P&L. No invented 2025 price, no fake 2024 forced close, no reset per year.

## 3. Implementation architecture — reuse once, stream economic states separately

**No new neural fit/forward pass. No extra classifier fitting.** The existing fast engine, one source-backed event clock and shared archived forecasts should be used. Before deciding new code structure, inventory the real modules and current cached data: do **not** guess package paths or rewrite a mature financial engine without necessity.

1. **Single read-only source pass:** select only necessary raw-minute price/volume timestamps/values and existing XNYS/action identifiers; stream months if needed. Build a single aligned `(timestamp, ticker)` accessible event store/pointer. Preserve full source provenance and `available_at`. No 40/240 duplicated price corpora.
2. **Shared feature/cache pass:** causal adjusted-price histories, daily OHLC, 14-session true ranges, 6/24 completed-hour momentum, same-clock rolling volume, native M/R/BN/LULL score kernels, T2/T3 originally saved predictions and `available_at`, original S2-C calibrated `m_hat`, original `b`/floor and contemporaneous `rho` ranks. Cache all 10:35 eligible entry candidates **once per distinct ID and session**; selection cadence then indexes it, never recalculates its historical features repeatedly. Keep full 40-ID availability/blocked mask.
3. **Hourly interval mark summaries:** for each stock and legal check, summarize *genuinely observed completed-minute CLOSES* between checks (last usable closing mark, highest/lowest close, validity/source timestamps). Reuse summaries across books. Do **not** turn interim high/low into a new guaranteed continuously active stop. Keep raw minute lookup for *actual future executable fill* events and corrections.
4. **Independent portfolio state machines:** run six independent books per signal (where valid), possibly in a single vectorized/compiled chronological event loop with shared signals, but preserve separate cash, shares, stop episodes, pending orders, short collateral, borrow, dividends/actions and daily NAV. B and C may diverge after exits; never reuse B shares/P&L as if C were the same physical book.
5. **Sparse persistence:** retain compact per-account daily NAV/exposure/cost/financial bridge, modest aggregated trade and rejections, small sampled actual-source audit traces and tiny ability to deterministic-restart. Do NOT emit per-minute×book parquet, full order journals for every portfolio, hundreds of duplicate OHLCV/forecast copies, giant JSON dumps, daily checkpoints, cloned model checkpoints, plots, dashboards or PDF.

### Budget and runtime policy

- **Final new outputs target ≤30 MB**, **hard ≤100 MB** (count cumulative new child files); **temporary scratch ≤350 MB**, excluding existing source data. Use compressed Parquet/Zstandard (or existing installed compressed alternatives), compact schema and shared caches. Report actual bytes, not guesses. Do not delete any protected file to save space.
- Aim for peak experiment **RSS below ~1.25 GiB** and explicitly monitor; if nearing **2 GiB**, stop launching additional books until streaming/mmap sharing fixes memory, **without changing the financial model**. The known previous rapid experiments consumed less than about a gigabyte RSS; this is an initial engineering target, not proof of available host memory.
- Pilot measurable signal/feature build time, 10–20-session six-lane replay, annual account event throughput, total bytes and peak RSS **before** full economic evaluation. If projected 240-book full run violates budget, reduce duplicated data copies, not trades, hours, years, costs or scientific validation. Batch by strategy/family/year with persistent exact pending positions/stop/cash state across batches; never create independent calendar resets.
- Reuse existing `.venv`/NumPy/Pandas/PyArrow, deterministic source reindex; no unnecessary dependency install or web request; no GPU work, no model fitting, no Git commit/push, no user files modified outside new versioned child namespaces.

## 4. Mandatory staged checks, then execute all feasible accounts

### G0 — Snapshot/contract/source audit (before new returns)

Record branch/HEAD/status, protected input directories and hashes/mtimes; verify original source manifests, model checkpoint, C3, time-lag, exact T2/T3 classifier cards; read every root source. Enumerate 40×6 status placeholders; source-verify every native score and threshold; default `HOLD_TIME` on original later-only M09/R08 unless a real source-native 10:35 variant exists. Freeze all v0.2 numbers before looking at financial outcomes. Make `SOURCE_AND_RUNTIME_PLAN.md` showing reused exact data/caches and no 2025+/2026 reads. Fail closed on systemic nonexistent sources rather than synthetic substitutes.

### G1 — Pure unit/property tests, no new financial results

At minimum test: full 14-prior-full-session ATR; 6/24 genuine full-hour source timing (incl. 09:35), first-hour 10:35, early-close/DST/weekend, no future label or source completeness filter, M09/R08 late-day prohibition, R05 pair atomicity, continuous vs sparse-entry MAD case, classifier score signs, a fully positive signed score panel, existing vs flip vs drop stock selection. Original `q,b,floor` and S2-C model/source IDs must match saved receipts; C rank ties/missing peer fallback; interaction on R,M = -1,0,+1, ±15% and after-clip activity. Finite/nonnegative ATR and legal points required.

Money/state tests: floor-rounded whole shares not ceil, $1 order minimum across multiple partial fills, physical-net versus virtual lots, long and short borrow/collateral, no free short-sale proceeds, no future filled-minute volume capacity, split-adjusted stop/watermark, cash dividend long/short and MRK/OGN signed action, held-lot add/reduce (one stop episode), no wealth creation by resizing, mandatory stop with unfilled exit persistent across days, pair failure partner-exit, 25% EOD breaker + five complete-session entry pause, no EOD guarantee and no fabricated 2025 exit. Test NAV/accounting component identity to original Decimal/tolerance contract.

### G2 — Tiny **source-backed** pilot, technical gate, not P&L selection

Run a fixed 10–20 trading-session source-backed smoke for **two deliberately different strategies**, e.g. one continuous BN-M02 and one sparse R07 (or a documented technically feasible substitute), **all six B/C×three-cadence lanes each**. Include a real overnight boundary; add targeted bounded source fixtures at **MRK/OGN Jun 2021**, a source-backed 2022 split, a 2024 early-close and dividend, and one real partial/unfillable order. Do not calibrate a stop or buy/sell threshold from these outcomes. Verify all daily financial bridges, source chronology, stop response, honest abstention and physical fill. Compare small overlapping simple-engine path to the known inherited engine on an **identical synthetic/real fixed intent** when feasible; distinguish intentional v0.2 policy changes from accounting mismatches. Record projected throughput, RSS, disk budget and source-reading cost.

**Hard full-run gate:** systemic causal/source/financial/stop failures -> `FULL_RUN_HOLD`, do not publish financial scorecards from a faulty engine. A **specific unsupported signal** is individually `HOLD_*` with its six statuses; continue other legitimate strategies. Bin-net attribution previously under `HOLD` may remain `BIN_NET_HOLD` if core full NAV/cost/action totals reconcile; do not report per-bin net benefits.

### G3 — Full *one-shot* explorative run (same Codex task if gates pass)

Run **ALL source-valid** 40 IDs × all **3** cadences × **B/C** with no Stage-1 P&L shortlist. Do not stop after `F4`, do not optimize any parameters, do not halve period, suppress zero-trade names or run only earlier winners. Maintain each account continuously across the legal study years and source validity. Use one $100k account for every lane. Preserve all six statuses for unusable IDs. Report whether full 2021–24 / T2–T3 2022–24 passes and exact count of valid funded books, nontrading valid books and held lanes. Six-lane accounts with different B/C exits must not share financial state. Terminal reports preserve true remaining open liabilities.

### G4 — Compact quantitative report and scientific interpretation

Produce one *primary* all-lane scorecard and one B/C paired comparator using identical algorithm/cadence/years, including negative failures, all statuses and source permits. Every account: net USD and %, final marked NAV, long/short signed-price gross, corporate action value, commission, spread, impact, borrow and other funding, maxDD, Sharpe, Sortino, annual vol, tail ES95, gross/net/long/short exposure, model-covered vs held exposure, #trades,#entry opportunities,#rejections,#stop checks,#new/closed/open positions,#partial/late executions,#days invested, peak single-name/sector, sector/stock and year concentration, 2024 censored ongoing holdings. C: legal rank support, C-B distance-change/locked-level-change/exit-timing-change and fallback counts. Include **2021,2022,2023,2024** annual rows with honest T2/T3 supported subset. Report catastrophic loss/friction flags (historical `HIGH_LOSS_OR_FRICTION`, e.g. modeled cost ≥$50k or DD ≥50%) as **anti-promotion warnings**, not a reason to erase those trials. No invented economic cost-ablation P&L; nonfunded exposure-normalization is explicitly `NONEXECUTED`.

Rank source-valid models primarily by **net funded dollar P&L**, while showing risks/costs/activity, not by the greatest reduction of a losing account. Mark low-evidence winners when profits derive from tiny actual exposure, one/few stock-year outliers, unverified signed corporate action or one lucky exit. Different periods are separate leaderboards. B-vs-C confirms only incremental exit adjustment under shared S2-C sizing; positive C alone is **not proof** of neural forecasting alpha. Historical 2021–24 reused, selected 20 survivors, approximate latency, conditional shorts, action-vintage uncertainty, no broker/NBBO or independent Stage 6 audit; all findings **exploratory**.

## 5. Required exact new output bundle (single immutable run directory)

Write to a unique **NEW** child directory e.g. `reports/experiments/hf20_hybrid_40x3x2_v02_<UTCSTAMP>/` (reuse verified repo convention; no overwrites), using the tightest reusable schema. Minimum artifacts:

```
FROZEN_RUN_CONTRACT.json        # 7 root doc SHA256, code/input/data/forecast bindings, fixed design
SOURCE_AND_RUNTIME_PLAN.md     # existing artifact reuse and memory/disk plan
SIGNAL_SOURCE_AUDIT.csv        # all 40: original code/clock/params, aliases, 10:35 STATUS
GATES_AND_TEST_MATRIX.md       # G0..G4, commands/fixtures/results, hard blockers
LANE_STATUS.csv                # EXACTLY 240 intended status rows; valid/HOLD/NO_TRADE
ALL_ACCOUNT_SCORES.csv         # funded economics with period/group/status; no hidden discarded rows
PAIRED_B_C.csv                 # matched ID/cadence/year and changes; count/coverage not invented
ANNUAL_RESULTS.csv             # all real annual outcomes for valid lanes
EXPOSURE_COST_DIAGNOSTICS.csv  # gross/net/long-short, cost, return and traded support
C_MECHANISM.csv                # C rank legal/fallback, distance and exit behavior
DAILY_NAV.parquet              # compressed account-session NAV/exposure/financial-bridge rows
END_2024_OPEN_BOOKS.csv        # censored open shares/stop, claims and financial mark provenance
SAMPLED_EVENT_TRACES.parquet   # small fixed source-identified sample, no giant journaling
SCREEN_SUMMARY.md              # readable verdict, all-counts, winners/failures and limitations
RESOURCE_AND_INTEGRITY.json    # runtime, peak RSS, new bytes, source pre/post hashes, Git diff
```

If a field requires source resolution not available in a rapid grain, record `UNOBSERVABLE_AT_SAVED_GRAIN` rather than computing a fake value; only assert complete NAV reconciliation from certified actual account bridges. Omit redundant diagnostics files if the same fields are losslessly included in another compact file; retain exact roster/counts and test evidence. No subfolder for each of 240 accounts, no graphical artifacts.

## 6. Non-negotiable preservation and failure protocol

- **Do not alter** original HF20 model, old raw/adjusted price partitions, fitted references, classical derivations, earlier 20×4 accounts, corrected Stage B, T2/T3 classifiers, signed actions, original 18/20 experiment records, or the protected 2026 confirmation files. No overwrites, deletes, cleanup/reset/retime of prior outputs, no new vendor acquisition, no 2025 equity prices, no web, no paper/live execution.
- Do not conflate nominal 240m target return with executable multiweek path risk. An origin target that begins before issuance is not an executable entry. Original S2-C Rank IC is *magnitude rank*, not directional signal.
- True source timing or economic blocker -> stop only affected lanes when isolated, or hold whole financial run when systemic. Report what was actually completed, with counters; never claim `COMPLETE` merely because a script returned a success code.
- Preserve failed technical attempts/read receipts and fixed method version. Technical code patches must have narrowly scoped immutable version changes, rerun affected tests, demonstrate original controls unchanged and state that no economic parameter was chosen after seeing P&L. Do not silently rerun a losing variant with a favorable default.
- No reuse of 2021–24 as independent significance. No claims of positive expected future profit, market-neutral alpha or real executable brokerage fills. Stage 6 and prospective evaluation are **not part of this job**.

## 7. Mandatory final Codex response to the user

After executing the task, report in **one concise handoff**:

1. **What was actually run**: commands/return status, root docs/source/Git hashes, G0–G4 gates, original signal and model IDs used.
2. **Completeness**: 40 core IDs × six planned = 240 intended rows; number valid executed, valid with no trades, HOLD by reason; supported 2021–24 and 2022–24 coverage; total B–C pairs actually comparable.
3. **Profit evidence**: top five **positive net** results if any (or explicitly `NONE`), exact B and C net, Sharpe, drawdown, exposure and cost warnings, by-year long/short contributions and whether C changed exits. Show meaningful negative outcomes too.
4. **Speed/storage**: preparation and full-run time, peak RSS, final/scratch bytes, number of cloned source datasets (must be zero), financial parity/reconciliation results.
5. **Paths**: `SCREEN_SUMMARY.md`, `ALL_ACCOUNT_SCORES.csv`, `LANE_STATUS.csv`, `FROZEN_RUN_CONTRACT.json`, `GATES_AND_TEST_MATRIX.md`, and remaining source/science blockers.
6. **Research verdict**: retrospective exploratory only; no new classifier/LSTM fits, no options, no independent 2026 confirmation or Stage 6.

**Start by reading the root inputs and auditing genuine 10:35/source identity. Then implement the exact v0.2 financial state machine, pilot/measure it, and—if financial/source gates pass—execute every feasible B/C × three-cadence trial in the same Codex run. Do not stop at a plan, do not replace missing native signals with guessed thresholds, and do not use a P&L shortlist.**
