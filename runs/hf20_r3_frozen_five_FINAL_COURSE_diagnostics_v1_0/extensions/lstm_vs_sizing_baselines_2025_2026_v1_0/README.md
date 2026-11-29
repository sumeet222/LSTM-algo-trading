# Did LSTM sizing improve the frozen five?

S2-C sizing beat equal sizing on net return for four of five frozen policies. It beat rolling risk on two and EWMA risk on two. No policy had a higher S2-C net return than all three controls. EWMA had lower maximum drawdown and lower daily expected shortfall than S2-C for all five.

Each cell gives cumulative net return / annualized daily Sharpe / maximum drawdown. Each 311-session book started with $100,000 in January 2025. Q1 carried belongs to this path. Fresh Q1 is a separate 61-session experiment.

| Frozen policy | S2-C | Equal | Rolling | EWMA |
|---|---:|---:|---:|---:|
| R07_W2-B_J1 | 0.67% / 0.38 / 0.95% | 0.87% / 0.35 / 1.31% | 1.62% / 0.59 / 1.31% | 0.87% / 0.55 / 0.73% |
| BN-D04_W2-B_L2 | -0.40% / -0.07 / 3.63% | -0.57% / -0.05 / 6.35% | -1.02% / -0.15 / 4.37% | -0.18% / -0.03 / 3.08% |
| M05_F4-B_J1 | -5.33% / -0.97 / 7.80% | -10.45% / -1.20 / 14.48% | -6.33% / -0.82 / 10.02% | -4.90% / -1.01 / 7.23% |
| M06_F4-B_L2 | 0.05% / 0.03 / 3.27% | -1.87% / -0.23 / 5.78% | 0.23% / 0.06 / 5.19% | -0.05% / 0.00 / 3.08% |
| BN-M02_F4-B_L2 | 1.47% / 0.28 / 4.38% | -1.42% / -0.12 / 8.73% | 2.56% / 0.34 / 6.62% | 0.79% / 0.17 / 4.35% |

**R07_W2-B_J1.** No against any control on net return. With only eight openings (one short), the relative ordering is fragile. All fresh Q1 books stayed in cash.

**BN-D04_W2-B_L2.** Yes on net return against equal and rolling. EWMA had the smallest loss and the lowest drawdown. All four full-period books lost money.

**M05_F4-B_J1.** Yes on net return against equal and rolling. EWMA had the smallest dollar loss. Rolling had the least negative Sharpe. Every sizing rule lost money.

**M06_F4-B_L2.** Yes on net return against equal and EWMA. Rolling earned more and had higher Sharpe. S2-C finished close to flat.

**BN-M02_F4-B_L2.** Yes on net return against equal and EWMA. Rolling earned more and had higher Sharpe while carrying more gross exposure.

Mean regular-hours exposure helps explain the risk comparisons. M05 used 30.3% gross under S2-C, compared with 48.1% equal, 42.1% rolling and 26.8% EWMA. Its S2-C loss was $5,328 versus $10,453 equal and $4,897 EWMA. BN-M02 earned 2.56% with rolling at 54.8% mean gross, versus 1.47% with S2-C at 38.7%. Independent funding also changes share quantities, feasible resizes, borrow and costs.

The continuous books recorded 860 openings each under S2-C, equal and EWMA, versus 858 under rolling. The two fewer rolling openings occurred in M06 and BN-M02, one each. Their funded histories differed despite identical source eligibility. For BN-M02 the net per gross-dollar-year was 3.1% under S2-C and 3.8% under rolling. These are observed exposure-normalized results.

All four methods admitted the same 6,212 of 6,220 stock reviews before account-specific constraints. 1,560/1,562 scheduled native signed candidates met this common forecast/control screen. A candidate on a held name can correspond to a resize or a rejected reversal. The rest of the entry rules still apply. Matched inputs do not isolate a pure neural sizing advantage at equal realized exposure.

[Full scorecard](ACCOUNT_PERIOD_SCORECARD.csv) · [Paired differences](BASELINE_VS_S2C_PAIRED_DELTAS.csv) · [Slide findings](SLIDE_READY_FINDINGS.md) · [Figure index](FIGURES_INDEX.csv) · [Financial QA and reproduction](BASELINE_REPRODUCTION_AND_QA.md)
