# Actual gates and tests

|Gate|Actual status|
|---|---|
|G0|PASS_AMENDED_SIX_ROOT_SOURCE_CONTRACT|
|G1|PASS_SYNTHETIC_AND_INHERITED_INVARIANTS|
|G2|NOT_REACHED|
|G3|NOT_REACHED|
|G4|NOT_REACHED|

The missing seventh root is waived only as a universal prerequisite. Native time/model holds remain distinct. Unit tests and pilots do not themselves certify a full-period account. Prior failed G0receipts remain unchanged.

Commands: `env PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m lstm_data.trading.track2.hybrid_screen_v02.cli all --run-id NEW_UNIQUE_ID`; `...cli verify --run-id EXISTING_ID`. G1 runs `...python -m pytest tests/hybrid_screen_v02 tests/track2_high_exposure_v1 tests/stage_b_60pct_source_repair_v1 tests/incremental_s2c_screen_v1 -q`. G2 first20XNYSsessions, continuousBN-M02+sparseR07, six lanes each; resumed and uninterrupted paths checked. Actual source fixture details and stdout/failures are in RESOURCE_AND_INTEGRITY.json.

Financialidentity tolerance1e-7USD, exact Decimal cash/position/claim/price/action/cost bridges; no execution/NBBO/locate/independentStage6certification. BIN_NET_HOLD, no per-bin net claim. Full-period numerical fields are published only after G3saved accounting validation. Protected2026and2025price/label access prohibited.

## Exact blocker

{'type': 'AssertionError', 'message': '', 'traceback': 'Traceback (most recent call last):\n  File "/Users/pradeepgupta/Desktop/Quant /Projects/LSTM/src/lstm_data/trading/track2/hybrid_screen_v02/cli.py", line 91, in execute\n    qa["source_fixtures"] = source_fixtures(data)\n                            ~~~~~~~~~~~~~~~^^^^^^\n  File "/Users/pradeepgupta/Desktop/Quant /Projects/LSTM/src/lstm_data/trading/track2/hybrid_screen_v02/fixtures.py", line 93, in verify\n    assert b.cash == original.cash and b.special == original.special\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\nAssertionError\n'}
