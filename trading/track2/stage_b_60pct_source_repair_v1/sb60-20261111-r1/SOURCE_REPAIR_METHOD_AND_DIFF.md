# Stage B: sealed method and deliberate differences

Policies: MICRO-CROSS-60 and LONG-HORIZON-CROSS-60; four separately funded arms each. This document records decisions before the full economic execution. SEALED_CONFIG.json is authoritative for this version. No parameters are chosen using returns.

## Original strict guard versus new estimator

`final_directional_slate/risk_inputs.py:20 control` uses `valid = (count == len(sample)) & (count >= 40)`. With the latest 60 scheduled same-clock matured observations this intentionally implements the inherited strict missing-data policy: one missing movement vetoes both controls. It is not claimed to be an indispensable statistical identity or silently relabeled a coding error. The Stage B estimator is a **new version**, FINITE40_OF_LAST60_ELAPSED_RMS_V1, permitted by the explicitly authorized experiment.

| Branch | Archived r4 | Stage B |
|---|---|---|
| History | Latest 60 same-clock strictly matured slots; all finite; at least 40 | Same latest 60 slots; at least 40 finite; no older-window expansion |
| Rolling | Median absolute matured log endpoint movement | Same median on observed support only |
| EWMA | Seed first square; v = .94 v + .06 x² | Preserve elapsed-slot decay and first observed initialization; normalize observed support |
| Missing endpoint | Veto control | No invented value; zero weight at its elapsed slot; retain count/span/ESS/gap provenance |
| Reference/model | Original frozen b/floor and original positive clipped q | Unchanged; exact origin/ticker/fold/issue identity; no adjacent joins |
| Rank pool | Select ten then veto all arms if one missing | Filter completed-signal cross-section to common four-arm eligibility, then rank 5+5 |
| LONG startup | pending_initial before weekly review; stale January basket survives | Weekly ranks refresh before any defer; daily unfunded retry uses latest weekly snapshot |
| Policy funding | 100% gross, 15% cap, old timestamps | New 60% gross, 30/30 sides, 9% cap; review 10:35/13:35 |
| Existing band | Original retail >$2000 path | v3 existing-position >20% AND >$1000; new retail ticket remains >=$2000 |
| Retry capacity | A zero-volume retry could retain an older earliest time | New child decision requires effective open strictly later than its own refreshed receipt |

For finite observations at slot indices I, seed at i0=min(I): w(i0)=lambda^(N-1-i0); all later observed i have w(i)=(1-lambda)*lambda^(N-1-i). RMS=sqrt(sum(w*x²)/sum(w)), ESS=sum(w)²/sum(w²). Missing middle/trailing scheduled slots decay the numerator and observed mass; they are not deleted from elapsed time. Leading slots have no invented seed. On dense windows this exactly reproduces the original recurrence to numerical tolerance (B0 receipt). Min40 is required independently of weight mass. Nonrandom missingness, low ESS and old support remain statistical limitations, not evidence of equal estimator quality.

## Source lineage and supplements

REPAIRED_INPUT_PROVENANCE.parquet retains original endpoints and separately reconstructed candidate endpoints from locally archived canonical/r4 supplement bars and verified split factors. 898 missing endpoint candidates can be reconstructed. Provider historical delivery/revision timestamps cannot be independently established for those reconstructed pairs. **None is promoted into primary controls.** All primary finite observations are from the original frozen matured movement tape under its original maturity contract (endpoint end+2 minutes strictly before decision). This is a conservative source hold, not invented historical availability. Candidates have primary_allowed=false and explicit PIT_HOLD. No original dataset is rewritten, downloaded, inferred or recalibrated. The original 131,111-row S2-C archive remains sealed; its forecast is 240 scheduled XNYS-minute endpoint absolute log return, never a directional score or full-hold variance.

## Causal selection and economic mechanics

Signals are original residual60 or previous-completed-session 6-minus-1-month momentum. Sorting is descending score then alphabetical ticker. Selection depends on finite exact risk/forecast support and at-decision received raw market state, not forecast magnitude or future outcomes. This availability-conditioned opportunity universe is a substantive direction-membership change versus r4. Four arms receive exactly the same signed stock identities at an admitted decision; positive q affects only side allocation. Fewer than ten eligible names means keep existing physical inventory/risks, otherwise flat. No arm-specific fallback, K=4 or later forecast substitution.

LONG membership refreshes only on the first valid full trading day weekly. Unfunded daily retries filter that current weekly snapshot; funded daily reviews only size existing membership. Native normal tenure is 10 sessions with three-rank hysteresis; mandatory risk/action exits remain. A retained young member missing current input holds the common update. No 914-session frozen pending basket is carried.

Water filling independently targets .30 per side and caps .09 per name, then causal integer shares. Existing no-trade bands are preserved as above. Raw-open fills require parent and child decision < effective time, two-minute receipt, next-valid open and ten-minute expiry. Volume participation is 1%; absent bars never fill. MICRO flat starts close-15 minutes; a legal next open may carry residual inventory and must be reported. Original cash, 150% restricted short collateral, signed dividends/dividend-in-lieu, splits, OGN claims/CIL and 2% ACT/365 borrow are inherited. Ordinary MICRO uses $0.002/share/no minimum plus 3+3bps; LONG uses $0.005/share/$1 minimum plus 5+5bps and original cent rounding. Native special-action disposal preserves its original 5+5bps contract even for MICRO; it is not recosted as an ordinary order. Short permissions remain conditional; historical locates and measured NBBO are not available.

## Code locations and validation

New package only: src/lstm_data/trading/track2/stage_b_60pct_source_repair_v1/{common,inputs,engine,report,cli}.py. The old Book/action kernel and read-only market loader are reused by subclassing. `inputs.estimate/history_window`, `engine.rank_order/choose/refresh`, `engine.fit_flags/execute/refresh_retry_capacity` implement the changes; targeted tests live in tests/stage_b_60pct_source_repair_v1/test_stage_b.py. SOURCE_MANIFEST.json seals 2,810 original files before preparation; verify_sources compares hashes after smoke and economic execution. EXECUTED_CODE.json seals the new implementation. No old run is relabeled or paired economically with these new 60% books.

Predeclared occupancy goals: MICRO mean full-RTH gross >=45%; LONG >=54% and >=90% nonzero sessions. MICRO intended next-open 10:36–15:46 is 310/390 minutes on normal days; the exact calendar ceiling is computed independently of returns. Forecast-covered inventory means its latest accepted sizing review still lies inside that original forecast's 240-minute target horizon; it is distinct from full holding exposure and from model input availability. No 20-strategy screen is authorized or executed.


Per-bin NET attribution HOLD: the inherited engine defers borrow accrual until flush, and updates the active forecast bin before a sizing-review flush. Total borrow/account NAV reconciles exactly, but some prior-interval borrow is booked to the new bin. Therefore FORECAST_BIN_PNL / LULL_PAIRED_DIFFERENCES and the actual_marked_hold_PnL_last_accepted_bin field are accounting buckets, not exact causal per-bin net results. Their totals bridge, but strict bin attribution is unsupported. Q/weight distributions, original calibrated forecasts and genuine post-hoc endpoint magnitudes remain valid. No per-bin net improvement claim is made. A future separately versioned instrumentation change must flush borrow under the old bin before switching; it is not implemented through another economic run here. Full-account P&L, six paired results, source/occupancy judgments and all original files are unchanged.
