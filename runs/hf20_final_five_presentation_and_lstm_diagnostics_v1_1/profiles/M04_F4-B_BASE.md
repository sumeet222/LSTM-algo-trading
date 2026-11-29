# M04_F4-B_BASE

![Policy portrait](../figures/profile_M04.png)

A large standardized gap requires a confirming first-hour move and above-reference volume. This was the original BASE book. In 2025 long net was positive, while short raw price P&L alone was −$1,901. Its low average gross exposure limits the dollar scale of both gains and losses.

**Frozen rules.** F4 cadence, B exit, BASE arm. Long/short notional coefficients 0.060/0.060, ATR intercepts 2.50/1.80, six-hour confirmation False/False. Each morning q review uses the unsigned 240-minute magnitude. The B exit uses the ATR/momentum stop without the neural rank adjustment.

| Window | Net | Return | Sharpe | Max DD | Mean gross | Entries / closes |
| --- | --- | --- | --- | --- | --- | --- |
| Development | $+3,354.49 | 3.35% | 0.38 | 3.34% | 9.93% | 259 / 257 |
| 2023–24 zoom | $+854.14 | 0.83% | 0.22 | 2.09% | 9.28% | 123 / 127 |
| 2025 | $-1,296.66 | -1.30% | -0.74 | 1.85% | 4.83% | 33 / 33 |
| 2026 carried | $-410.29 | -0.42% | -1.26 | 0.81% | 3.34% | 6 / 6 |
| 2026 fresh | $-412.34 | -0.41% | -1.27 | 0.80% | 3.30% | 6 / 6 |

### Side and trade quality

| Window | Side | Entry / close / open | Net wins / classified | Price wins / classified | Mean gain $ | Mean loss $ | Median sessions |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Development | LONG | 160 / 158 / 2 | 59/158 | 62/158 | 241 | -133 | 9 |
| Development | SHORT | 99 / 99 / 0 | 41/99 | 45/98 | 208 | -109 | 6 |
| 2023–24 zoom | LONG | 66 / 67 / 2 | 20/67 | 23/67 | 250 | -122 | 8 |
| 2023–24 zoom | SHORT | 57 / 60 / 0 | 30/60 | 31/60 | 224 | -105 | 8 |
| 2025 | LONG | 17 / 17 / 0 | 3/4 | 9/17 | 210 | -99 | 16 |
| 2025 | SHORT | 16 / 16 / 0 | 1/6 | 2/9 | 30 | -153 | 2 |
| 2026 carried | LONG | 5 / 5 / 0 | 3/5 | 3/5 | 132 | -286 | 10 |
| 2026 carried | SHORT | 1 / 1 / 0 | 0/1 | 0/1 | — | -234 | 5 |
| 2026 fresh | LONG | 5 / 5 / 0 | 3/5 | 3/5 | 132 | -287 | 10 |
| 2026 fresh | SHORT | 1 / 1 / 0 | 0/1 | 0/1 | — | -234 | 5 |

Dollar summaries cover uniquely attributable closes. Price winners use external first/last fills. An empty denominator means there was no classified outcome. Final inventory stays marked.

### Actual forecast use

| Window | Entries | Median q | At 0.50 | Mean forecast % | Favorable at 10 sessions / observed |
| --- | --- | --- | --- | --- | --- |
| Development | 259 | 0.53 | 103 | 0.874 | 134/259 |
| 2025 | 33 | 0.50 | 19 | 1.071 | 18/33 |
| 2026 carried | 6 | 0.68 | 1 | 0.954 | 1/6 |
| 2026 fresh | 6 | 0.68 | 1 | 0.954 | 1/6 |

### Identified extremes

| Design | Identified rank | Ticker | Side | Entry | Exit | Net |
| --- | --- | --- | --- | --- | --- | --- |
| development | highest | TSLA | SHORT | 2022-12-05 | 2023-01-09 | $+1,397.70 |
| development | lowest | TSLA | LONG | 2022-09-27 | 2022-10-03 | $-605.75 |
| continuous | highest | CSCO | LONG | 2025-04-23 | 2025-05-30 | $+273.60 |
| continuous | lowest | TSLA | LONG | 2026-03-04 | 2026-03-19 | $-386.55 |
| fresh | highest | AAPL | LONG | 2026-01-22 | 2026-02-12 | $+219.25 |
| fresh | lowest | TSLA | LONG | 2026-03-04 | 2026-03-19 | $-386.55 |

Later extremes rank the observed dollar subset. The [top/bottom table](../tables/TOP_AND_BOTTOM_TRADES.csv) gives the observed pool, possible signed-price rankings and separate annual windows. Read alongside the [shared magnitude evaluation](../LSTM_FORECAST_EVALUATION.md) and [side attribution](../tables/SIDE_METRICS.csv).
