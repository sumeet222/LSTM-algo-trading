# Do frozen LSTM-informed long/short equity policies generalize?

## Abstract

We evaluated five preselected stock-selection policies with physical long and short positions across 20 U.S. equities. Each policy had earned positive after-cost returns in the repeatedly examined 2021–2024 development period. Only one earned a positive 2025 return. All five lost money over the available first quarter of 2026, whether funded from scratch or continued from December. Exposure, source availability and the distribution of gains between longs and shorts explain why a technically repeatable model prediction need not yield repeatable portfolio profits.

## Design and development

The experiment began with 40 native signals, three selection cadences and two trailing-exit methods. The prior 216 feasible S2-C books and 648 classical sizing controls provided development context. Prompt 1 fixed ten native ID/cadence pairs and tested 120 funded intervention books against 20 archived references. The six prespecified interventions covered short confirmation, a global short stop, long confirmation, a wider long stop, larger long allocation and one full combination. A promotion needed at least $750 more net profit, 0.05 more Sharpe, at most 0.75 percentage points worse drawdown, and nonnegative annual changes in at least two of four years, with funding and two-sided participation intact. No later-year result entered this selection.

Only 308 of 1,318 qualifying losing short stop-outs showed the prespecified favorable ten-session diagnostic outcome. The locked short-stop alternative used a 1.55 ATR intercept. The earlier 216-book screen found short price losses before costs in 195 books. These diagnostics motivated a single bounded short confirmation and stop comparison. Repeated use of development data limits inference even with fixed search boundaries.

| Frozen native rule | Schedule / exit | Intervention kept | 2021–24 net on $100,000 |
|---|---|---|---:|
| BN-D04, prior 20-session range location | First session each week / C | Long NAV coefficient 0.075 | $16,168.20 |
| M05, opening-range breakout | Every fourth session / B | Both confirmations, 2.85 long and 1.55 short intercepts, 0.075 long coefficient | $15,512.33 |
| MICRO-CROSS-60, first-hour return relative to peers | First session of alternating weeks / B | 2.85 long ATR intercept | $15,818.19 |
| M04, gap confirmed by first-hour return and volume | Every fourth session / B | Original rules | $3,354.49 |
| BN-D05, ten sessions of overnight minus intraday return | Every fourth session / B | Short relative-six-hour confirmation | $11,703.92 |

The cadence anchor was January 4, 2021. BN-D04 used twice the prior close's clipped location in its prior 20-session range minus one. BN-D05 summed log(open/previous close) minus log(close/open). MICRO-CROSS-60 subtracted the median of at least eight other valid first-hour returns. These continuous signals admitted the native top or bottom five subject to ten finite names, positive MAD and robust z thresholds of +0.50 and −0.85. M05 required a received price strictly outside the completed first half-hour range by 5 bp and a valid volatility scale. M04 required absolute gap z of at least one, same-direction first-hour movement and above-average received cumulative volume. The confirmations compare six completed-hour returns with a leave-one-out median of at least ten eligible peers. They apply only on a new entry. The signed freeze snapshot preserves the exact functions and thresholds.

## Neural predictor and portfolio mechanics

For each legal stock-slot forecast, the target was \(m=|\log(P_{t+240}/P_t)|\) in scheduled XNYS trading minutes. A 48-by-16 own-stock FT16 sequence and ten calendar features entered the 6,572-parameter original F24 model. The restricted fit ended September 29, 2023. The latest calibration label matured at 19:32 UTC on December 29, 2023. The frozen scale was 0.00617444719514992. C3 applied factors 1.116060942657516 for intraday endpoints and 1.1827459536995002 for overnight endpoints. Endpoint geometry came from the exchange calendar. Observing the endpoint price was unnecessary for issuance. Historical movements used in features and controls entered only after their own maturity and receipt.

The signed native rule selected the side. The model supplied \(q=\mathrm{clip}(b/\max(\hat m,m_{floor}),0.5,1.5)\) with fixed stock-and-slot references. The tentative absolute target was \(NAV\min(0.10,cq)\). The usual long and short coefficients were 0.06. The initial F24 overlap gave zero maximum forecast error for 20 original evaluation keys and 140 frozen input-only forecasts. A later independent feature rebuild reproduced 140 exact input hashes in December 2024. Forward inference generated 34,749 of 34,820 2025 opportunities and 8,535 of 8,540 2026 opportunities. This was chronological transfer of an old annual-fold model.

At 10:35 ET the engine evaluated eligible candidates or resized ongoing holdings. Resizes had to exceed both 20% and $1,000. New tickets needed $2,000 and estimated round-trip costs below 35 bp. Seven hourly reviews tested received marks against a one-way stop before updating it. Distances used the preceding 14 full-session ATR and signed 60/40 scaled six- and 24-hour momentum. Long and short default intercepts were 2.50 and 1.80, with momentum slopes 0.40 and 0.25. Method C applied the received cross-sectional magnitude rank interaction to the uncapped distance, with lawful B fallback. Stops, open inventory, pending orders, claims and collateral persisted across year-end.

Every book began with $100,000. Gross, long, short, single-name and sector caps were 100%, 85%, 40%, 10% and 30% of NAV. Physical whole-share fills used a subsequent genuine minute open and at most 1% of previously observed minute volume. A 10-minute discretionary entry expiry coexisted with persistent mandatory exits. Fill-bar future volume never sized the order. The book charged a cumulative $1 per order minimum or $0.005 per share, 5 bp each for spread and impact per side with adverse cent rounding, and 2% ACT/365 short borrow with 150% collateral. Signed dividends accrued at ex-date and settled on the scheduled pay date. A 25% marked drawdown triggers a five-session entry pause. The evaluation retained the original zero cash carry.

## Later-period evidence

| Frozen policy | 2025 net | 2025 Sharpe | 2025 max DD | 2026 carried net | Carried Sharpe / max DD | 2026 fresh net | Fresh Sharpe / max DD | Combined net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BN-D04 W1-C S1 | $0.00 | undefined | 0.00% | −$1,174.09 | −1.94 / 1.42% | −$1,174.09 | −1.94 / 1.42% | −$1,174.09 |
| M05 F4-B J1 | −$1,871.32 | −0.62 | 2.89% | −$938.60 | −1.02 / 2.04% | −$1,403.68 | −1.54 / 2.02% | −$2,809.93 |
| MICRO-CROSS-60 W2-B L2 | +$1,231.58 | 0.37 | 2.98% | −$1,276.43 | −1.73 / 1.97% | −$1,499.63 | −2.25 / 2.14% | −$44.85 |
| M04 F4-B BASE | −$1,296.66 | −0.74 | 1.85% | −$410.29 | −1.26 / 0.81% | −$412.34 | −1.27 / 0.80% | −$1,706.95 |
| BN-D05 F4-B H1 | −$1,181.10 | −0.29 | 3.85% | −$386.61 | −0.47 / 1.60% | −$593.36 | −0.73 / 1.54% | −$1,567.70 |


Across the four active 2025 policies average gross exposure ranged from 4.83% to 17.78%. All four had negative short contributions. M05's long gains were outweighed by short losses. In early 2026 its shorts contributed positively on both starting conventions while its longs lost money. In the weekly BN-D04 policy, complete prior high/low data and the ten-name quorum eliminated every 2025 candidate. This distinction between source coverage, forecast availability and actual invested capital matters for interpreting the modest absolute drawdowns.

For the combined MICRO-CROSS-60 path, S2-C net was −$44.85 at 17.12% average gross. EQUAL, EWMA and ROLLING net were −$1,160.46, +$349.81 and +$3,503.71 at 27.50%, 14.82% and 24.15% gross. All methods had the same morning admission counts in these later periods. The controls experienced different risk, subsequent positions, stops and costs. Exposure-matched attribution was outside the registered design. BN-D04 also used neural ranks in its C exit, including its classical-sizing control accounts.

## Measures, evidence and limits

Close-to-close returns include the first change from assigned capital or the previous year's funded NAV. Sharpe annualizes the daily arithmetic mean and sample standard deviation by √252 with zero risk-free return. Sortino uses the root mean squared negative part of all daily returns. Expected shortfall uses the worst ceiling of 5% of sessions, reported as a loss. Drawdown includes starting equity. Average exposure uses measured regular-session minutes. Stock, sector and side tables attribute components to the same funded book. The signed NAV bridge had a maximum absolute discrepancy below $1.2 × 10⁻²¹ for 7,440 account-days. Daily and monthly ledgers include cash-only periods.

The development period was selected repeatedly. An incidental 2025 annotation predated the five-policy freeze. After the policy/model lock, a public search for a 2025 dividend returned later 2026 Merck dividend metadata before the 2025 performance receipt was sealed. Those later terms and yield did not enter any forecast, sizing choice, trading ledger or comparison. Raw 2026 price processing began after the 2025 receipt. Both later periods carry access-history qualifications. The matching original source stops at March 31, 2026, and the five correlated policies do not support a statistical significance or live profitability claim.

Other limits include survivor selection, retrospective source/action vintages, unmeasured latency and locates, and modeled adverse execution prices. A profitable historical backtest depended on both information availability and the portfolio's exposure path. The later-period findings support reporting model parity, accounting integrity and the negative replication outcome as separate conclusions.

## Replication

Use the recorded environment and commands in [RUN_COMMANDS.md](RUN_COMMANDS.md). The exact contracts, bundle identities and reference values are in [P2_PRE_OUTCOME_LOCK.json](P2_PRE_OUTCOME_LOCK.json). The row-level score, cost, side, source and inventory tables and their hashes are indexed in [HANDOFF_QA.json](HANDOFF_QA.json).
