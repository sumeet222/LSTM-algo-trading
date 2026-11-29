# Results of the frozen five-policy evaluation

One of the five funded accounts was profitable in 2025. MICRO-CROSS-60 gained $1,231.58 after costs at 17.07% average regular-session gross exposure. That account lost $1,276.43 in the subsequent 61 sessions and ended $44.85 below its original $100,000. All five policies lost money through March 31, 2026 under both starting conventions. Every policy remains in the results.

| Frozen policy | 2025 net | 2025 Sharpe | 2025 max DD | 2026 carried net | Carried Sharpe / max DD | 2026 fresh net | Fresh Sharpe / max DD | Combined net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BN-D04 W1-C S1 | $0.00 | undefined | 0.00% | −$1,174.09 | −1.94 / 1.42% | −$1,174.09 | −1.94 / 1.42% | −$1,174.09 |
| M05 F4-B J1 | −$1,871.32 | −0.62 | 2.89% | −$938.60 | −1.02 / 2.04% | −$1,403.68 | −1.54 / 2.02% | −$2,809.93 |
| MICRO-CROSS-60 W2-B L2 | +$1,231.58 | 0.37 | 2.98% | −$1,276.43 | −1.73 / 1.97% | −$1,499.63 | −2.25 / 2.14% | −$44.85 |
| M04 F4-B BASE | −$1,296.66 | −0.74 | 1.85% | −$410.29 | −1.26 / 0.81% | −$412.34 | −1.27 / 0.80% | −$1,706.95 |
| BN-D05 F4-B H1 | −$1,181.10 | −0.29 | 3.85% | −$386.61 | −0.47 / 1.60% | −$593.36 | −0.73 / 1.54% | −$1,567.70 |

The 2025 accounts and the 2026 fresh accounts started at $100,000 each. Each carried return uses its actual December 31, 2025 NAV. The five primary books held 12 positions at that close. M05 carried three, MICRO-CROSS-60 six and BN-D05 three. The other two carried none. Closing inventory stayed marked at the last observed session. Annual drawdowns include the period's opening equity. The combined score files also measure drawdown without resetting the peak at year-end.

## Where performance came from

All four strategies that traded in 2025 had negative attributed short net. For MICRO-CROSS-60, longs contributed +$2,620.59 and shorts −$1,389.01. M05 earned +$1,982.60 on longs and lost $3,853.92 on shorts. The pattern changed in early 2026. In the carried M05 book, shorts earned $703.99 while longs lost $1,642.59. Each side's figure includes its own allocated actions and costs within one funded account.

BN-D04 stayed in cash for all of 2025. Only two to nine names had the required complete 20-session daily range at any of its 52 weekly selections. The frozen gate required ten. Its return and drawdown are measured zeros. With no variation in daily returns its Sharpe is undefined. The policy resumed trading when eligibility allowed in 2026. Across the panel, 1,927,011 of 1,939,200 scheduled stock-minutes passed physical price/volume checks in 2025. A single missing minute can invalidate a daily extreme and many subsequent rolling windows. Only 1,770 of 5,000 morning stock reviews supplied the frozen ATR in 2025, despite much wider neural forecast coverage. In 2026 the corresponding counts were 474,738 of 475,800 stock-minutes and 567 of 1,220 morning ATR values.

## Classical sizing comparisons

Each of the three controls shared the same original S2-C admission support and the identical trading and financing rules. The legal morning sizing counts were 4,992 of 5,000 in 2025 and 1,220 of 1,220 in the first quarter of 2026 for each method. For MICRO-CROSS-60 over the combined path, equal sizing lost $1,160.46 at 27.50% average gross, EWMA gained $349.81 at 14.82%, rolling risk gained $3,503.71 at 24.15%, and S2-C lost $44.85 at 17.12%. Initial sizing changed subsequent holdings, stops and trading costs. BN-D04 retained its neural C exit under every control. The results do not establish a general advantage for the LSTM. The development controls had three 2024 AVGO availability differences, independently of the later-period matching.

## Qualifications

- The 2021–2024 selection history involved repeated inspection. The prior failed Prompt 1 run exposed one qualitative 2025 market annotation. Accordingly, 2025 is a qualified later-period evaluation.
- During this run's 2025 dividend reconciliation, a date-restricted public search also returned later 2026 Merck dividend metadata, including a displayed yield, before the 2025 account receipt was sealed. The pre-outcome policy/model lock was already in place. Those later fields were excluded from the data adapter, model, selection, cash ledger and interpretation of results. The 2025 entitlement used the November 2025 declaration, the December ex-date and its announced payment terms. The dated Nasdaq record supplied PepsiCo's crossing entitlement. The G1 receipt preceded opening the 2026 price series and running the 2026 books. Characterize 2026 as a frozen chronological replay with qualified access history. Its data vintage is retrospective.
- March 31 was the last complete session shared by the original local raw-minute and adjusted-hourly sources. The archive supplies no matching April–November partitions. The 61-session Sharpe estimates are annualized and sensitive to a small sample. The five policies trade correlated stocks from a fixed surviving universe.
- Source timestamps model receipt after completion. Historical vendor announcement latency, true NBBO, stock-specific locates, borrow recalls and live fill quality are unverified. Cash earns the frozen zero modeled rate. Unused NAV includes collateral and cannot all be assumed investible.
- Daily marked headroom is reported from cash, restricted collateral and net claims. Gross liabilities across offsetting claims and intraminute minimum headroom are unavailable in the saved daily projection. The funding kernel separately applies the actual outstanding liability checks. No passive or risk-free investment benchmark was introduced.

## Reading the tables

The score CSVs give exact dollar components and period starting NAV alongside the return, annualized volatility, Sharpe, Sortino, expected shortfall, worst calendar week and month, invested days and maximum exposures. Expenses are positive charges. LONG_SHORT_COST_EXPOSURE.csv reports turnover and the total execution-plus-borrow burden. CAP_AND_COST_DIAGNOSTICS.csv separates the execution-cost ratio. ENTRY_EXIT_COVERAGE.csv retains stop and hard-risk closures, holding sessions, partial fills and outstanding orders. SOURCE_COVERAGE.parquet records every stock and session, and MONTHLY_SOURCE_COVERAGE.csv aggregates the same observations. All five primary books ended each evaluation year without pending orders. The 12 positions carried into 2026 and the March closing inventories (11 positions in the continuing accounts and 11 in the fresh accounts) remain visible in END_OPEN_POSITIONS.csv.

The initial position size bound the received magnitude at the morning review. Later hourly C decisions used the then-available peer rank and current momentum. BN-D04 recorded 202 stop-level updates in each 2026 book, with zero recorded initial or hourly B fallbacks. In 2025 it had no open episodes on which to exercise C. Each of the other four policies used the B exit. The matched table CLASSICAL_MATCHED_COMPARISON.csv gives S2-C minus control net, drawdown, mean exposure, turnover and individual costs for every policy, period and account start.
