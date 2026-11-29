# Entry and exit outcomes

Signed log returns compare the external first fill with the exact close h XNYS sessions after the entry session. A missing exact close and a horizon beyond March 31 have separate statuses. Post-exit returns use the final external exit fill and the exit session as origin. Physical P&L includes all fills, resizes, carry and fees.

| Account | Horizon | Availability | Rows |
|---|---|---|---|
| CONTINUOUS | 1 | MATURED | 860 |
| CONTINUOUS | 5 | FRONTIER_CENSORED | 6 |
| CONTINUOUS | 5 | MATURED | 854 |
| CONTINUOUS | 10 | FRONTIER_CENSORED | 23 |
| CONTINUOUS | 10 | MATURED | 837 |
| CONTINUOUS | 20 | FRONTIER_CENSORED | 52 |
| CONTINUOUS | 20 | MATURED | 808 |
| FRESH | 1 | MATURED | 175 |
| FRESH | 5 | FRONTIER_CENSORED | 6 |
| FRESH | 5 | MATURED | 169 |
| FRESH | 10 | FRONTIER_CENSORED | 23 |
| FRESH | 10 | MATURED | 152 |
| FRESH | 20 | FRONTIER_CENSORED | 52 |
| FRESH | 20 | MATURED | 123 |

| Policy | Side | Opened | Mature | Nonpositive | Rate | Mean signed log |
|---|---|---|---|---|---|---|
| R07_W2-B_J1 | LONG | 7 | 7 | 2 | 28.6% | 3.98% |
| R07_W2-B_J1 | SHORT | 1 | 1 | 1 | 100.0% | -9.89% |
| BN-D04_W2-B_L2 | LONG | 89 | 85 | 42 | 49.4% | -0.10% |
| BN-D04_W2-B_L2 | SHORT | 63 | 63 | 36 | 57.1% | -0.28% |
| M05_F4-B_J1 | LONG | 105 | 103 | 50 | 48.5% | -0.53% |
| M05_F4-B_J1 | SHORT | 120 | 116 | 70 | 60.3% | -0.99% |
| M06_F4-B_L2 | LONG | 89 | 86 | 42 | 48.8% | 0.53% |
| M06_F4-B_L2 | SHORT | 94 | 91 | 56 | 61.5% | -0.93% |
| BN-M02_F4-B_L2 | LONG | 155 | 148 | 68 | 45.9% | 0.46% |
| BN-M02_F4-B_L2 | SHORT | 137 | 137 | 87 | 63.5% | -1.13% |

[Entry returns](tables/ENTRY_RETURNS_1_5_10_20_SESSIONS.csv) · [Post-exit returns](tables/POST_EXIT_RETURNS_5_10_20_SESSIONS.csv) · [Term structure](figures/entry_sign.png)
