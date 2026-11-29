# MICRO-CROSS-60_W2-B_L2

![Policy portrait](../figures/profile_MICRO-CROSS-60.png)

The initial 60-minute stock return is compared with its available peer median. The selected wider long stop earned $4,904 more than the archived same-exit BASE in development. In 2025 long net contribution outweighed short losses. Both sides lost money in carried Q1.

**Frozen rules.** W2 cadence, B exit, L2 arm. Long/short notional coefficients 0.060/0.060, ATR intercepts 2.85/1.80, six-hour confirmation False/False. Each morning q review uses the unsigned 240-minute magnitude. The B exit uses the ATR/momentum stop without the neural rank adjustment.

| Window | Net | Return | Sharpe | Max DD | Mean gross | Entries / closes |
| --- | --- | --- | --- | --- | --- | --- |
| Development | $+15,818.19 | 15.82% | 1.03 | 3.37% | 22.74% | 465 / 455 |
| 2023–24 zoom | $+9,086.32 | 8.51% | 1.14 | 2.79% | 24.96% | 245 / 244 |
| 2025 | $+1,231.58 | 1.23% | 0.37 | 2.98% | 17.07% | 73 / 67 |
| 2026 carried | $-1,276.43 | -1.26% | -1.73 | 1.97% | 17.31% | 25 / 27 |
| 2026 fresh | $-1,499.63 | -1.50% | -2.25 | 2.14% | 13.72% | 25 / 21 |

### Side and trade quality

| Window | Side | Entry / close / open | Net wins / classified | Price wins / classified | Mean gain $ | Mean loss $ | Median sessions |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Development | LONG | 272 / 267 / 5 | 122/266 | 116/266 | 385 | -189 | 13 |
| Development | SHORT | 193 / 188 / 5 | 67/188 | 69/187 | 218 | -153 | 6 |
| 2023–24 zoom | LONG | 138 / 138 / 5 | 63/137 | 60/138 | 418 | -194 | 13 |
| 2023–24 zoom | SHORT | 107 / 106 / 5 | 36/106 | 38/106 | 265 | -149 | 7 |
| 2025 | LONG | 49 / 45 / 4 | 0/1 | 17/45 | — | -106 | 13 |
| 2025 | SHORT | 24 / 22 / 2 | 3/6 | 9/20 | 66 | -234 | 5 |
| 2026 carried | LONG | 17 / 17 / 4 | 1/2 | 5/17 | 1492 | -76 | 8 |
| 2026 carried | SHORT | 8 / 10 / 0 | 0/4 | 0/10 | — | -78 | 4 |
| 2026 fresh | LONG | 17 / 13 / 4 | 0/1 | 3/13 | — | -74 | 8 |
| 2026 fresh | SHORT | 8 / 8 / 0 | 0/6 | 0/8 | — | -79 | 4 |

Dollar summaries cover uniquely attributable closes. Price winners use external first/last fills. An empty denominator means there was no classified outcome. Final inventory stays marked.

### Actual forecast use

| Window | Entries | Median q | At 0.50 | Mean forecast % | Favorable at 10 sessions / observed |
| --- | --- | --- | --- | --- | --- |
| Development | 465 | 0.59 | 139 | 0.859 | 256/458 |
| 2025 | 73 | 0.59 | 17 | 0.986 | 38/69 |
| 2026 carried | 25 | 0.50 | 12 | 0.959 | 8/20 |
| 2026 fresh | 25 | 0.50 | 12 | 0.959 | 8/20 |

### Identified extremes

| Design | Identified rank | Ticker | Side | Entry | Exit | Net |
| --- | --- | --- | --- | --- | --- | --- |
| development | highest | TSLA | LONG | 2021-10-11 | 2021-11-09 | $+2,660.20 |
| development | lowest | TSLA | LONG | 2024-07-29 | 2024-08-05 | $-933.14 |
| continuous | highest | JNJ | LONG | 2025-04-21 | 2026-03-23 | $+1,491.96 |
| continuous | lowest | TSLA | SHORT | 2025-05-05 | 2025-05-09 | $-351.46 |
| fresh | highest | AMZN | SHORT | 2026-02-09 | 2026-02-20 | $-24.03 |
| fresh | lowest | CSCO | SHORT | 2026-03-09 | 2026-03-10 | $-134.76 |

Later extremes rank the observed dollar subset. The [top/bottom table](../tables/TOP_AND_BOTTOM_TRADES.csv) gives the observed pool, possible signed-price rankings and separate annual windows. Read alongside the [shared magnitude evaluation](../LSTM_FORECAST_EVALUATION.md) and [side attribution](../tables/SIDE_METRICS.csv).
