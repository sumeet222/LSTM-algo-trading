"""Predeclared dated metadata/bar/trade probes; never request latest snapshots."""

import argparse
import re
from math import floor

import pandas as pd

from .acquisition import BARS, CONTRACTS, TRADES, Client
from .common import ROOT, csv_out, publish


def standard_contract(c: dict, symbol: str, day: str) -> bool:
    try:
        match = re.fullmatch(re.escape(symbol) + r"(\d{6})([CP])(\d{8})", str(c.get("symbol", "")))
        if match is None:
            return False
        encoded_expiry = "20" + match[1][:2] + "-" + match[1][2:4] + "-" + match[1][4:6]
        if encoded_expiry != c.get("expiration_date"):
            return False
        if match[2] != {"call": "C", "put": "P"}.get(str(c.get("type", ""))):
            return False
        if int(match[3]) != round(float(c["strike_price"]) * 1000):
            return False
        size = float(c.get("size", 0))
        deliver = c.get("deliverables")
        return (
            c.get("underlying_symbol") == symbol
            and c.get("root_symbol", symbol) == symbol
            and c.get("type") in ("call", "put")
            and size == 100
            and float(c.get("multiplier", 0)) == 100
            and 7 <= (pd.Timestamp(c["expiration_date"]) - pd.Timestamp(day)).days <= 21
            and (
                bool(deliver)
                and (
                    len(deliver) == 1
                    and float(deliver[0].get("amount", 0)) == 100
                    and deliver[0].get("symbol") == symbol
                )
            )
        )
    except (TypeError, ValueError, KeyError):
        return False


def expiry(day: str) -> str:
    dates = pd.date_range(
        pd.Timestamp(day) + pd.Timedelta(days=7), pd.Timestamp(day) + pd.Timedelta(days=21)
    )
    return min(
        (d for d in dates if d.dayofweek == 4),
        key=lambda d: (abs((d - pd.Timestamp(day)).days - 14), d),
    ).strftime("%Y-%m-%d")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-namespace", default="authorized_options_cache_retry_01")
    args = parser.parse_args()
    client = Client(args.cache_namespace)
    x = pd.read_parquet(ROOT / "OPPORTUNITIES.parquet")
    rows = []
    census = []
    prices = []
    for symbol, day in [
        ("AAPL", "2024-07-02"),
        ("AAPL", "2024-10-01"),
        ("AMD", "2024-07-02"),
        ("TSLA", "2024-07-02"),
        ("AMD", "2024-10-01"),
        ("TSLA", "2024-10-01"),
    ]:
        r = x[(x.symbol == symbol) & (x.day == day)].iloc[0]
        spot = float(r.strike_spot)
        exp = expiry(day)
        params = {
            "underlying_symbols": symbol,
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
        valid = [c for c in contracts if standard_contract(c, symbol, day)]
        census.extend(
            {"probe_day": day, "standard_verified": standard_contract(c, symbol, day), **c}
            for c in contracts
        )
        calls = {float(c["strike_price"]): c for c in valid if c["type"] == "call"}
        puts = {float(c["strike_price"]): c for c in valid if c["type"] == "put"}
        both = calls.keys() & puts.keys()
        verified = bool(both)
        if verified:
            strike = min(both, key=lambda k: (abs(k - spot), k))
            symbols = [calls[strike]["symbol"], puts[strike]["symbol"]]
        else:
            # Unverified conventional symbol reconstruction is a PROBE only, not a position.
            strike = 5 * floor(spot / 5 + 0.5)
            prefix = symbol + pd.Timestamp(exp).strftime("%y%m%d")
            symbols = [prefix + right + f"{round(strike * 1000):08d}" for right in ("C", "P")]
        item = {
            "symbol": symbol,
            "day": day,
            "expiry": exp,
            "contract_status": receipt["status"],
            "metadata_contracts": len(contracts),
            "verified_standard_contracts": len(valid),
            "symbols": ",".join(symbols),
            "pair_identity_verified": verified,
            "Q_status": "NO_DOCUMENTED_HISTORICAL_QUOTE_ENDPOINT; latest not requested",
        }
        for label, first, last in [("ENTRY", "10:20", "10:43"), ("EXIT", "14:32", "14:43")]:
            first = (
                pd.Timestamp(day + " " + first, tz="America/New_York").tz_convert("UTC").isoformat()
            )
            last = (
                pd.Timestamp(day + " " + last, tz="America/New_York").tz_convert("UTC").isoformat()
            )
            bars, b = client.pages(
                BARS,
                {
                    "symbols": ",".join(symbols),
                    "timeframe": "1Min",
                    "start": first,
                    "end": last,
                    "limit": 1000,
                },
                "bars",
            )
            item[label + "_bar_status"] = b["status"]
            item[label + "_bars"] = len(bars)
            prices.extend(
                {
                    "probe_day": day,
                    "phase": label,
                    "basis": "API_HISTORICAL_BAR_UNTIL_VALIDATED",
                    **v,
                }
                for v in bars
            )
        trades, t = client.pages(
            TRADES,
            {
                "symbols": ",".join(symbols),
                "feed": "opra",
                "start": pd.Timestamp(day + " 10:27", tz="America/New_York")
                .tz_convert("UTC")
                .isoformat(),
                "end": pd.Timestamp(day + " 10:37", tz="America/New_York")
                .tz_convert("UTC")
                .isoformat(),
                "limit": 1000,
            },
            "trades",
        )
        item["trade_status"] = t["status"]
        item["trades"] = len(trades)
        prices.extend(
            {
                "probe_day": day,
                "phase": "ENTRY_TRADE_VALIDATION",
                "basis": "OPRA_REQUEST_HISTORICAL_TRADE",
                **v,
            }
            for v in trades
        )
        rows.append(item)
    csv_out(ROOT / "FREE_DATA_PROBE_COVERAGE.csv", rows)
    publish(
        ROOT / "CONTRACT_PROBE_CENSUS.json", {"contracts": census, "no_future_OI_selection": True}
    )
    publish(ROOT / "HISTORICAL_OPTION_PROBE_OBSERVATIONS.json", {"observations": prices})
    publish(
        ROOT / "ACCESS_PROBE_RECEIPT.json",
        {
            "HTTP_requests_total": client.count,
            "rows": len(prices),
            "contract_rows": len(census),
            "quote_rows": 0,
            "credential_configured": bool(client.key),
            "snapshot_requests": 0,
            "Q_status": (
                "not available in documented historical API; no latest-as-history substitution"
            ),
            "tier": "T_CANDIDATE"
            if prices and any(r["pair_identity_verified"] for r in rows)
            else "NO_USABLE_PAIRED_OPTIONS_HISTORY",
        },
    )
    print(
        "HTTP requests",
        client.count,
        "option observation rows",
        len(prices),
        "metadata rows",
        len(census),
    )


if __name__ == "__main__":
    main()
