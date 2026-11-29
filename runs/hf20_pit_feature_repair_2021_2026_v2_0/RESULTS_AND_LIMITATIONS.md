# Funded results and limitations

## Continuous accounts and the year boundary

Net dollars below include the original commissions, modeled spread and impact, 2% ACT/365 short borrow and signed corporate-action cash flows. Each row starts with $100,000 on the first actual 2025 trading session. R1 exactly reproduced R0 across the original annual order digests, NAV and cash/position ledgers. Fractional cents arise from borrow accrual. The change at December 31 is calculated against that year's actual closing NAV and outstanding claims.

| Policy | 2025 original / R2 / R3 | Q1 2026 carried original / R2 / R3 | Q1 2026 fresh original / R2 / R3 |
|---|---:|---:|---:|
| BN-D04 | $0 / −$1,366 / −$1,129 | −$1,174 / +$1,530 / +$1,757 | −$1,174 / +$1,348 / +$1,298 |
| M05 | −$1,871 / −$4,204 / −$4,319 | −$939 / +$474 / −$1,396 | −$1,404 / −$517 / −$1,860 |
| MICRO-CROSS-60 | +$1,232 / −$885 / −$998 | −$1,276 / −$765 / −$1,758 | −$1,500 / −$496 / −$1,246 |
| M04 | −$1,297 / −$1,591 / −$696 | −$410 / −$405 / −$69 | −$412 / −$406 / +$11 |
| BN-D05 | −$1,181 / −$3,807 / −$5,741 | −$387 / +$1,302 / +$1,935 | −$593 / +$869 / +$1,086 |

BN-D04’s R3 gross exposure rose from 1.32% to 32.38% of NAV on average. Longs contributed +$4,800 and shorts −$4,173. Its full-period profit depended on Q1 gains after a losing 2025. M05’s R3 gross exposure rose from 14.15% to 30.93%. Its longs contributed −$412 and shorts −$5,302. Turnover increased from $914k to $2.10m. M04’s R3 long contribution rose to +$2,542, but shorts still lost $3,307. The broad increase in activity did not consistently improve economic selection. The five policies share price paths and cannot be counted as independent evidence. [Returns, costs, turnover, exposures and risk](ACCOUNT_COMPARISON.csv)

## Entries, stops and observed movement

The 2025 M05, MICRO-CROSS-60, M04 and BN-D05 native counters were 351, 260, 100 and 620. Their post-threshold signed candidate counts were 351, 217, 100 and 531. In the continuous ranking kernel ten names enter the native counter on a rankable date before the side-specific robust-z cut. The original physical entries were 73, 73, 33 and 92. The protection vetoes on flat entry attempts were 163, 104, 63 and 192. Earlier development years recorded respectively 280, 123, 165 and 172 unique flat protection vetoes across the five original books, and 597, 663, 598 and 701 entries. [First operative reason by action](FIRST_REJECT_FUNNEL.csv)

R2 produced **299 long and 256 short fills** among newly eligible candidates over the continuous period. R3 produced **384 long and 314 short**. Some original admissions disappeared because inventory and available capital had changed. A repair can also create a technically rankable candidate that still fails a native six-hour confirmation. The broader potential-recovery file includes these earlier vetoes. [Paired decisions and earliest physical open](NEWLY_RECOVERED_ENTRIES.csv) · [Potential candidates including secondary gates](POTENTIAL_RECOVERIES.parquet)

On filled R2 recoveries, mean signed 240-minute movement was −0.053% for 299 longs and +0.005% for 256 shorts. At ten sessions it was +0.917% for 297 longs and −0.492% for 256 shorts. R3’s corresponding ten-session figures were +0.710% for 378 longs and −0.686% for 309 shorts. These ex-post marks use the first eligible physical open as the price reference. The event study includes hypothetical holding periods and right-censors missing or beyond-frontier prices. It supplies no causal estimate of trading profitability. [Cohorts, original eligibility and horizon denominators](EVENT_STUDY.csv)

Of 327 R2 episodes with the same policy, ticker, side and first-fill minute as R0, both paths closed 320 before the frontier. R2 closed 38 earlier, 281 at the same minute and one later. For R3, 316 episodes matched and 310 had two observed closures. Of those, 37 closed earlier, 272 at the same minute and one later. R2 used an observed-range ATR at 30,184 eligible stop checkpoints. R3 used it at 31,786, the statistical ATR at 9,423 and neutral exit momentum at 9,351. Neutral and ATR counts overlap. All audited locked levels tightened or stayed level in the protective direction.

Newly source-eligible, subsequently closed episodes contributed **−$3,750 across 546 R2 closures** and **−$5,525 across 688 R3 closures** in execution cash flows after commission and adverse fill pricing. This subtotal excludes signed dividends, borrow and open inventory. Matched episodes can have a different size and exit even at the same entry minute. Full account P&L reconciles all components. It cannot be assigned uniquely to a single stop change. [Matched exits](MATCHED_EXITS.csv) · [Matched locked levels](PAIRED_STOP_LEVELS.csv) · [Checkpoint use by side](STOP_UPDATES.csv)

## Accuracy and interpretation of the repair

The exact arm found no additional admissible same-vintage raw observation. R2 used physically present minute highs/lows only on ordinary sessions with valid first/last anchors, at most five missing minutes and at most two consecutive missing. Early closes continue to enter the original 20-session channel when complete and remain excluded as ATR samples. In 2025, 16 accepted partial stock-sessions had a gap adjacent to an observed extremum. The location of a true unobserved extremum remains unknown.

On pre-2025 complete sessions, deterministic one-, two- and five-minute masks and earlier observed ticker-specific patterns yielded 59,352 supported ATR comparisons. Median ATR error was zero. The worst was a **9.29% understatement**. Across 55,232 evaluable name-level robust-z admission comparisons there were no signed-admission flips. Individual masked highs could be 1.85% low and lows 3.51% high. These fixtures measure removal from one historical day at a time; simultaneous errors across multiple partial days could accumulate. Results do not establish that every real missing extremum was harmless.

R3 used decay 0.94. The last pre-2025 coefficient, **1.8711293583**, used 14,932 earlier mature cross-stock scale pairs. No later observations entered that fit. In all supported 2021–March 2026 comparisons against strict ATR, the estimated scale’s fifth/median/95th percentile errors were −21.4%, −0.5% and +23.6%. About 23.5% of estimates were more than 10% low. Observable calibration targets and actual missing-ATR cases may differ. The statistical fallback also changes which stops can update when a required hour is missing. [Masked and statistical errors by year, name and regime](FEATURE_APPROXIMATION_ERROR.csv)

## Scope of inference

The feature store has 1,316 genuine exchange sessions and 26,320 stock-day snapshots, plus scheduled hourly snapshots. Calibration and indicators use only earlier information under the original receipt convention. The archive was captured retrospectively. User authorization covered assumed bar-end plus two-minute availability; independent provider publication and prior-revision history are unavailable. Ambiguous records were excluded. Surviving liquid names, assumed short locates, modeled friction and later-period prior inspection constrain generalization. The economic comparison is an **out-of-development-period, retrospectively inspected, exploratory replay**. All five original freezes and official results remain separately identifiable. The Stage II plan requires a new authorization.
