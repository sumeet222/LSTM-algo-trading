# Measured performance and storage

- Final engine: 351.374442 seconds (includes final compact output writes; CLI source audits are additional).
- Final four-fold smoke: 25.370234 seconds.
- Final peak RSS: 501,809,152 bytes (501.809 decimal MB).
- All new delivered code/tests/reports/artifacts, including invalid attempts and this report: 16,374,023 bytes (16.374 decimal MB).
- Final r4 subtree including its smoke/replay/QA: 5,298,533 bytes (5.299 MB).
- Session temporary logs/type receipts/sample diagnostics under /private/tmp/high_exposure_*: 537,818 bytes (0.538 MB).
- Combined measured delivered + session temporary total: **16,911,841 bytes (16.912 MB)**.
- Real files: 660; symlinks: 84 (target data counted once, link metadata 10090 bytes).
- 30 MB target: PASS; 100 MB hard ceiling: PASS.

Measured roots are the new high_exposure_v1 output namespace, its source package,
dedicated tests and mandatory session report. Includes pycache generated for these
new modules. User-provided root prompts, unchanged original sources/libraries and
earlier unrelated explorer/Track3 work are excluded. No raw corpus was copied.
Transient pytest/type-checker framework scratch outside these roots is not a
delivered cache; explicitly named session logs above are nevertheless included.

Eight books share one raw-stream pass. Final primary: 8,040 account/day rows,
7,960 accepted stock/arm allocation rows, 16,821 order summaries (16,790 with fills).
No full-minute account, all-price, repeated model-inference or scenario-grid cache.
Sparse progress every 100 sessions exists for failure recovery, not minute replay.

Extra runtime was spent on correctness failures, preserved r1/r2 completed attempts,
interrupted r3, their repeated source/smoke checks and static analysis. The number
above is the measured corrected primary, not total elapsed session time or a claim
that only one computational attempt occurred. All attempts have identical economic
configuration hashes; no result-selection grid.

Largest delivered files:

| Path | Bytes |
| --- | ---: |
| `trading/track2/high_exposure_v1/runs/he-20261111-r1/HOLDING_DURATIONS.json` | 1,290,345 |
| `trading/track2/high_exposure_v1/runs/he-20261111-r2/HOLDING_DURATIONS.json` | 1,290,345 |
| `trading/track2/high_exposure_v1/runs/he-20261111-r4/HOLDING_DURATIONS.json` | 1,290,345 |
| `trading/track2/high_exposure_v1/runs/he-20261111-r1/SOURCE_MANIFEST.json` | 613,554 |
| `trading/track2/high_exposure_v1/runs/he-20261111-r2/SOURCE_MANIFEST.json` | 613,554 |
| `trading/track2/high_exposure_v1/runs/he-20261111-r4/SOURCE_MANIFEST.json` | 613,554 |
| `trading/track2/high_exposure_v1/runs/he-20261111-r3/SOURCE_MANIFEST.json` | 613,554 |
| `trading/track2/high_exposure_v1/runs/he-20261111-r2/PHYSICAL_ORDER_SUMMARIES.parquet` | 585,272 |
