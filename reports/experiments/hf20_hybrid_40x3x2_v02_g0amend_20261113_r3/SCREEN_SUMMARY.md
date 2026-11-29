# HF20 hybrid v0.2 — completed feasible funded screen

G0 passed under the owner-authorized six-document amendment. G1 passed 110 tests. The fixed source-backed G2 pilot and restart checks passed. G3 completed 216 independent funded books over all 1,005 XNYS sessions in 2021–2024, and G4 reconciled their saved financial results. This is a retrospective exploratory screen, not a deployment approval.

The roster contains exactly 40 IDs × six lanes = 240 rows. There are 216 COMPLETE_EXPLORATORY accounts, zero VALID_NO_TRADE accounts, 12 HOLD_TIME lanes (M09/R08), and 12 HOLD_MODEL lanes (T2/T3). The held model lanes have no 2022–2024 financial result. All 216 funded books retain continuous cash and inventory across year boundaries.

The old G0 receipts remain unchanged and contain zero prior economic accounts. The six required document hashes and exact v1.1 amendment are in FROZEN_RUN_CONTRACT.json, together with the mandated null historical seventh-slot exception. The supplementary partner replication document has since appeared and is separately hashed as currently present; no forged replacement or seven-required-file pass is claimed. Native code/config/receipts independently establish R01/M04/R07 entry equivalence.

## Actual positive results

48 accounts finished with positive net P&L and 168 lost money. The five highest positive net accounts are listed below; every result, including losses and held lanes, remains in ALL_ACCOUNT_SCORES.csv. Values include marked year-end inventory and all booked costs.

|Algorithm|Lane|Net USD|Sharpe|Max DD|Mean RTH gross|Costs USD|
|---|---|---:|---:|---:|---:|---:|
|BN-D04|W1-C|11,960.32|0.795|3.98%|27.21%|9,011.33|
|MICRO-CROSS-60|W2-B|10,914.26|0.774|3.22%|20.42%|6,263.68|
|MICRO-CROSS-60|W2-C|9,697.60|0.701|3.99%|20.03%|6,294.69|
|BN-D04|W1-B|9,578.24|0.646|4.00%|27.44%|8,800.14|
|BN-D04|W2-B|7,776.68|0.618|4.38%|19.77%|6,066.54|

Long/short contributions below are real account-linked price + signed actions − allocated physical costs/borrow; they sum to the account net. They are not returns of independently rerun long-only/short-only portfolios.

|Account|Long net USD|Short net USD|Top ticker net USD|Share of account net|
|---|---:|---:|---|---:|
|BN-D04 W1-C|17,177.80|-5,217.48|TSLA 6,739.65|56.4%|
|MICRO-CROSS-60 W2-B|15,522.14|-4,607.88|AMD 3,331.58|30.5%|
|MICRO-CROSS-60 W2-C|13,650.17|-3,952.57|AMD 3,696.76|38.1%|
|BN-D04 W1-B|14,277.92|-4,699.68|TSLA 7,066.34|73.8%|
|BN-D04 W2-B|11,664.23|-3,887.55|TSLA 5,334.69|68.6%|

The leading BN-D04 W1-C book was long-biased: mean long gross 18.09%, short gross 9.12%, net exposure +8.97%. Its $19,908.20 raw-price P&L plus $1,063.45 signed actions less $9,011.33 costs produced $11,960.32 net. Longs earned $17,177.80 net; shorts lost $5,217.48. TSLA contributed $6,739.65 (56.3% of net). This is not market-neutral alpha or broad stock-independent evidence.

## B versus C and negative evidence

Both methods use original frozen S2-C within-stock sizing. C−B tests only the additional relative-magnitude-conditioned stop interaction, plus the lawful ensuing physical account path. Across 108 full-period pairs, C won 54 and lost 54; median net difference was $4.22. The 108 differences are correlated exploratory comparisons, not independent significance tests.

|Algorithm / schedule|B net USD|C net USD|C−B USD|C−B Sharpe|C−B DD (percentage points)|
|---|---:|---:|---:|---:|---:|
|BN-D04 / W1|9,578.24|11,960.32|+2,382.08|+0.150|-0.020|
|MICRO-CROSS-60 / W2|10,914.26|9,697.60|-1,216.66|-0.073|+0.760|
|BN-D04 / W2|7,776.68|6,339.09|-1,437.59|-0.104|+0.386|

Positive DD differences mean worse drawdown. For BN-D04 W1, actual exits differed for 177 of 656 common closed entry-origin/ticker episodes; 24 episodes were unmatched or censored. For MICRO W2 the corresponding count was 140/477 with 14 unmatched/censored; for BN-D04 W2, 133/451 with 17 unmatched/censored. These are narrower subsets than all account trades. Do not interpret the unverified local locked-stop counter as a causal effect; see QUALIFIED_DIAGNOSTICS.md.

|Worst account|Net USD|Max DD|Costs USD|
|---|---:|---:|---:|
|R02 F4-B|-21,614.20|22.53%|7,227.92|
|R02 F4-C|-21,439.50|22.42%|7,341.20|
|BN-D03 F4-B|-17,021.62|17.14%|7,405.60|
|BN-D03 F4-C|-16,246.48|16.38%|7,541.22|
|M07 W1-B|-15,951.93|16.78%|6,347.76|

31 accounts are labeled LOW_EVIDENCE by the locked exposure/episode/concentration screen. None crossed the specified 50%-DD / $50,000-cost safety flag, which does not constitute financing approval.

## Annual support and ending inventory

|Account|2021 net USD|2022 net USD|2023 net USD|2024 net USD|
|---|---:|---:|---:|---:|
|BN-D04_W1-C|5,106.97|1,210.68|5,310.14|332.53|
|MICRO-CROSS-60_W2-B|1,987.79|1,497.15|7,029.12|400.21|
|MICRO-CROSS-60_W2-C|2,184.20|478.60|7,611.31|-576.50|
|BN-D04_W1-B|3,618.42|311.93|5,206.46|441.43|
|BN-D04_W2-B|3,647.62|-1,379.32|6,804.14|-1,295.76|

Annual side, action and cost detail is in ANNUAL_RESULTS.csv; ticker/sector/year attribution is in EXPOSURE_COST_DIAGNOSTICS.csv. MICRO W2 gains were concentrated in 2023, and C lost money in 2024. BN-D04 W2 lost in 2022 and 2024. No years or zero-exposure sessions were removed.

At 2024 year-end the 216 books retained 1,426 aggregate physical stock positions. They are marked and censored in END_2024_OPEN_BOOKS.csv, not liquidated at invented future prices; no physical stop exit remained pending. Exact cash/claim/position and cumulative price/action/cost bridges reconcile all 217,080 daily rows to at most 4.141e-21 USD (1e-7 tolerance). The source-backed tests do not replace an independent Stage 6 execution audit.

## Measured execution and resources

- Preparation: 37.935 seconds, 60 monthly source reads, 9,712 native frame parity checks. One shared raw pass in the successful pipeline; two earlier technical fixture-only attempts also performed preparation and are preserved separately.
- Pilot: 12 account paths × 20 sessions, 69 orders, 1.344 seconds uninterrupted; resumed versus uninterrupted daily rows and order digest matched exactly. Sparse R07 had no native entries in this pilot window.
- Full screen: 216 books × 1,005 sessions, 271,764 finished physical orders, 549.681 seconds. Whole successful pipeline: 617.956 seconds. These times exclude implementation and static-check work.
- Peak RSS: 941,785,088 bytes including reporting. Shared raw scratch peak: 312,552,000 bytes, removed. No per-account market corpus or source dataset clone.
- New result bundle: approximately 48.7 MB after lossless Parquet re-encoding; exact final bytes are in HANDOFF_QA.json. The preferred 30 MB target was exceeded, while the 100 MB hard cap was respected. The 40.4 MB daily table retains all 49 columns/217,080 rows, exact Decimal accounting strings and zero periods; no precision or audit evidence was dropped to reduce size.
- 2,217 bound original files, code/configs and prior receipts preserved by SHA-256 and mtime. Frozen strategy code/parameters did not change after the successful G0.

## Limitations and handoff

Fresh-240-minute allocation-binding exposure is UNOBSERVABLE_AT_SAVED_GRAIN; current hourly forecast-context gross is a different diagnostic. The local C_MINUS_B_LOCKED_LEVEL_CHANGED counter is HOLD_UNVERIFIED_LOCAL_COUNTER. Per-lot net attribution and bin net P&L remain unavailable. These qualifications do not alter reconciled account economics; the exact field meanings and bounded follow-up are in QUALIFIED_DIAGNOSTICS.md.

Original S2-C is an unsigned 240-scheduled-XNYS-minute endpoint magnitude forecast, not direction, complete-hold variance or ten-day volatility. No classifier or LSTM fit/forward pass occurred. Costs are hypothetical raw-print concessions with original adverse-cent rounding; shorts and locates remain conditional, and signed actions use retrospective source handling. The static survivor sector map is not a historical point-in-time membership database. No 2025 prices/labels, protected 2026 data, new feeds, options P&L, NBBO certification or independent Stage 6 audit were used.

The screen does not establish incremental sizing superiority versus EQUAL/ROLLING/EWMA: both B and C use S2-C. Nor does 54/108 positive C deltas support a general C advantage. A possible future independently confirmable hypothesis is BN-D04 W1 C versus B, with exact forecast-binding and stop-change instrumentation and a separately authorized untouched population. It is not launched here.

Use RUN_COMMANDS.md for exact executed and read-only verification commands. Repository-wide static closure is reported separately in HANDOFF_QA/session report; the new nine owned Python files have zero basic Pylance-profile errors. No commit or push was made.

Final static check: 851 project-owned files, 32 errors in unchanged code, zero in the nine new files. Global release/editor HOLD remains despite passing experiment source/causality/accounting gates; exact diagnostics are retained in HANDOFF_QA.
