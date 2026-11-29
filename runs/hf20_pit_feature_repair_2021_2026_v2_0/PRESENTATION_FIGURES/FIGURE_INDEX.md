# Stage I figures

- [Daily support across 20 stocks](01_session_heatmap.png) — Rows within each year: ATR strict / R2 / R3, channel strict / R2. Dark = 0 names, yellow = 20. Q1 ends March 31.
- [BN-D04 weekly channel coverage](02_weekly_quorum.png) — Each point is one scheduled weekly selection. The dashed line is the frozen ten-name minimum.
- [Small minute gaps disable many later windows](03_amplification.png) — Minute denominator is scheduled stock-minutes. Window denominator is daily stock reviews.
- [Which protection vetoes were new-entry attempts?](04_entry_veto.png) — All vetoes include attempted increases. New episodes count first physical fills in the original continuous books.
- [From source eligibility to funded entry](05_recovery_funnel.png) — Continuous accounts, 2025 through Q1 2026. Already-held names and later rejections can be source eligible.
- [Five separately funded policy paths](06_funded_nav.png) — Simulated $100,000 per book. R0 and R1 coincide. Positions and financing carry across the year boundary.
- [Deeper drawdowns after recovery](07_drawdown.png) — Peak-to-trough daily NAV, continuous simulation through March 2026. R1 equals R0.
- [Long and short contributions after costs](08_side_pnl.png) — Full continuous simulated paths. Each side includes its allocated price change, actions and costs.
- [More exposure produced different outcomes by policy](09_exposure.png) — Connected points follow R0, R2, R3 for each continuous book. R1 equals R0.
- [Price movement after newly eligible fills](10_recovered_returns.png) — Ex-post scheduled endpoints, censored at the data frontier. Independent of stop exits and costs. Counts in EVENT_STUDY.csv.
- [A partial range and a statistical scale have different errors](11_proxy_error.png) — 2021–2024. Left: masked complete sessions. Right: strictly earlier pooled calibration on original observable targets.
