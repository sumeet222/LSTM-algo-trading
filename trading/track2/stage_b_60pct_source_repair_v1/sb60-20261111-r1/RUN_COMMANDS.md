# Commands actually executed (repository root)

Interpreter: repository .venv/bin/python; versions in ENVIRONMENT.json. No upgrades or new packages. Current unique namespace: sb60-20261111-r1. Original run he-20261111-r4 is immutable and economically different.

```sh
git status --short --branch
git branch --show-current
git rev-parse HEAD
git remote -v
git fetch --all --prune
.venv/bin/python -m lstm_data.trading.track2.stage_b_60pct_source_repair_v1.cli preflight
.venv/bin/python -m lstm_data.trading.track2.stage_b_60pct_source_repair_v1.cli prepare
.venv/bin/python -m pytest -q tests/stage_b_60pct_source_repair_v1 tests/track2_high_exposure_v1
.venv/bin/pyright --project /private/tmp/stage_b_types_config.json --outputjson
.venv/bin/python -m lstm_data.trading.track2.stage_b_60pct_source_repair_v1.cli smoke
.venv/bin/python -m lstm_data.trading.track2.stage_b_60pct_source_repair_v1.cli run
.venv/bin/python -m lstm_data.trading.track2.stage_b_60pct_source_repair_v1.cli report
.venv/bin/python -m lstm_data.trading.track2.stage_b_60pct_source_repair_v1.cli verify
.venv/bin/python scripts/check_python_types.py --pylance-dist /Users/pradeepgupta/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist
```

Fetch required sandbox escalation to write FETCH_HEAD and then succeeded; no pull/merge/rebase, commit, push or unknown-file cleanup. Starting branch feat/track-a-data-intake; SHA95e8e5a62b4a7e04c1f1fd69d00536adf5b73c8a. Starting tree contains substantial untracked prior work, preserved. Branch is synchronized with fetched upstream.

45 tests passed repeatedly (last recorded4.22s); five source-driven smoke folds PASS; a single full economic pass8×1,005 completed385.207s; post-run report and independent verification PASS. No returns-based revision or second full economic execution occurred. Post-execution additions affected reporting/archive serialization only: detail_tables, source_window_bounds and pack_holdings; these were invoked directly against verified ledgers. pack_holdings produces deterministic gzip, verifies byte-for-byte decompression, records original SHA and removes only its known generated Stage B uncompressed spells. No original source/run file is removed. Current report command performs those same steps automatically on a fresh run. Financial execution code common/inputs/engine hashes still equal the tested/launched versions; final postprocessing/test hashes are recorded separately. Bounded old/new input comparison and action examples read only saved source/account rows, not a funded replay.

For a new unique run ID, follow README. Set STAGE_B_TEST_INPUTS_RUN to that run folder when invoking tests. Never rerun output-producing commands into an already populated namespace. The portable source manifest requires existing immutable local datasets, not an external service or automatic market download. A clone needs both the documented archival sources and the currently untracked earlier source packages; see the session report before integration.

Additional deterministic reporting calls, against the already verified run (not another backtest):

```python
from pathlib import Path
import pandas as pd
from lstm_data.trading.track2.stage_b_60pct_source_repair_v1.report import pack_holdings, source_window_bounds, funded_sizing_audit
p = Path('trading/track2/stage_b_60pct_source_repair_v1/sb60-20261111-r1')
# Each call was executed once before its output existed; report now calls them on a fresh run.
pack_holdings(p)
source_window_bounds(p, pd.read_parquet(p/'DAILY_NAV_EXPOSURE.parquet'), pd.read_parquet(p/'COMMON_OPPORTUNITIES.parquet'))
funded_sizing_audit(p, pd.read_parquet(p/'OPPORTUNITY_AND_ALLOCATION.parquet'), pd.read_parquet(p/'PHYSICAL_ORDER_SUMMARIES.parquet'))
```

The final supplementary fill table is `orders.groupby([account_id, UTC-decision-year, kind])` with mutually exclusive `filled_shares==0`, `filled_shares>0 and unfilled_shares!=0`, `unfilled_shares==0`. Kind friction/turnover is the sum of saved commission/spread/impact/executed_notional. These are saved-order arithmetic, not reruns. The bounded control comparison selects the earliest both-supported key in each original fold/slot/ticker group; b/floor/model q are exact original fields and controls come from the derivative. Action examples are exact saved account/date/ticker attribution rows with original fact IDs; no new source data.

Final focused pytest rerun after reporting-status qualification:45 passed in5.47s. Reporting now emits PER_BIN_NET_ATTRIBUTION_HOLD labels automatically on fresh exports; no financial execution file was modified.
