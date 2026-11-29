"""Calendar-selected historical contracts and compact bar windows; no outcome ranking."""

import argparse

import pandas as pd

from .acquisition import BARS, CONTRACTS, TRADES, Client
from .common import NAMES, ROOT, csv_out, frame, publish
from .probe import expiry, standard_contract


def choose_contracts(contracts: list[dict], symbol: str, day: str, spot: float) -> dict:
    valid = [c for c in contracts if standard_contract(c, symbol, day)]
    calls = {float(c["strike_price"]): c for c in valid if c["type"] == "call"}
    puts = {float(c["strike_price"]): c for c in valid if c["type"] == "put"}
    common = calls.keys() & puts.keys()
    out = {}
    if common:
        k = min(common, key=lambda v: (abs(v - spot), v))
        out["A"] = [calls[k], puts[k]]
    ck = [k for k in calls if k >= 1.01 * spot]
    pk = [k for k in puts if k <= 0.99 * spot]
    if ck and pk:
        out["B"] = [calls[min(ck)], puts[max(pk)]]
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=["TT", "ALL"], default="TT")
    args = parser.parse_args()
    client = Client("authorized_options_cache_retry_01")
    if args.phase == "ALL":
        client.cap = 1000
        publish(
            ROOT / "COVERAGE_ONLY_AMENDMENT.json",
            {
                "reason": "TT paired coverage below20 or fewer than2 names",
                "calendar_expansion": "all eligible10:30 sessions; thresholds unchanged",
                "HTTP_cap": 1000,
            },
        )
    opportunities = pd.read_parquet(ROOT / "OPPORTUNITIES.parquet")
    if args.phase == "TT":
        opportunities = frame(opportunities.loc[opportunities.scheduled_TT])
    contracts_out = []
    identity = []
    bars_out = []
    trade_proofs = []
    coverage = []
    for day, block in opportunities.groupby("day", sort=True):
        selected = []
        symbols = []
        for s in NAMES:
            matched = frame(block.loc[block.symbol == s])
            if matched.empty:
                continue
            r = matched.iloc[0]
            exp = expiry(str(day))
            row = {
                "day": str(day),
                "underlying": s,
                "phase": args.phase,
                "expiry": exp,
                "status": str(r.status),
                "A_symbols": "",
                "B_symbols": "",
            }
            if r.status != "READY" or r.action_exclusion:
                row["status"] = str(r.action_exclusion or r.status)
                coverage.append(row)
                continue
            if exp > "2024-12-31":
                row["status"] = "EXPIRY_METADATA_POST2024_GUARD"
                coverage.append(row)
                continue
            spot = float(r.strike_spot)
            params = {
                "underlying_symbols": s,
                "status": "inactive",
                "expiration_date": exp,
                "strike_price_gte": round(spot * 0.95, 2),
                "strike_price_lte": round(spot * 1.05, 2),
                "show_deliverables": "true",
                "limit": 100,
            }
            contracts, receipt = client.pages(CONTRACTS, params, "option_contracts")
            if receipt["status"] == 401:
                contracts, receipt = client.pages(
                    CONTRACTS.replace("paper-api.", "api."), params, "option_contracts"
                )
            chosen = (
                choose_contracts(contracts, s, str(day), spot) if receipt.get("complete") else {}
            )
            if not chosen:
                row["status"] = "NO_VERIFIED_STANDARD_PAIR"
            else:
                row["status"] = "METADATA_PAIR_READY"
            for mechanism, pair in chosen.items():
                row[mechanism + "_symbols"] = ",".join(c["symbol"] for c in pair)
                for c in pair:
                    # Only identity fields enter selection.
                    # Expiry close and future OI remain unused in the source cache.
                    identity.append(
                        {
                            "day": str(day),
                            "underlying": s,
                            "mechanism": mechanism,
                            **{
                                k: c.get(k)
                                for k in (
                                    "symbol",
                                    "underlying_symbol",
                                    "root_symbol",
                                    "type",
                                    "strike_price",
                                    "expiration_date",
                                    "size",
                                    "multiplier",
                                    "style",
                                    "deliverables",
                                )
                            },
                        }
                    )
                    symbols.append(c["symbol"])
            coverage.append(row)
            selected.append(row)
            contracts_out.extend(contracts)
        if not symbols:
            continue
        all_symbols = ",".join(sorted(set(symbols)))
        date = str(day)
        for label, first, last in [("ENTRY", "10:20", "10:43"), ("EXIT", "14:32", "14:43")]:
            params = {
                "symbols": all_symbols,
                "timeframe": "1Min",
                "start": pd.Timestamp(date + " " + first, tz="America/New_York")
                .tz_convert("UTC")
                .isoformat(),
                "end": pd.Timestamp(date + " " + last, tz="America/New_York")
                .tz_convert("UTC")
                .isoformat(),
                "limit": 1000,
            }
            bars, receipt = client.pages(BARS, params, "bars")
            bars_out.extend({"day": date, "phase": label, **r} for r in bars)
            for row in selected:
                row[label + "_status"] = receipt["status"]
                row[label + "_complete"] = receipt.get("complete", False)
        if date in ("2024-07-02", "2024-10-01"):
            trades, receipt = client.pages(
                TRADES,
                {
                    "symbols": all_symbols,
                    "start": pd.Timestamp(date + " 10:27", tz="America/New_York")
                    .tz_convert("UTC")
                    .isoformat(),
                    "end": pd.Timestamp(date + " 10:37", tz="America/New_York")
                    .tz_convert("UTC")
                    .isoformat(),
                    "limit": 1000,
                },
                "trades",
            )
            trade_proofs.extend({"day": date, **r} for r in trades)
    target = ROOT / ("observed_" + args.phase)
    target.mkdir(exist_ok=False)
    csv_out(target / "CONTRACT_COVERAGE.csv", coverage)
    publish(target / "SELECTED_CONTRACT_IDENTITIES.json", {"contracts": identity})
    pd.DataFrame(bars_out).to_parquet(
        target / "HISTORICAL_BARS.parquet", index=False, compression="zstd"
    )
    publish(target / "DATED_TRADE_CORROBORATION.json", {"trades": trade_proofs})
    publish(
        target / "DOWNLOAD_RECEIPT.json",
        {
            "phase": args.phase,
            "HTTP_count_total": client.count,
            "bars": len(bars_out),
            "historical_trade_rows": len(trade_proofs),
            "selected_contracts_unique": len({r["symbol"] for r in identity}),
            "metadata_rows_received": len(contracts_out),
            "quoted_bid_ask_rows": 0,
            "data_basis": "Alpaca historical bar OHLC/tradecounts; assumed receipt, not NBBO",
        },
    )
    print(target, "bars", len(bars_out), "trade proofs", len(trade_proofs), "HTTP", client.count)


if __name__ == "__main__":
    main()
