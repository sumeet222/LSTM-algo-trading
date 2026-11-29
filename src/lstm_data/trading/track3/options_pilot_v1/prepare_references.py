"""Separate historical observations and virtual MODEL_GENERATED reference tapes."""

import argparse

import numpy as np
import pandas as pd

from .common import ROOT, column, csv_out, frame, load, publish, stamp
from .economics import bs, virtual_strikes
from .references import paired_after, prior_pair, trade_observations, valid_bars


def virtual_values(
    r: dict, stage: str, multiplier: float = 1.25, shock: float = 0.0
) -> list[float]:
    kc, kp = virtual_strikes(float(r["strike_spot"]), r["mechanism"])
    expire = (
        stamp(
            pd.Timestamp(str(r["virtual_expiry"]) + " 16:00", tz="America/New_York").tz_convert(
                "UTC"
            )
        ).timestamp()
        / 60
    )
    sigma = float(np.clip(multiplier * float(r["sigma_realized20"]), 0.20, 0.90))
    if stage == "known":
        spot = float(r["strike_spot"])
        at = float(r["decision"])
    elif stage == "entry":
        spot = float(r["entry_stock"])
        at = float(r["entry_at"])
    else:
        spot = float(r["exit_stock"])
        at = float(r["exit_at"])
        sigma = float(np.clip(sigma + shock, 0.05, 1.50))
    tau = (expire - at) / (365 * 24 * 60)
    return [bs(spot, kc, tau, sigma, "C"), bs(spot, kp, tau, sigma, "P")]


def model_references(opps: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for r in opps.to_dict("records"):
        if not r["scheduled_TT"]:
            continue
        for kind in ("A", "B"):
            row = {**r, "mechanism": kind, "basis": "MODEL_GENERATED_NOT_LISTED_OPTION"}
            row["known_status"] = "MODEL_GENERATED" if r["status"] == "READY" else r["status"]
            for stage in ("known", "entry", "exit"):
                if r["status"] != "READY" or (
                    stage != "known" and not np.isfinite(float(r.get(stage + "_stock", np.nan)))
                ):
                    row[stage + "_C"] = None
                    row[stage + "_P"] = None
                else:
                    values = virtual_values(row, stage)
                    row[stage + "_C"], row[stage + "_P"] = values
            row["entry_status"] = (
                "OBSERVED_UNDERLYING_MODEL_OPTION"
                if row.get("entry_C") is not None
                else "ENTRY_PRICE_UNOBSERVED"
            )
            row["exit_status"] = (
                "OBSERVED_UNDERLYING_MODEL_OPTION"
                if row.get("exit_C") is not None
                else "EXIT_PRICE_UNOBSERVED"
            )
            rows.append(row)
    return pd.DataFrame(rows)


def observed_references(phase: str, secondary: bool = False) -> pd.DataFrame:
    source = ROOT / ("observed_" + phase)
    opps = pd.read_parquet(ROOT / "OPPORTUNITIES.parquet")
    if phase == "TT":
        opps = frame(opps.loc[column(opps, "scheduled_TT")])
    coverage = pd.read_csv(source / "CONTRACT_COVERAGE.csv").fillna("")
    bars = pd.read_parquet(source / "HISTORICAL_BARS.parquet")
    extra = load(source / "SECOND_ENDPOINT_TRADES.json")["trades"] if secondary else []
    rows = []
    for r in opps.to_dict("records"):
        c = frame(
            coverage.loc[
                (column(coverage, "underlying") == r["symbol"])
                & (column(coverage, "day") == r["day"])
            ]
        )
        for kind in ("A", "B"):
            row = {
                **r,
                "mechanism": kind,
                "basis": "OBSERVED_TRADE_PRINT_PROXY",
                "known_status": "NO_VERIFIED_STANDARD_PAIR",
                "entry_status": "UNAVAILABLE",
                "exit_status": "UNAVAILABLE",
            }
            if len(c) != 1 or not c.iloc[0][kind + "_symbols"]:
                row["contract_status"] = (
                    str(c.iloc[0]["status"]) if len(c) else "NO_CONTRACT_REQUEST"
                )
                rows.append(row)
                continue
            row["contract_status"] = "VERIFIED_STANDARD_100_IDENTITY"
            symbols = str(c.iloc[0][kind + "_symbols"]).split(",")
            row["call_symbol"], row["put_symbol"] = symbols
            legs = [valid_bars(bars, s) for s in symbols]
            prior = prior_pair(legs, int(r["decision"]))
            entry = paired_after(legs, int(r["decision"]))
            exit_ref = paired_after(legs, int(r["endpoint"]) + 2)
            if secondary:
                joined = []
                for symbol, leg in zip(symbols, legs, strict=True):
                    trade = trade_observations(extra, symbol)
                    joined.append(
                        pd.concat([leg, trade], ignore_index=True) if not trade.empty else leg
                    )
                if prior["status"] != "OBSERVED":
                    prior = prior_pair(joined, int(r["decision"]))
                if entry["status"] != "OBSERVED":
                    entry = paired_after(joined, int(r["decision"]))
                if exit_ref["status"] != "OBSERVED":
                    exit_ref = paired_after(joined, int(r["endpoint"]) + 2)
            for stage, obj in [("known", prior), ("entry", entry), ("exit", exit_ref)]:
                row[stage + "_status"] = obj["status"]
                if obj["status"] == "OBSERVED":
                    row[stage + "_C"], row[stage + "_P"] = obj["prices"]
                    row[stage + "_C_at"], row[stage + "_P_at"] = obj["times"]
                    row[stage + "_basis"] = "|".join(obj.get("basis", ["HISTORICAL_REFERENCE"]))
                    if stage != "known":
                        row[stage + "_posted"] = obj["posted"]
                        row[stage + "_skew_minutes"] = obj["skew_minutes"]
            rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=["TT", "ALL", "M"], default="TT")
    parser.add_argument("--secondary", action="store_true")
    args = parser.parse_args()
    out = ROOT / ("references_" + args.phase + ("_SECONDARY" if args.secondary else ""))
    out.mkdir(exist_ok=False)
    d = (
        model_references(pd.read_parquet(ROOT / "OPPORTUNITIES.parquet"))
        if args.phase == "M"
        else observed_references(args.phase, args.secondary)
    )
    d.to_parquet(out / "REFERENCES.parquet", index=False, compression="zstd")
    counts = []
    for group, block in d.groupby(["symbol", "mechanism"]):
        if not isinstance(group, tuple):
            raise ValueError("REFERENCE_GROUP")
        s, k = group
        ready = column(block, "status").eq("READY") & column(block, "action_exclusion").fillna(
            ""
        ).eq("")
        known = column(block, "known_status").isin(["OBSERVED", "MODEL_GENERATED"])
        entry = column(block, "entry_status").isin(["OBSERVED", "OBSERVED_UNDERLYING_MODEL_OPTION"])
        exit_ready = column(block, "exit_status").isin(
            ["OBSERVED", "OBSERVED_UNDERLYING_MODEL_OPTION"]
        )
        counts.append(
            {
                "symbol": s,
                "mechanism": k,
                "candidates": len(block),
                "input_ready": int(ready.sum()),
                "causal_prior_pricing": int((ready & known).sum()),
                "entry_pairs": int((ready & known & entry).sum()),
                "complete_pairs": int((ready & known & entry & exit_ready).sum()),
                "unpriced_exit_after_ready_entry": int((ready & known & entry & ~exit_ready).sum()),
            }
        )
    csv_out(out / "REFERENCE_COVERAGE.csv", counts)
    publish(
        out / "REFERENCE_RECEIPT.json",
        {
            "phase": args.phase,
            "rows": len(d),
            "complete_pairs": sum(r["complete_pairs"] for r in counts),
            "underlyings_with_complete_pairs": sum(
                any(r["symbol"] == s and r["complete_pairs"] > 0 for r in counts)
                for s in ("AAPL", "AMD", "TSLA")
            ),
            "price_basis": "MODEL_GENERATED"
            if args.phase == "M"
            else "dated positive-tradecount bars; NOT NBBO",
            "selection_uses_exit_coverage": False,
        },
    )
    print(counts)


if __name__ == "__main__":
    main()
