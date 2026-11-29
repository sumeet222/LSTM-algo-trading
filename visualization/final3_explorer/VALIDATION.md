# Validation — frozen HF20 final-three explorer

Application/data status: **PASS_WITH_EXPLICIT_UNAVAILABLE_VIEWS**. Global repository
static gate: **HOLD — 32 inherited errors; zero explorer errors**. No Stage 6 audit,
new trading run, model inference, feature recomputation or empirical confirmation.
Data budget is **150,000,000 bytes**, per the current user instruction.

## Available and deliberately unavailable views

| View | Status | Evidence / limitation |
| --- | --- | --- |
| Four-arm equity and drawdown, all three policies | PASS | 12 exact MATCHED accounts × 1,005 common XNYS sessions; full funded NAV unchanged by trade filters |
| All-policy metrics, year/shading controls | PASS | terminal, returns/DD, Sharpe, Sortino, volatility and ES95 independently checked against archive |
| Raw 15m candles, close line and volume | PASS_WITH_GAPS | 529,223 contiguous real-observation candles; 48 monthly source partitions; 10,374 missing scheduled minute slots preserved |
| Physical simulated BUY/SELL markers and order hover | PASS_WITH_4_UNBACKED_SPECIAL_FILLS | 16,758 retained portions; 16,754 raw-minute-backed fills, exact raw-open residual 0 USD; four R01 OGN disposal rows retained without invented prices |
| Selected virtual holding and allocated lifetime P&L | PASS_WITH_SCOPE_LABEL | 8,029 virtual cohorts, all have actual entry/exit-minute backing; segment is entry VWAP→last exit, not physical paired fills or remaining inventory |
| Dynamic partial virtual exits | PASS | saved R01/R07 portions table; fixed M04 partial path unavailable; no unsupported inventory reconstruction |
| Original forecast / four saved risk multipliers | PASS | all 2,267 unique funded origin/ticker keys verify against original C-A FT16/CLOCK/C3 exports; original archive has 131,111 eligible forecasts |
| Post-hoc realized 240m magnitude comparison | DISABLED | genuine outcome not present in joined entry export; not re-created |
| Exposure, embedded costs, allocated lifetime attribution | PASS_WITH_SCOPE_LABEL | RTH filled virtual gross, signed close physical net and cash proxy are distinct; attribution reconciles by account |
| Physical per-trade net P&L / exact physical order-to-cohort links | DISABLED | PER_TRADE_NET_PNL_UNAVAILABLE; original compact exports lack exact linking/allocation fields |
| Certified signal/mark receipts, per-ticker marked exposures, daily action P&L, adjusted/raw transformation | DISABLED | fields not saved or transformation not verified; no imputation |
| PNG / offline HTML | PASS | Plotly native PNG modebar present; embedded-JS downloadable HTML and presentation snapshot |

The 36 showcase cases (12/policy, S2C origins transferred to another arm only when
that exact origin/ticker/direction was funded) are deterministic explanatory cherry
picks: annual outcomes, short/action/hold examples and magnitude extremes, deduplicated
to the 12-case cap. They are not representative evidence. All other cohorts remain
searchable. No missing loser, short or special fill is removed from full-book results.

## Account identity and financial parity

Only `trading/track2/final_directional_slate_v1/runs/sizing-matched-20261110-r1/`
feeds accounts. Exact IDs are `RESULTS.strategy_id + '_' + variant`. Raw cohort
`arm/population` are preserved as legacy fields, then mapped through `case` to the
catalog; no parent, attainable, unpaired or V3-M04 series enters a chart. M04 retains
its original MICRO_PRO mode; R01/R07 retain RETAIL_CONSERVATIVE/H85.

| Policy | Arm | Net USD | Status |
| --- | --- | ---: | --- |
| M04-T480 | EQUAL | +2,606.13 | PASS |
| M04-T480 | ROLLING_RISK | +1,718.00 | PASS |
| M04-T480 | EWMA_RISK | -2,567.51 | PASS |
| M04-T480 | S2C_RISK | -2,036.51 | PASS |
| R01-A | EQUAL | -8,981.08 | PASS |
| R01-A | ROLLING_RISK | -7,968.61 | PASS |
| R01-A | EWMA_RISK | -7,703.25 | PASS |
| R01-A | S2C_RISK | -8,276.07 | PASS |
| R07-PERSIST | EQUAL | +1,895.02 | PASS |
| R07-PERSIST | ROLLING_RISK | +2,984.09 | PASS |
| R07-PERSIST | EWMA_RISK | +2,318.84 | PASS |
| R07-PERSIST | S2C_RISK | +3,111.78 | PASS |

Maximum terminal NAV residual vs original Decimal initial+net:
**1.04e-11 USD**, below **1e-7 USD** tolerance.
Maximum risk-metric residual vs archived risk table:
**1.11e-16**. Terminal holdings/pending orders are zero.
Daily NAV = cash + claims + signed physical value + special asset marks. Restricted
cash is not counted twice. Cohort lifetime price + action − allocated cost − borrow
− funding reconciles to account net; costs embedded in fill prices are not charged
again. Exact accounting strings remain in `cache/accounts.parquet`.

Returns use previous daily NAV with a pre-first-session $100k capital anchor. The
first saved EOD NAV can already include trading; no artificial $100k session row is
inserted. Drawdown includes initial capital. Sharpe/vol use sqrt(252), sample SD;
Sortino uses MAR0 downside RMS over all sessions; ES95 uses the worst ceil(.05×1005)=51
daily returns. No metric uses chart candles or selected-trade portfolio reconstruction.

## Price and execution checks

Original monthly raw minute OHLCV is read with genuine/non-imputed/RTH predicates;
only the existing executed raw gap supplement supplies missing source keys. No
prices after 2024, new data request, V5 archive scan or source edit occurs. Candles
split at every missing minute/session, with first/open, max/high, min/low, last/close
and sum/volume. An independent real-row sample in each month checks those values;
QA also tests a deliberate gap on synthetic QA-only data that never enters cache.
Candle count is 1–15 actual consecutive minutes; partial bars are labeled.

Every rendered fill retains order/source ID, signed shares, decision/effective/posting
UTC, execution/raw-reference price and modeled costs. Effective >= decision and
posted >= effective; cohort first fill >= saved decision and final exit >= entry.
UTC identity is preserved. DST QA checks March 12/15 2021 map differing UTC hours to
09:33 ET. Original forecast availability <= entry decision and matured controls <
decision at every verified entry. These are saved/assumed clocks, not certified receipts.
Physical BUY/SELL is never reinterpreted as a particular long/short entry. A virtual
entry VWAP/last-exit segment is not an execution-by-execution inventory path. Split
crossing virtual price segments are suppressed; holding intervals remain displayed.
Line charts break across absent observations and sessions. No adjusted prices are
plotted against untransformed raw fills.

## Original-file hash audit and lineage

**1,665 original consumed files** SHA-256 hashed before/after the final
preparation; all hashes and mtimes unchanged. Final QA independently rehashed them.
Core result files also match their frozen content-manifest hashes; raw monthly,
gap-supplement and original prediction partitions match their executed source seals.
`cache/source_manifest.json` records every full relative path, purpose, keys, units,
timezone, run identity, byte size, before/after hashes and quality scope. The original
files remain in their original directories; no source is copied wholesale.

Forecast joins use exact original origin UTC minute + ticker; funded cross-arm sizes
add policy + direction and authoritative arm/account. No nearest-time forecast join,
Phase2 weights, signed-head substitution, future-outcome filtering or new multiplier
calculation. The saved tensor and original exports agree for all 2,267 entry keys.
Magnitudes are endpoint absolute log return; multiply by 10,000 for bps, without sign.
R01/R07 hold up to ten sessions, exceeding the 240 scheduled-minute forecast endpoint;
M04 holds 480 scheduled minutes under its frozen rule. No full-hold variance claim.

## Measured storage and performance

- Final preparation: **226.722 s** (one-time, including original
  source hashing/readback); prior successful pass was 140.527 s. Initial unoptimized
  formatting pass was interrupted after a stack sample found per-row macOS timezone
  formatting overhead. Vectorized ET date extraction fixed that bottleneck.
- Cache: **14,846,559 bytes (14.847 MB)**.
- Offline `exports/presentation.html`: **5,081,011 bytes
  (5.081 MB)**, with embedded Plotly, no CDN dependency.
- Total before final documentation/static receipts: **20,013,980
  bytes**. Final exact inventory/bytes are in `validation/ARTIFACT_INVENTORY.json`.
- Cold AppTest render including loading and figure serialization: **1.561 s**.
- Four subsequent selected-cohort rerenders: 0.364, 0.349, 0.336, 0.281 s;
  median **0.343 s**. All 12 account switch/selection
  timings are in `QA.json`. These measure local Python render, not browser/network paint.
- Final QA: **16.375 s**. Runtime only reads compact cache; no original
  giant source files, model, server outside localhost, or strategy execution.
- Price detail cap: 1,000 bars and 150 physical markers per page; cohort/physical
  tables page at 200. Full-book NAV remains 1,005 dates per arm. No full minute corpus
  is duplicated; raw source libraries/preexisting files are excluded from the budget.

## Commands and observed results

```bash
.venv/bin/python visualization/final3_explorer/prepare_data.py
.venv/bin/python visualization/final3_explorer/smoke_qa.py
.venv/bin/streamlit run visualization/final3_explorer/app.py --server.address 127.0.0.1 --server.port 8519 --server.headless true --browser.gatherUsageStats false
curl --silent http://127.0.0.1:8519/_stcore/health
.venv/bin/python scripts/check_python_types.py --pylance-dist /Users/pradeepgupta/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist
.venv/bin/pyright --project /private/tmp/final3_owned_pylance_config.json --outputjson
```

Preparation and final QA **PASS**. QA covers 11 integrity/interaction groups, every
policy/account render and cohort selection, empty filter/reset, deliberate absent
optional price/forecast/action cache, source immutability, gaps/DST, and offline HTML.
No heavyweight test framework or new dependency was installed. Initial emoji validation
and mixed timestamp-dtype failures were corrected; final app tests have no exceptions.
Arrow CPU-cache sysctl warnings inside the sandbox are nonfatal and do not alter data.

Local socket binding was sandbox-blocked; the authorized localhost rerun succeeded
at `http://127.0.0.1:8519`, health response `ok`. Firefox visually showed the live
comparison table/NAV/drawdown. Browser-host access was unavailable; native Firefox
access became intermittent and timed out before a complete hero pixel review. The
hero and all supporting panels nevertheless execute with real data in AppTest;
this is not a claim of screenshot-based QA for every chart. PNG modebar controls were
observed in the live browser; the portable HTML snapshot was generated and checked.

Final owned installed-Pylance basic profile: **4 files, 0 errors, 0 warnings**
(`validation/OWNED_PYLANCE.json`). Its temporary config includes this whole folder,
repository interpreter, installed bundled stubs/typeshed and explicit local script
import roots; no exclusions, ignored diagnostics or severity reductions. Config is
verification metadata, not an application dependency. The machine-specific extension
path above must be replaced by a collaborator's installed Pylance `dist` directory.

Full repository check: **801 files, 32 inherited errors,
0 explorer errors**, runtime 274.892 s. Receipt:
`validation/FULL_PYLANCE.json`. These match inherited Phase2/Phase3, Plotly-test and
frozen R01 diagnostics from preceding reports. No unrelated/frozen code is edited to
clear them. Thus global type-clean gate remains **HOLD**; application/data QA passes.
Human editor verification: select `.venv/bin/python`, retain installed Pylance basic,
restart/refresh language server and inspect Problems over project-owned Python. The
final editor Problems refresh is human-confirmed and has not been claimed here.

## Interpretation and handoff

R07 S2C's rolling-relative +$127.68 includes −$21.80 price, +$153.98 signed actions
and $4.50 extra costs. R01 S2C loses less than EQUAL but has worse DD; M04 S2C worsens
EQUAL/rolling. Differing funded paths do not hold identical shares or trades. Repeated
investigation, the survivor universe, hypothetical execution and retrospective actions
prevent new OOS, trading-profit or universal S2-C benefit claims. Stage 6 is separate.
No commits, pushes, merges, raw edits or changes to predictions/account paths occurred.
See the mandatory session report for exact Git state and protected preexisting work.

## Detailed source paths


Full relative paths, SHA-256 before/after, column keys, units, purpose and identity
are in `cache/source_manifest.json`; exact account IDs and Decimal amount strings
are in `cache/accounts.parquet`.

- `trading/track2/final_directional_slate_v1/runs/sizing-matched-20261110-r1/results/`:
  `RESULTS.csv`, `DAILY_NAV.parquet`, `COHORTS.parquet`, `PHYSICAL_FILLS.parquet`,
  `DYNAMIC_EXIT_PORTIONS.parquet`, output manifest and run receipt.
- `trading/track2/final_directional_slate_v1/`: frozen registries/content manifest,
  `SIGN_INDEPENDENT_RISK_INPUTS.npz` and `RISK_INPUT_READINESS.json`. This is the
  executed entry tensor, not Phase 2 approximation weights or auxiliary signed heads.
- `trading/track2/stage35/completion_v2/audits/signals/F21/` through `F24/`:
  genuine archived predictions; all funded origin/ticker keys cross-checked against
  these exports, whose identities are in `FULL_SIGNAL_COVERAGE_REPORT.json`.
  Original archive contains 131,111 input-eligible forecasts. No model file is loaded.
- `trading/track2/stage012/original_bundles.json`: original C-A FT16/CLOCK/C3 identities.
- `trading/track2/final3_risk_attribution_v1/runs/analysis_01/MATCHED_PORTFOLIO_RISK_TABLE.csv`:
  metric parity reference. Metrics are independently checked from authoritative NAV.
- `data/processed/hf20_hf1m_long_v1/776328445b7ac6e7815ef3a483e9c8ded1eb6d56/qa_v2/canonical_observed/2021-01.parquet`
  through `2024-12.parquet`: original raw-share minute observations, projected to
  genuine non-imputed regular-session bars. Monthly hashes are bound by
  `trading/track2/rapid_v1/audits/FROZEN_BOUNDARY_BASELINE.json`.
- `trading/track2/stage35/final_backtest_v4/ECONOMIC_GAP_SUPPLEMENT_MANIFEST_V4.json`
  and its exact `sources/gap_raw/YYYY-MM-DD.json` files: already archived, executed
  supplemental raw observations, added only for missing keys. No new requests.
- `trading/track2/stage35/completion_v3/ACTION_PROVENANCE_V3.jsonl`: retrospective
  split/dividend/spinoff annotations; not a certified point-in-time publication tape.


## 2026-11-11 presentation and date-navigation repair (append-only follow-up)

**PASS**: `app.py`, `charts.py`, `smoke_qa.py` updated in place; builder, historical
cache, source manifest, accounts/predictions/executions and prior reports preserved.
Heading is outside Plotly; legend has a reserved row (130px top margin, 110px maximum
legend height, wrapping/scrolling on narrow widths). Event text is hover-only; the
vertical modebar has a reserved right margin. Volume is blue #2563EB at .85 opacity
on its own zero-based share axis. Virtual LONG/SHORT use teal/purple dashed
open-diamond lines; actual physical BUY/SELL timestamps, prices and styling unchanged.

Start/end ET pickers + Apply dates, presets/month/year/full history, and Fit selected
holding work without dragging. Custom dates persist across plot modes and other
cohorts in the same stock/book; new stock/book initializes deterministic bounds.
Compressed observed-bar ordinals are the default; fractional positions change only
display geometry, with exact ET/UTC times and real fill prices in hover. Elapsed mode
uses original timestamp coordinates. Unsafe placements are counted/omitted with
ledger records retained. Line traces retain null breaks; no prices or bars are filled.

All 20 stocks genuinely have cached observations from 2021-01-04 to 2024-12-31. Auto
uses intraday/daily/weekly aggregation over the entire applied interval; explicit
oversized requests coarsen with a notice, never a first-1000-bar slice. Aggregation
uses observed first/max/min/last/sum, real XNYS session lengths, partial coverage flags
and weekly action-date boundaries. TSLA full history: 26,046
source bars → 210 weekly/action-separated display bars.
COP many-event check: 29 action events, 226 weekly bars, seven partial-coverage bars.

Final smoke QA **PASS**, 19.073s: original account/forecast/source tests
plus 11 presentation/navigation cases, including TSLA SHORT 2021-02-22 10:33 ET
(signal origin 10:30 ET), Friday→Monday compression, DST labels, opposing virtual
sides, daily/weekly OHLCV, disjoint/year/reversed/full date ranges, mode/cohort
persistence and Fit. All 12 books and all 8,029 chart-backed cohorts retained. All
14 existing cache files byte-identical; all 1,665 original source hashes
reverified. No cache rebuild or new market/provider read; `prepare_data.py` not run.

Measured Python/AppTest: cold app 1.021s; median holding
selection 0.346s; normal TSLA figure assembly
0.050s; full-history aggregation+figure 0.121s;
full-history app rerender 0.413s. These are not
browser-paint benchmarks. Cache unchanged **14,846,559 bytes (14.847 MB)**;
HTML export 5,108,426 bytes. Final footprint/delta is recorded by
`validation/PRESENTATION_AFTER.json`; under both the +5 MB preference and 150 MB total
limit. The previous artifact inventory remains the original-version receipt.

Fresh startup at **http://127.0.0.1:8520**, local health `ok`; existing8519 untouched:
`.venv/bin/streamlit run visualization/final3_explorer/app.py --server.address 127.0.0.1 --server.port 8520 --server.headless true --browser.gatherUsageStats false`.
`.venv/bin/python visualization/final3_explorer/smoke_qa.py` passes. Final owned
installed-Pylance basic: **4 files, 0 errors/warnings**; full project: **801 files,
32 diagnostics identical to the previous inherited set, zero explorer errors**.
Global type-clean gate remains HOLD; new application checks pass. Final commands:
`.venv/bin/pyright --project /private/tmp/final3_owned_pylance_config.json --outputjson`
and `.venv/bin/python scripts/check_python_types.py --pylance-dist /Users/pradeepgupta/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist`.
Versioned receipts have the `PRESENTATION_` prefix; no severity reductions or ignored
diagnostics. Refresh the editor with `.venv/bin/python` and Pylance basic; final
Problems refresh remains human-confirmed.

**Graphical review limitation:** isolated browser host unavailable; native Firefox
actions rejected stale user-window state. No automated pixel/screenshot claim. Layout
geometry, actual Streamlit rendering and interactions pass programmatically. Manual
check: use README's TSLA SHORT/Feb22 case at normal and narrow width, check legend
row/blue volume/purple segment, toggle both axes, then apply 2022 and Full available
history. No dragging is needed. Scientific/price/accounting caveats above still apply.
