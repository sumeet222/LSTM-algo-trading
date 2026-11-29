"""Date-scoped adapter over the original raw-share and native signal kernels."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from lstm_data.trading.track2.rapid_v1.sources import RawMarket
from lstm_data.trading.track2.rapid_v1.shared_features import FeatureBuilder
from lstm_data.trading.track2.rapid_v1.strategies import evaluate
from lstm_data.trading.track2.incremental_s2c_screen_v1.signals import (
    daily_scores,
    micro_scores,
    ret,
    sd,
    append_clock_histories,
)
from lstm_data.trading.track2.hybrid_screen_v02.rules import (
    cadence_flags,
    historical_atr,
    hourly_momentum,
    continuous_candidates,
)
from lstm_data.trading.track2.hybrid_screen_v02.data import Candidate
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from runs.hf20_final_p1_v1_2_recovery.data import HistoricalData, relative_six
from .forecasts import RAW, INV, Calendar, inventory
from .preflight import OUT, read, sha


class Market(RawMarket):
    def __init__(self, first: str, last: str):
        previous = RawMarket()
        self.clock = Calendar()
        self.first, self.last = first, last
        ids = inventory(INV)
        self.parts = {
            p.stem: {"path": str(p), "sha256": ids[str(p)]}
            for p in RAW.glob("*.parquet")
            if first[:7] <= p.stem <= last[:7]
        }
        self.reads = []
        self.gaps = previous.gaps
        self.ogn = {}


class LaterData(HistoricalData):
    def __init__(self, first: str, last: str):
        self.market = Market(first, last)
        self.schedule = self.market.clock.calendar.loc["2025-01-01":last]
        self.dates = [str(t.date()) for t in self.schedule.index]
        self.opens = np.array([int(t.timestamp() // 60) for t in self.schedule.open])
        self.ends = np.array([int(t.timestamp() // 60) for t in self.schedule.close])
        self.offsets = np.r_[0, np.cumsum(self.ends - self.opens)]
        self.times = np.concatenate([np.arange(a, b) for a, b in zip(self.opens, self.ends)])
        self.raw = np.full((len(self.times), 20, 5), np.nan)
        n = len(self.dates)
        self.atr = np.full((n, 20), np.nan)
        self.factors = np.ones((n, 20))
        self.momentum = np.full((n, 7, 20), np.nan)
        self.rank = np.full_like(self.momentum, np.nan)
        self.cover_end = np.full((n, 7), -1, dtype=np.int64)
        self.q = np.full((n, 20), np.nan)
        self.relative = np.full((n, 20), np.nan)
        self.candidates = [{} for _ in self.dates]
        self.counts = [{} for _ in self.dates]
        self.cadence = np.zeros((n, 3), bool)
        self.lineage = [""] * n
        self.warm_marks = np.full(20, np.nan)
        self.warm_receipt = np.full(20, -1, dtype=np.int64)
        self.warm_volume = np.zeros(20)
        self.context: dict[int, tuple[int, np.ndarray, np.ndarray, int]] = {}
        self.arm_q: dict[str, dict[int, np.ndarray]] = {
            k: {} for k in ("EQUAL", "ROLLING_RISK", "EWMA_RISK", "S2C")
        }
        self.controls = "S2C"

    def add_forecast(self, year: int):
        p = OUT / f"F24_TRANSFER_{year}.parquet"
        assert sha(p) == read(OUT / f"FORECAST_SOURCE_{year}.json")["output_sha256"]
        for at, frame in pd.read_parquet(p).groupby("origin", sort=False):
            key = int(pd.Timestamp(str(at)).timestamp() // 60)
            frame = frame.set_index("ticker").loc[list(SYMBOLS)]
            q = frame.q.to_numpy(float)
            self.context[key] = (
                int(frame.received.iloc[0].timestamp() // 60),
                q,
                frame["rank"].to_numpy(float),
                int(frame.scheduled_endpoint.iloc[0].timestamp() // 60),
            )
            self.arm_q["EQUAL"][key] = np.ones(20)
            self.arm_q["S2C"][key] = q
            for ctrl, col in (("ROLLING_RISK", "rolling"), ("EWMA_RISK", "ewma")):
                self.arm_q[ctrl][key] = np.clip(
                    frame.b.to_numpy(float)
                    / np.maximum(frame.floor.to_numpy(float), frame[col].to_numpy(float)),
                    0.5,
                    1.5,
                )

    def forecasts(self, origin: int, decision: int) -> tuple[np.ndarray, np.ndarray]:
        entry = self.context.get(origin)
        if entry is None or entry[0] > decision:
            return np.full(20, np.nan), np.full(20, np.nan)
        return self.arm_q[self.controls][origin], entry[2]


def prepare(data: LaterData, start_state: dict | None = None) -> dict:
    clock = data.market.clock
    builder = FeatureBuilder(clock)
    init = start_state or {}
    if start_state:
        builder.__dict__.update(init["builder"])
        builder.clock = clock
    history = init.get("history", [])
    hours = init.get("hours", [])
    bn = init.get("bn", [[], []])
    lull = init.get("lull", [[], []])
    gaps = init.get("gaps", [])
    openings = init.get("openings", [])
    index = {d: i for i, d in enumerate(data.dates)}
    anchor = [str(t.date()) for t in clock.calendar.loc["2021-01-04":].index]
    anchored = {d: i for i, d in enumerate(anchor)}
    for day in data.market.days():
        builder.begin(day)
        f = builder.factor
        p = history[-1]["close"] if history else np.full(20, np.nan)
        atr = historical_atr(history, f)
        gap = np.where(day.valid[0], np.log(day.opens[0] * f / p), np.nan)
        opening = ret(day, 60, 60)
        gs = sd(np.asarray(gaps[-20:]), 15) if gaps else np.full(20, np.nan)
        oscale = sd(np.asarray(openings[-20:]), 15) if openings else np.full(20, np.nan)
        scores, h, l = micro_scores(day, 60, f, bn[0], opening, gs, oscale, lull[0], gap)
        refs, pairs = builder.references()
        frames = [builder.frame(day, k, refs, pairs) for k in range(2)]
        ix = index.get(day.date)
        opened = int(day.starts[0])
        if ix is not None:
            data.lineage[ix] = day.source_hash
            a, b = data.offsets[ix : ix + 2]
            for k, array in enumerate((day.opens, day.closes, day.volumes, day.highs, day.lows)):
                data.raw[a:b, :, k] = array
            data.atr[ix] = atr
            data.factors[ix] = f
            t = anchored[day.date]
            data.cadence[ix] = cadence_flags(day.date, t, anchor[t - 1])
            data.q[ix], _ = data.forecasts(opened + 60, opened + 65)
            daily = daily_scores(history)
            for name, v in (
                ("BN-D04", daily[4]),
                ("BN-D05", daily[5]),
                ("MICRO-CROSS-60", scores[0]),
            ):
                intents, rankable, native = continuous_candidates(v, SYMBOLS)
                data.candidates[ix][name] = [
                    Candidate(j, s, strength) for j, s, strength in intents
                ]
                data.counts[ix][name] = (rankable, native, len(intents))
            frame = replace(frames[1], decision=opened + 65, weekly_scan=True)
            for name in ("M04", "M05"):
                intents = evaluate(name, frame).intents
                candidates = [
                    Candidate(j, s, e.strength)
                    for e in intents
                    for j, s in zip(e.tickers, e.signs, strict=True)
                ]
                data.candidates[ix][name] = candidates
                data.counts[ix][name] = (
                    int(np.isfinite(frame.values["raw_price"]).sum()),
                    len(candidates),
                    len(candidates),
                )
        for slot in range(len(clock.origins(day.date))):
            if slot:
                end = slot * 60
                ok = day.valid[end - 60 : end].all(axis=0)
                hours.append(np.where(ok, day.closes[end - 1] * f, np.nan))
            if ix is not None:
                at = opened + 60 * slot
                if slot == 1:
                    data.relative[ix] = relative_six(hours, np.isfinite(data.q[ix]))
                data.momentum[ix, slot] = hourly_momentum(hours, atr, p, f)
                _, data.rank[ix, slot] = data.forecasts(at, at + 5)
                data.cover_end[ix, slot] = data.context[at][3]
        builder.finish(day, frames)
        valid = day.valid
        history.append(
            dict(
                open=np.where(valid[0], day.opens[0] * f, np.nan),
                close=np.where(valid[-1], day.closes[-1] * f, np.nan),
                high=np.where(valid.all(axis=0), day.highs.max(axis=0) * f, np.nan),
                low=np.where(valid.all(axis=0), day.lows.min(axis=0) * f, np.nan),
                previous_close=p.copy(),
                full=len(day.starts) == 390,
            )
        )
        append_clock_histories([(0, h, l)], bn, lull)
        gaps.append(gap)
        openings.append(opening)
        if ix is None:
            data.warm_marks = np.where(valid[-1], day.closes[-1], data.warm_marks)
            data.warm_receipt = np.where(valid[-1], int(day.starts[-1]) + 3, data.warm_receipt)
            data.warm_volume = np.where(valid[-1], day.volumes[-1], data.warm_volume)
    return dict(
        builder={k: v for k, v in vars(builder).items() if k != "clock"},
        history=history,
        hours=hours,
        bn=bn,
        lull=lull,
        gaps=gaps,
        openings=openings,
    )
