# Did the frozen magnitude forecast generalize?

**It retained useful relative information on its own target, with weaker ranking and limited tail discrimination.** In 2025 the frozen F24 model reduced raw squared error by 19.1% relative to the pre-existing stock/slot magnitude on 34,260 matched observations. In Q1 2026 it reduced squared error by 17.3% on 8,415. Mean Spearman IC declined from 0.333 across original scientific folds to 0.292 and 0.259. Retrospective fit of physical equity trades answers a different question. [Forecast skill](figures/forecast_skill.png) · [Monthly rank IC](figures/forecast_rank_ic.png)

| Origin window | Labeled N | MAE (bp) | MSE × 10⁶ | Bias (bp) | Mean IC | Positive / defined IC | Tail miss |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2021 | 19,100 | 64.85 | 85.43 | 3.86 | 0.332 | 862/955 | 95.80% |
| 2022 | 23,600 | 84.55 | 149.92 | -0.10 | 0.353 | 1063/1180 | 85.71% |
| 2023 | 17,740 | 60.28 | 86.35 | -1.63 | 0.329 | 813/887 | 97.92% |
| 2024 | 19,820 | 64.77 | 115.26 | 1.55 | 0.315 | 892/991 | 95.83% |
| 2025 | 34,260 | 72.38 | 135.56 | -1.86 | 0.292 | 1513/1737 | 90.39% |
| 2026 | 8,415 | 72.37 | 114.21 | -3.19 | 0.259 | 343/423 | 99.12% |
| Development | 80,260 | 69.61 | 111.96 | 0.91 | 0.333 | 3630/4013 | 91.64% |
| Zoom | 37,560 | 62.65 | 101.61 | 0.05 | 0.321 | 1705/1878 | 96.78% |
| Later pooled | 42,675 | 72.37 | 131.35 | -2.12 | 0.285 | 1856/2160 | 92.24% |

All observations have equal weight in this descriptive comparison. One basis point is 0.0001 of absolute log return. Bias is predicted less realized. Rank uses contemporaneous cross-sections with at least ten valid pairs. Ties and zero correlations are distinct from negative correlations. Overlapping forecast windows and a shared stock panel limit inferential precision. The [original prefix-scale transformed losses](tables/ORIGINAL_WEIGHTED_LOSS.csv) retain the scientific fold weights.

### Benchmarks and calibration

| Window | Benchmark | Pairwise N | MSE reduction | Model MAE (bp) | Benchmark MAE (bp) |
| --- | --- | --- | --- | --- | --- |
| 2025 | b | 34,260 | 19.07% | 72.38 | 73.11 |
| 2025 | rolling | 25,099 | 13.00% | 73.82 | 74.19 |
| 2025 | ewma | 25,099 | 21.90% | 73.82 | 95.12 |
| 2026 | b | 8,415 | 17.26% | 72.37 | 74.10 |
| 2026 | rolling | 5,927 | 9.97% | 73.90 | 73.90 |
| 2026 | ewma | 5,927 | 15.95% | 73.90 | 86.57 |
| Development | b | 80,260 | 19.05% | 69.61 | 70.29 |
| Development | rolling | 54,591 | 9.65% | 69.74 | 68.67 |
| Development | ewma | 54,591 | 16.29% | 69.74 | 82.50 |

The prefix b is a stock-and-clock-slot baseline. The rolling control is the median of strictly matured, same-slot absolute 240-minute endpoint moves. EWMA is an RMS endpoint-movement proxy with 0.94 decay and a different loss target. Their availability depends on valid trailing observations. Q1 2026 rolling median and model MAE were essentially tied on their 5,927 common rows. All pairwise MSE comparisons use the very same realized labels. The calibrated model retained rank information while underpredicting many extreme realized moves. Of 910 Q1 observations above the historical 90th percentile (0.02420), 99.1% had a forecast below that threshold. An absolute-movement point forecast targets typical conditional magnitude, so that exceedance statistic describes its limitations as a tail alarm. [Calibration](figures/forecast_calibration.png) · [Full-range density](figures/forecast_density.png) · [Ticker error](figures/forecast_ticker_errors.png)

### Chronology, vintage and forecast support

Historic F21–F24 rows come directly from each annual scientific OOS file. Their eligibility, mixture of trading slots and training vintages differ from the all-hour transfer opportunity grid. The original F24 scientific panel alone had MAE 64.77 bp and IC 0.315 on 19,820 rows. That same frozen checkpoint supplied the later predictions. Its training ended September 29, 2023. Its last calibration label matured December 29, 2023 at 19:32 UTC. The archived 140-key operational parity fixture matched exactly. Decode uses the frozen prefix scale 0.00617444719514992 and conditional C3 factors 1.116060942657516 intraday and 1.1827459536995002 overnight. Original M-domain loss uses log1p(A/scale). The archived later decoded values allow recovery of unconstrained Mhat only above the zero decoder clamp. [Model and parity receipt](../hf20_final_p2_frozen_five_v1_0/FORECAST_READYNESS_AND_VINTAGE.json)

2025 issued 34,749 of 34,820 stock-slot opportunities. Q1 issued 8,535 of 8,540. Eighty December 2025 stock-origin endpoints crossed into 2026, with 78 genuine later labels. Annual primary measurements exclude that group. Eighty March endpoints reached beyond the data frontier and were censored. At other origins, absent orderable forecasts and missing genuine anchors or endpoint prints explain the remaining gaps. The [coverage table](tables/LSTM_FORECAST_COVERAGE.csv) accounts for every opportunity. The [operational historical grid](tables/ORIGINAL_OPERATIONAL_MODEL_COVERAGE.csv) includes opportunities omitted by the original scientific evaluation.

### Where model use diverged from trade performance

The model estimated unsigned movement over 240 scheduled minutes. Its ordering can reward forecasts of both rising and falling names. Native rules determine direction, q determines tentative size, and only BN-D04 C adjusts stop distance directly with the model rank. Of 333 continuous later closes with unique clocks, 332 lasted longer than the forecast horizon. The median was 3,270 trading minutes. Daily q updates use fresh forecasts inside these positions. They do not turn a four-hour label into a multi-session forecast.

In 2025, 58 of 94 source-matched short entries moved adversely by the tenth session. In carried Q1 2026 only 18 of 55 observed long entries moved favorably at the same horizon. BN-D04's 2025 account stayed dormant while model coverage exceeded 99%. MICRO-CROSS produced different funded outcomes under the archived sizing controls, which carried different exposures. Neither the model's decaying rank IC nor its retained benchmark skill uniquely explains these trading results. [Forecast versus native direction](figures/forecast_vs_direction.png) · [q bins at entry](figures/forecast_trade_bins.png) · [Funded controls](figures/funded_sizing_controls.png)

The original trade-selection years were inspected repeatedly. A qualitative 2025 annotation had been viewed before freeze. A 2026 Merck dividend metadata response was seen after the policy/model lock and before the 2025 seal. The recorded arithmetic excluded the incidental information. Both later evaluations retain those qualifications. The short quarter, changing opportunity set and shared stock exposures limit generalization beyond March 2026.
