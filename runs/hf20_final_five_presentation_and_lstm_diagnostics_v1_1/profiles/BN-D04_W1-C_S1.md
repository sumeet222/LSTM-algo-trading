# BN-D04_W1-C_S1

![Policy portrait](../figures/profile_BN-D04.png)

The close’s location within the previous 20 complete daily high/low ranges drives the weekly channel ranking. The 20-session completeness rule removed the 2025 opportunity set. All 52 weekly reviews had 2–9 rankable names. Q1 2026 had five qualifying weekly pools, and both sides lost money.

**Frozen rules.** W1 cadence, C exit, S1 arm. Long/short notional coefficients 0.075/0.060, ATR intercepts 2.50/1.80, six-hour confirmation False/False. Each morning q review uses the unsigned 240-minute magnitude. Hourly C also uses contemporaneous relative magnitude rank where available.

| Window | Net | Return | Sharpe | Max DD | Mean gross | Entries / closes |
| --- | --- | --- | --- | --- | --- | --- |
| Development | $+16,168.20 | 16.17% | 0.90 | 3.90% | 31.86% | 679 / 673 |
| 2023–24 zoom | $+7,945.37 | 7.34% | 0.81 | 3.90% | 34.93% | 355 / 357 |
| 2025 | $+0.00 | 0.00% | — | 0.00% | 0.00% | 0 / 0 |
| 2026 carried | $-1,174.09 | -1.17% | -1.94 | 1.42% | 6.69% | 12 / 11 |
| 2026 fresh | $-1,174.09 | -1.17% | -1.94 | 1.42% | 6.69% | 12 / 11 |

### Side and trade quality

| Window | Side | Entry / close / open | Net wins / classified | Price wins / classified | Mean gain $ | Mean loss $ | Median sessions |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Development | LONG | 368 / 364 / 4 | 162/364 | 161/363 | 357 | -180 | 10 |
| Development | SHORT | 311 / 309 / 2 | 109/309 | 119/309 | 171 | -123 | 6 |
| 2023–24 zoom | LONG | 184 / 187 / 4 | 78/187 | 79/187 | 422 | -183 | 9 |
| 2023–24 zoom | SHORT | 171 / 170 / 2 | 58/170 | 62/170 | 174 | -128 | 5 |
| 2025 | LONG | 0 / 0 / 0 | 0/0 | 0/0 | — | — | — |
| 2025 | SHORT | 0 / 0 / 0 | 0/0 | 0/0 | — | — | — |
| 2026 carried | LONG | 10 / 9 / 1 | 1/9 | 1/9 | 305 | -145 | 5 |
| 2026 carried | SHORT | 2 / 2 / 0 | 1/2 | 1/2 | 58 | -288 | 11 |
| 2026 fresh | LONG | 10 / 9 / 1 | 1/9 | 1/9 | 305 | -145 | 5 |
| 2026 fresh | SHORT | 2 / 2 / 0 | 1/2 | 1/2 | 58 | -288 | 11 |

Dollar summaries cover uniquely attributable closes. Price winners use external first/last fills. An empty denominator means there was no classified outcome. Final inventory stays marked.

### Actual forecast use

| Window | Entries | Median q | At 0.50 | Mean forecast % | Favorable at 10 sessions / observed |
| --- | --- | --- | --- | --- | --- |
| Development | 679 | 0.61 | 161 | 0.771 | 365/675 |
| 2025 | 0 | — | 0 | — | 0/0 |
| 2026 carried | 12 | 0.58 | 3 | 0.874 | 4/8 |
| 2026 fresh | 12 | 0.58 | 3 | 0.874 | 4/8 |

### Identified extremes

| Design | Identified rank | Ticker | Side | Entry | Exit | Net |
| --- | --- | --- | --- | --- | --- | --- |
| development | highest | TSLA | LONG | 2023-05-15 | 2023-06-22 | $+2,717.76 |
| development | lowest | TSLA | SHORT | 2024-10-14 | 2024-10-24 | $-942.28 |
| continuous | highest | XOM | LONG | 2026-03-02 | 2026-03-31 | $+305.20 |
| continuous | lowest | AMD | SHORT | 2026-03-02 | 2026-03-10 | $-288.07 |
| fresh | highest | XOM | LONG | 2026-03-02 | 2026-03-31 | $+305.20 |
| fresh | lowest | AMD | SHORT | 2026-03-02 | 2026-03-10 | $-288.07 |

Later extremes rank the observed dollar subset. The [top/bottom table](../tables/TOP_AND_BOTTOM_TRADES.csv) gives the observed pool, possible signed-price rankings and separate annual windows. Read alongside the [shared magnitude evaluation](../LSTM_FORECAST_EVALUATION.md) and [side attribution](../tables/SIDE_METRICS.csv).
