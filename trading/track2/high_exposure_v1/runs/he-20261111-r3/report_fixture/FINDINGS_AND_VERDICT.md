| Strategy | EQUAL net | ROLLING net | EWMA net | S2C net | S2C Sharpe / DD loss |
| --- | ---: | ---: | ---: | ---: | --- |
| MICRO-CROSS | $-520.11 | $-582.65 | $-568.20 | $-594.34 | -11.021 / 0.59% |
| LONG-HORIZON-CROSS | $+0.00 | $+0.00 | $+0.00 | $+0.00 | N/A / -0.00% |

Eight independent continuous $100k MATCHED books; new designs, not old final-three replication.

- **MICRO-CROSS S2C vs EQUAL — S2C_NO_BENEFIT**: net Δ $-74.23; Sharpe Δ -0.711; DD loss Δ +0.074%; ES95 loss Δ +0.009%; gross Δ -0.013%; price Δ $-74.28; signed actions Δ $+0.00; costs Δ $-0.04.
- **MICRO-CROSS S2C vs ROLLING_RISK — S2C_RISK_BENEFIT_ONLY**: net Δ $-11.69; Sharpe Δ -0.230; DD loss Δ +0.012%; ES95 loss Δ -0.008%; gross Δ -0.022%; price Δ $-11.88; signed actions Δ $+0.00; costs Δ $-0.19.
- **MICRO-CROSS S2C vs EWMA_RISK — S2C_RISK_BENEFIT_ONLY**: net Δ $-26.14; Sharpe Δ -0.268; DD loss Δ +0.026%; ES95 loss Δ -0.000%; gross Δ -0.022%; price Δ $-25.96; signed actions Δ $+0.00; costs Δ $+0.18.
- **LONG-HORIZON-CROSS S2C vs EQUAL — S2C_NO_BENEFIT**: net Δ $+0.00; Sharpe Δ N/A; DD loss Δ +0.000%; ES95 loss Δ +0.000%; gross Δ +0.000%; price Δ $+0.00; signed actions Δ $+0.00; costs Δ $+0.00.
- **LONG-HORIZON-CROSS S2C vs ROLLING_RISK — S2C_NO_BENEFIT**: net Δ $+0.00; Sharpe Δ N/A; DD loss Δ +0.000%; ES95 loss Δ +0.000%; gross Δ +0.000%; price Δ $+0.00; signed actions Δ $+0.00; costs Δ $+0.00.
- **LONG-HORIZON-CROSS S2C vs EWMA_RISK — S2C_NO_BENEFIT**: net Δ $+0.00; Sharpe Δ N/A; DD loss Δ +0.000%; ES95 loss Δ +0.000%; gross Δ +0.000%; price Δ $+0.00; signed actions Δ $+0.00; costs Δ $+0.00.

MICRO-CROSS: EQUAL mean gross 22.72% (SHORTFALL), EWMA_RISK mean gross 22.73% (SHORTFALL), ROLLING_RISK mean gross 22.73% (SHORTFALL), S2C_RISK mean gross 22.71% (SHORTFALL). Exposure is measured from every received-mark RTH interval, with exact known/unknown minute denominators. Common missing inputs block all four refreshes; integer shares, source gaps, fill latency, liquidity and mandatory hard-cap trims can lower deployment. The target was not used as a performance filter. Weight differences and threshold-suppressed updates are saved; daily near-term weights are not a multiday variance forecast.

LONG-HORIZON-CROSS: EQUAL mean gross 0.00% (SHORTFALL), EWMA_RISK mean gross 0.00% (SHORTFALL), ROLLING_RISK mean gross 0.00% (SHORTFALL), S2C_RISK mean gross 0.00% (SHORTFALL). Exposure is measured from every received-mark RTH interval, with exact known/unknown minute denominators. Common missing inputs block all four refreshes; integer shares, source gaps, fill latency, liquidity and mandatory hard-cap trims can lower deployment. The target was not used as a performance filter. Weight differences and threshold-suppressed updates are saved; daily near-term weights are not a multiday variance forecast.

Positive net is not uniformly positive incremental S2C value. Every comparator and worsened metric remains visible; losses are not hidden. Difference attribution includes signed actions and costs; own-top-two omissions and constant exposure normalizers are nonexecuted arithmetic descriptors. Physical paths can diverge despite identical directional intent; large realized gross differences (>5percentagepoints) are HOLD for comparative benefit claims. Full CSVs include absolute control and S2C metrics, yearly differences and exposure/turnover denominators.

The 13:30 micro240minute forecast extends beyond planned flat time. Long direction may persist for weeks/months while weights repeatedly use a240minute magnitude proxy. Forecast calibration uses genuine archived endpoint outcomes, after execution only; last accepted forecast-bin P&L is a different, actual marked holding-window statistic. Original causal prefix median exists; prefix20th percentile does not, so LULL_BIN20_UNAVAILABLE is explicit. Model magnitudes are neither signs, probabilities, IV nor multiday variance.

Costs are hypothetical fixed raw-print concessions, not observed NBBO. Shorts/locates/margin are conditional academic assumptions, not verified executable rights. Original retrospective actions, five-session conditional CIL and market-price/receipt limitations persist. Carried accounting marks are explicitly stale when sources are absent; no market bars are manufactured. Unfilled exits/censored end2024inventory and unpaid signed claims remain visible. No2025stock price was read.

This survivor-selected2021–2024sample has been repeatedly investigated. These are exploratory descriptions, not fresh independent OOS confirmation or statistical superiority. No Stage6 independent execution audit or optional parameter/architecture/universe search. No optional reversed-direction control or dynamic-gross branch was run. Friction sensitivities are NONEXECUTABLE unchanged-order add-backs because changed fees could change cash, sizing and fills.
