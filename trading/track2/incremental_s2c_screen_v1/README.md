# HF20 twenty-policy incremental sizing screen

Final corrected run: `runs/is2c-20261112-r2/README.md`; findings: `runs/is2c-20261112-r2/ACTUAL_FINDINGS.md`. Original `is2c-20261112-r1` preserved with technical HOLD. Code: `src/lstm_data/trading/track2/incremental_s2c_screen_v1/`; tests: `tests/incremental_s2c_screen_v1/`.

From repository root: `.venv/bin/python -m lstm_data.trading.track2.incremental_s2c_screen_v1.cli all --run-id NEW_UNIQUE_ID`, using immutable local data, no model inference/download/service. G1/G2core/G3 pass for80accounts; bin-net/Stage6/global inherited static holds remain explicit. Runs are ignored; no commit/push performed.
