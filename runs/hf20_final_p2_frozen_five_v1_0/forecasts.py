"""Forward-only F24 transfer with completed hourly windows and day-open maturity barriers."""

from __future__ import annotations

import csv
import hashlib
import resource
import sys
import time
from pathlib import Path

import exchange_calendars as xcals
import numpy as np
import pandas as pd
import torch

from lstm_data import hf1m_ft16_math as math16
from lstm_data.hf1m_ft16_source import COMMON, ORDER
from lstm_data.hf20_mag_c3_io import decode
from lstm_data.hf20_s4_preflight import input_valid, field_masks
from lstm_data.hf20_s4_witnesses import scaled
from lstm_data.hf20_stage2_bcd import clock_values
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS, ModelRegistry
from lstm_data.trading.track2.stage012.calendar_schedule import MarketClock
from lstm_data.trading.track2.stage012.historical_source_store import HOUR_COLUMNS
from lstm_data.trading.track2.stage35.completion_v2.cache import geometry, ns, source_movements
from lstm_data.trading.track2.final_directional_slate.common import CACHE, RISK, COVERAGE
from lstm_data.trading.track2.final_directional_slate.risk_inputs import control, factor
from lstm_data.trading.track2.hybrid_screen_v02.rules import rho_rank
from .preflight import OUT, REGISTRY, read, save, sha

HOURS = Path(
    "data/processed/hf20_hf1m_long_v1_action_qa_v1/ta019b_action_qa_2026-10-22_201224/hourly"
)
RAW = Path(
    "data/processed/hf20_hf1m_long_v1/776328445b7ac6e7815ef3a483e9c8ded1eb6d56/qa_v2/canonical_observed"
)
INV = Path("reports/data_audit/ta018d_hf1m_long_2026-10-22_155547/artifact_inventory.csv")
HOUR_INV = Path("reports/data_audit/ta019b_action_qa_2026-10-22_201224/artifact_inventory.csv")


class Calendar(MarketClock):
    def __init__(self):
        self.calendar = xcals.get_calendar("XNYS", start="2021-01-01", end="2026-12-31").schedule[
            ["open", "close"]
        ]
        self.id = "XNYS:exchange_calendars:minute-start:[open,close)"

    def endpoint(self, origin):
        from lstm_data.hf20_s4_clock import endpoint

        stamp = pd.Timestamp(origin)
        return endpoint(stamp, self.calendar.loc[str(stamp.date()) :].iloc[:4]).to_pydatetime()


def inventory(file: Path) -> dict[str, str]:
    with file.open() as stream:
        return {
            r["path"]: r["sha256"]
            for r in csv.DictReader(stream)
            if "/canonical_observed/" in r["path"] or "/hourly/" in r["path"]
        }


def gather(common, m2, ends, rows):
    last = np.searchsorted(ends, ns(rows.entry_end_utc), side="right") - 1
    assert (last >= 47).all()
    hist = last[:, None] - 47 + np.arange(48)
    ctx = rows.context.to_numpy(int)[:, None]
    x = np.stack(
        [
            (m2[hist, :, ctx] if name == "M2" else common[hist, :, COMMON.index(name)]).transpose(
                0, 2, 1
            )
            for name in ORDER
        ],
        axis=-1,
    )
    assert np.isfinite(x).all()
    return x, last


def produce(year: int, stop: str) -> None:
    start = time.perf_counter()
    assert (
        sha(OUT / "P2_PRE_OUTCOME_LOCK.json")
        == (OUT / "P2_PRE_OUTCOME_LOCK.sha256").read_text().strip()
    )
    if year == 2026:
        assert read(OUT / "G1_SEAL.json")["status"] == "COMPLETE"
    assert year in (2025, 2026) and stop.startswith(str(year)) and stop <= "2026-11-19"
    torch.set_num_threads(2)
    model = ModelRegistry(Path("."), REGISTRY).load(2024)
    cal = Calendar()
    geo = geometry(cal, "2024-07-01", stop)
    monthly = sorted(p for p in HOURS.glob("*.parquet") if "2022-01" <= p.stem <= stop[:7])
    ids = inventory(HOUR_INV)
    rawids = inventory(INV)
    cols = list(
        dict.fromkeys(
            [*HOUR_COLUMNS, "hour_id", "expected_minutes", "price_basis_id", "price_factor"]
        )
    )
    evidence = {}
    parts = []
    for p in monthly:
        assert sha(p) == ids[str(p)], p
        hours = pd.read_parquet(p, columns=cols, filters=[("session_date_et", "<=", stop)])
        # Future split factors may not enter a transferred forecast. All later factors must be one.
        if p.stem >= "2025-01" and not hours.price_factor.eq(1).all():
            raise ValueError("LATER_SPLIT_BASIS_REQUIRES_CAUSAL_CONVERSION")
        parts.append(hours)
        evidence[str(p)] = ids[str(p)]
    hours = pd.concat(parts, ignore_index=True)
    del parts
    from runs.hf20_final_p1_v1_2_recovery.data import historical_events, EVENTS

    facts = historical_events(EVENTS)
    # Explicit append-only extension of the original feature function's static historical year guard.
    # Only eligibility frontier changes in this process. Source formula and original files remain intact.
    if year == 2026:
        math16.BARRIER = str(pd.Timestamp(stop).date() + pd.Timedelta(days=1))
    c = math16.build(hours, field_masks(hours, facts))
    del hours
    previous_geo = pd.read_parquet(CACHE / "movement_geometry.parquet")
    prev = np.load(CACHE / "matured_source_moves.npy", mmap_mode="r")
    hist = geo.session_date_et.lt("2025-01-01")
    pos = previous_geo.set_index("origin_id").index.get_indexer(geo.loc[hist, "origin_id"])
    assert min(pos) >= 0
    moves = np.full((len(geo), 20), np.nan)
    moves[hist] = prev[pos]
    # Recover year-crossing legacy endpoints only once they have physically matured.
    need = ~hist | (pd.to_datetime(geo.exit_end_utc, utc=True).dt.year >= 2025)
    times = pd.DatetimeIndex(geo.loc[need, "entry_end_utc"]) - pd.to_timedelta(
        np.where(geo.loc[need, "slot"].eq("09:30"), 0, 1), unit="m"
    )
    keys = times.union(pd.DatetimeIndex(geo.loc[need, "exit_end_utc"]) - pd.Timedelta(minutes=1))
    pieces = []
    for month in sorted(set(keys.strftime("%Y-%m"))):
        if month > stop[:7]:
            continue
        p = RAW / (month + ".parquet")
        assert sha(p) == rawids[str(p)], p
        k = keys[(keys.strftime("%Y-%m") == month) & (keys.strftime("%Y-%m-%d") <= stop)]
        part = pd.read_parquet(
            p,
            columns=["ticker", "timestamp", "open", "close"],
            filters=[("timestamp", "in", k), ("is_rth", "==", True), ("is_genuine", "==", True)],
        )
        pieces.append(part)
        evidence[str(p)] = rawids[str(p)]
    prices = pd.concat(pieces, ignore_index=True)
    future_geo = geo.loc[need]
    moves[need] = source_movements(future_geo, prices)
    open_refs = prices.set_index(["timestamp", "ticker"]).open
    c.m2_mean = np.full((len(c.grid), 20, 7), np.nan)
    c.m2_rms = np.full_like(c.m2_mean, np.nan)
    mature = ns(geo.exit_end_utc) + 120 * 10**9
    day_indices = c.grid.groupby("session_date_et").indices
    for context in range(7):
        g = geo.index[geo.context.eq(context) & geo.regular_session].to_numpy(int)
        d = geo.session_date_et.to_numpy(str)[g]
        for day, idx in day_indices.items():
            if str(day) < "2024-12-01":
                continue
            end = np.searchsorted(d, day)
            if end < 60:
                continue
            sample = moves[g[end - 60 : end]].copy()
            sample[
                mature[g[end - 60 : end]] >= pd.Timestamp(cal.calendar.loc[str(day), "open"]).value
            ] = np.nan
            c.m2_mean[idx, :, context] = math16.rolling(sample[-20:], 20, 19)[-1]
            c.m2_rms[idx, :, context] = math16.rolling(sample, 60, 57, True)[-1]
    common, m2 = scaled(c, read(model.bundle.recipe))
    valid = input_valid(c)
    ends = ns(c.grid.hour_end_utc)
    refs = {
        (r["ticker"], r["slot"]): r for r in read(RISK)["payload"]["records"] if r["fold"] == "F24"
    }
    records = []
    overlap_day = "2024-12-27"
    part = next(r for r in read(COVERAGE)["partitions"] if r["date"] == overlap_day)
    assert sha(Path(part["path"])) == part["sha256"]
    ref = pd.read_parquet(
        part["path"], columns=["ticker", "origin", "input_hash", "magnitude_c3", "input_eligible"]
    ).set_index(["origin", "ticker"])
    matches = 0
    for day, rows in geo.loc[
        geo.session_date_et.eq(overlap_day) | geo.session_date_et.str.startswith(str(year))
    ].groupby("session_date_et"):
        x, last = gather(common, m2, ends, rows)
        clocks, _ = clock_values(rows, cal.calendar)
        with torch.inference_mode():
            z = (
                model.model(
                    torch.from_numpy(x.reshape(-1, 48, 16)),
                    torch.from_numpy(np.repeat(clocks, 20, axis=0)),
                )
                .numpy()
                .reshape(-1, 20)
            )
        mag = decode(z, model.scale, np.array([model.factors[k] for k in rows.category])[:, None])
        for i, r in enumerate(rows.itertuples()):
            if not isinstance(r.entry_end_utc, pd.Timestamp):
                raise TypeError("Expected exchange-clock timestamp")
            at = r.entry_end_utc
            if day == overlap_day:
                for j, s in enumerate(SYMBOLS):
                    stored = ref.loc[(at, s), :]
                    h = hashlib.sha256(x[i, j].tobytes() + clocks[i].tobytes()).hexdigest()
                    if h != stored["input_hash"]:
                        raise ValueError(f"REBUILT_F24_TENSOR_MISMATCH {day} {r.slot} {s}")
                    if stored["input_eligible"]:
                        np.testing.assert_allclose(
                            mag[i, j], stored["magnitude_c3"], atol=1e-7, rtol=1e-5
                        )
                    matches += 1
                continue
            received = at + pd.Timedelta(minutes=3 if r.slot == "09:30" else 2)
            ok = valid[last[i]].copy()
            if r.slot == "09:30":
                opened = open_refs.reindex(pd.MultiIndex.from_product([[at], SYMBOLS])).to_numpy(
                    float
                )
                ok &= np.isfinite(opened) & (opened > 0)
            b, floor = np.array(
                [(refs[(s, r.slot)]["b"], refs[(s, r.slot)]["m_floor"]) for s in SYMBOLS]
            ).T
            m = np.where(ok, mag[i], np.nan)
            legal = np.flatnonzero(geo.slot.eq(r.slot) & (mature < received.value))[-60:]
            rolling, ewma, _ = control(moves[legal])
            q = factor(b, floor, m)
            rank = rho_rank(m, b, ok)
            for j, s in enumerate(SYMBOLS):
                records.append(
                    (
                        day,
                        r.slot,
                        s,
                        at,
                        received,
                        pd.Timestamp(r.exit_end_utc),
                        m[j],
                        q[j],
                        rank[j],
                        rolling[j],
                        ewma[j],
                        b[j],
                        floor[j],
                    )
                )
    assert matches == 140
    out = pd.DataFrame(
        records,
        columns=[
            "session",
            "slot",
            "ticker",
            "origin",
            "received",
            "scheduled_endpoint",
            "magnitude",
            "q",
            "rank",
            "rolling",
            "ewma",
            "b",
            "floor",
        ],
    )
    p = OUT / f"F24_TRANSFER_{year}.parquet"
    assert not p.exists()
    out.to_parquet(p, index=False, compression="zstd")
    save(
        f"FORECAST_SOURCE_{year}.json",
        dict(
            through=stop,
            source_hashes=evidence,
            source_files=len(evidence),
            opportunities=len(out),
            issued=int(out.q.notna().sum()),
            overlap_day=overlap_day,
            matched_input_hashes=matches,
            seconds=time.perf_counter() - start,
            process=tuple(resource.getrusage(resource.RUSAGE_SELF))[:3],
            output_sha256=sha(p),
        ),
    )
    print(year, len(out), int(out.q.notna().sum()), flush=True)


if __name__ == "__main__":
    produce(int(sys.argv[1]), sys.argv[2])
