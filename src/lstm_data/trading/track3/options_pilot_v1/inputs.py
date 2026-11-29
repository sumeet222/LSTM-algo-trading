"""Causal F24 inputs and a bounded, three-name May-December raw-stock projection."""

from pathlib import Path

import exchange_calendars as xcals
import numpy as np
import pandas as pd

from .common import (
    ACTION,
    BUNDLES,
    CACHE,
    NAMES,
    ROOT,
    SLATE,
    SYMBOLS,
    column,
    csv_out,
    digest,
    frame,
    load,
    publish,
    stamp,
    verify,
)


def minutes(x) -> np.ndarray:
    return pd.DatetimeIndex(x).as_unit("ns").astype("int64").to_numpy() // 60_000_000_000


def next_observed(times: np.ndarray, prices: np.ndarray, after: int, maximum: int = 10):
    """Strictly later raw reference; no backward fill or interpolation."""
    ix = int(np.searchsorted(times, after, side="right"))
    if (
        ix == len(times)
        or times[ix] > after + maximum
        or times[ix] * 60 > stamp("2024-12-31T23:59:59Z").timestamp()
    ):
        return None
    return int(times[ix]), float(prices[ix])


def action_gate(symbol: str, day: str, expiry: str, actions: list[dict]) -> str:
    for a in actions:
        at = a.get("ex_date") or a.get("effective_date")
        if a["symbol"] != symbol or not at or not day <= at <= expiry:
            continue
        if a["action_type"] not in ("CASH_DIVIDEND", "SPLIT", "SPINOFF"):
            continue
        declared = a.get("declared_at")
        # Date-only announcements on the decision day are not assumed known at 10:32.
        if at == day or (declared and declared < day):
            return "KNOWN_ACTION_VIRTUAL_LIFE_EXCLUDED:" + a["event_id"]
    return ""


def build_inputs() -> pd.DataFrame:
    verify()
    if (ROOT / "OPPORTUNITIES.parquet").exists():
        raise FileExistsError("INPUT_PROJECTION_ALREADY_SEALED")
    registry = load(ROOT / "PILOT_REGISTRY.json")
    publish(
        ROOT / "ACTION_POLICY_DETAIL.json",
        {
            "known": "ex/effective already today OR declaration strictly earlier than decision day",
            "same_day_announcement": "not assumed known intraday from a date-only timestamp",
            "unannounced_future_action": (
                "not an entry filter; q=0 deliberately ignores unannounced future cash flow"
            ),
            "virtual_life_gate": (
                "known action through full14day expiry excluded, even though hold only4h"
            ),
            "vintage": "existing retrospective verified action tape, not a new PIT certification",
        },
    )
    snapshot = load(Path("trading/track2/rapid_v1/audits/FROZEN_BOUNDARY_BASELINE.json"))
    parts = []
    sources = []
    for r in snapshot["files"]:
        if (
            "/canonical_observed/" not in r["path"]
            or not "2024-05" <= Path(r["path"]).stem <= "2024-12"
        ):
            continue
        p = Path(r["path"])
        d = pd.read_parquet(
            p,
            columns=["ticker", "timestamp", "is_rth", "open", "high", "low", "close", "volume"],
            filters=[("ticker", "in", list(NAMES)), ("is_rth", "==", True)],
        )
        if column(d, "timestamp").dt.tz is None or d.duplicated(["ticker", "timestamp"]).any():
            raise ValueError("RAW_TIME_IDENTITY")
        d["minute"] = minutes(column(d, "timestamp"))
        d["day"] = column(d, "timestamp").dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
        good = (
            (column(d, "open") > 0)
            & (column(d, "close") > 0)
            & (column(d, "low") > 0)
            & (column(d, "volume") >= 0)
        )
        good &= column(d, "low") <= d[["open", "close"]].min(axis=1)
        good &= column(d, "high") >= d[["open", "close"]].max(axis=1)
        d["valid"] = good & np.isfinite(
            d[["open", "high", "low", "close", "volume"]].to_numpy(float)
        ).all(axis=1)
        parts.append(d)
        sources.append({"path": str(p), "sha256": digest(p), "projected_rows": len(d)})
    raw = pd.concat(parts, ignore_index=True).sort_values(["ticker", "minute"])
    calendar = xcals.get_calendar("XNYS").schedule.loc["2024-05-01":"2024-12-31"]
    sessions = {
        str(k.date()): (int(v["open"].timestamp() / 60), int(v["close"].timestamp() / 60))
        for k, v in calendar.iterrows()
    }
    by_symbol = {s: frame(raw.loc[column(raw, "ticker") == s]) for s in NAMES}
    # Use the last regular minute close only.
    # A missing official last bar makes the session close unavailable.
    daily = {}
    for s, d in by_symbol.items():
        valid = frame(d.loc[column(d, "valid")]).set_index("minute")
        daily[s] = {
            day: float(valid.loc[close - 1, "close"]) if close - 1 in valid.index else np.nan
            for day, (_, close) in sessions.items()
        }
    z = np.load(SLATE / "SIGN_INDEPENDENT_RISK_INPUTS.npz", allow_pickle=False)
    risk = {k: z[k] for k in z.files}
    index = {int(t): i for i, t in enumerate(risk["origin"])}
    geometry = pd.read_parquet(
        CACHE / "movement_geometry.parquet", columns=["slot", "exit_end_utc"]
    )
    matured = minutes(column(geometry, "exit_end_utc")) + 2
    same = np.asarray(column(geometry, "slot") == "10:30")
    moves = np.load(CACHE / "matured_source_moves.npy", mmap_mode="r")
    action_rows = [__import__("json").loads(x) for x in ACTION.read_text().splitlines()]
    coverage = load(Path("trading/track2/stage35/completion_v2/FULL_SIGNAL_COVERAGE_REPORT.json"))
    signals = {
        r["date"]: r
        for r in coverage["partitions"]
        if r["fold"] == "F24" and "2024-07-01" <= r["date"] <= "2024-12-31"
    }
    checks = []
    rows = []
    all_days = list(sessions)
    hashes = load(BUNDLES)["bundles"]["2024"]["sha256"]
    for day, (opening, closing) in sessions.items():
        if day < "2024-07-01":
            continue
        origin = opening + 60
        nominal_end = origin + 240
        src = signals[day]
        p = Path(src["path"])
        if digest(p) != src["sha256"]:
            raise ValueError("ORIGINAL_F24_PARTITION_HASH")
        f = pd.read_parquet(
            p,
            columns=[
                "ticker",
                "origin",
                "issued_at",
                "source_latest_completed",
                "input_eligible",
                "magnitude_c3",
                "checkpoint_hash",
                "recipe_hash",
                "c3_hash",
            ],
        )
        f["minute"] = minutes(column(f, "origin"))
        for field, h in zip(("checkpoint_hash", "recipe_hash", "c3_hash"), hashes[:3], strict=True):
            if set(column(f, field)) != {h}:
                raise ValueError("ORIGINAL_F24_ASSOCIATION")
        for s in NAMES:
            j = SYMBOLS.index(s)
            i = index.get(origin)
            selected = pd.Timestamp(day).dayofweek in (1, 3)
            row = {
                "symbol": s,
                "day": day,
                "scheduled_TT": selected,
                "origin": origin,
                "endpoint": nominal_end,
                "registry": registry["identity"],
                "status": "READY",
                "tier": "UNDERLYING_OBSERVED_ONLY",
            }
            if nominal_end + 12 >= closing:
                row["status"] = "CALENDAR_NO_SAME_DAY_240"
                rows.append(row)
                continue
            if i is None or not np.isfinite(risk["magnitude"][i, j]):
                row["status"] = "ORIGINAL_F24_INPUT_UNAVAILABLE"
                rows.append(row)
                continue
            decision = max(origin + 2, int(risk["available"][i, j]))
            match = frame(f.loc[(column(f, "ticker") == s) & (column(f, "minute") == origin)])
            if len(match) != 1:
                raise ValueError("F24_KEY_CENSUS")
            record = match.iloc[0]
            a_hat = float(risk["magnitude"][i, j])
            if (
                not bool(record["input_eligible"])
                or abs(float(record["magnitude_c3"]) - a_hat) > 1e-12
            ):
                raise ValueError("CACHED_ORIGINAL_PREDICTION_MISMATCH")
            issued = int(stamp(record["issued_at"]).timestamp() / 60)
            latest = int(stamp(record["source_latest_completed"]).timestamp() / 60)
            if max(issued, latest + 2) > decision:
                raise ValueError("FORECAST_NOT_ISSUED")
            checks.append(
                {
                    "path": str(p),
                    "sha256": src["sha256"],
                    "symbol": s,
                    "origin": origin,
                    "original_forecast_equal": True,
                }
            )
            hix = np.flatnonzero(same & (matured < decision))[-40:]
            hist = np.abs(np.asarray(moves[hix, j]))
            prior_days = [x for x in all_days if x < day][-21:]
            closes = np.asarray([daily[s][x] for x in prior_days])
            sig = (
                float(np.std(np.diff(np.log(closes)), ddof=1) * np.sqrt(252))
                if len(closes) == 21 and np.isfinite(closes).all()
                else np.nan
            )
            stock = by_symbol[s]
            valid = frame(stock.loc[column(stock, "valid") & (column(stock, "day") == day)])
            ts = column(valid, "minute").to_numpy("int64")
            op = column(valid, "open").to_numpy(float)
            known = frame(valid.loc[column(valid, "minute") + 3 <= decision])
            if len(hist) != 40 or not np.isfinite(hist).all() or np.median(hist) <= 0:
                row["status"] = "HISTORICAL40_UNAVAILABLE"
            elif not np.isfinite(sig):
                row["status"] = "PRIOR20_VOL_UNAVAILABLE"
            elif known.empty:
                row["status"] = "CAUSAL_SPOT_UNAVAILABLE"
            elif decision >= origin + 10:
                row["status"] = "FORECAST_TOO_LATE"
            expiry = (pd.Timestamp(day) + pd.Timedelta(days=14)).strftime("%Y-%m-%d")
            row.update(
                decision=decision,
                issued=issued,
                latest_input_end=latest,
                a_hat=a_hat,
                historical40=float(np.median(hist))
                if np.isfinite(hist).all() and len(hist) == 40
                else np.nan,
                historical_count=len(hist),
                control_latest=int(matured[hix[-1]]) if len(hix) else None,
                ewma=float(risk["ewma"][i, j]),
                sigma_realized20=sig,
                vol_latest_day=prior_days[-1],
                strike_spot=float(known.iloc[-1]["close"]) if len(known) else np.nan,
                strike_spot_bar=int(known.iloc[-1]["minute"]) if len(known) else None,
                virtual_expiry=expiry,
                action_exclusion=action_gate(s, day, expiry, action_rows),
            )
            entry = next_observed(ts, op, decision)
            exit_mark = next_observed(ts, op, nominal_end + 2)
            row.update(
                entry_at=entry[0] if entry else None,
                entry_stock=entry[1] if entry else None,
                exit_at=exit_mark[0] if exit_mark else None,
                exit_stock=exit_mark[1] if exit_mark else None,
            )
            # Exit availability is never part of READY/entry eligibility.
            row["exit_status"] = "OBSERVED" if exit_mark else "EXIT_PRICE_UNOBSERVED"
            row["entry_status"] = "OBSERVED" if entry else "ENTRY_PRICE_UNOBSERVED"
            rows.append(row)
    out = pd.DataFrame(rows)
    out.to_parquet(ROOT / "OPPORTUNITIES.parquet", index=False, compression="zstd")
    csv_out(ROOT / "ORIGINAL_F24_SAMPLE_PARITY.csv", checks)
    publish(
        ROOT / "INPUT_PROJECTION_RECEIPT.json",
        {
            "rows": len(out),
            "forecast_keys_verified": len(checks),
            "raw_reads": sources,
            "market_years_read": ["2024"],
            "warmup": "2024-05 onward",
            "source_latest_control_endpoint_rule": "strictly < decision",
            "no_future_outcome_eligibility": True,
        },
    )
    return out
