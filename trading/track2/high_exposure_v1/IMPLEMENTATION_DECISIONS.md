# Implementation decisions — frozen pre-results

1. Owner design + implementation prompt authorize two new matched books, eight100k
   accounts. No previous policy/account/model/source file is changed. No parameter
   selection after P&L, optional reversed direction or dynamic-gross experiment.
2.10:30/13:30 are nominal endpoints. Last required close completes at origin;
   two-minute receipt =>decision origin+2; next permissible raw open origin+3.
   Initial60m return uses9:30open to10:29close; later windows close[t−61] toclose[t−1],
   with every required scheduled minute valid. Leave-one-out median needs8othernames.
   No intraday overnight splice. Daily6−1 momentum uses previous history[-22]/[-126],
   all126 past session closes valid, using only original split-genesis signal factors;
   dividends/spinoff total-return adjustments are not invented.
3. First full session each calendar week is calendar-metadata-defined. Long membership
   reviewed only then, at10:32 actual decision; daily full-session sizing at10:32.
   Common membership tenure is10completed calendar sessions; actual filled positions
   also cannot be normally removed before10sessions. Forced legal/cap/carry exceptions
   are separately tagged. Micro13:30 review only if slot exists; on half days10:30
   still exists and flat decision is12:45. Long sizing skips half days.
4. Common basket proposed by directional scores before any q. Any selected missing
   S2C/control or stale price blocks all four discretionary updates (retain/defer).
   No filling from adjacent forecasts, future outcomes or surrogate heads. Common
   in-flight orders likewise block all four scheduled updates until resolved.
5. Original savedq values, clipped0.5–1.5, distribute each0.5NAV side with15% waterfill.
   Integer shares round toward zero. Retail preferred discretionary minimum2000USD
   chosen as a strict minimum, alongside>20% band; micro>1000USD. Replacements and
   mandatory reductions exempt. No H85/vintage/headroom rules or strategy stops.
6. No intentional leverage: admission uses actual execution-price/cost/collateral
   feasibility, gross<=NAV,15%new-name cap. At every received mark, a known gross/name
   breach creates minimal proportional integer-share risk reductions (not all-cash
   stops). Tiny share-rounding slack only, no discretionary cash buffer. Realized drift
   during receipt/order waits is measured and reported; no fabricated instantaneous
   cap restoration. Fixed ordering reductions/covers, shorts, longs; universe-index
   tie order everywhere. Side50/50 is the fixed target, with actual drift reported.
7. New orders have10wall-minute lifetime, clipped to actual session availability.
   No fill before decision+1; missing raw minute not fabricated. Each portion<=1%of
   received prior valid minute volume; partial retry only after fill receipt+nextminute.
   Opposing share targets net at stock level; reversal first covers current inventory.
   Minimum commission paid once cumulatively per physical order. Costs embedded in
   external price once; separate spread/impact attribution does not charge again.
8. Economic inventory changes at effective raw open; source/fill confirmation recorded
   effective+3. Account sends no new discretionary/risk orders while unsettled fills
   are still unknown. Opening-boundary liquidity, source/receipt assumptions remain
   conditional: no historical NBBO or broker locates/margin are certified.
9. Restrict150%of marked short value from cash, plus negative ordinary claims. No
   borrowing of restricted proceeds; no implicit loan/negative free-cash funding to
   enable new risk.2%ACT/365 borrow on original microdollar/minute integral convention,
   including nights/weekends using explicitly stale carried accounting marks, not
   manufactured market bars. Funding0 because negative financing is not admitted.
10. Micro flat orders start15:45 (close−15min), next permissible open. Expired failed
    closes retain actual inventory; mandatory carry liquidation attempted next opening.
    Long never flattens nightly.2024last actual marks and outstanding signed claims
    retained; no2025stock data or fabricated liquidation.
11. Signed original dividends accrue at ex transition and settle on source payment
    dates; short payment-in-lieu retained. Splits change shares/basis and old mark units
    together. OGN uses existing signed physical distribution, observed raw quote/open
    disposal,1%prior volume and original5-session conditional first-quote CIL policy;
    micro commission precision follows original FastEngine correction. Unpriced special
    intervals are excluded from measured exposure denominator and explicitly counted.
12. One shared received-mark timeline is vectorized over8×20stocks for exact RTH
    mark/exposure/risk checks. No minute rows/checkpoints are saved. Net positions,
    compact per-order/per-decision/per-day stock summaries only. Eight primary books
    run in one stream; smoke books are separate5-session fixtures per year.
13. All performance is exploratory/repeated2021–2024survivor sample. Prefix medianb
    is a genuine causal lull threshold; prefix20th percentile absent =>BIN20_UNAVAILABLE.
    Realized240m outcomes are read only by post-run report. Last accepted forecast-bin
    P&L is separate from240m calibration and not a future-volatility/direction forecast.
    Fixed-path1.5×commission/concession/impact and micro5+5stress are explicitly
    NONEXECUTABLE accounting add-backs, not new selected/funded variants.
14. Financial residual tolerance1e−7USD; descriptive float attribution tolerance1e−5USD.
    Realized exposure targets80%micro/90%long are diagnostic, never eligibility filters.
    Comparator assessment HOLD if mean exposure differs>5percentagepoints (pre-results
    materiality convention) or reconciliation/source quality fails; all raw deltas kept.
    No statistical superiority/Stage6claim; optional uncertainty/permutation not added.
