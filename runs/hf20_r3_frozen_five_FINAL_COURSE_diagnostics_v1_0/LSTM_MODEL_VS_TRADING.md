# What the LSTM predicts and how the portfolio uses it

S2-C predicts the absolute stock log-price move over 240 scheduled XNYS trading minutes. Each native rule supplies direction. The engine uses q = clip(b / max(predicted magnitude, floor), 0.5, 1.5), with b and floor frozen by stock, slot and forecast vintage. Greater predicted magnitude can reduce share size. Whole-share rounding, capital checks, stops and costs intervene before that size becomes a funded result.

| Window | Matched | Predicted abs | Observed abs | Bias | Raw MAE | Transformed MAE | Mean rank IC |
|---|---|---|---|---|---|---|---|
| 2025 | 34260 | 1.07% | 1.09% | -0.019% | 0.007238 | 0.3933 | 0.292 |
| 2026 | 8415 | 1.11% | 1.14% | -0.032% | 0.007237 | 0.4047 | 0.259 |
| Development | 80260 | 1.08% | 1.07% | 0.009% | 0.006961 | 0.3906 | 0.333 |
| Later pooled | 42675 | 1.08% | 1.10% | -0.021% | 0.007237 | 0.3955 | 0.285 |

F21–F24 are fold-specific OOS checkpoints. Later dates use the frozen F24 transfer. Only matured, exact matched endpoints score. Original later endpoint QA records 80 frontier-censored opportunities. The later pooled forecast underestimated mean absolute movement by 2.12 basis points. Relative to the stock/slot reference b on identical support, later raw MSE improved 18.8%. The trailing rolling comparison improved 12.5% on its smaller 31,026-row support. The 240-minute error has a distinct horizon and target from ten-session native direction and trade P&L.

[Calibration, clipping and matched trailing baselines](standard_analytics/tables/FORECAST_CALIBRATION_AND_BASELINES.csv) · [Sizing and cap use](standard_analytics/tables/POSITION_SIZING_Q_AND_CAPS.csv) · [Matched later entries](later_mechanism_diagnostics/SIGNAL_VS_SIZING_VS_FRICTION.md)
