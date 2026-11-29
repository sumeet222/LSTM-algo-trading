# Native direction, magnitude sizing and friction

At each physical entry, the signed native proposal was matched by ticker and lawful origin to the archived unsigned 240-minute magnitude forecast. Mean error is predicted minus observed absolute log return. The directional result uses ten sessions. Marginally undersized or oversized risk predictions do not identify the outcome of a different funded position.

| Policy | Side | Direction +10 | Matched | Predicted abs | Observed abs | Bias | Mean q |
|---|---|---|---|---|---|---|---|
| BN-D04_W2-B_L2 | LONG | nonpositive | 42 | 0.69% | 0.68% | 0.01% | 0.66 |
| BN-D04_W2-B_L2 | LONG | positive | 43 | 0.87% | 0.78% | 0.08% | 0.61 |
| BN-D04_W2-B_L2 | SHORT | nonpositive | 36 | 0.78% | 0.60% | 0.18% | 0.66 |
| BN-D04_W2-B_L2 | SHORT | positive | 27 | 0.78% | 0.64% | 0.14% | 0.65 |
| BN-M02_F4-B_L2 | LONG | nonpositive | 68 | 0.80% | 0.77% | 0.02% | 0.60 |
| BN-M02_F4-B_L2 | LONG | positive | 80 | 0.78% | 0.82% | -0.04% | 0.62 |
| BN-M02_F4-B_L2 | SHORT | nonpositive | 87 | 0.85% | 0.95% | -0.10% | 0.58 |
| BN-M02_F4-B_L2 | SHORT | positive | 49 | 0.86% | 0.81% | 0.05% | 0.63 |
| M05_F4-B_J1 | LONG | nonpositive | 50 | 0.75% | 0.59% | 0.16% | 0.62 |
| M05_F4-B_J1 | LONG | positive | 53 | 0.75% | 0.62% | 0.13% | 0.63 |
| M05_F4-B_J1 | SHORT | nonpositive | 70 | 0.93% | 1.00% | -0.07% | 0.59 |
| M05_F4-B_J1 | SHORT | positive | 45 | 0.82% | 0.83% | -0.01% | 0.65 |
| M06_F4-B_L2 | LONG | nonpositive | 42 | 0.88% | 0.82% | 0.06% | 0.56 |
| M06_F4-B_L2 | LONG | positive | 44 | 0.91% | 0.94% | -0.03% | 0.61 |
| M06_F4-B_L2 | SHORT | nonpositive | 56 | 0.92% | 0.93% | -0.01% | 0.59 |
| M06_F4-B_L2 | SHORT | positive | 35 | 0.85% | 0.91% | -0.05% | 0.64 |
| R07_W2-B_J1 | LONG | nonpositive | 2 | 0.93% | 0.65% | 0.29% | 0.71 |
| R07_W2-B_J1 | LONG | positive | 5 | 1.12% | 0.67% | 0.45% | 0.70 |
| R07_W2-B_J1 | SHORT | nonpositive | 1 | 1.25% | 5.89% | -4.64% | 0.50 |

On the 70 matched M05 shorts with a nonpositive ten-session move, the model forecast an average 0.927% absolute move over 240 minutes versus 0.998% observed, an underestimate of 7.1 bp. On the 45 matched positive shorts it underestimated by 1.2 bp. The sample supports modest magnitude underprediction alongside weak native short direction. These two targets and horizons cannot establish that model error caused the funded loss.

Of 842 completed continuous episodes, 17 had positive price plus actions and a negative net after recorded costs. For M05 short, that count was 0. These figures isolate sign reversals on actual sizes. Costs also reduce gains and deepen existing losses.

[Matched forecasts](tables/MATCHED_FORECAST_AND_NATIVE_SIGN.csv) · [Actual funded proposals and size](tables/LATER_CAP_AND_SIZING_DECISION_TRACES.csv)
