# Exact daily ledger representation

`DAILY_BASELINE_ACCOUNTS.parquet` contains only the new baseline accounts. Primary key: (account_id,date); sizing, algorithm_id and lane identify independent books. Dates are XNYS session labels in New York market time. The old 216-account daily table is referenced by immutable path/hash in the contract, never copied into the new results.

Do not interpret an encoded__ field as cash or NAV. Every monetary field is recoverable without rounding by the versioned decoder:

```python
from pyarrow.parquet import ParquetFile
from lstm_data.trading.track2.hybrid_sizing_v01.storage import money_unpack
for batch in ParquetFile(path).iter_batches(batch_size=4096):
    rows = [money_unpack(row) for row in batch.to_pylist()]
    # rows now contain actual Decimal nav, cash, price_pnl, costs, claims,
    # positions and all original float statistics, not encoded residuals.
```

Monetary operations below use a LOCAL Decimal precision of 100, solely as a reversible storage transform. The trading engine's original Decimal context, prices, fill ordering and accounting arithmetic are unchanged. The decoder reverses these exact operations, and every source value is checked for equality before writing:

|Stored key|Value|
|---|---|
|encoded__nav|NAV − (100000 + price_pnl + action_pnl − commission − spread − impact − borrow − funding)|
|encoded__cash|cash − NAV|
|encoded__physical_value|physical_value − long_value + short_value|
|encoded__restricted|restricted − 1.5 short_value|
|encoded__price_pnl|price_pnl − LONG_price|
|encoded__SHORT_price|SHORT_price − price_pnl + LONG_price|
|encoded__SHORT_actions|SHORT_actions − action_pnl + LONG_actions|
|encoded__SHORT_cost|SHORT_cost − total_cost + LONG_cost|
|encoded__impact|impact − spread|
|encoded__residual|original residual − encoded__nav|
|Other encoded__ money keys|Exact original numeric value as a canonical decimal string|

`encoded__codec_version=2` and Parquet schema metadata identify the representation. There is no imputation, floating substitution, cent quantization or deleted bridge component. Coefficients are reversible accounting identities used for compression, not a new P&L estimator. The explicit residuals retain original rounding differences too.

Three redundant *float* exposure statistics are stored as bitwise XOR differences relative to long±short or long-name+short-name values. `encoded_f64__*` fields retain the complete IEEE754 difference; prediction is not accepted as the value. The decoder reconstructs every original bit, including signed zero, without approximating exposure. All remaining columns are checked exactly. Within each shared month the stored rows are sorted by account/date for compression; each account's date order is unchanged, and the simulation's event/order priority is untouched. Original row values are preserved at their unique keys.

Daily monetary columns recovered by money_unpack are nav,cash,claims,physical_value,special_value,price_pnl,action_pnl,commission,spread,impact,borrow,funding,restricted,long_value,short_value,residual,LONG_price,SHORT_price,LONG_actions,SHORT_actions,LONG_cost,SHORT_cost. Statistics and source-quality flags are preserved alongside them. Full and annual scorecards use original funded values, not encoded fields.

The pilot and all original 110 tests plus21 control/codec tests precede full execution. The saved verifier streams all account days, decodes exact original values, and independently checks cash+positions+claims and price/action/cost bridges. Side/stock attribution is supported only at aggregate grain; no exact per-lot/bin net claim. Current-hour forecast-context exposure is not allocation-bound fresh240m risk coverage.
