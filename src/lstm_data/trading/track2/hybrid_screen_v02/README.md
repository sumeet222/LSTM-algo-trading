# HF20 persistent hybrid v0.2, owner amendment v1.1

From project root with the existing `.venv` and manifest-bound local input bundle:

```bash
env PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python -m lstm_data.trading.track2.hybrid_screen_v02.cli all --run-id NEW_UNIQUE_ID
.venv/bin/python -m lstm_data.trading.track2.hybrid_screen_v02.cli verify --run-id EXISTING_ID
```

No model fitting or inference, market download or new dependency. New run IDs
are exclusive. All outputs are in one new `reports/experiments/ID/` child. Both
old document-HOLD receipts and all original sources remain immutable. The owner
v1.1 prompt is transcribed at root; the optional replication document subsequently
appeared and is separately bound rather than falsely recorded as still absent.

`common` freezes the six required roots/amendment and exact original sources.
`data` performs one raw pass into a shared, byte-preserving float64 scratch mmap,
with causal native candidates, ATR and hourly momentum/ranks. `rules` owns fixed
stop mathematics. `engine` has independent cash/shares/lots/stop/order books,
reusing the old Decimal fill/cash/action implementation. `fixtures` checks real
source actions, ATR/timing and partial execution. `cli` runs synthetic/inherited
invariants, fixed two-strategy×six-lane source pilot, exact resume parity, then
all source-valid lanes and reconciliation/reporting. `report` keeps all 240
statuses, full/annual paired tables and open boundary inventory.

Cash dividends and MRK/OGN obligations stay in the original signed account
ledger. Stops use observed raw-share stock prices; verified splits convert the
episode's units. No retrospective total-return adjustment or synthetic market
mark is applied to a cash/spin-off event. Such ex-action raw-price moves can
therefore affect the stock stop; accounting credits are reported separately.
First-entry stop reference uses modeled external fill price, financial price
P&L uses raw fills with costs once. Additions retain separate raw financial bases;
pro-rata virtual reductions agree with the native pooled financial basis.

Source-native M/R signs remain decisive, continuous ranks alone receive MAD-Z.
R05 entry/exit is atomic/persistent; new v0.2 per-name q supersedes old beta-size
weights, so the hybrid is not described as beta neutral. Native tenures/flat/age
or old fixed30/30 budgets do not survive. Original C3 magnitude is unsigned
endpoint movement240scheduled minutes, not full-hold volatility or direction.
M09/R08 remain HOLD_TIME and unavailable saved T2/T3 outputs HOLD_MODEL.

Only hash-verified, trusted own ending-state pickles are legitimate restart
inputs; never unpickle an external/untrusted file. A single ending aggregate
checkpoint is retained, not daily histories. No bin-net or Stage6 certification.
Every result is retrospective exploratory on repeatedly inspected survivors.
