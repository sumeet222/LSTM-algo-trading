# CV and interview handoff

## CV bullets

- Built and evaluated five LSTM-informed long/short equity strategies across 20 U.S. stocks, using timestamped forecasts, physical-share execution, short collateral, borrow and transaction costs.
- Reproduced all 20 overlapping original LSTM forecasts on a held historical fixture and reconciled 7,440 later-period account-days across 10 primary and 30 classical-sizing comparison paths.
- Found that one of five frozen strategies earned a positive 2025 return and all five lost money through March 2026 under both carried-inventory and fresh-start tests.

## Interview answer

**What did the network predict?** The absolute log return between the decision point and the endpoint 240 scheduled trading minutes later. Native price and volume rules supplied direction. Predicted magnitude scaled the position, and one policy also used the relative magnitude rank to adjust its trailing stop.

**What made the evaluation informative?** We kept the losing and inactive policies, used only received inputs and strictly subsequent raw-minute fills, and tested both continuing and newly funded books. One strategy stayed flat through 52 weekly decisions because the raw source never supplied its ten-name quorum. Its Sharpe was undefined. Smoothing over missing minutes would have manufactured admission.

**Did the model add value?** Results depended on the strategy and sizing control. MICRO-CROSS-60 earned 1.23% after costs in 2025 but ended the combined path down $44.85. Its rolling-risk comparison gained $3,503.71 with higher gross exposure. The simulation provides evidence about mechanisms and generalization limits, without supporting a broad neural outperformance claim.

**How independent was the evaluation?** The four development years were repeatedly inspected, 2025 had a prior incidental annotation, and a dated dividend lookup returned some later Merck metadata before the 2025 result was sealed. Policy parameters, checkpoint and baseline rules had already been locked. The original matching archive supports January through March 2026. Live execution and full-year 2026 performance remain unverified.
