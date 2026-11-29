# Pre-primary correctness follow-up (not outcome-driven tuning)

Before the primary run, source inspection confirmed original RETAIL_CONSERVATIVE
adverse cent rounding and cumulative commission-to-cent semantics. The new retail
Book now calls the exact original CostReference.quote kernel; actual total friction,
including adverse tick rounding, is split equally into assumed spread/impact channels,
without a second charge. MICRO remains owner-specified fixed3+3bps and .002/share
without a minimum. A direct synthetic parity assertion covers buy/sell211shares.

Partial-order traces now distinguish initial parent decision from actual later
resubmission, using only volume received before that child decision. This corrects
trace identity; targets/direction are unchanged. All financial changes occur before
the primary evaluation. Earlier five-session development smoke versions are retained,
not used to choose a profitable parameter. The latest code-hash-bound smoke gates
are the authority for launching the primary run. Cash/collateral solvency and
same-side budget admissions are enforced without borrowing restricted proceeds.
