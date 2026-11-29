# What changed after development?

| Frozen native | 2021–24 | 2025 | Q1 2026 carried | Q1 2026 fresh |
| --- | --- | --- | --- | --- |
| BN-D04 | 16.17% | 0.00% | -1.17% | -1.17% |
| M05 | 15.51% | -1.87% | -0.96% | -1.40% |
| MICRO-CROSS-60 | 15.82% | 1.23% | -1.26% | -1.50% |
| M04 | 3.35% | -1.30% | -0.42% | -0.41% |
| BN-D05 | 11.70% | -1.18% | -0.39% | -0.59% |

**Model skill persisted; the funded gains did not.** Relative to the stock/slot reference, the original-fold, 2025 and Q1 2026 MSE reductions were 19.1%, 19.1% and 17.3%. Magnitude rank IC weakened, and MAE rose from 69.61 bp to about 72.37 bp. The switch from historical fold vintages and scientific eligibility to hourly F24 transfer matters. [Forecast evaluation](LSTM_FORECAST_EVALUATION.md)

**MICRO-CROSS-60 had the strongest development Sharpe, 1.03**, with a 15.82% gain, 3.37% maximum drawdown and 22.74% average gross. M04's drawdown was marginally smaller at 3.34%, alongside a 3.35% gain and 0.38 Sharpe. MICRO-CROSS was the only profitable book in 2025 (+$1,231.58). Its carried Q1 loss of $1,276.43 put the continuous book $44.85 below initial capital. All five lost money under both Q1 starting conventions. [Period scorecard](tables/PERIOD_SCORECARD.csv)

**The failure changed sides.** In 2025, 108 of 168 matched long entries moved favorably at 10 sessions, compared with 36 of 94 shorts. Two books show the cost of the short direction particularly clearly. M05 lost $3,406 in short raw price before costs, and M04 lost $1,901. BN-D05 also had negative short price P&L, while costs turned its small positive long price contribution into a long net loss. In carried Q1, 18/55 observed long entries and 13/25 shorts were favorable. M05 shorts contributed +$704 and longs −$1,643. These are correlated episodes within funded books. [Direction after entry](figures/entry_direction.png) · [Side bridge](figures/side_contributions.png)

**Stops sometimes surrendered subsequent gains and sometimes protected capital.** Across 153 measured long stop exits in 2025, the median subsequent 10-session signed move was +2.01%. For 46 measured long exits in carried Q1 it was −0.68%. Post-exit prices were unknown when the trade closed. Pre-exit adverse excursions, fill costs and the availability of capital all matter to an attainable counterfactual. [Loss-stop paths](figures/stop_cost_of_waiting.png)

**A source gate explains one entire year.** BN-D04 required ten names with 20 complete prior daily highs and lows. Its 52 weekly 2025 panels contained 2–9. It placed no trade, earned 0% and had undefined Sharpe. Five of thirteen Q1 weekly pools cleared the quorum. This prevented exposure even though 4,992/5,000 stock-level morning forecasts were ready in 2025. [Opportunity gate](figures/bn_d04_gate.png)

**Sizing changed exposure, and the historical advantage was conditional.** On the full later MICRO-CROSS path, S2-C lost $44.85 at 17.12% average gross, equal sizing lost $1,160.46 at 27.50%, rolling risk gained $3,503.71 at 24.15%, and EWMA gained $349.81 at 14.82%. Three AVGO availability differences qualify the original 2024 controls. Every BN-D04 control retains its neural C exit. [Matched funded controls](tables/CLASSICAL_FUNDED_COMPARISON.csv)

**Short hedging remains a counterfactual question.** In 2025 MICRO shorts gained on 25 of 125 down-NAV days even though their annual net was −$1,389. M05 shorts gained on 11 of 119 down days. These observations establish some contemporaneous offsets. They cannot establish what the drawdown or ES would have been with different collateral, capital, and orders. The optional long-only funding experiment was omitted to keep this pass on the actual approved books. [Hedge-day receipts](tables/HEDGE_AND_WORST_DAYS.csv)

The 2021–24 period was repeatedly used to choose these five. The 2025 annotation and 2026 Merck disclosure qualify the later evaluations. Evidence ends March 31. Future research could separate how well sizing allocates a fixed gross budget from how well the unsigned model ranks movement. That comparison would need a prospective design.
