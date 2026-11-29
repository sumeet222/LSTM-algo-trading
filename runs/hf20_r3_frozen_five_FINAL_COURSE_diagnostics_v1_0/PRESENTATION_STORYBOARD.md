# Final course presentation · 16-slide storyboard

## 1. Five native policies

Two use W2 and three use F4. All five use B exits and keep their own $100,000 balance. [Five separately funded accounts](standard_analytics/figures/01_funded_paths.png) · [Slide source and definitions](FINAL_FIVE_STRATEGY_RULES.md).

## 2. The forecast sets size

The S2-C target is a 240-trading-minute absolute move; q ranges from 0.5 to 1.5. [Mean frozen multiplier at entry proposals](standard_analytics/figures/mean_q.png) · [Slide source and definitions](LSTM_MODEL_VS_TRADING.md).

## 3. R3 source reconstruction

365 of 860 continuous openings used exact original ATR; 386 used observed-day and 109 statistical ATR proxies. [ATR available at the first funded fill](standard_analytics/figures/atr_quality.png) · [Slide source and definitions](later_mechanism_diagnostics/SOURCE_AVAILABILITY.md).

## 4. Selection history

216 funded screen accounts preceded 120 intervention arms. The five selected policies are a development-selected set. [Daily-return Sharpe by funding period](standard_analytics/figures/Sharpe.png) · [Slide source and definitions](source_snapshots/original_freeze_and_receipts/NEW_FIVE_SELECTION_AUDIT.md).

## 5. Development paths

All five gained over 1,005 sessions. M05 earned $13,401 and reached a 6.4% maximum drawdown. [M05 · F4-B · J1](standard_analytics/figures/NAV_DD_M05.png) · [Slide source and definitions](CROSS_PERIOD_COMPARISON.md).

## 6. Continuous and fresh Q1

BN-M02 earned $2,765 in carried Q1 and $506 in fresh Q1 across the same 61 sessions. [BN-M02 · F4-B · L2](standard_analytics/figures/NAV_DD_BN-M02.png) · [Slide source and definitions](standard_analytics/profiles/BN-M02_F4-B_L2.md).

## 7. Capital and risk

Mean later gross exposure ranged from 1.8% for R07 to 38.7% for BN-M02. [Capital used during trading hours](standard_analytics/figures/mean_RTH_gross.png) · [Slide source and definitions](CROSS_PERIOD_COMPARISON.md).

## 8. Signed contributions

M06 earned $4,980 long and lost $4,930 short, leaving $49 after costs. [LATER · long and short net contribution](standard_analytics/figures/side_LATER.png) · [Slide source and definitions](later_mechanism_diagnostics/FAILURE_EVIDENCE_MATRIX.md).

## 9. Transaction costs

M05 incurred $2,897 in later fees, spread, impact and borrow. Both physical sides pay 5 bp spread and 5 bp impact per fill. [LATER · cost of trading and financing](standard_analytics/figures/cost_LATER.png) · [Slide source and definitions](METRIC_DICTIONARY.md).

## 10. Closed episodes

M05 won 35.3% of 221 continuous closed-net episodes. R07 had only eight closures. [Profitable closed episodes (%)](standard_analytics/figures/win_rate.png) · [Slide source and definitions](standard_analytics/tables/LONG_SHORT_TRADE_STATS.csv).

## 11. Concentration

AMD supplied 94.8% of positive ticker contributions for R07 and 59.3% for M06 during the continuous later period. [Where each account made and lost money](standard_analytics/figures/stock_contribution.png) · [Slide source and definitions](standard_analytics/tables/STOCK_SECTOR_CONTRIBUTION.csv).

## 12. First rejection

71 of 1,028 flat attempts first failed for missing inputs, including 56 missing genuine momentum. [From native entry attempt to funded position](standard_analytics/figures/entry_funnel.png) · [Slide source and definitions](later_mechanism_diagnostics/SOURCE_AVAILABILITY.md).

## 13. Entry direction

M05 placed 120 short openings and lost $5,278 on that side. The chart compares four fixed forward horizons. [Entry direction at four fixed horizons](later_mechanism_diagnostics/figures/entry_sign.png) · [Slide source and definitions](later_mechanism_diagnostics/SHORT_SIDE_FAILURES.md).

## 14. Timing of actual stops

Three M05 short cases show the 10th, 50th and 90th closed-P&L ranks. The vertical line marks the physical exit. [M05 · short episode timelines](later_mechanism_diagnostics/figures/paths_M05_SHORT.png) · [Slide source and definitions](later_mechanism_diagnostics/STOP_BEHAVIOR_AND_EXCURSIONS.md).

## 15. Magnitude transfer

42,675 later realized endpoints matched the frozen forecast. Mean predicted magnitude was 1.078% versus 1.099% realized. [Frozen magnitude forecasts across vintages](standard_analytics/figures/forecast_skill.png) · [Slide source and definitions](LSTM_MODEL_VS_TRADING.md).

## 16. What holds up

Three of five continuous books finished above funding. M05 lost in both 2025 and carried Q1; BN-M02’s Q1 reversed its 2025 loss. [Geometric annualized return](standard_analytics/figures/cagr.png) · [Slide source and definitions](EXECUTIVE_SUMMARY.md).

Use the [common-convention slide table](presentation_assets/slide_tables/metric_comparison.csv). Footnote each economics slide with the independent account population, previously inspected window and cost convention. Q1 has 61 sessions. Event studies use correlated retrospective outcomes. Missing provider vintage, estimated fills and unavailable locates limit external validity.

## Market-state diagnostics, November 25, 2026

[Market-state results for course slides](extensions/market_state_2025_2026_v1_0/PRESENTATION_GUIDE.md) covers January 2025 through March 2026.
