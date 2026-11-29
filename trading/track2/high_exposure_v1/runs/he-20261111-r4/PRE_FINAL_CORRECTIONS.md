# Correctness addendum to the sealed implementation decisions

The original economic decisions and their seal remain unchanged. This additive
record binds three implementation repairs, with no parameter selection:

1. An unfunded initial weekly basket is retained and retried at daily sizing
   opportunities, without daily re-ranking. Actual minimum tenure begins on
   admission. Established membership remains weekly-only.
2. The current completed observed close enters daily signal history only **after**
   the session, so the next session's weekly momentum uses the correct prior
   `d−22/d−126` observations. A consecutive-session stream test checks this state.
3. Additions to existing signed inventory allocate their already-charged physical
   fees/concessions to the correct side. Tests cover both directions and reversals;
   every daily side total must reconcile to account P&L.

r1 and r2 completed but are invalid attempts; r3 was interrupted and is incomplete.
Their files are preserved. Only r4 is eligible for final reported results. There
is one economic configuration, no model or parameter search and no claim that the
earlier invalid computations satisfy the requested primary execution gate.

Report-only QA also reconstructs terminal signed stock inventory from physical
order summaries and source splits, checks all accepted q/magnitude/b/floor keys,
and verifies selected weekly scores against independently streamed prior closes.
Source outcomes whose endpoint extends beyond 2024 are excluded from calibration.
Empty deferred smoke folds remain empty; undefined ratios remain unavailable.
