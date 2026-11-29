# Comparing the frozen accounts

Each account started with $100,000. Development covers 1,005 sessions and the continuous later period covers 311. The 61-session fresh book is reported separately. Net and costs below are USD; the exposure and trade-rate columns account for the unequal windows.

| Policy | Window | N sessions | Net | Annualized return | Sharpe | Max DD | Mean gross | Entries / 100 sessions | Closed net wins (N) | Costs |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R07_W2-B_J1 | DEV | 1005 | 4,253 | 1.0% | 0.79 | 1.7% | 2.7% | 4.2 | 51.2% (41) | 624 |
| R07_W2-B_J1 | LATER | 311 | 669 | 0.5% | 0.38 | 1.0% | 1.8% | 2.6 | 37.5% (8) | 139 |
| R07_W2-B_J1 | 2025 | 250 | 610 | 0.6% | 0.39 | 1.0% | 2.1% | 3.2 | 42.9% (7) | 123 |
| R07_W2-B_J1 | Q1_CARRIED | 61 | 59 | 0.2% | 0.41 | 0.3% | 0.6% | 0.0 | 0.0% (1) | 17 |
| R07_W2-B_J1 | Q1_FRESH | 61 | 0 | 0.0% | undefined | 0.0% | 0.0% | 0.0 | undefined (0) | 0 |
| BN-D04_W2-B_L2 | DEV | 1005 | 10,563 | 2.5% | 0.77 | 3.9% | 23.3% | 51.0 | 41.4% (505) | 6,667 |
| BN-D04_W2-B_L2 | LATER | 311 | -401 | -0.3% | -0.07 | 3.6% | 21.9% | 48.9 | 32.9% (149) | 1,841 |
| BN-D04_W2-B_L2 | 2025 | 250 | -720 | -0.7% | -0.17 | 3.4% | 23.1% | 52.8 | 32.3% (130) | 1,589 |
| BN-D04_W2-B_L2 | Q1_CARRIED | 61 | 318 | 1.3% | 0.48 | 0.8% | 16.6% | 32.8 | 36.8% (19) | 252 |
| BN-D04_W2-B_L2 | Q1_FRESH | 61 | 26 | 0.1% | 0.05 | 0.8% | 15.8% | 34.4 | 27.8% (18) | 239 |
| M05_F4-B_J1 | DEV | 1005 | 13,401 | 3.2% | 0.63 | 6.4% | 32.6% | 65.5 | 38.0% (650) | 9,660 |
| M05_F4-B_J1 | LATER | 311 | -5,328 | -4.3% | -0.97 | 7.8% | 30.3% | 72.3 | 35.3% (221) | 2,897 |
| M05_F4-B_J1 | 2025 | 250 | -4,220 | -4.3% | -0.98 | 6.7% | 30.1% | 70.8 | 34.5% (171) | 2,315 |
| M05_F4-B_J1 | Q1_CARRIED | 61 | -1,108 | -4.7% | -0.93 | 3.0% | 31.1% | 78.7 | 38.0% (50) | 583 |
| M05_F4-B_J1 | Q1_FRESH | 61 | -1,858 | -7.5% | -1.50 | 3.0% | 29.4% | 82.0 | 30.4% (46) | 570 |
| M06_F4-B_L2 | DEV | 1005 | 8,850 | 2.1% | 0.60 | 8.0% | 23.7% | 55.6 | 37.9% (551) | 7,045 |
| M06_F4-B_L2 | LATER | 311 | 49 | 0.0% | 0.03 | 3.3% | 23.6% | 58.8 | 33.5% (179) | 2,113 |
| M06_F4-B_L2 | 2025 | 250 | 97 | 0.1% | 0.04 | 3.3% | 24.6% | 60.4 | 32.6% (144) | 1,743 |
| M06_F4-B_L2 | Q1_CARRIED | 61 | -48 | -0.2% | -0.03 | 2.9% | 19.7% | 52.5 | 37.1% (35) | 370 |
| M06_F4-B_L2 | Q1_FRESH | 61 | -707 | -2.9% | -0.81 | 2.8% | 17.2% | 59.0 | 34.4% (32) | 340 |
| BN-M02_F4-B_L2 | DEV | 1005 | 10,204 | 2.5% | 0.55 | 7.8% | 39.0% | 87.9 | 39.4% (870) | 11,418 |
| BN-M02_F4-B_L2 | LATER | 311 | 1,474 | 1.2% | 0.28 | 4.4% | 38.7% | 93.9 | 35.4% (285) | 3,367 |
| BN-M02_F4-B_L2 | 2025 | 250 | -1,291 | -1.3% | -0.26 | 4.4% | 38.9% | 93.2 | 32.7% (223) | 2,699 |
| BN-M02_F4-B_L2 | Q1_CARRIED | 61 | 2,765 | 12.1% | 2.27 | 2.3% | 37.9% | 96.7 | 45.2% (62) | 668 |
| BN-M02_F4-B_L2 | Q1_FRESH | 61 | 506 | 2.1% | 0.47 | 2.4% | 36.2% | 111.5 | 34.4% (61) | 675 |

Annualized return is the geometric 252-session estimator. Three-month estimates are particularly uncertain. P&L is measured from marked period-boundary NAV. Win rates use completed inventory episodes assigned by closing date.

- **R07_W2-B_J1**. Net long/short attribution per 252 sessions moved from $1,124 / $-58 in development to $601 / $-59 later. Mean gross exposure moved from 2.7% to 1.8%. These components share the same funded balance sheet.
- **BN-D04_W2-B_L2**. Net long/short attribution per 252 sessions moved from $3,463 / $-815 in development to $2,326 / $-2,651 later. Mean gross exposure moved from 23.3% to 21.9%. These components share the same funded balance sheet.
- **M05_F4-B_J1**. Net long/short attribution per 252 sessions moved from $5,024 / $-1,663 in development to $-40 / $-4,277 later. Mean gross exposure moved from 32.6% to 30.3%. These components share the same funded balance sheet.
- **M06_F4-B_L2**. Net long/short attribution per 252 sessions moved from $3,378 / $-1,159 in development to $4,035 / $-3,995 later. Mean gross exposure moved from 23.7% to 23.6%. These components share the same funded balance sheet.
- **BN-M02_F4-B_L2**. Net long/short attribution per 252 sessions moved from $3,329 / $-771 in development to $6,116 / $-4,921 later. Mean gross exposure moved from 39.0% to 38.7%. These components share the same funded balance sheet.

## Proposal size across periods

Means use observed q on proposals, including proposals on existing positions. The size multiplier and market exposure have different denominators.

| Policy | Window | Long mean q (N) | Short mean q (N) |
|---|---|---:|---:|
| R07_W2-B_J1 | DEV | 0.66 (481) | 0.65 (87) |
| R07_W2-B_J1 | LATER | 0.76 (102) | 0.50 (3) |
| BN-D04_W2-B_L2 | DEV | 0.66 (4250) | 0.65 (1869) |
| BN-D04_W2-B_L2 | LATER | 0.65 (1387) | 0.66 (457) |
| M05_F4-B_J1 | DEV | 0.66 (5541) | 0.64 (2032) |
| M05_F4-B_J1 | LATER | 0.66 (1585) | 0.61 (707) |
| M06_F4-B_L2 | DEV | 0.66 (4201) | 0.63 (2177) |
| M06_F4-B_L2 | LATER | 0.64 (1421) | 0.62 (675) |
| BN-M02_F4-B_L2 | DEV | 0.65 (7367) | 0.64 (3250) |
| BN-M02_F4-B_L2 | LATER | 0.65 (2491) | 0.60 (935) |

[Machine-readable comparison](standard_analytics/tables/PERIOD_COMPARISON_MATRIX.csv) · [Trade distributions](standard_analytics/tables/LONG_SHORT_TRADE_STATS.csv)
