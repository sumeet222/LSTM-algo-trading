# BN-D05_F4-B_H1

![Policy portrait](../figures/profile_BN-D05.png)

The native divergence score sums ten prior overnight gap returns less their intraday returns. H1 vetoes a new short unless its past six-hour return trails the eligible peer median. In 2025 long raw price P&L was roughly flat and short raw price P&L was negative. Carried Q1 short gains partly offset long losses.

**Frozen rules.** F4 cadence, B exit, H1 arm. Long/short notional coefficients 0.060/0.060, ATR intercepts 2.50/1.80, six-hour confirmation False/True. Each morning q review uses the unsigned 240-minute magnitude. The B exit uses the ATR/momentum stop without the neural rank adjustment.

| Window | Net | Return | Sharpe | Max DD | Mean gross | Entries / closes |
| --- | --- | --- | --- | --- | --- | --- |
| Development | $+11,703.92 | 11.70% | 0.62 | 8.41% | 27.40% | 629 / 620 |
| 2023–24 zoom | $+11,801.14 | 11.81% | 1.29 | 4.24% | 30.50% | 312 / 313 |
| 2025 | $-1,181.10 | -1.18% | -0.29 | 3.85% | 17.78% | 92 / 89 |
| 2026 carried | $-386.61 | -0.39% | -0.47 | 1.60% | 14.50% | 26 / 26 |
| 2026 fresh | $-593.36 | -0.59% | -0.73 | 1.54% | 14.42% | 27 / 24 |

### Side and trade quality

| Window | Side | Entry / close / open | Net wins / classified | Price wins / classified | Mean gain $ | Mean loss $ | Median sessions |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Development | LONG | 470 / 465 / 5 | 186/465 | 190/465 | 309 | -157 | 10 |
| Development | SHORT | 159 / 155 / 4 | 49/155 | 53/154 | 214 | -122 | 6 |
| 2023–24 zoom | LONG | 231 / 233 / 5 | 105/233 | 107/233 | 324 | -158 | 11 |
| 2023–24 zoom | SHORT | 81 / 80 / 4 | 29/80 | 30/80 | 244 | -144 | 7 |
| 2025 | LONG | 74 / 71 / 3 | 1/4 | 25/65 | 412 | -130 | 11 |
| 2025 | SHORT | 18 / 18 / 0 | 0/7 | 5/18 | — | -175 | 6 |
| 2026 carried | LONG | 21 / 21 / 3 | 0/1 | 4/21 | — | -94 | 8 |
| 2026 carried | SHORT | 5 / 5 / 0 | 2/3 | 2/5 | 317 | -39 | 8 |
| 2026 fresh | LONG | 22 / 19 / 3 | 0/1 | 4/19 | — | -96 | 8 |
| 2026 fresh | SHORT | 5 / 5 / 0 | 2/3 | 2/5 | 317 | -39 | 8 |

Dollar summaries cover uniquely attributable closes. Price winners use external first/last fills. An empty denominator means there was no classified outcome. Final inventory stays marked.

### Actual forecast use

| Window | Entries | Median q | At 0.50 | Mean forecast % | Favorable at 10 sessions / observed |
| --- | --- | --- | --- | --- | --- |
| Development | 629 | 0.59 | 185 | 0.853 | 323/623 |
| 2025 | 92 | 0.58 | 22 | 0.947 | 55/89 |
| 2026 carried | 26 | 0.58 | 5 | 0.885 | 9/23 |
| 2026 fresh | 27 | 0.57 | 6 | 0.907 | 10/24 |

### Identified extremes

| Design | Identified rank | Ticker | Side | Entry | Exit | Net |
| --- | --- | --- | --- | --- | --- | --- |
| development | highest | TSLA | LONG | 2022-12-28 | 2023-02-22 | $+1,966.16 |
| development | lowest | AMD | LONG | 2024-03-15 | 2024-04-04 | $-589.51 |
| continuous | highest | AMD | SHORT | 2026-02-03 | 2026-02-09 | $+522.41 |
| continuous | lowest | AMD | SHORT | 2025-09-26 | 2025-10-02 | $-434.25 |
| fresh | highest | AMD | SHORT | 2026-02-03 | 2026-02-09 | $+522.41 |
| fresh | lowest | KO | LONG | 2026-03-10 | 2026-03-20 | $-95.89 |

Later extremes rank the observed dollar subset. The [top/bottom table](../tables/TOP_AND_BOTTOM_TRADES.csv) gives the observed pool, possible signed-price rankings and separate annual windows. Read alongside the [shared magnitude evaluation](../LSTM_FORECAST_EVALUATION.md) and [side attribution](../tables/SIDE_METRICS.csv).
