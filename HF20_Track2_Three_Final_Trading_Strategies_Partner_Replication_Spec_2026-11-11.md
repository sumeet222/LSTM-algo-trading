# HF20 Track 2 — Partner Replication Specification: Three Selected Equity Trading Strategies

**Version:** 1.0 — 11 November 2026  
**Audience:** A project partner implementing the strategies on a **different stock universe and/or historical equity dataset**  
**Status:** **Research replication handoff**, not an independently validated trading recommendation  
**Selected strategies:** `R01-A` (intermediate-momentum, H85); `M04-T480` (confirmed opening-gap continuation, fixed 480 scheduled trading minutes); `R07-PERSIST` (volatility-compression channel breakout, H85 with two valid daily failure checks).  
**Optional extension:** Frozen S2-C LSTM risk sizing versus equal, rolling-magnitude and EWMA-magnitude controls.

> **Reproducibility limitation:** This document is consolidated from the surviving strategy menus, frozen five-candidate Codex specification, and executed-results handoffs supplied in the HF20 project. **The actual executable Python strategy modules, JSON configuration values, individual source caches and original trade journals are not attached to this document.** Values explicitly supported by the project records are stated as such. Several *inherited, implementation-specific choices* are deliberately marked **SOURCE-CHECK REQUIRED**; they must be extracted from the original tested strategy registry/code before claiming an **exact** reproduction. Do not quietly substitute a plausible default and call it identical. A partner can implement a close *portable research variant* from this document alone, but exact historical policy parity requires those listed source artifacts.

---

## 1. What is being replicated, and what is not

### 1.1 The three distinct directional hypotheses

| Strategy | Type | Directional idea | When new positions may be initiated | Intended exit logic |
|---|---|---|---|---|
| **R01-A** | Retail/low turnover | Cross-sectional **six-minus-one-month** momentum; buy relative winners and short relative losers | **One scheduled full-session decision per ISO week**, typically the first valid 10:30 a.m. ET decision | Native signal/weakening/reversal, trailing and risk exits; **maximum 10 trading sessions**; **H85** new-entry budget |
| **M04-T480** | Micro/intraday-to-overnight | Continue an opening price gap **only after first-hour price and volume confirmation** | Predeclared legal hourly origins **10:30, 11:30, 12:30 ET** (`slots 1–3`), after input availability | Planned **fixed 480 scheduled exchange trading minutes**; risk/other mandatory closes may occur earlier; **NOT the dynamic V3 M04 policy** |
| **R07-PERSIST** | Retail/low turnover | Breakout of a prior price channel following low historical volatility | **Once weekly**, same retail scan convention | Native dynamic exits, but channel-failure `EVENT_RESOLVED` exit needs **two distinct valid completed daily checks**; mandatory exits and **10-session maximum** unchanged; **H85** budget |

The strategies' **direction is not predicted by the LSTM**. The original LSTM predicts the **magnitude** of an endpoint move and was introduced only as a **position-size overlay** in a later experiment.

### 1.2 Transfer to another universe

- Replace the fixed original 20-name panel with a **predeclared, dated point-in-time investible universe** (or explicitly disclose a retrospective survivor roster). Freeze the inclusion/rebalancing rule, stock identifier mapping and eligible exchange schedule **before** inspecting the new test outcomes.
- Apply exactly the same formulas, fixed numerical parameters, eligible-time rules, source thresholds and portfolio constraints to the new names. If a 20-name-specific requirement cannot sensibly transfer (e.g., number of qualifying stocks or peer count), write a separate **versioned transfer amendment before evaluating results**; never silently rescale based on profits.
- For the original U.S. equities, XNYS trading-calendar geometry was used. For other exchanges replace the session/calendar adapter and maintain causality, opening intervals, holidays, early closes, DST and action-adjustment conventions.
- The original project used 20 *surviving* stocks. Better transfer research should avoid that survivorship design. Bankruptcy/delisting, ticker changes, corporate events and missing symbols need an as-of eligibility policy, not post-hoc exclusion.

### 1.3 Original study context (not transferable performance guarantees)

The selected protocols arose from extensive **2021–2024 exploratory** testing (1,005 XNYS sessions) and cannot be called untouched out-of-sample discovery. In the original fixed roster the **parent stand-alone** directional-account net P&L, each from `$100,000` and after the applicable assumed costs, was approximately:

| Original parent account, **not a paired sizing comparison** | Net 2021–2024 | Interpretation |
|---|---:|---|
| `R01-A` V3/H85 | **+$10,488.39** | Exposed to significant name and tail concentration; top two contributing names more than account net gain |
| `M04-T480` V2/fixed | **+$1,454.02** | Very limited positive exploratory result; distinct from losing V3 M04 dynamic-exit arm |
| `R07-PERSIST` V3/H85 + confirmed failure | **+$445.41** | Sparse and concentrated; sensitive to execution assumptions |

In the later **four-arm common-opportunity** sizing study, each directional strategy's reference `EQUAL` account can be **different** from these parent results because the common candidate universe requires causal readiness of every sizing control. **Never compare the parent figure to a matched LSTM figure as if all trades were identical.** The exact matched results appear in §9.

---

## 2. Common input contract and clock conventions

### 2.1 Minimum raw inputs

1. **Regular trading-hours minute bars per stock**: timestamp (explicit start/end semantics), open/high/low/close, volume, symbol/security ID, data source, revision/provenance and observed/available timestamps where recorded.
2. **Daily session aggregates / past completed sessions**: consistently split-adjusted (or split-consistent) prices for returns and signals; true daily highs/lows for channel/range calculations; session volume, with correct corporate-action unit interpretation.
3. **Exchange calendar**: every valid regular/short session, exact open and close, DST, holidays, exceptional closures, scheduled-minute index and completed-session index.
4. **Corporate actions**: split ratio/effective date, dividends with ex-date/pay date and amounts, spin-offs and reorganizations when present, identifier histories, as-of-known timestamp or explicit retrospective-data qualification.
5. **Optional external constraints**: point-in-time short borrow availability and rates, trading halts. If unavailable, declare conditional shorting with a precommitted financing/borrow scenario; do not claim actual locates.
6. **Only for S2-C overlay**: original own-stock 48×16 FT16 historical feature producer, ten CLOCK inputs, original annual checkpoint/config/C3 calibration, original phase recipe/normalizers and prefix risk-reference values or an explicitly separate *new-universe* risk-reference procedure.

Historical minute OHLCV **cannot establish actual NBBO quotes or broker fills**. All prior reported financial performance is a source-backed *price-proxy simulation*.

### 2.2 Two distinct price bases

- **Signal price basis:** Split-consistent past prices and returns. A pre/post-split comparison must never create a spurious momentum/gap/channel trigger. Do not adjust historical prices for dividends in an unexamined way that introduces future corporate-action knowledge into historical signals. Label point-in-time limitations of any retrospectively adjusted dataset.
- **Economic accounting basis:** Actual **raw share-unit price** at simulated execution and raw position quantities; corporate actions are applied separately to shares, cash, obligations and basis. **Never mix adjusted LSTM/feature prices with raw-share cash accounting.**

### 2.3 Timing and causality

For U.S. equities, the original HF20 scheduler enumerated seven nominal intraday origins on a normal day:

`09:30, 10:30, 11:30, 12:30, 13:30, 14:30, 15:30 ET`.

Only a strategy's own legal subset creates entry opportunities. The source input can arrive after the nominal time. The initial **receipt-delay assumption was 2 minutes** (not measured vendor latency), with processing duration modeled as zero; use actual later receipt if known. Input for the 09:30 opening reference is the **completed 09:30–09:31 minute**, not a tradable instantaneous 09:30 tick. The actual decision must be after *all* required input intervals have completed and become available.

**Execution convention:** Submit a simulated order only after its decision. The next eligible and actual **valid raw minute bar opening** can be used as an execution proxy **only if the order was already effective before that minute began**. The bar-opening price is learned later, when the bar arrives; it may not be used to choose that same order's sign, priority, size, acceptance or cancellation. If the intended minute lacks a qualified bar, an already standing order remains pending until the next qualified minute, within the permitted entry lifetime. Do **not** shift a later bar's timestamp backward or treat an absent bar as a known unfilled/canceled broker order.

The previously approved **new-entry expiry was nominal origin +10 wall-clock minutes**. Exits cannot be fabricated at a missing bar; hold and retry using actual later eligible prices with costs/carry and unresolved-exit reporting. The order-lifetime and event-posting details require implementation-level checks for precise parity.

**Scheduled trading minutes** exclude market closures, nights, weekends and holidays. `480 scheduled minutes` is *not* eight continuous wall-clock hours, and a 10-session maximum is not ten calendar days. An exit decision's time, its executable order time and the eventual observed/posted fill must be recorded separately. Do not use prices beyond the permitted study cutoff; an entry whose intended terminal event is outside the source period needs a prespecified calendar-based treatment.

---

## 3. Strategy A — R01-A: intermediate-term momentum, conservative entry headroom

### 3.1 Formation signal and ranking

Let `D` denote the index of the **most recently completed trading session** preceding a weekly entry decision (the original code's index alignment must be checked). For security `i`, compute

\[
J_{i,D}=\log\left(\frac{C^{\mathrm{sc}}_{i,D-22}}{C^{\mathrm{sc}}_{i,D-126}}\right),
\]

where `C^sc` is a consistently split-adjusted/split-consistent daily close. This is approximately the **six-month momentum excluding the most recent month**. Do not accidentally compute a five-session return (the failed V5 strategy was different).

- Original **hypothesis menu**: rank stocks by `J` cross-sectionally, **long the top two positive** scores and **short the bottom two negative**, subject to sufficient currently eligible names and the online entry budget. Do not invent a forced long or short if no score of the corresponding sign exists.
- **Exact executed rank count, any minimum cross-sectional support, tie-breakers, threshold standardizer and already-held-name treatment:** **SOURCE-CHECK REQUIRED** in the original Rapid V3 R01 signal module/registry. The menu is a design description, subordinate to the executed policy.
- Inputs must come from completed sessions. Refresh the weekly decision score at that legal decision, but preserve any predeclared frozen weekly cache and no-trade/missingness rule.

### 3.2 Entry cadence and H85 risk reserve

- One weekly opportunity: originally the **first full regular XNYS session with a valid 10:30 ET decision**, respecting the source-ready frontier. ISO-week schedule, no weekly reset of cash or existing lots.
- Conservative **retail** cost and budget mode; at most **five new physical external entry orders per ISO week** across the entire strategy account (see §6). Opposing legs physically net; order counters are for external market orders, not each virtual cohort.
- Each new origin/vintage has a nominal maximum allocation budget of **20% of marked NAV**, subject to cash, fees, existing virtual gross/reservations and the name cap. `H85` reduces **new intended commitments** to 85% of the original eligible budget. It **does not relax the 10% per-stock hard name cap** or any compulsory liquidation rule. In general the actual budget is smaller than `0.85 × 20% NAV` when capacity is already consumed.
- Whole shares, original order priority and no redistribution after caps. Retail minimum candidate external notional was **$2,000**; under-cap smaller intended orders can be rejected, not forced to borrow cash to meet the minimum.
- Do not duplicate an already open same-side security position unless the executed strategy specifically authorizes it. New positions coexist with older virtual cohorts and compete for account capital.

### 3.3 Exit policy — *dynamic*, not a fixed 240-minute exit

An R01 lot may remain open until a discretionary causal exit, a hard marked-risk event or its **10-trading-session maximum age**. The V3 research design used daily **completed and received** monitoring (not a new entry scan):

- A decisive reversal of the native R01 relative-strength/rank signal, with the executed hysteresis policy;
- Weakening of aligned signal strength sufficiently below the entry score and original entry eligibility threshold;
- A causally updated volatility-adjusted trailing level (original V3 design proposed `2 ×` a historical volatility/ATR-like distance); a trigger is **not** a guaranteed stop-price fill;
- Expiry at maximum 10 completed XNYS sessions;
- Mandatory risk/short/solvency/action events, which **always** supersede optional holding decisions.

**SOURCE-CHECK REQUIRED**: exact implemented R01 reversal buffer, weakening predicate, normalized score/scale, trailing basis and refresh, minimum age, cooldown, how 10-session age is indexed, and order priority when multiple reasons occur. **Do not replace these with an arbitrary textbook moving-average exit and claim R01-A parity.**

### 3.4 What distinguishes R01-A

It is **H85**, *not* the alternate `R01-B` H100 one-`v20` pre-entry stress reserve. The latter is a separate portfolio-construction variant tested in the project, not one of the three selected final strategies. Neither is an S2-C risk model.

---

## 4. Strategy B — M04-T480: confirmed opening-gap continuation

### 4.1 Opening gap and completed first-hour confirmation

For the current session `d`, define a split-consistent log gap

\[
g_{i,d}=\log\frac{O^{\mathrm{sc}}_{i,d}}{C^{\mathrm{sc}}_{i,d-1}}.
\]

Use an opening **observation** backed by a completed and received opening minute, not an unknowable 09:30 instantaneous execution price. Define a past-only standardized gap `z_gap = g/σ_gap,past` (with original missing/zero-scale handling). Once the first hour is mature, compute

\[
r^{\mathrm{open}}_{i,d}=\log\frac{P^{\mathrm{sc}}_{i,\mathrm{end\ of\ first\ hour}}}{O^{\mathrm{sc}}_{i,d}},
\]

and the current completed cumulative volume ratio relative to the same relevant prior-clock reference `V_ratio`.

**Executed entry identity supported by the final project freeze:**

1. `abs(z_gap) >= 1`;
2. `sign(r_open) == sign(g_gap)` and both signs nonzero;
3. Causally completed cumulative volume ratio `V_ratio > 1`;
4. Eligible original **slots 1–3**, nominally `10:30, 11:30, 12:30 ET` on a full day, with all required minute intervals actually received;
5. Direction `s = sign(g_gap)` (long an upward gap with confirming continuation; short a downward gap with confirming continuation).

The original research menu proposed standardized strength such as `min(|g|/σ_gap, |r_open|/σ_open)`; **verify whether this exact quantity, the volume ratio baseline/window and the tie-breaker were actually used in M04 V2/T480**. No re-estimation of a missing scaler using future OOS data.

### 4.2 Holding / execution — this is specifically `T480`

- **Fixed nominal horizon of 480 scheduled exchange trading minutes**, not four hours, not a wall-clock 8-hour timer. The original V2 funded horizon arm is authoritative for whether its scheduled endpoint is anchored to nominal signal origin or actual entry; **SOURCE-CHECK REQUIRED** on this small but consequential point.
- The position is intended to remain until that planned endpoint, **unless an original mandatory marked-risk, corporate-action, short-recall, terminal-source or solvency event requires a prospective earlier exit**.
- **Do not attach V3 M04 discretionary dynamic weakening, event-resolution or trailing-stop logic.** Do not attach the later **two-event-check failure confirmation**: that change was explicitly tested and worsened results.
- Orders are priced at subsequent causally valid raw minute bar proxies with the micro cost model in §6; positions can remain overnight when the calendar endpoint crosses a session boundary.
- Micro mode allows **up to six new physical external orders per trading session**, subject to original eligible sources, rank/strength selection, 1% prior-volume participation and portfolio limits. A given signal is not permission to open duplicate same-side cohorts without a frozen exception.

### 4.3 Why this distinction matters

The positive original historical M04/T480 result came from an **isolated fixed-horizon V2 test**. Later V3 M04 and later two-check M04 use different exit mechanisms and are **not** interchangeable or an automatic upgrade.

---

## 5. Strategy C — R07-PERSIST: compressed-volatility channel breakout

### 5.1 Entry filter and breakout signal

The original research menu specifies a deterministic entry hypothesis:

1. Compute a prior-data realized-volatility proxy `RV10_i` over **ten completed sessions**;
2. Compute the **20th percentile** of a **60-session historical reference distribution** of that volatility proxy, with all source windows fully mature before the decision;
3. Recognize a compression state if current completed `RV10` is below the past-only reference quantile;
4. Define the **highest high / lowest low of the preceding 20 completed sessions** as the past-known channel bounds `H20` and `L20`;
5. Enter long if a currently observed and received price qualifies as an upside breakout, short if it qualifies as a downside breakout, with a frozen price/buffer and candidate-ranking rule.

**Important evidence boundary:** Those lookbacks and percentile values are documented in the **early R07 research menu**, but the original **executed** V3 config has priority. Confirm the realized-volatility definition (close-close vs high-low; `sqrt` and annualization), whether the 60-session window refers to percentile *observations* or their underlying data support, channel price basis and **exact entry breakout threshold/buffer** from the actual registry/code. These details are **SOURCE-CHECK REQUIRED** before asserting exact replication. A new universe may lack 60+ mature sessions: abstain, do not fill thresholds with future outcomes.

### 5.2 Retail schedule, H85 and dynamic monitoring

- Use the same **once-per-ISO-week first eligible full-session 10:30 ET decision** and **five-new-external-orders weekly budget** as other retail strategies. This is an entry scan; monitoring existing holdings may occur daily.
- Adopt the **H85** new-entry-vintage budget with unchanged 10% per-name cap, 20% maximum per vintage before H85, 100% virtual gross and physical net caps, own-cash constraints and mandatory liquidation.
- Compression is **entry-only**. **Do not exit just because volatility rises after a breakout**—expansion is compatible with the directional hypothesis.
- Native causal exit logic monitors the original channel/breakout level, decisive reversal or weakening, trailing levels, maximum age and hard risk events. Maximum planned hold **10 trading sessions**.

### 5.3 The defining `PERSIST` refinement

At entry, **freeze the original breakout channel boundary**. The original R07 discretionary channel-failure exit used a **5 basis-point band** around the frozen channel. `R07-PERSIST` changes **only this discretionary `EVENT_RESOLVED` / channel-failure exit**:

- A channel-failure observation qualifies only at a valid, completed and received **full-session daily monitoring checkpoint**, using the original failure predicate and the appropriate frozen breakout boundary;
- Require **two valid distinct completed daily checks** satisfying the failure predicate before issuing the discretionary exit. Do not count the same observation twice, combine two readings from the same session, or manufacture a full-session check on an early close;
- Missing/stale/unsupported checks **do not count as a successful confirmation**; the recorded final targeted R07 specification uses consecutive *valid* failure checks; **verify the precise reset/skip policy in executed code**;
- **Signal reversal, weakening, trailing stop, mandatory risk, borrow recall, corporate events and maximum 10-session age** remain independently operative and may close the lot before the second failure confirmation;
- The qualifying monitor may cause a **later** exit order; no retroactive fill at the monitor-price bar.

**Never conflate this with the separate R07 V2 fixed three- or five-session horizon variants.** Those were investigated but are **not** the selected `R07-PERSIST` algorithm.

---

## 6. Common portfolio construction, risk, order economics

### 6.1 Separate books and limits

- For replication comparisons create **one independently funded account per directional strategy × sizing arm × evaluation population**. Original account starts at **$100,000 USD**, runs without weekly/yearly resets, and carries cash, dividends, shorts, overlapping lots and debts continuously.
- Allow long and short securities conditionally. Maintain **virtual per-origin cohorts** for signal attribution while sending only the **net physical order** per ticker at the applicable physical execution time.
- No leverage from short proceeds: restricted short-sale proceeds stay restricted in cash. Do not add them to NAV twice.
- Hard constraints in the original project: `<= 20%` marked NAV for a new vintage, `<= 10%` aggregate name gross, `<= 100%` aggregate virtual gross including pending reservations, and `<= 100%` absolute physical net exposure. Preserve fee/commission buffers, own-cash capacity, short constraints, pending orders and forced prospective liquidation on marked breaches.
- **H85** for R01-A and R07-PERSIST means `0.85 ×` the budget *otherwise eligible under original constraints*; it is not a relaxation of the hard caps.
- Whole-share rounding is toward zero. Don't redistribute leftover capital after hitting caps unless the executed account contract explicitly requires it. Rank eligible proposals by the frozen strategy strength and deterministic tie breaker; rank only among signals known at that decision time.
- The same-side duplicate suppression, risk-trigger liquidation order, partial fill attribution, previously open lot reservation, exact margin/headroom treatment and initial allocation denominator must be read from the original source modules for bitwise/behavioral parity. **SOURCE-CHECK REQUIRED**.

### 6.2 Mode-specific transaction-cost rules

| Cost / execution item | `MICRO_PRO` (M04-T480) | `RETAIL_CONSERVATIVE` (R01-A, R07-PERSIST) |
|---|---|---|
| Commission | **Hypothetical** `$0.002` per external traded share, **no ticket minimum** | `$0.005` per external share, **cumulative $1 minimum per physical external order** (partial fills do not each get a new minimum) |
| Price concession / half-spread proxy per external side | `h = clip(0.0003 × clip(v20/v60, 0.5, 2), 0.0001, 0.0006)` (1–6 bps), with `v20/v60` sourced from completed prior data | Constant 5 bps per external side **plus** specified adverse cent rounding of share execution prices |
| Additional impact per external side | `j = clip(0.0001 × clip(v20/v60,0.5,2) × sqrt(((abs(q)/ADV20)/0.0001)), 0.000025, 0.0005)` (0.25–5 bps) | Fixed 5 bps per external side |
| Minimum candidate external order notional | No retail `$2,000` rule | `$2,000` initial filter, subject to caps/whole-share rounding; may reject otherwise good-looking signals |
| Entry budget | At most **6** new physical external entry orders per XNYS day | At most **5** per ISO week |
| Borrow (conditional) | 2% annualized baseline on **physical net short notional**, ACT/365 over wall-clock time | Same |
| Funding | 0% baseline under no borrowed-cash leverage; funding scenarios separate | Same |
| Participation | 1% of **previously observed, received** minute volume when capping new orders | Same |

`v20`, `v60`, `ADV20` must be built from past completed sessions with the original lookback/missingness/units, not today’s as-yet-unobserved volume. The micro `h` and `j` are **assumed incremental concessions on raw minute trade prints**, not a verified midpoint bid/ask spread. A raw print may already embody some spread; the historical simulation's total friction could therefore be conservative. Keep the price reference and modeled incremental concession separate so it is not double-charged.

Base physical fill price for a buy: `P_raw_open × (1 + h + j)` plus any executed round-to-cent convention. For a sell: `P_raw_open × (1 − h − j)`; the exact sequencing of retail cent rounding vs percentages, and cumulative fee-floor treatment, must match original code for exact cents. An internal transfer between virtual cohorts uses the *same observed after-the-event raw reference* and **no fictitious external fees**. Only net external quantity pays modeled external costs. A fill does **not** occur before source and order chronology permit it.

Borrow cost should accrue using actual elapsed calendar seconds, including weekends, e.g. `rate × marked physical net short notional × seconds/(365×86400)` with the original event/mark/rate segmentation and appropriate claim settlement. Interest/financing and dividends must never be silently treated as observed zero when unknown.

### 6.3 Corporate-action/accounting requirements

Keep a physical inventory and separate virtual lot books. At ex-dividend dates accrue a **signed** cash receivable or payable based on actual physically held shares; on payment date settle it once. Process splits/mergers/spinoffs without confusing adjusted input prices with raw economic prices; capture fractional entitlements, assignment and short liabilities, using verified sources or separately documented conditional assumptions. Do not make an unknown merger/spinoff an unexplained price loss or simply erase the asset.

For the original MRK/OGN event, the historical research used a signed **one OGN per ten MRK** entitlement and conditional fractional cash-in-lieu convention; this is a **source-specific validation fixture**, not a generic ratio for other companies/universes.

The account reconciliation identity is economic, not an alpha formula:

`Net account P&L = signed raw-price trading P&L + signed corporate-action value − external commissions − execution concessions − market impact − borrow − funding`.

Reconcile this to `NAV_final − NAV_initial`, including all priced terminal claims and inventory. Distinguish gross winners and losers before execution costs from net outcomes; avoid double subtraction of concessions already embedded in executed cash.

---

## 7. Partner implementation blueprint (portable, compact)

### 7.1 Suggested modules and shared state

```text
replication/
  universe.py           # date-as-of symbol eligibility; identity and exchange
  source.py             # minute/daily data, available-at time, action vintages
  calendar.py           # completed sessions, 7 origin slots, scheduled minutes
  features_daily.py     # rolling log returns, gaps, RV10, history quantile, H20/L20
  features_intraday.py  # opening reference, first hour, volume ratio
  strategies/
    r01_h85.py          # R01-A score, weekly ranking, dynamic exit adapter
    m04_t480.py         # confirmed gap, 480-scheduled-minute planned exit
    r07_persist.py      # compression breakout + two-daily-channel-failure checks
  portfolio.py          # H85/vintage/name/physical+virtual gross, own cash
  execution.py          # eligible future raw-minute proxy, costs, missing bars
  actions.py            # split, dividend, reorganization and borrow carry
  sizing.py             # EQUAL and optional ROLLING/EWMA/S2C
  runner.py             # chronological event loop, independent strategy books
  audit.py              # logs, hashes, identities, leakage and exact parity gates
  outputs/
```

The split is illustrative; the partner can use their existing backtest framework if its events and constraints meet the same contract.

### 7.2 Causal event-loop pseudocode

```python
for event in exchange_calendar_and_market_event_stream:
    # Apply only events and market data that have actually matured/arrived.
    source_state.accept_completed_observations(event)
    account.apply_due_actions_and_known_rate_carry(event)
    account.mark_known_inventory(event)

    # Pending orders use only order state established BEFORE the eligible bar.
    execution.process_eligible_source_bars_and_pending_orders(event)
    account.reconcile_after_fills(event)

    # Forced prospective liquidations take precedence over discretion.
    for account in accounts:
        if account.has_marked_solvency_or_risk_breach():
            account.submit_future_effective_risk_reduction(event)

    # Entry scanning is strategy-specific: weekly R01/R07 or slots 1–3 M04.
    for account, strategy in accounts_and_strategies:
        if strategy.is_valid_exit_monitor(event, source_state):
            for lot in account.open_virtual_lots():
                strategy.update_exit_state_from_received_inputs(lot, event)
                account.submit_future_effective_exit_if_triggered(lot, event)

        if strategy.is_valid_new_entry_scan(event, source_state):
            candidates = strategy.make_candidates_from_past_and_received_data(event)
            selected = strategy.rank_select_and_filter(candidates, account)
            proposals = account.apply_hard_caps_and_H85_if_applicable(selected)
            account.submit_future_effective_net_external_orders(proposals, event)

    account.write_compact_end_of_session_ledger_and_integrity_checks(event)
```

Real replay code must impose a deterministic intra-event ordering and prevent using a just-completed fill/reference to decide an impossible same-time order. This pseudocode is a **conceptual event structure**, not a byte-identical implementation of the original event kernel.

### 7.3 Do not overfit across universes

Do not modify a volatility threshold, name-count ranking, daily monitor time, risk cap, candidate order quota, stop multiple or holding period because the new universe's early results look poor. Any economically necessary universe adaptation should be justified *before* reading the evaluation outcome and documented as `TRANSFER_POLICY_vN`, with the untouched original specification retained as the comparison.

---

## 8. Optional original S2-C position-sizing overlay (separate from the three alphas)

The final original model was a **shared own-stock LSTM** with `48×16` FT16 stock history, `10` CLOCK features, hidden size `32` and `6,572` parameters. It was trained on the **absolute** log return between a nominal origin and the endpoint **240 scheduled trading minutes later**. Three auxiliary **signed** heads were training aids, **not approved directional alpha**. C3 yields a calibrated forecast `mhat_i,t >=0` of **absolute endpoint log return**, not price direction, option IV, conditional variance or risk for a full 10-day hold.

The previous risk-sizing interface used a positive historical slot/stock/fold reference `b` and positive `m_floor`, with candidate multiplier

\[
g_{i,t}=\operatorname{clip}\left(\frac{b_{i,h}}{\max(\widehat A_{i,t},m_{\mathrm{floor},i,h})},\;0.5,\;1.5\right).
\]

The original `b/m_floor` were fit strictly from a **2019 training-prefix reference**, with stock/slot/fold association and maturity checks; a concrete original recipe was `b = median` of nonnegative matured 240-minute magnitudes and `m_floor = max(10^{-6},0.25b)` for supported groups (minimum support 40). These risk parameters are **not** the neural feature floors/scalers and not the C3 factors.

Paired controls in the completed sizing study:

- `EQUAL`: multiplier `g=1` on the same causally eligible comparison opportunities.
- `ROLLING_RISK`: a causal same-slot 60-observation median of **fully matured 240-minute absolute endpoint returns**, minimum 40 complete observations.
- `EWMA_RISK`: causal EWMA **RMS** of the same 60 matured observations, decay `0.94`, seed from the first squared observation; minimum 40.
- `S2C_RISK`: frozen C3 magnitude forecast plus original `b/m_floor` and clip.

**Crucial matched-population rule:** define `MATCHED_4ARM` from *decision-time input availability* of the directional signal and every risk-control reference, **not future return completeness or a scored-results table**. Also report arm-specific `ATTAINABLE` opportunities, which will not necessarily be paired across arms. Freeze the entry policy, capital book and directional exits identically; different sizes legitimately lead to different later fills/capital and exposure.

For a **different universe**, the original weights can sometimes be evaluated as a research *domain transfer* because the LSTM uses own-stock features, but original feature standardization, stock-dependent calibration and the 2019 `b` reference are not automatically valid. If those artifacts cannot be legally shared or do not cover the partner's stocks, the partner can reproduce the **three directional strategies only**, and should label any new model/recalibration as a new experiment—not a reproduction of the original S2-C sizing study. A 480-minute or 10-session trading rule is **not** a 240-minute risk target.

---

## 9. Original benchmark numbers for regression checks (NOT expected on new data)

### 9.1 Parent strategies (different opportunity sets)

As §1.3, original standalone policy results were `R01-A +$10,488.39`, `M04-T480 +$1,454.02`, `R07-PERSIST +$445.41`; selected because of an explicitly exploratory procedure, not proven independent alpha.

### 9.2 Later common-opportunity, four-arm results

Each entry below is **2021–2024 net USD P&L** from its own `$100,000` continuous account and its original **four-arm matched opportunity subset**:

| Directional strategy | EQUAL | ROLLING_RISK | EWMA_RISK | S2C_RISK |
|---|---:|---:|---:|---:|
| **R01-A** | −8,981.08 | −7,968.61 | −7,703.25 | −8,276.07 |
| **M04-T480** | +2,606.13 | +1,718.00 | −2,567.51 | −2,036.51 |
| **R07-PERSIST** | +1,895.02 | +2,984.09 | +2,318.84 | +3,111.78 |

The reported risk metrics for the matched `EQUAL → S2C` arms were:

| Directional strategy | Sharpe EQUAL → S2C | Sortino EQUAL → S2C | Max drawdown loss EQUAL → S2C | Mean regular-hours virtual gross/NAV EQUAL → S2C |
|---|---|---|---|---|
| **R01-A** | −0.654 → −0.605 | −0.889 → −0.808 | 11.508% → 12.493% | 11.819% → 11.283% |
| **M04-T480** | +0.232 → −0.162 | +0.365 → −0.246 | 6.160% → 7.264% | 7.826% → 7.948% |
| **R07-PERSIST** | +0.389 → +0.602 | +0.586 → +0.977 | 2.261% → 2.088% | 1.732% → 1.597% |

**Interpretation limits:** S2-C improved matched R01 and R07 versus equal P&L, but hurt M04. R01 max drawdown worsened even as Sharpe and total losses improved. For R07 the **~$128** gain over rolling magnitude sizing was mostly a signed corporate-action difference, not a compelling raw-price alpha uplift; some drawdown benefit reflected lower exposure. On the reused original survivor set, no robust positive directional baseline or significant S2-C superiority over all classical controls was established. **These numbers are regression targets only when the partner possesses the same source data, symbol set, code/version, cost policy and archived model artifacts.** On a different stock universe their values should not match.

---

## 10. Exact-replication gaps and required source-to-spec verification

The documents available for this handoff **do not expose** several implementation choices. The partner must obtain the **executed original strategy source/registry** or a certified values-only export for the following, and place the resolved values in a versioned `REPLICATION_PARAMETER_LOCK.json` **before** looking at new-universe profits.

| Area | Known from research records | **SOURCE-CHECK REQUIRED for exact parity** |
|---|---|---|
| R01 formation | Six-minus-one-month log close ratio; weekly scan; relative longs/shorts; H85; 10-session max | Actual top/bottom count, rank support, scoring/ties, trailing units/strength, hysteresis and cooldown, session indexing, default share and fee reserves |
| M04 formation | `abs(gap_z)>=1`, aligned first-hour continuation, volume ratio `>1`, original slots 1–3, T480 | Definition and history of gap/first-hour standardizer, cumulative-volume reference, strength/rank priority, exact T480 origin/entry anchoring, how repeated origins avoid duplicated same-side orders |
| R07 formation | Historical low-volatility compression, 20-session channel, weekly breakout | Exact `RV10` formula, 60-session percentile implementation and minimum support, precise entry price/breakout buffer, rank thresholds and priority |
| R07 exit | Known entry-frozen channel; 5-bp channel failure; two valid distinct daily confirmations; 10-session maximum | Exact threshold inequality, monitor timestamp/price, consecutive-valid reset on missingness, other weakening/reversal/trailing exit predicates, age and cooldown semantics |
| Both retail accounts | H85; 5 physical external entries/week; 10% name/20% vintage/100% gross; $2k min candidate; retail conservative costs | Exact ranking when long/short budgets conflict, internal-cross/partial rules, budget exhaustion, forced-liquidation ordering |
| Micro account | 6 external entries/session; assumed dynamic concession/impact; 480 scheduled minutes | Exact cent-rounding/cost sequencing, all dynamic capacity/cancellation boundary semantics |
| Data and actions | Split-consistent features, raw economic prices, XNYS geometry, 2-min assumed receipt | Vendor interval labels, causal receipt implementation, ex-/pay-date action source and point-in-time accessibility, special-action and missing-bar statuses |
| S2-C overlay (optional) | 48×16+10 original model; 2019 b/floor; rolling60/EWMA .94; four-arm match | Actual original checkpoint file hashes, annual fold associations, fitted recipe/scaler/C3 coefficients, per-stock new-universe feasibility and calibration |

### 10.1 Exact source artifacts to request from the project owner

- The frozen executed `R01`, `M04`, `R07` **strategy code and their actual registry/config JSON**, including Rapid V2/T480, Rapid V3/H85 and final-targeted R07 two-check policy — or a source-verified export of every referenced parameter and policy branch.
- Executed rapid backtest engine modules for signals, account/risk, order netting, execution/event timing, fees/impact, actions/borrow and tests; and the **code/config content-hash manifest**.
- `FIVE_ALGORITHM_FROZEN_SPEC.md` and `FIVE_ALGORITHM_REGISTRY.json` from the actually executed final-five Codex run, if present; their signed/hash-bound parameter audit may resolve several gaps.
- **Only if numeric parity on identical data is intended:** full original source/canonical OHLCV and corporate-action revision, XNYS calendar/version, original control/matched sample identities, saved daily/account and order receipts.
- **Only if transferring LSTM sizing:** original annual S2-C checkpoint/normalizer/C3 bundles, `original_bundles.json`, 2019 risk-reference manifest and original input-only feature code. Respect rights and keep sensitive/provider data private.

If these aren't available, mark the result `PORTABLE_HYPOTHESIS_REPLICATION` or `INDEPENDENT_ADAPTATION` as appropriate; **never claim exact R01-A/M04-T480/R07-PERSIST parity** based solely on this explanatory document.

---

## 11. Mandatory partner validation checklist

### Phase A — lock inputs and policies **before** studying results

- [ ] Freeze universe membership/identifiers, exchange calendar and test start/end; identify any survivor/delist/IPO bias.
- [ ] Freeze source access, quote/bar provenance, action history, interval and `available_at` conventions.
- [ ] Freeze `R01-A`, `M04-T480`, `R07-PERSIST` numeric registry from original executed evidence; if a SOURCE-CHECK item remains unavailable, label the replication non-exact and seal a portable default.
- [ ] Freeze each strategy's distinct mode costs, schedule, horizon, entry budget, risk caps and missingness policies.
- [ ] Designate development, walk-forward and untouched confirmation periods without consulting future outcomes; preserve an audit ledger of research decisions.

### Phase B — causal feature/unit tests

- [ ] Mutating prices and actions *after* a particular decision cannot change the features, sign or allocation for that earlier decision (except for explicitly documented retrospective-data corrections in a historical research setting).
- [ ] Missing opening minute, incomplete first hour, half-day, DST, holiday, weekend, split boundary, late receipt and 2024 year-end all work correctly.
- [ ] R01 uses only past completed closes and an actual once-weekly decision, not a future close or repeated hourly entries.
- [ ] M04 requires **all** gap, price and volume confirmation conditions; planned T480 does not acquire dynamic V3 exits.
- [ ] R07 compression is entry-only; only two distinct valid full daily failed-channel observations satisfy its modified event exit, with hard risks still enabled.
- [ ] A submitted order precedes its simulated fill; a missing minute cannot be manufactured, backdated or retroactively canceled with hindsight.

### Phase C — accounting and fairness tests

- [ ] Whole shares and named/vintage/gross limits; no hidden leverage/recycling short proceeds; H85 only scales new entry budget.
- [ ] Long/short cash, stock splits, ordinary dividends, special actions, borrow across nontrading days and unresolved exits reconcile to actual marked NAV.
- [ ] Physical net order commissions charged once; no virtual-cohort double fees; internal transfers are ex-post accounting only.
- [ ] Original selected policy and any risk-sized variant use identical directional candidate rules. Label matched-input versus arm-specific attainable opportunities.
- [ ] Export gross winning/losing trade dollars, aggregate gross price, action value, commissions, price concession, impact, borrow, funded P&L, turnover, risk exits, realized holding and unused cash. Require exact financial bridges.
- [ ] Compare original policy vs copied policy on a small **identical input fixture** and assert decision/hold/rejection/exit trace parity before moving to a different universe.

### Phase D — reporting

- [ ] Report all three policies regardless of loss. Each has separate annual and cumulative NAV, long/short, ticker, entry clock, overnight and exit-reason breakdown.
- [ ] Report gross and net exposure-normalized economics, Sharpe, Sortino, max drawdown, expected shortfall, costs, worst five winners/losers and profit concentration.
- [ ] Report cost sensitivities as separate controlled research cases; do not choose the favorable one after seeing outcomes.
- [ ] Document both `SOURCE-CHECK REQUIRED` values finally resolved and remaining limitations, code/source hashes and all deviations from the original.
- [ ] **Do not treat repeated 2021–2024 exploration as untouched significance or a prospective deployment demonstration.**

---

## 12. Final handoff summary

These **three final directional policies are different trading algorithms**, not three variants of one generic momentum rule:

1. `R01-A`: weekly **6−1 month cross-sectional return ranking**, H85 conservative portfolio entry sizing, **dynamic multiday exits** and 10-session maximum.
2. `M04-T480`: **opening-gap continuation with completed first-hour and volume confirmation**, intraday-hourly eligible entry scans, **fixed 480-scheduled-minute planned exit**, micro-cost assumptions.
3. `R07-PERSIST`: weekly **volatility-compression channel breakout**, H85 entry budget, **two-valid-daily-check confirmed channel failure** plus independent other dynamic/risk exits, 10-session maximum.

A partner may copy all three onto another stock universe if the **causal clocks, portfolio budgets, security-unit rules, and executed strategy parameters** are preserved. If any authoritative implementation detail is not recoverable, make the adaptation explicit before testing rather than inventing a false exact-replication claim. The frozen S2-C forecasting model, when available, is a separate **unsigned 240-minute risk-sizing overlay**, not the directional component of any strategy.