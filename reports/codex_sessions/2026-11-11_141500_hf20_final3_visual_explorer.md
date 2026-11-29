# Codex Session Report

## 1. Session metadata

- Date/time: 2026-11-11T14:14:14.020156-05:00.
- Contributor/session: Codex, local offline final-three presentation implementation.
- Requested: build/run/validate/handoff interactive frozen HF20 Track 2 trade explorer;
  user revised generated-data ceiling to 150 MB.
- Branch: `feat/track-a-data-intake`.
- Starting/ending HEAD: `95e8e5a62b4a7e04c1f1fd69d00536adf5b73c8a`.
- No commit, push, merge, reset, stash, rebase or branch change. No issue/PR.
- Start: tracked tree clean; untracked Track3 report, `src/lstm_data/trading/track3/`,
  `tests/track3_options_pilot_v1/`, `trading/track3/` protected. End adds only explorer
  namespace and this report. Upstream fetched successfully; ahead/behind 0/0.

## 2. Executive summary

Implemented and ran a usable Streamlit/Plotly offline app under
`visualization/final3_explorer/`, default R07-PERSIST/S2C_RISK. All 12 exact matched
accounts reconcile. All 8,029 virtual cohorts have genuine entry/exit-minute backing;
16,754/16,758 physical fill portions have exact source raw-open backing; four retained
R01 OGN disposal fills have no chart-minute backing. All 2,267 unique funded forecast
keys verify against original S2-C exports. Cache 14.847 MB;
offline interactive presentation 5.081 MB. Application/data QA
passes. Global type gate remains HOLD for 32 inherited errors; zero explorer errors.

## 3. Research/protocol impact

No research question, target, horizon, universe, input, feature, split, cost, policy,
portfolio, search space, model/prediction or final-test protocol changed. Presentation
metrics use saved NAV; no trading/model/feature code is imported or run. Original V3
R01/H85, V2 M04-T480 and R07 two-completed-daily-check policies preserved. Four arms
are matched within each policy but separately funded; parent/attainable books excluded.
Entry-only original S2-C endpoint magnitude is not direction or full-hold variance.
No independent Stage 6 audit, scientific-gate closure or fresh OOS confirmation.

## 4. Files created

All paths below are relative to `visualization/final3_explorer/` unless noted.

- `app.py`: primary interactive application, all policies/arms, overview, trade detail,
  exact saved forecast/sizing context, exposure/cost/attribution, source/methodology.
- `prepare_data.py`: deterministic source-bound cache builder; direct archive reads,
  finance/cause/account identity, 15m contiguous real-minute aggregation and hashes.
- `charts.py`: small pure Plotly helper module, capped price views and ET axes.
- `smoke_qa.py`: executable data/interaction QA and offline HTML export.
- `requirements.txt`: minimal existing-version dependencies, no installation performed.
- `.gitignore`: local cache, exports and Python bytecode excluded from Git.
- `README.md`: setup/run/navigation and main chart semantics; further detail in validation.
- `VALIDATION.md`: parity table, available/unavailable views, lineage, measurements,
  error history, exact static commands and browser/QA limits.
- `QA.json`: final measured runtime/interaction/integrity receipt.
- `validation/OWNED_PYLANCE.json`, `validation/FULL_PYLANCE.json`: installed-Pylance
  basic-profile evidence; global preexisting diagnostics preserved.
- `validation/ARTIFACT_INVENTORY.json`: generated final per-file hashes/sizes and total.
- `cache/`: owned derived Parquet daily/accounts/metrics/cohorts/fills/dynamic exits,
  risk context, 15m prices, XNYS metadata calendar, action flags, 36 showcase records;
  source-manifest/build JSON and parity CSV. All intentionally local/ignored.
- `exports/presentation.html`: self-contained Plotly overview/DD and one real trade
  illustration, embedded JavaScript; intentionally local/ignored.
- `reports/codex_sessions/2026-11-11_141500_hf20_final3_visual_explorer.md`: this mandatory handoff.

## 5. Files modified

No preexisting project file modified. Only newly created explorer files were refined
for runtime correctness, exact units, portable paths, missing-data states, readable
cards/tables, date-formatting efficiency and installed-stub compatibility. No original
experiment/source directory was written.

## 6. Files deleted, renamed, or moved

None. Original source data, shared work, archives and model bytes preserved.

## 7. Critical functions, classes, variables and config keys

- `prepare_data.Sources(root: Path)`: records per-file SHA256/mtime, optional frozen
  expected hash, schema/keys and quality metadata; `finish()` rehashes every consumed
  source. Original files are read-only; writes stay in owned cache.
- `finance(s, cache, calendar)`: exact RESULTS case catalog binds raw legacy arms;
  validates 12×1005 calendar, Decimal terminal/account bridges and archived metric
  parity; produces daily/accounts/metrics plus typed cohorts/fills. Initial NAV
  anchor is 100000 before first EOD, never an invented session mark.
- `risk_context(s, cache, cohorts)`: exact origin/ticker join to executed tensor,
  checked against original annual-bundle prediction exports; no nearest-time joining,
  reforecasting or recomputed multiplier. Fields: magnitude/rolling/EWMA log units,
  saved four-arm `g`, availability/control maturity and original issued/source clocks.
- `aggregate(frame, calendar)`: genuine OHLCV only; session+15m bucket+contiguous
  minute-run grain, no missing-bar fill; first/max/min/last/sum aggregation. `prices`
  uses original hashed monthly raw partitions and already executed gap supplement.
- `dates_et(values)`/`epoch_minutes(values)`: vectorized time identity conversions;
  UTC epochs retained; ET market date extraction avoids per-row libc formatting.
- `showcase(cohorts, context)`: stable 12-case/policy explanatory examples, outcome/
  year/short/action/hold/magnitude selection with no research eligibility effects.
- `app.load(name)` / `price_window(symbol,start,end)`: cached compact local reads;
  no giant source file accessed during widget use. Rebuild cache then restart app.
- `charts.price_figure`: filled physical BUY/SELL markers; separate labeled virtual
  entry-VWAP/last-exit segment and interval, split suppression, calendar gaps and
  source-backed/assumed timing annotations. No physical paired-trade P&L implied.
- Limits: 150,000,000 generated bytes, <=1000 price bars, <=150 physical markers/page,
  200 table rows/page. Full-book NAV never recomputed by trade filters.

## 8. Data/schema/provenance changes

Only derived display schemas created; original schemas and data untouched. Canonical
run `sizing-matched-20261110-r1`; raw cohort `case` maps to sealed account ID while
legacy arm/economic-mode fields are retained separately. 12,060 daily marks, 8,029
cohorts, 16,758 physical portions and 529,223 real 15m candles. Exact accounting
strings retained in accounts Parquet; chart arithmetic uses floats. Original sources
and 1,665 unchanged before/after fingerprints appear in source_manifest; every
original forecast key and every backed physical raw-open price reconciles. 10,374
missing minute slots remain missing. No post-2024 price data or new provider access.
Actions are raw-share retrospective flags, not PIT publication certification.

## 9. Dependency/environment changes

No package install/upgrade or global/project environment change. Existing `.venv`
Python3.14.6, Streamlit1.64.0, Plotly6.3.1, pandas3.0.6, Arrow23.0.1, numpy and
exchange_calendars. Isolated requirements document direct dependencies. Localhost
binding required sandbox escalation; authorized server remains at port8519 with
telemetry disabled. No external service, cloud, broker or new market API.

## 10. Commands and tests run

```bash
git status --short --branch
git branch --show-current
git rev-parse HEAD
git remote -v
git fetch --all --prune
git rev-list --left-right --count HEAD...@{u}
.venv/bin/python visualization/final3_explorer/prepare_data.py
.venv/bin/python visualization/final3_explorer/smoke_qa.py
.venv/bin/streamlit run visualization/final3_explorer/app.py --server.address 127.0.0.1 --server.port 8519 --server.headless true --browser.gatherUsageStats false
curl --silent http://127.0.0.1:8519/_stcore/health
.venv/bin/pyright --pythonpath .venv/bin/python visualization/final3_explorer --level error
.venv/bin/python scripts/check_python_types.py --pylance-dist /Users/pradeepgupta/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist
.venv/bin/pyright --project /private/tmp/final3_owned_pylance_config.json --outputjson
git diff --check
git diff --stat
```

- Final preparation PASS, 226.722s. Initial mixed-timestamp/invalid
  alert-icon failures corrected. An unoptimized prep was interrupted after a local
  stack sample showed per-row timezone-formatting overhead; vectorized dates fixed it.
- Final smoke QA PASS, 16.375s: 11 integrity/interaction groups,
  every account, individual holding selection, filters/reset/empty states, optional
  missing prices/forecasts/actions, raw aggregation/gaps, DST, causal joins, original
  hash preservation, HTML export and budget. No final app exceptions. No strategy
  tests/backtests needed or invoked; source research code never changed.
- HTTP health `ok`; Firefox live overview/metrics/NAV/DD visually observed. Browser
  host unavailable; intermittent native access timed out before full hero pixel QA.
  Every hero/account nevertheless executed through Streamlit AppTest with real data.
- Ordinary Pyright owned check zero. Final installed-Pylance basic owned config:
  **4 files, zero errors/warnings**. Config uses repository interpreter, installed
  bundled stubs/typeshed, all four owned Python files and explicit script import roots.
  No severity reduction, ignores, exclusions, broad Any or unjustified casts.
- Full installed-Pylance basic: **801 files, 32 inherited errors, zero explorer**,
  274.892s. Global type-clean gate remains **HOLD**. Receipts retain diagnostics in
  frozen Phase2/Phase3, Plotly tests and R01; no unrelated repair performed.
- Human editor verification: select `.venv/bin/python`, keep installed Pylance basic,
  restart/refresh language server, inspect Problems over all owned Python. Final
  editor Problems refresh is human-confirmed, not claimed done. Extension path above
  is verification-machine metadata and should be replaced on another computer.
- Nonfatal Arrow sysctl CPU-cache warnings under sandbox; local socket/ps/sample
  restrictions resolved by authorized task-scoped escalation, no data substitutions.

## 11. Experiment/results summary

No new empirical experiment. Archived matched net amounts retained exactly:
R01 EQUAL−8981.08, rolling−7968.61, EWMA−7703.25, S2C−8276.07 USD;
M04 +2606.13,+1718.00,−2567.51,−2036.51;
R07 +1895.02,+2984.09,+2318.84,+3111.78. All terminal residuals <1.1e-11 USD;
risk metric residuals <=1.11e-16 vs archive. R07's +127.68 vs rolling includes
−21.80 price,+153.98 signed actions,−4.50 extra costs. Retrospective exploratory
period, not fresh OOS or uniform magnitude-model improvement.

## 12. Reproduction instructions

Use repository setup and local archived inputs in README/VALIDATION source map; no
secrets or network needed. From root run preparation then smoke_qa, then `.venv/bin/streamlit
run visualization/final3_explorer/app.py`. Default streamlit port8501 or supplied8519.
After cache preparation the application is portable with this folder+cache and its
minimal environment. No original archive needed at runtime. Missing optional data
shows unavailable states; failed primary reconciliation shows PARITY_HOLD.

## 13. Git / collaboration status

Same branch/HEAD, fetch succeeded, 0 ahead/0 behind, no integration. Original Track3
untracked work unchanged. New explorer and this report are uncommitted. Generated
price/cache/HTML files intentionally ignored, original files not duplicated/staged.
No likely shared-code conflicts because implementation is isolated. A focused PR
is recommended after review. Exact staging guidance (only if later authorized):

```bash
git switch -c feat/hf20-final3-explorer
git add visualization/final3_explorer/.gitignore visualization/final3_explorer/app.py visualization/final3_explorer/prepare_data.py visualization/final3_explorer/charts.py visualization/final3_explorer/smoke_qa.py visualization/final3_explorer/requirements.txt visualization/final3_explorer/README.md visualization/final3_explorer/VALIDATION.md visualization/final3_explorer/QA.json visualization/final3_explorer/validation
git add reports/codex_sessions/2026-11-11_141500_hf20_final3_visual_explorer.md
git diff --cached --stat
git commit -m "Add offline frozen HF20 final-three trade explorer"
git fetch --all --prune
git push -u origin feat/hf20-final3-explorer
```

Review staged metadata/rights first; do not force-add cache/exports or bulk-add
`trading/`, `src/` or unrelated Track3 work. Do not merge/rebase over unknown work.

## 14. Known issues, risks and limitations

Global32 inherited static diagnostics/HOLD remain. Physical per-trade net P&L,
exact order-to-lot linking, full remaining partial inventory, fixed M04 partial tape,
certified receipts, per-stock marked exposure, daily action attribution and joined
realized240-minute outcomes unavailable. Four special OGN fills have no chart bars;
retained in physical ledger/NAV. Candle gaps retained. Browser hero pixel QA limited
by host/native accessibility failure, though AppTest render/interaction passes.
Retrospective survivor/action/cost limitations and horizon mismatch remain explicit.

## 15. Decisions requiring human or teammate review

No research decision needed for this authorized local tool. Human editor Problems
refresh, global inherited type repair in separate scoped work, and eventual code/PR
review remain. Distributing raw-derived cache requires appropriate data rights.
No Stage6 certification, new strategy, financial live use or global gate clearance.

## 16. Next recommended steps

1. Open `http://127.0.0.1:8519`, select policy/arm and a cohort; inspect raw candles,
   physical markers, virtual holding and original magnitude/size context.
2. Read VALIDATION limitations and source_manifest before presentations.
3. Privately transfer compact cache as needed, or rebuild from exact source archive.
4. Review a focused code-only PR; preserve existing work and scientific holds.

## 17. Artifact inventory

Cache 14.847 MB and one offline HTML 5.081 MB
are intentionally local/ignored. `QA.json` and validation receipts are small reviewable
metadata. `validation/ARTIFACT_INVENTORY.json` gives final file sizes/hashes and budget,
excluding itself, preexisting libraries/sources and Python bytecode. No checkpoints,
new market prices, raw corpus copy or giant multi-scenario artifact created.
