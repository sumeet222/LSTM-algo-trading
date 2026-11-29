# Observed stops, gaps and subsequent prices

| Policy | Side | Stops | Recovered | Eligible early losses | Adverse later | Eligible post +10 | Large adverse |
|---|---|---|---|---|---|---|---|
| R07_W2-B_J1 | LONG | 7 | 2 | 2 | 3 | 7 | 1 |
| R07_W2-B_J1 | SHORT | 1 | 0 | 1 | 1 | 1 | 0 |
| BN-D04_W2-B_L2 | LONG | 86 | 4 | 26 | 31 | 82 | 19 |
| BN-D04_W2-B_L2 | SHORT | 63 | 13 | 43 | 33 | 63 | 5 |
| M05_F4-B_J1 | LONG | 101 | 5 | 37 | 39 | 95 | 25 |
| M05_F4-B_J1 | SHORT | 120 | 19 | 81 | 62 | 116 | 23 |
| M06_F4-B_L2 | LONG | 86 | 4 | 28 | 31 | 81 | 30 |
| M06_F4-B_L2 | SHORT | 93 | 15 | 62 | 46 | 90 | 19 |
| BN-M02_F4-B_L2 | LONG | 148 | 8 | 44 | 49 | 140 | 32 |
| BN-M02_F4-B_L2 | SHORT | 137 | 16 | 95 | 71 | 133 | 16 |

For 842 continuous trigger records the median observed delay to first recorded stop fill was 1 elapsed minutes. The execution study records the previous and ratcheted stop, watermark, received hourly mark, ATR source, q, order and actual fill portions. A signed adverse gap compares the stop level to first external fill. Overnight delays include calendar minutes.

Between the previous completed review (or entry) and the actual trigger, 138/842 continuous stop events already showed at least the prespecified adverse move. 820 had an observed minute close across the previously standing stop. Intrabar order and executable prices are unknown. [Between-check observations](tables/BETWEEN_CHECK_AND_FILL_PATH.csv) · [Actual hourly source readiness](tables/STOP_REVIEW_SOURCE_BY_SLOT.csv)

An early losing stop is eligible if closed before entry +10 with a negative signed exit price move and a mature +10 close. Recovery means that close exceeds the signed break-even level. Protective observations have an adverse signed move from exit to +10. These events can overlap. A large adverse holding path reaches signed log(0.95) on observed closes. Its causal avoidability and the executable price of an alternative stop are unobservable.

The excursion table gives observed adverse/favorable signed log moves and peak-to-trough loss for actual holdings, entry +1/5/10/20 and exit +5/10/20. Missing minutes do not create zero returns. The hourly-sampled timelines include median and tail cases selected by fixed rank in closed-net P&L. Sparse R07 short contributes its single case.

[Excursion table](tables/MINUTE_CLOSE_MAE_MFE.csv) · [Trigger and fill trace](tables/STOP_SUBMISSION_AND_FILL.csv) · [Stop results](figures/stop_outcomes.png)
