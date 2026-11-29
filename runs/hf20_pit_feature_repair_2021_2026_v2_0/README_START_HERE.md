# HF20 point-in-time feature repair

**Stage I, January 2025 through March 31, 2026.** A few missing minutes spread across many stocks and sessions disabled a large share of the original 14- and 20-session windows. The exact-source audit found no recoverable indexing error. Bounded approximations reopened trading. Four of five policies earned less with the observed-range treatment, and all five experienced a larger maximum drawdown.

## Why 2025 looked so different

Of 1,939,200 scheduled stock-minutes, 1,927,011 passed physical checks (99.37%). The 12,189 unavailable minutes comprised 12,133 absent minutes and 56 ambiguous minute keys. None of the 5,000 stock-sessions was wholly absent. Gaps occurred in 1,206 stock-sessions. The strict factory discarded each incomplete day’s high and low. A single bad day then affected up to 20 successive daily channel calculations and 14 ordinary-session ATR samples. In 2024, just 414 of 5,040 stock-sessions were incomplete.

R2 accepted 857 of the 1,206 incomplete stock-sessions under its fixed anchor and gap rules. The 2025 morning ATR count rose from **1,770 to 4,033 of 5,000**. BN-D04 went from **0 to 51 of 52 weekly ten-name quorums**. In Q1 2026, ATR support rose from 567 to 863 of 1,220 and weekly quorums from 5 to 13 of 13. The statistical R3 treatment supplied all remaining later-period morning ATR values. [Annual coverage](YEARLY_SOURCE_SUMMARY.csv) · [Weekly dates](WEEKLY_QUORUM.csv)

## Which entries actually changed?

In 2025 the original engines recorded 772 protection vetoes. **522 were unique proposals for a new position** and 250 were attempted position increases. The engine checks the six-hour entry confirmation, q and fresh mark before a flat candidate reaches that veto. Capital, cost and fill gates remain downstream. The weekly BN-D04 book never reached this candidate stage that year.

| Continuous books, five separately funded policies | Original / exact R1 | Observed range R2 | Statistical fallback R3 |
|---|---:|---:|---:|
| Filled long episodes | 242 | 520 | 601 |
| Filled short episodes | 126 | 371 | 426 |
| Net additional episodes vs original | 0 | **523** | **659** |
| Newly source-eligible signed candidates | 0 | 899 | 1,131 |
| Actual fills from those candidates | 0 | 555 | 698 |

R2’s 899 newly eligible candidates produced 555 fills. Existing holdings accounted for 333 and the submission capital/cap gate rejected 11. Under R3 those counts were 698 fills, 408 already held and 25 capital/cap rejections. A changed earlier position can displace a later original entry. This explains why the number of recovered fills exceeds the net increase in episodes. [Event-level pairing](NEWLY_RECOVERED_ENTRIES.csv) · [Year, side, policy and funding design](ORIGINAL_VS_RECOVERED_COVERAGE.csv)

## What happened to the money?

Net dollars after costs on a separate initial $100,000 per policy, carried continuously through March 2026. R1 matched R0 exactly. Drawdown is peak-to-trough daily NAV loss.

| Frozen policy | R0 net | R2 net | R3 net | Sharpe R0 → R3 | Max drawdown R0 → R3 |
|---|---:|---:|---:|---:|---:|
| BN-D04 | −$1,174 | +$164 | +$627 | −0.86 → 0.13 | 1.42% → 5.25% |
| M05 | −$2,810 | −$3,730 | −$5,714 | −0.71 → −1.02 | 3.80% → 8.23% |
| MICRO-CROSS-60 | −$45 | −$1,650 | −$2,756 | 0.01 → −0.47 | 3.35% → 5.17% |
| M04 | −$1,707 | −$1,996 | −$765 | −0.82 → −0.24 | 2.11% → 2.96% |
| BN-D05 | −$1,568 | −$2,504 | −$3,806 | −0.32 → −0.66 | 3.85% → 6.23% |

The run completed **15 new continuous and 15 new Q1 fresh-start accounts**. Ten separate R0 control paths verified archived balances and order digests. Stage II remains unexecuted. [Full account comparison](ACCOUNT_COMPARISON.csv) · [Figures](PRESENTATION_FIGURES/FIGURE_INDEX.md) · [Detailed findings](RESULTS_AND_LIMITATIONS.md)

**Interpretation.** This is an out-of-development-period, retrospectively inspected, exploratory replay. Per the owner’s instruction, the immutable archived sources use the original assumed receipt lag. Market event times and source hashes can be verified. Provider first-publication times and corrections embedded before archive capture cannot be independently established. Ambiguous versions were excluded. The reusable store supports a separately authorized development study under those same assumptions. [Store manifest](FEATURE_STORE_MANIFEST.json) · [Stage II handoff](NEXT_STAGE_2021_2024_OPTIMIZATION_PLAN.md)
