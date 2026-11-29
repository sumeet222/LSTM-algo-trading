# Reporting qualifications after the completed funded screen

These qualifications concern saved diagnostic interpretation. They do not change a source, rule, order, fill, NAV, accounting component or funded B/C result. The original G3 numerical account tables and financial bridge remain unchanged. The lossless Parquet re-encoding is separately recorded in LOSSLESS_STORAGE_REPACK.json.

|Field/claim|Final status|Precise meaning and limitation|
|---|---|---|
|Full-book NAV, cash/positions/claims, signed price/action and once-only costs|PASS|216 independent books, 217,080 stored account-days; maximum Decimal residual 4.141e-21 USD, tolerance 1e-7 USD. This is not an independent execution audit.|
|Actual independent B/C net and risk differences|PASS_EXPLORATORY|108 matched ID/cadence/calendar pairs; different exits can lawfully change subsequent holdings, cash and missed entries. Both use original S2-C sizing.|
|Actual exit-time difference|PASS_MATCHED_SUBSET|Compare only closed episodes sharing algorithm, cadence, entry decision origin and ticker in both accounts. Do not treat unmatched/censored episodes as equal exits; duplicate B/C summary rows are counted once.|
|C_AFTER_CLIP_DISTANCE_CHANGED|PASS_LOCAL_DISTANCE_DIAGNOSTIC|Actual evaluated C distance differs from B formula on the same current C-state inputs; not a funded B-account counterfactual.|
|STOP_LEVEL_UPDATES|PASS_OWN_STATE|Actual own-account monotone stop updates, not an isolated C effect.|
|C_RAW_DISTANCE_CHANGED|POTENTIAL_INTERACTION_ONLY|Nonzero finite interaction at a supported check; includes checks where the previously locked stop already breached, so not every count is a newly applied distance.|
|C_MINUS_B_LOCKED_LEVEL_CHANGED|HOLD_UNVERIFIED_LOCAL_COUNTER|Its local hypothetical B calculation can run after an already-breached old stop, although lawful B would exit without updating. Do not use the raw saved counter as a verified causal locked-stop change count. Exact corrected count is UNOBSERVABLE_AT_SAVED_GRAIN; prospective bounded trace needed before such a claim.|
|C_B_FALLBACK|PASS_COMPUTED_UPDATE_SCOPE|Counts evaluated C updates that actually use B for unavailable current rank; already-pending or already-breached stops do not compute a fresh distance. It is not all missing hourly forecasts.|
|mean_forecast_context_gross|CONTEMPORANEOUS_CONTEXT_ONLY|Held gross with a legal current received hourly forecast context. It is not exact original daily-q allocation binding still within its 240-minute horizon.|
|Fresh-240-minute allocation-binding gross|UNOBSERVABLE_AT_SAVED_GRAIN|The saved daily aggregation does not retain all per-allocation forecast issue/expiry bindings. Do not substitute current hourly context or assert full-hold risk coverage.|
|Per-lot net profit/cost and bin net profit|UNOBSERVABLE / BIN_NET_HOLD|Physical financial totals and stock/side aggregates are supported; shared costs are not retrospectively assigned to idealized paired lots or bins.|

The G0 SIGNAL_SOURCE_AUDIT is the pre-economic identity snapshot: its pending-G1/G2 and NOT_MEASURED_G0 fields describe that stage, not a final global hold. Final actual lane outcomes are in LANE_STATUS; 36 source-valid IDs completed all six lanes. M09 and R08 remain HOLD_TIME (native late-only); T2/T3 remain HOLD_MODEL (no authenticated saved per-origin score panels). No other secondary HOLD is inferred solely from the historical missing document.

The fixed 20-session pilot included BN-M02 (active) and R07 (sparse): R07 had zero native entry candidates in that window. Twelve account paths were processed, not twelve funded pilot accounts. All 216 full-period accounts subsequently had real simulated executions. Split/dividend/OGN and partial-fill checks use explicitly labeled actual-source component fixtures, not fabricated profitable strategy trades.

All four C interaction sign quadrants are present in the saved annual counters. These count observed diagnostic checks, not independent trades or predeclared statistical trials. Entry, cost, source and fill counters in account summaries may count repeated attempts and overlapping reasons; they are not a disjoint event funnel unless explicitly labeled so.

Received-mark exposure includes flagged stale minutes; unmeasurable minutes remain explicit. Raw-share stops are split-transformed, while cash dividends and MRK/OGN signed obligations remain separate ledger components; there is no retrospective total-return stop adjustment. A cash/spin-off ex-action raw-price move can therefore affect a stop. This was locked and documented before the full run.

No classifier/LSTM fit or forward pass, new feeds, options valuation, 2025 price/label research, protected 2026 data access, NBBO/locate certification or Stage 6 audit occurred. Repeated-look 2021–2024 fixed-survivor results remain exploratory. No next-stage experiment is initiated.
