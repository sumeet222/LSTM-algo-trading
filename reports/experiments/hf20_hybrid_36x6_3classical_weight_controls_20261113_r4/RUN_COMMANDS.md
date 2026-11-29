# Executed commands and reproduction

From repository root, existing `.venv`, original manifest-bound local sources. No install, model operation, market feed, broker call or cloud service.

## Current gated execution

```bash
env PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python -m lstm_data.trading.track2.hybrid_sizing_v01.cli all --run-id hf20_hybrid_36x6_3classical_weight_controls_20261113_r4
```

The runner is exclusive and refuses a prior directory. To reproduce use a NEW_UNIQUE_ID and unchanged source/code/rules, not the completed ID. One shared raw source preparation serves the three independent 216-account arms, sequentially. It does not run old control P&L or a new full216S2Cscreen.

## Actual test command

```bash
.venv/bin/python -m pytest tests/hybrid_sizing_v01 tests/hybrid_screen_v02 tests/track2_high_exposure_v1 tests/stage_b_60pct_source_repair_v1 tests/incremental_s2c_screen_v1 -q
```

Original110 tests plus21 new q/storage/restart tests =131. The source-backed fixtures then verify actual ATR/hourly timing, DST/half-days, split/dividend/OGN accounting and raw-volume partial execution. Original S2C bounded replay compares saved240daily financial rows and saved69orderpilotdigest, and compares the new adapter's complete stop/value state to the authenticated original-kernel replay. Source risks are independently recomputed exactly at1005 morning origins/20100stockwindows using unchanged finite40, latest60slots, RMSlambda.94 and original b/floor.

The fixed G2 pilot is BN-M02 and M04 × all six cadence/exits × three new q arms =36paths,20sessions. These are not36new full-period financial results. New-arm restart versus uninterrupted requires full canonical typed value state, every daily row and order digest. A further BN-M02 EQUAL/EWMA B/C fixture crosses2021/2022. Original serialization/restoration code is unchanged. Pickle identity/memo bytes are not a valid substitute for full value-state equality.

## Read-only final verification

```bash
env PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m lstm_data.trading.track2.hybrid_sizing_v01.cli verify --run-id hf20_hybrid_36x6_3classical_weight_controls_20261113_r4
```

Run after completion. It verifies immutable old source/results/code/control hashes, all960unique nominal status identities and all saved decoded daily financial bridges. Daily calendar/order and year chains are additionally checked by report-only postprocessing. Return0 is accounting/source validation, not an independent execution/Stage6audit.

## Report-only analysis, no new funded accounts

```bash
.venv/bin/python reports/experiments/hf20_hybrid_36x6_3classical_weight_controls_20261113_r4/POSTPROCESS_ANALYSIS.py
```

The script refuses to proceed until G3reconciles all648books. It restores archived exact-money string fields from the immutable source CSV, adds all2592annual paired contrasts, all216ranked groups and all48previous-positive group diagnostics, verifies stock/side aggregate bridges, exact calendars and year NAV chains. No new parameter or trading rule, model fitting, common-support portfolio replay, long-only run or post-short lookahead study is performed. Full-period classical comparisons remain source-qualified; annual2021–2023 have no control source holes.

## Preserved technical attempts

The same all command with r1 returned2 in the pilot after raw pickle bytes differed despite equal daily rows/order digests; no full baseline accounts ran. Before-patch CLI bytes and diagnostic receipt preserved. Canonical typed complete value state was introduced with regression tests.

r2 returned2 in the year-boundary fixture because the inherited helper also asserted byte-identical pickle memoization immediately after restore. The adapter now checkpoints/restores with the original serializer outside that byte-only assertion and requires exact typed value-state, daily rows and order digests. The 36-path first20 pilot passed typed state parity before that later harness failure. Before-patch engine/CLI/report preserved; no q/cost/stop/accounting change.

r3 passed G0/G1/G2 and began EQUAL. Its original Decimal256storage grew faster than the short-pilot estimate. The task's own identified PID22348 was sent SIGINT (exit130) before the hard cap. No full books completed. All108648stored partial account-days (216×503sessions, through2022-12-30) remain in the failed directory, losslessly re-encoded twice with exact recovery proofs/original hashes in PARTIAL_LOSSLESS_REPACK and PARTIAL_CODEC_V2_REPACK. No original experiment was changed. SOURCE/risk/financial constants were unchanged; only restart harness and reversible storage coding were repaired. The final equal-prefix comparison verifies financial invariance against this partial run.

There were four raw preparation passes across these technical attempts, one in the final pipeline, not one total historical read. Do not count failed pilot/partial observations as extra completed accounts or another strategy variant.

## Static and Git checks

```bash
.venv/bin/python scripts/check_python_types.py --pylance-dist /Users/pradeepgupta/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist
```

Executed with a `nice -n10` prefix; lowering scheduling priority was denied by the sandbox, but the checker itself ran. Full profile basic860projectPythonfiles:32preexistingerrors,0newdiagnostics,334.564analyzerseconds. Focused `.venv/bin/pyright --project /private/tmp/hf20_hybrid_sizing_types.json --outputjson`:9newfiles/0errors. Exact results included in final resource/handoff QA. No exclusions, lower severity, ignore directives or broad casts. In editor select `.venv/bin/python`, retain basic, restart Pylance and refresh Problems; final human editor confirmation remains pending. Global static release/editor HOLD does not falsely become a financial failure or a green repository build.

Git status/branch/HEAD/remote/fetch/ahead-behind inspected. Branch feat/track-a-data-intake, HEAD95e8e5a62b4a7e04c1f1fd69d00536adf5b73c8a,0ahead/0behind, many preserved owner untracked files. No commit/push/reset/stash/integration. Do not gitaddall or pull blindly over this work.

## Schema and limits

DAILY_SCHEMA_AND_REPRODUCTION documents explicit encoded__ money and encoded_f64__ fields. Decode via money_unpack before interpreting NAV/cash. All original numeric values and float bits are restored exactly; no monetary rounding/date deletion/bridge loss. SOURCE_CONTRACT_BRIDGE explains actual source readiness, model/common masks and only3AVGOcontrol holes. The complete final resource/handoff seal records actual output bytes, cumulative failed-attempt bytes, peak RSS, runtime and scratch cleanup. Source-corpus clones0; raw temporary mmap312552000bytes plus bounded own repack scratch stayed under350MB. No old raw/model/forecast/account dataset is changed.

Final actual completion:allcommandexit0,648/648fullnewbooks,216originalreferencesverified. Readonlyverifyexit0 afterreportanalysis,651240newdailyrows/max5.200e-21USD,2263sourcefilesunchanged,960statuses. Final combinedpytest137passed12.35s(including6postrun syntheticpartialcheckpointfixtures); pre-full131passed6.32s. Final focusedprofile `/private/tmp/hf20_hybrid_sizing_final_owned_types.json`:11files0errors; mandatedcomplete-projectcheck862files32inheritederrors0new,264.459s. Intermediate36messagepass did not constitute source changes or an olderrorfix. Finaleditor/releaseHOLD;humanProblemsrefreshpending.

Succeeded fullarmseconds:EQUAL801.386960583,ROLLING695.346152583,EWMA607.945449458(sum2104.678562624). Complete successfulpipeline2229.005980459s,preparation39.301573667s/pilot14.246870667s;peakRSS1062223872bytes. These exclude earlierfailedattempts/engineering/static/handoff. r1recorded58.8092389998s,r265.3134684579s,r3interruptedpartialruntime not fully captured; last500-sessionlog311.35s,503savedfinalsessions. No invented overallr3runtime. Finalnewoutputs/cumulativecurrenttaskbytesandallbefore/afterhashesinHANDOFF_QA.
