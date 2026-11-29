# Input inventory and copy provenance

The intake verified 2,791 input hashes and 139 members of the successful parent R3 bundle. The copy register lists 166 selected files and 124 local byte-identical snapshots. The parent input manifest enumerates lower-level source hashes and repo-relative locations. Each CSV/Parquet entry includes row count and schema. Dates, key choices and account selection are summarized below.

| Status | Input and keys | Actual coverage and use |
|---|---|---|
| FOUND | Frozen five, original R3 feature partitions and schema receipts | 20-stock panel, partitioned by year, archived timestamps and locked quality hierarchy |
| FOUND | VARIANT and replay account ledgers keyed by design/account/date | 2021-01-04–2024-12-31, 2025-01-02–2026-03-31 and 2026-01-02–2026-03-31. Filter the five exact IDs. |
| RECONSTRUCTABLE, verified | Account/fill/order/ticker/minute and signed episode entry | Only the frozen five. Funded daily accounting, annual event counters and exit clocks reconcile. |
| FOUND | Forecast and realized magnitude keyed by stock/origin and checkpoint | F21–F24 and transferred F24, 122,935 matured outcomes across both periods |
| FOUND | Stock panel daily market context | Comparable dates require ≥10 stocks. No external benchmark acquisition. |
| UNOBSERVABLE_AT_SAVED_GRAIN | Vendor first release, revisions, real fills, actual locates and quotes | Assumed receipt time and modeled execution are documented separately. |

Original snapshot scorecards can contain additional policies or repeated summary windows. The canonical derived scorecard filters immutable IDs and uses exactly one row per design/account/period. The earlier diagnostics contributed only strategy-independent model and panel evidence.

[Copy and source hashes](SOURCE_COPY_MANIFEST.csv) · [Parent source inventory](source_snapshots/original_freeze_and_receipts/INPUT_AND_CODE_MANIFEST.json) · [Yearly R3 feature store manifest](source_snapshots/repaired_feature_provenance/FEATURE_STORE_MANIFEST.json)
