| Strategy | EQUAL net | ROLLING net | EWMA net | S2C net | S2C Sharpe / DD loss |
| --- | ---: | ---: | ---: | ---: | --- |
| MICRO-CROSS | $-26,786.58 | $-27,666.61 | $-27,065.16 | $-27,049.42 | -3.193 / 27.05% |
| LONG-HORIZON-CROSS | $+12,634.70 | $+10,410.35 | $+11,865.93 | $+11,033.23 | 0.603 / 3.87% |

Eight independent continuous $100k MATCHED books; new designs, not old final-three replication.

- **MICRO-CROSS S2C vs EQUAL — S2C_RISK_BENEFIT_ONLY**: net Δ $-262.84; Sharpe Δ +0.083; DD loss Δ +0.263%; ES95 loss Δ +0.019%; gross Δ -0.006%; price Δ $-297.71; signed actions Δ $+0.00; costs Δ $-34.87.
- **MICRO-CROSS S2C vs ROLLING_RISK — S2C_INCREMENTAL_POSITIVE**: net Δ $+617.19; Sharpe Δ +0.072; DD loss Δ -0.617%; ES95 loss Δ -0.006%; gross Δ +0.001%; price Δ $+614.61; signed actions Δ $+0.00; costs Δ $-2.58.
- **MICRO-CROSS S2C vs EWMA_RISK — S2C_INCREMENTAL_POSITIVE**: net Δ $+15.74; Sharpe Δ +0.089; DD loss Δ -0.016%; ES95 loss Δ +0.013%; gross Δ -0.005%; price Δ $-26.64; signed actions Δ $+0.00; costs Δ $-42.38.
- **LONG-HORIZON-CROSS S2C vs EQUAL — S2C_RISK_BENEFIT_ONLY**: net Δ $-1,601.47; Sharpe Δ -0.039; DD loss Δ +0.210%; ES95 loss Δ -0.025%; gross Δ -0.033%; price Δ $-1,586.56; signed actions Δ $-3.81; costs Δ $+11.11.
- **LONG-HORIZON-CROSS S2C vs ROLLING_RISK — S2C_INCREMENTAL_POSITIVE**: net Δ $+622.89; Sharpe Δ +0.009; DD loss Δ +0.155%; ES95 loss Δ +0.022%; gross Δ +0.006%; price Δ $+627.31; signed actions Δ $+12.33; costs Δ $+16.75.
- **LONG-HORIZON-CROSS S2C vs EWMA_RISK — S2C_RISK_BENEFIT_ONLY**: net Δ $-832.69; Sharpe Δ -0.009; DD loss Δ +0.009%; ES95 loss Δ -0.024%; gross Δ -0.077%; price Δ $-792.68; signed actions Δ $-5.92; costs Δ $+34.09.

MICRO-CROSS: EQUAL mean gross 9.02% (SHORTFALL), EWMA_RISK mean gross 9.01% (SHORTFALL), ROLLING_RISK mean gross 9.01% (SHORTFALL), S2C_RISK mean gross 9.01% (SHORTFALL). Exposure is measured from every received-mark RTH interval, with exact known/unknown minute denominators. Common missing inputs block all four refreshes; integer shares, source gaps, fill latency, liquidity and mandatory hard-cap trims can lower deployment. The target was not used as a performance filter. Weight differences and threshold-suppressed updates are saved; daily near-term weights are not a multiday variance forecast.

LONG-HORIZON-CROSS: EQUAL mean gross 8.67% (SHORTFALL), EWMA_RISK mean gross 8.71% (SHORTFALL), ROLLING_RISK mean gross 8.63% (SHORTFALL), S2C_RISK mean gross 8.63% (SHORTFALL). Exposure is measured from every received-mark RTH interval, with exact known/unknown minute denominators. Common missing inputs block all four refreshes; integer shares, source gaps, fill latency, liquidity and mandatory hard-cap trims can lower deployment. The target was not used as a performance filter. Weight differences and threshold-suppressed updates are saved; daily near-term weights are not a multiday variance forecast.

Positive net is not uniformly positive incremental S2C value. Every comparator and worsened metric remains visible; losses are not hidden. Difference attribution includes signed actions and costs; own-top-two omissions and constant exposure normalizers are nonexecuted arithmetic descriptors. Physical paths can diverge despite identical directional intent; large realized gross differences (>5percentagepoints) are HOLD for comparative benefit claims. Full CSVs include absolute control and S2C metrics, yearly differences and exposure/turnover denominators.

The 13:30 micro240minute forecast extends beyond planned flat time. Long direction may persist for weeks/months while weights repeatedly use a240minute magnitude proxy. Forecast calibration uses genuine archived endpoint outcomes, after execution only; last accepted forecast-bin P&L is a different, actual marked holding-window statistic. Original causal prefix median exists; prefix20th percentile does not, so LULL_BIN20_UNAVAILABLE is explicit. Model magnitudes are neither signs, probabilities, IV nor multiday variance.

Costs are hypothetical fixed raw-print concessions, not observed NBBO. Shorts/locates/margin are conditional academic assumptions, not verified executable rights. Original retrospective actions, five-session conditional CIL and market-price/receipt limitations persist. Carried accounting marks are explicitly stale when sources are absent; no market bars are manufactured. Unfilled exits/censored end2024inventory and unpaid signed claims remain visible. No2025stock price was read.

This survivor-selected2021–2024sample has been repeatedly investigated. These are exploratory descriptions, not fresh independent OOS confirmation or statistical superiority. No Stage6 independent execution audit or optional parameter/architecture/universe search. No optional reversed-direction control or dynamic-gross branch was run. Friction sensitivities are NONEXECUTABLE unchanged-order add-backs because changed fees could change cash, sizing and fills.

## Deployment interpretation

See [SCIENTIFIC_INTERPRETATION.md](SCIENTIFIC_INTERPRETATION.md) for the actual 196/2003 and 3/998 source-gate coverage, late-2024 LONG funding, concentration, cost-driven deltas and the unresolved high-exposure objective. Eight completed accounting books do not establish a continuously funded high-exposure test.
