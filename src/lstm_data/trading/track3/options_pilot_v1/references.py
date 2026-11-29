"""Dated option observations only; chain metadata never supplies pricing or OI scores."""

import itertools

import numpy as np
import pandas as pd

from .common import column, frame, stamp


def valid_bars(d: pd.DataFrame, symbol: str) -> pd.DataFrame:
    x = frame(d.loc[column(d, "symbol") == symbol]).copy()
    if x.empty:
        return x
    x["minute"] = (
        pd.DatetimeIndex(column(x, "t")).as_unit("ns").astype("int64").to_numpy() // 60_000_000_000
    )
    valid = (
        (column(x, "o") > 0) & (column(x, "c") > 0) & (column(x, "n") > 0) & (column(x, "v") > 0)
    )
    valid &= column(x, "l") <= x[["o", "c"]].min(axis=1)
    valid &= column(x, "h") >= x[["o", "c"]].max(axis=1)
    valid &= np.isfinite(x[["o", "h", "l", "c", "v", "n"]].to_numpy(float)).all(axis=1)
    if column(x, "minute").duplicated().any():
        raise ValueError("DUPLICATE_OPTION_BAR")
    x["available"] = column(x, "minute") + 3
    x["observation_type"] = "HISTORICAL_AGGREGATE_OPEN"
    return frame(x.loc[valid]).drop_duplicates("minute").sort_values("minute")


def paired_after(legs: list[pd.DataFrame], effective: int) -> dict:
    if len(legs) != 2:
        return {"status": "MISSING_LEG"}
    choices = []
    for leg in legs:
        x = (
            frame(
                leg.loc[
                    (column(leg, "minute") > effective) & (column(leg, "minute") <= effective + 10)
                ]
            )
            if not leg.empty
            else leg
        )
        choices.append([r for _, r in x.iterrows()])
    pairs = [
        (a, b)
        for a, b in itertools.product(*choices)
        if abs(float(a["minute"]) - float(b["minute"])) <= 2
    ]
    if not pairs:
        return {"status": "PAIRED_REFERENCE_UNAVAILABLE"}
    a, b = min(
        pairs,
        key=lambda v: (
            max(float(v[0]["minute"]), float(v[1]["minute"])),
            float(v[0]["minute"]),
            float(v[1]["minute"]),
        ),
    )
    return {
        "status": "OBSERVED",
        "prices": [float(a["o"]), float(b["o"])],
        "times": [float(a["minute"]), float(b["minute"])],
        "posted": max(
            float(a.get("available", a["minute"] + 3)), float(b.get("available", b["minute"] + 3))
        ),
        "basis": [a.get("observation_type", "FIXTURE"), b.get("observation_type", "FIXTURE")],
        "skew_minutes": abs(float(a["minute"]) - float(b["minute"])),
    }


def prior_pair(legs: list[pd.DataFrame], decision: int) -> dict:
    if len(legs) != 2:
        return {"status": "MISSING_LEG"}
    chosen = []
    for leg in legs:
        known = (
            frame(
                leg.loc[
                    (column(leg, "available") <= decision) & (column(leg, "minute") >= decision - 5)
                ]
            )
            if not leg.empty
            else leg
        )
        if known.empty:
            return {"status": "NO_CAUSAL_PRIOR_OPTION_PRICE"}
        chosen.append(known.iloc[-1])
    if abs(float(chosen[0]["minute"]) - float(chosen[1]["minute"])) > 2:
        return {"status": "STALE_PRIOR_LEG_SKEW"}
    return {
        "status": "OBSERVED",
        "prices": [float(x["c"]) for x in chosen],
        "times": [float(x["minute"]) for x in chosen],
    }


def trade_observations(trades: list[dict], symbol: str) -> pd.DataFrame:
    """Keep only timely automatic/ISO single-leg trade conditions I/S, never corrections."""
    rows = []
    for r in trades:
        if r.get("symbol") != symbol or r.get("c") not in ("I", "S"):
            continue
        t = stamp(r["t"])
        minute = t.timestamp() / 60
        if t.year != 2024 or float(r.get("p", 0)) <= 0 or float(r.get("s", 0)) < 1:
            continue
        rows.append(
            {
                "minute": minute,
                "o": float(r["p"]),
                "c": float(r["p"]),
                "available": minute + 2,
                "observation_type": "HISTORICAL_TRADE_" + r["c"],
                "original_timestamp": r["t"],
            }
        )
    return pd.DataFrame(rows)
