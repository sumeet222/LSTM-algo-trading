# Hybrid v0.2 — gated source preflight

This additive package records the actual G0 failure for the owner-authored
40×3×2 experiment. It is **not a completed hybrid backtest engine**. The mandatory
partner-replication source specification was absent after exact filename search.
Do not bypass that requirement or reuse an old portfolio's P&L under new labels.

From project root, existing environment, no new dependencies:

```bash
.venv/bin/python -m lstm_data.trading.track2.hybrid_rapid_v02.preflight preflight --run reports/experiments/NEW_UNIQUE_HYBRID_G0
.venv/bin/python -m pytest tests/hybrid_rapid_v02 -q
.venv/bin/python -m lstm_data.trading.track2.hybrid_rapid_v02.preflight verify --run reports/experiments/NEW_UNIQUE_HYBRID_G0
```

Preflight exits **2** for a documented gate hold. Verify exits0 for integrity of
that hold, not for passing a financial gate. Existing outputs are never replaced.
All240 statuses remain visible and numeric results stay absent. If the required
document later exists, this version fails explicitly as preflight-only; a future
version must complete the financial/stop implementation and G1/G2 before trading.
No price arrays, classifier inference/refits or protected data are loaded here.
