# S2-C free options pilot: result and data quality

**Primary verdict: MODEL_PRICED_OPTIONS_SCENARIO_ONLY.** Observed-data T pilot retained
separately as PARTIAL / HOLD, with no certified full-period S2C portfolio P&L. Q did
not run: no documented historical bid/ask endpoint. No latest snapshot was backdated.
Both strategies and controls were actually evaluated; negative/unknown outcomes remain.

Alpaca expired contract metadata, historical minute bars and historical trades worked
on existing credentials, with no purchase/account change. 276 HTTP attempts,
2,588,503 successful-response bytes; 6,171 TT bar rows over
339 price-observed series, plus 1,698 corroboration
and 7,166 second-endpoint trade rows (overlap possible; not unique executions).
Actual bar observations: 2024-07-02T14:20:00Z through 2024-11-12T19:43:00Z.
Selected identity metadata covers 353 distinct
standard100-share symbols. These are raw trade/aggregate proxies, **not historical
bid/ask or certified OPRA-executable fills**. Billing tier is not independently
verified; successful historical access and zero new purchases are the facts.

The fixed calendar has128 sessions,51 Tuesday/Thursday sessions×3 names=153 candidates
per strategy. Missing past inputs/40-move support and known action masks leave99
causal-ready candidates per strategy. The T source has84 complete A/B reference pairs
across3 names; these are diagnostic coverage, NOT entry eligibility. There remain24
ready-entry package references with unobserved exits inside the fixed10-minute window.
Both primary S2C T accounts encountered such a position and become HOLD; later entries
are stopped, not secretly scored on a future-complete subset. See concrete contract/
date witnesses and complete monthly denominators in CSVs. More calendar dates cannot
repair an already unpriced holding; no profit-driven coverage expansion was performed.
The overall completed-funded Q/T comparison is INSUFFICIENT_OPTIONS_HISTORY even
though the source-only reference count exceeds20. One count-matched B control fully
closes13 packages, below20 and not the LSTM strategy. No unknown exit is assigned zero.

| Tier | Strategy | Selector | Status | Closed | Unpriced | Net USD |
| --- | --- | --- | --- | --- | --- | --- |
| T | A | S2C | HOLD_UNPRICED_EXIT | 3 | 1 | UNPRICED / HOLD |
| T | A | HIST_MAG_CONTROL | HOLD_UNPRICED_EXIT | 3 | 1 | UNPRICED / HOLD |
| T | A | HIST_RANK_COUNT_MATCHED | HOLD_UNPRICED_EXIT | 3 | 1 | UNPRICED / HOLD |
| T | A | ALL_READY | HOLD_UNPRICED_EXIT | 3 | 1 | UNPRICED / HOLD |
| T | A | NO_TRADE | NO_TRADES | 0 | 0 | +0.00 |
| T | B | S2C | HOLD_UNPRICED_EXIT | 2 | 1 | UNPRICED / HOLD |
| T | B | HIST_MAG_CONTROL | HOLD_UNPRICED_EXIT | 8 | 1 | UNPRICED / HOLD |
| T | B | HIST_RANK_COUNT_MATCHED | COMPLETE | 13 | 0 | -2,492.84 |
| T | B | ALL_READY | HOLD_UNPRICED_EXIT | 6 | 1 | UNPRICED / HOLD |
| T | B | NO_TRADE | NO_TRADES | 0 | 0 | +0.00 |
| M | A | S2C | COMPLETE | 32 | 0 | -4,700.54 |
| M | A | HIST_MAG_CONTROL | COMPLETE | 62 | 0 | -9,845.60 |
| M | A | HIST_RANK_COUNT_MATCHED | COMPLETE | 17 | 0 | -2,839.99 |
| M | A | ALL_READY | COMPLETE | 62 | 0 | -9,845.60 |
| M | A | NO_TRADE | NO_TRADES | 0 | 0 | +0.00 |
| M | B | S2C | COMPLETE | 17 | 0 | -2,185.91 |
| M | B | HIST_MAG_CONTROL | COMPLETE | 52 | 0 | -7,151.74 |
| M | B | HIST_RANK_COUNT_MATCHED | COMPLETE | 5 | 0 | -678.45 |
| M | B | ALL_READY | COMPLETE | 65 | 0 | -8,714.47 |
| M | B | NO_TRADE | NO_TRADES | 0 | 0 | +0.00 |

T net values, where present, apply only to complete accounts; known closed-subset
P&L on HOLD books is explicitly uncertified, not an account return. M prices are
virtual European Black–Scholes values on genuine stock observations and frozen F24
forecasts, not listed quotes. Model A/S2C closes32 packages, gross+$131.43 but net
−$4,700.54 after modeled concession/impact and fees. Model B/S2C closes17 packages,
gross+$18.15 but net−$2,185.91. Cash/no-trade wins. Lower loss than native historical
control mainly accompanies fewer funded packages/premium; count-matched controls
fund fewer because costly names fail the same cash cap. It is not evidence that S2C
beats option-implied volatility or improves predictive accuracy.

The model assumes r=q=0, annualized prior20-day realized volatility×1.25 clipped20–90%,
fixed base IV through exit and14-calendar-day virtual expiry; actual calendar theta
and the stock path determine marks. Raw zero-concession model net after fees is
+$48.23 for A and−$26.05 for B, **not executable options profit**. The frozen 9 IV
stress cases and3 friction cases are all published, never selected by P&L. A forecast
of nominal240-minute absolute endpoint movement cannot price a14-day option or
predict its IV change. OPTION_IMPLIED_CONTROL is UNAVAILABLE in both T and M.

Controls: native EWMA magnitude / same historical40median at the fixed1.25/1.5
thresholds; causal daily intent-count rank matching (inherits S2C timing); unconditional
ready exposure; cash. No neural fit/forward, recalibration, direction inference,
post2024 market-price read, options writing, leverage, real orders or Stage6 audit.
All2024 results are repeatedly researched, exploratory, with survivor/action/latency
and hypothetical friction limitations. Raw data stay private; no redistribution
rights or exchange quote accuracy are inferred from a successful request.
