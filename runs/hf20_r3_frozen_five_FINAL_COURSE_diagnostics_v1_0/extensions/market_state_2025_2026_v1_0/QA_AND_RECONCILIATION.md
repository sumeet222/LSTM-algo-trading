# Finance, source timing and publication checks

**G0–G6 empirical result: PASS.** The five continuous accounts cover 1,555 funded account-days. The five fresh Q1 accounts contribute another 305, separately labeled. Every daily observation reconciles to its original book. The largest double-precision difference for long plus short versus the daily NAV change is $1.43 × 10⁻¹¹. The independent decimal cash/claims/inventory and cumulative side checks each stayed below $10⁻¹⁸.

| Evidence | Check | Result |
|---|---|---|
| Freeze | Original five IDs, B exits, interventions, repair manifest hash, S2-C reference sizing and independent $100,000 funding | All ten books match both original replay and authenticated S2-C comparison receipts |
| Parent | Course diagnostics and baseline-extension verifiers before adding files | 472 parent members and 119 prior sizing members plus its checksum verified |
| Daily ledgers | All original columns and dates compared to the sealed course daily table | Exact equality across 1,860 account-days |
| State timing | True XNYS sessions, preceding exact close receipt, DST, holiday and early close; future-data mutation and missing/late-source fixtures | All 311 outcome dates have 60 complete prior returns and 20 valid breadth names |
| Physical traces | Historical yearly order digest, actual first fill and submission, unchanged event economics | 860 continuous episodes and 175 fresh episodes. All 1,035 have matched submissions |
| Trade costs | Recalculate original retail quote and commission on every genuine fill portion | 2,572 portions on 2,556 orders with fills. Raw-open, tick rounding, 5 bps spread and 5 bps impact match within $10⁻⁸ |
| Exposure and action costs | Reconstruct per-episode daily stock price P&L and start/end holdings, then compare stock sums to daily side prices and fees | Matched both sides on every account-day; signed action and short borrow kept in the true account |
| Cohort observations | Closed net uses trace price + actions − commission − spread − impact − borrow | 842 continuous and 157 fresh episodes closed. The remaining 18 in each design are terminal open positions |
| Conditioned bridges | Sum each full category partition, including unknown and flat dates | Each account reconciles on every axis. The 250-day 2025 subtotal plus 61-day carried Q1 reproduces the continuous total |
| Presentation | Compare canonical chart CSV values, counts, timeline and held-direction transitions to published analytical tables | All 15 figures matched. Each PNG/SVG pair and all five policy panels received visual review |
| Reproduction | Recompute into fresh temporary storage from frozen inputs | All 37 analytic/display tables agreed. All 15 PNGs matched byte-for-byte |

## Tests and support

Seven diagnostic tests and 102 inherited regression tests passed. The receipt and exact commands are linked below. All 10 extension Python files have zero local Pyright errors or warnings using the repository Pylance basic profile. The project-wide static results and human editor status are recorded separately in the session report.

Four sessions met the reversal-like autocorrelation cutoff, three met the continuation-like cutoff, and 304 were inconclusive. The held-day minimum is 20 active days plus $20,000 of summed beginning exposure. For episodes, 20 resolved openings, 20 distinct resolved entry dates and three resolved names are required. Of 960 displayed policy/side/axis/state/period combinations, 859 have insufficient support in at least one view, including zero-opportunity unknown cells. A conditional mean or win rate with no eligible observations is blank. A funded dollar contribution on genuinely flat days can be exactly zero.

**Limits of the evidence.** The 20-stock panel is the available full-period proxy. The source lacks an independently audited vendor publication clock. Beta-adjusted returns describe complete stock holding sessions without fills; they do not identify a strategy alpha. Ticker daily concentration uses verified price changes and fill-level costs. Exact episode and daily-side net amounts are available at their labeled grains. Missing forward horizons remain censored. Stops and subsequent price moves do not identify the payoff of a hypothetical alternative exit.

[Source gate](provenance/G0.json) · [Contract lock](provenance/G1.json) · [Daily and episode parity](provenance/G2_G3.json) · [Quote arithmetic](provenance/FILL_COST_FORMULA_CHECK.json) · [Statistical support](account_tables/LOW_SUPPORT_AND_UNOBSERVABLE_CELLS.csv) · [Verification receipt](provenance/verification.json) · [Session report](SESSION_REPORT.md) · [Exact commands](REPRODUCE.md)
