"""Second documented endpoint for missing prior/entry/exit records, never price optimization."""

import pandas as pd

from .acquisition import TRADES, Client
from .common import ROOT, column, frame, publish


def main() -> None:
    d = pd.read_parquet(ROOT / "references_TT/REFERENCES.parquet")
    missing = d[
        (d.status == "READY")
        & d.action_exclusion.eq("")
        & (
            (d.known_status != "OBSERVED")
            | (d.entry_status != "OBSERVED")
            | (d.exit_status != "OBSERVED")
        )
    ]
    client = Client("authorized_options_cache_retry_01")
    rows = []
    receipts = []
    for day, raw_block in missing.groupby("day", sort=True):
        block = frame(raw_block)
        symbols = set()
        for name in ("call_symbol", "put_symbol"):
            if name in block:
                symbols.update(str(x) for x in column(block, name).dropna())
        if not symbols:
            continue
        for phase, first, last in [("ENTRY", "10:20", "10:43"), ("EXIT", "14:32", "14:43")]:
            result, receipt = client.pages(
                TRADES,
                {
                    "symbols": ",".join(sorted(symbols)),
                    "start": pd.Timestamp(str(day) + " " + first, tz="America/New_York")
                    .tz_convert("UTC")
                    .isoformat(),
                    "end": pd.Timestamp(str(day) + " " + last, tz="America/New_York")
                    .tz_convert("UTC")
                    .isoformat(),
                    "limit": 1000,
                },
                "trades",
            )
            rows.extend(
                {
                    "day": str(day),
                    "phase": phase,
                    "observation_type": "ACTUAL_HISTORICAL_TRADE",
                    **r,
                }
                for r in result
            )
            receipts.append({"day": str(day), "phase": phase, **receipt})
    publish(
        ROOT / "observed_TT/SECOND_ENDPOINT_TRADES.json",
        {
            "trades": rows,
            "receipts": receipts,
            "HTTP_total": client.count,
            "basis": "dated trade endpoint without unsupported feed parameter",
            "scope": "missing observations only; fixed10tradingminute search; no price/PnL ranking",
        },
    )
    print("second-endpoint rows", len(rows), "HTTP", client.count)


if __name__ == "__main__":
    main()
