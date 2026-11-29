# HF20 final-three visual trade explorer

An offline Streamlit + Plotly presentation of the **already executed** final-three
MATCHED HF20 Track 2 accounts. Default: **R07-PERSIST / S2C_RISK**. Nothing here
downloads market data, runs inference, recalculates features, replays strategies,
changes account files or clears a scientific gate. Generated-data budget: **150 MB**.

From the repository root, using its existing authoritative `.venv`:

```bash
.venv/bin/python visualization/final3_explorer/prepare_data.py
.venv/bin/python visualization/final3_explorer/smoke_qa.py
.venv/bin/streamlit run visualization/final3_explorer/app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

Open the localhost URL printed by Streamlit. Preparation is a one-time step; restart
the app after rebuilding its cache. No source archive is needed at runtime once the
cache is present. For another machine, follow the repository environment setup and,
if needed, install this folder's `requirements.txt` with that environment's Python.
The versions are the existing environment versions; no upgrade was made here.
Supply the documented original local archives to rebuild, or transfer this derived
cache privately with appropriate data rights. Do not commit vendor price data.
`prepare_data.py --root PATH --cache PATH` supports an explicit source checkout and
output directory; the app reads `cache/` beside itself. Rebuilding only replaces
owned derived cache files, never experiment/source files.

The application has four tabs:

- **Equity & comparison:** exact saved account metrics; all four independent $100k
  NAV paths and full-history drawdowns, year selector/shading; optional all-policy
  metric table. A year filter does not rebase NAV or choose a new portfolio.
- **Trade on price:** searchable/selectable virtual cohorts; stock, entry year,
  long/short, winner/loser and final-exit filters; deterministic illustrative showcase;
  start/end date controls and presets; raw candles/close line, actual physical buy/sell portions,
  origin/decision timing, virtual holding span, volume and retrospective actions.
  The selected holding opens with one available XNYS session on each side.
- **Magnitude context** inside the trade tab: original S2-C calibrated 240 scheduled
  minute endpoint `|log(P_endpoint/P_origin)|`, bps = saved log units ×10,000;
  exact origin/ticker forecast validation; saved rolling/EWMA inputs, four saved
  multipliers, requested shares and executed virtual-entry notional where funded.
  No sign is inferred. Holdings can exceed this horizon; it is not full-hold variance.
- **Risk & accounting:** separate exposure/cash chart, cumulative already-embedded
  costs, and account-reconciled virtual-cohort lifetime attribution by stock, side,
  exit cause or exit year. **Sources & methodology** exposes lineage and caveats.

Use Plotly's modebar to save PNG, pan, zoom or isolate series. The trade chart has an
offline HTML download with embedded Plotly. `exports/presentation.html`, created by
QA, is a portable interactive snapshot of one overview and one holding; changing
accounts/holdings requires the Streamlit app. No Kaleido/browser screenshot package
is required. Default cap: 1,000 display bars, with daily/weekly aggregation over the entire long
interval, and 150 physical markers per page. Tables have 200-row pages and native sorting.

## Frozen policy identity

| Policy | Frozen rule | Accounts |
| --- | --- | --- |
| R01-A | intermediate 6-minus-1-month momentum, original V3 conservative/H85, weekly selection, dynamic exits, maximum 10 sessions | EQUAL / ROLLING_RISK / EWMA_RISK / S2C_RISK |
| M04-T480 | original V2 confirmed opening-gap continuation, fixed 480 scheduled-minute endpoint, native risk preemption | same four |
| R07-PERSIST | original compression/channel breakout, conservative/H85, two distinct valid completed-daily channel-failure checks, other native exits, maximum 10 sessions | same four |

All financial views use only `sizing-matched-20261110-r1`, 12 exact case identities
from its `RESULTS.csv`; there are 1,005 XNYS dates per account. Parent, ATTAINABLE,
unpaired and V3-M04 series are never used. Raw cohort `arm/population` fields are
legacy book/economic-mode fields; the authoritative `case` maps them to the catalog.
Matching is within each policy's four arms. M04 preserves original MICRO_PRO costs;
R01/R07 preserve RETAIL_CONSERVATIVE/H85. No new common-cost comparison is constructed.


## Semantics and limits

Filled triangles are actual simulated physical BUY/SELL portions, not inferred
long/short entries. The optional dashed/open-diamond segment is virtual entry VWAP
to last exit, not a paired physical trade or market-price interpolation. Cohort net
is the saved engine allocation; physical per-trade net P&L and exact order-to-lot
links are unavailable. Requested shares are intent. The full physical ledger includes
special OGN disposals even where no market-price window is available.

Candles and volume aggregate real raw-share minute observations within sessions,
splitting at every missing minute. No gap filling or raw/adjusted mixing. UTC identity
is retained; axes show ET/DST. Actions are retrospective flags; split-crossing virtual
price segments are suppressed. RTH virtual gross is different from signed physical
net; exit-year cohort attribution is different from calendar-year account return.

`NOT_JOINABLE` replaces missing forecast identity. Realized 240-minute outcomes,
certified receipts, complete partial inventory, ticker-marked exposure and daily
action-P&L attribution are unavailable and not manufactured. These repeatedly
inspected survivor-sample simulations are exploratory, with hypothetical costs and
no independent Stage 6 audit or fresh confirmation. S2-C supplies magnitude, not
direction or multiday variance, and is not uniformly beneficial.

Full source paths/hashes, units, reconciliation, missing fields and measured timings
are in **VALIDATION.md**, **QA.json** and **cache/source_manifest.json**. The local
cache/exports are intentionally Git-ignored. The app passes its QA; the repository
wide static gate retains 32 inherited errors in preexisting code.

## Date navigation and chart presentation

In **Trade on price**, enter **Start date (ET)** and **End date (ET)**, then press
**Apply dates**. No chart dragging is required. **Use preset** applies Selected
holding, 1 month, 3 months, 1 year, Full available history or a calendar year.
**Fit selected holding** returns to one observed XNYS session before/after the holding.
Custom/preset dates remain fixed across candle/line, resolution and time-axis changes
and other cohorts in the same stock/book. A new stock/account initializes its own
holding window. Invalid reversed dates keep the last valid applied range.

**Time axis** defaults to **Compress gaps between observed candles**: bars use
ordinal positions, so elapsed time is not proportional. Actual ET/UTC timestamps
remain in hover; within-candle/gap positions are display geometry only. Daily/weekly
markers map to a containing observed aggregate for display, retaining actual fill
prices and explicitly labeled underlying timestamps. Unsafe/out-of-window placements
are omitted and counted, with ledger rows retained. **Real elapsed time** restores
authentic timestamp spacing. Compression never inserts bars or interpolates prices.

**Price resolution: Auto / Intraday / Daily / Weekly** uses the existing 15-minute
cache. Auto retains intraday for short holdings, daily for intermediate ranges and
weekly for long histories. An oversized explicit choice is coarsened with a notice,
never silently sliced to the first 1,000 bars. Weekly groups split at action dates;
partial source coverage is labeled. All 20 stock histories genuinely span
**2021-01-04–2024-12-31**, with original gaps retained; no new cache was created.

The heading and legend have separate space; event labels appear on hover. Volume
is blue and starts at zero. Virtual LONG holdings are teal, SHORT purple; physical
BUY blue / SELL red triangles keep their original, separate meaning.

Manual visual check if browser automation is unavailable: choose R07-PERSIST /
S2C_RISK, Stock TSLA, SHORT, entry 2021-02-22 10:33 ET; Fit selected holding. Check
legend separation, blue volume and purple holding at normal/narrow widths. Toggle
both time axes, then apply one year and Full available history; dates/resolution
and real timestamps must remain explicit. The source signal origin is 10:30 ET;
10:33 ET is the actual entry, not a backdated signal.
