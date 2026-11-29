"""One raw-source pass, exact float64 scratch mmap, shared causal features."""
from __future__ import annotations
from dataclasses import dataclass, replace
from pathlib import Path
import time
import numpy as np
import pandas as pd

from ..rapid_v1.sources import RawMarket, RawDay, valid_ohlcv
from ..rapid_v1.shared_features import FeatureCache, PAIRS
from ..rapid_v1.strategies import evaluate
from ..incremental_s2c_screen_v1.signals import daily_scores, micro_scores, ret, sd, append_clock_histories
from ..final_directional_slate.risk_inputs import RiskInputs
from ..stage012.model_registry import SYMBOLS
from .common import CACHE, VALID, MICRO, DAILY, peak_rss
from .rules import cadence_flags, historical_atr, hourly_momentum, continuous_candidates, rho_rank


@dataclass(frozen=True)
class Candidate:
    ticker: int
    side: int
    strength: float
    pair: int = -1


class Data:
    def __init__(self, scratch: Path):
        self.market = RawMarket()
        self.risk = RiskInputs()
        assert int(np.isfinite(self.risk.data["magnitude"]).sum()) == 131111
        self.cache = FeatureCache(CACHE)
        self.schedule = self.market.clock.calendar.loc["2021-01-04":"2024-12-31"]
        self.dates = [str(d)[:10] for d in self.schedule.index]
        self.opens = np.asarray([int(r.timestamp() // 60) for r in self.schedule["open"]])
        self.ends = np.asarray([int(r.timestamp() // 60) for r in self.schedule["close"]])
        self.lengths = self.ends - self.opens
        assert len(self.dates) == 1005 and int(self.lengths.sum()) == 390690
        self.offsets = np.r_[0, np.cumsum(self.lengths)]
        self.times = np.concatenate([np.arange(a, b, dtype=np.int64) for a, b in zip(self.opens, self.ends)])
        self.file = scratch / "shared_raw_float64.bin"
        self.raw = np.memmap(self.file, mode="w+", dtype=np.float64, shape=(len(self.times), 20, 5))
        self.raw[:] = np.nan
        self.atr = np.full((1005, 20), np.nan)
        self.momentum = np.full((1005, 7, 20), np.nan)
        self.factors = np.ones((1005, 20))
        self.q = np.full((1005, 20), np.nan)
        self.rank = np.full((1005, 7, 20), np.nan)
        self.cover_end = np.full((1005, 7), -1, np.int64)
        self.candidates: list[dict[str, list[Candidate]]] = [{} for _ in self.dates]
        self.counts: list[dict[str, tuple[int, int, int]]] = [{} for _ in self.dates]
        self.cadence = np.zeros((1005, 3), bool)
        self.lineage = [""] * 1005
        self.warm_marks = np.full(20, np.nan)
        self.warm_receipt = np.full(20, -1, np.int64)
        self.warm_volume = np.zeros(20)
        self.stats: dict = {}

    def forecasts(self, origin: int, decision: int) -> tuple[np.ndarray, np.ndarray]:
        ix = self.risk.index.get(origin)
        if ix is None:
            return np.full(20, np.nan), np.full(20, np.nan)
        m, b, floor, available = (self.risk.data[k][ix] for k in ("magnitude", "b", "floor", "available"))
        good = np.isfinite(m) & (m >= 0) & np.isfinite(b) & (b > 0) & np.isfinite(floor) & (floor > 0) & (available <= decision) & (available >= 0)
        q = np.where(good, np.clip(b / np.maximum(m, floor), .5, 1.5), np.nan)
        return q, rho_rank(m, b, good)

    def prepare(self) -> dict:
        started = time.perf_counter()
        history: list[dict] = []
        hours: list[np.ndarray] = []
        bn_hist: list[list[dict]] = [[], []]
        lull_hist: list[list[dict]] = [[], []]
        gap_hist = []
        opening_hist = []
        factor = np.ones(20)
        facts = __import__("json").loads(Path("configs/hf1m_p019_verified_event_facts_v1.json").read_text())["events"]
        splits: dict[str, list[tuple[int, float]]] = {}
        for event in facts:
            if event["kind"] == "SPLIT":
                splits.setdefault(event["date"], []).append((SYMBOLS.index(event["ticker"]), float(event["factor_denominator"])))
        date_index = {d: i for i, d in enumerate(self.dates)}
        previous_date: str | None = None
        native_parity = 0
        for day in self.market.days():
            for j, ratio in splits.get(day.date, []):
                factor[j] *= ratio
            previous = history[-1]["close"] if history else np.full(20, np.nan)
            atr = historical_atr(history, factor)
            current_gap = np.where(day.valid[0], np.log(day.opens[0] * factor / previous), np.nan)
            opening = ret(day, 60, 60)
            gap_scale = sd(np.asarray(gap_hist[-20:]), 15) if gap_hist else np.full(20, np.nan)
            opening_scale = sd(np.asarray(opening_hist[-20:]), 15) if opening_hist else np.full(20, np.nan)
            values, f, l = micro_scores(day, 60, factor, bn_hist[0], opening, gap_scale, opening_scale, lull_hist[0], current_gap)
            daily = daily_scores(history)
            ix = date_index.get(day.date)
            if ix is not None:
                start, end = self.offsets[ix:ix+2]
                for k, array in enumerate((day.opens, day.closes, day.volumes, day.highs, day.lows)):
                    self.raw[start:end, :, k] = array
                self.atr[ix] = atr
                self.factors[ix] = factor
                self.lineage[ix] = day.source_hash
                self.cadence[ix] = cadence_flags(day.date, ix, previous_date)
                previous_date = day.date
                self.q[ix], _ = self.forecasts(int(day.starts[0]) + 60, int(day.starts[0]) + 65)
                frames = [x for x in self.cache.frames(day.date) if x.slot == 1]
                assert len(frames) == 1
                original = frames[0]
                frame = replace(original, decision=int(day.starts[0]) + 65, weekly_scan=True)
                assert frame.latest_observation_end + 2 <= frame.decision and frame.prior_available <= frame.decision
                for sid in VALID:
                    if sid in MICRO or sid in DAILY:
                        score = (values[MICRO.index(sid)] if sid in MICRO else daily[DAILY.index(sid)]).copy()
                        # Direction is source-native. Missing q blocks a candidate
                        # later, never invents a replacement direction/basket here.
                        proposals, rankable, native = continuous_candidates(score, SYMBOLS)
                        self.candidates[ix][sid] = [Candidate(j, side, strength) for j, side, strength in proposals]
                        self.counts[ix][sid] = (rankable, native, len(proposals))
                    else:
                        decision = evaluate(sid, frame)
                        proposals = []
                        for intent in decision.intents:
                            pair = PAIRS.index(intent.tickers) if len(intent.tickers) == 2 else -1
                            proposals.extend(Candidate(j, s, intent.strength, pair) for j, s in zip(intent.tickers, intent.signs))
                        self.candidates[ix][sid] = proposals
                        self.counts[ix][sid] = (int(np.isfinite(frame.values["raw_price"]).sum()), len(proposals), len(proposals))
                        if original.weekly_scan or sid.startswith("M"):
                            old = evaluate(sid, original)
                            assert [(x.tickers, x.signs, x.strength) for x in old.intents] == [(x.tickers, x.signs, x.strength) for x in decision.intents]
                            native_parity += 1
            # At09:35 there is no completed opening hour: retain yesterday's
            # final genuinely complete hour. Never insert a partial terminal stub.
            for slot in range(7):
                check = 5 + slot * 60
                if check >= len(day.starts):
                    continue
                if slot:
                    end_hour = slot * 60
                    complete = day.valid[end_hour-60:end_hour].all(axis=0)
                    hours.append(np.where(complete, day.closes[end_hour-1] * factor, np.nan))
                if ix is not None:
                    self.momentum[ix, slot] = hourly_momentum(hours, atr, previous, factor)
                    origin = int(day.starts[0]) + slot * 60
                    _, self.rank[ix, slot] = self.forecasts(origin, origin + 5)
                    from lstm_data.hf20_s4_clock import endpoint
                    stamp = pd.Timestamp(origin * 60, unit="s", tz="UTC")
                    end_stamp = endpoint(stamp, self.market.clock.calendar.loc[day.date:])
                    self.cover_end[ix, slot] = int(end_stamp.timestamp() // 60)
            # Complete any remaining full hour not yet seen by a lawful check.
            # 15:30 on full sessions was appended at15:35; final30m is a stub.
            valid = day.valid
            high = np.where(valid.all(axis=0), day.highs.max(axis=0) * factor, np.nan)
            low = np.where(valid.all(axis=0), day.lows.min(axis=0) * factor, np.nan)
            history.append({"open": np.where(valid[0], day.opens[0] * factor, np.nan),
                            "close": np.where(valid[-1], day.closes[-1] * factor, np.nan),
                            "high": high, "low": low, "previous_close": previous.copy(), "full": len(day.starts) == 390})
            # Only the10:30history is needed: no later native features are borrowed.
            append_clock_histories([(0, f, l)], bn_hist, lull_hist)
            gap_hist.append(current_gap)
            opening_hist.append(opening)
            if ix is None:
                self.warm_marks = np.where(valid[-1], day.closes[-1], self.warm_marks)
                self.warm_receipt = np.where(valid[-1], int(day.starts[-1]) + 3, self.warm_receipt)
                self.warm_volume = np.where(valid[-1], day.volumes[-1], self.warm_volume)
            if ix is not None and ix % 250 == 0:
                print("PREP", day.date, "RSS", peak_rss(), flush=True)
        self.raw.flush()
        self.stats = {"seconds": time.perf_counter() - started, "source_months": len(self.market.reads),
                      "scratch_bytes": self.file.stat().st_size, "sessions": 1005,
                      "native_fixed_frame_parity_checks": native_parity, "peak_RSS_bytes": peak_rss(),
                      "no_new_prediction_or_price_dataset": True, "price_passes": 1}
        if self.file.stat().st_size > 350000000:
            raise RuntimeError("RESOURCE_HOLD_SCRATCH")
        return self.stats

    def day(self, ix: int) -> RawDay:
        values = self.raw[self.offsets[ix]:self.offsets[ix+1]]
        op, cl, vol, hi, lo = (values[:, :, k] for k in range(5))
        valid = valid_ohlcv(op, hi, lo, cl, vol)
        return RawDay(self.dates[ix], np.arange(self.opens[ix], self.ends[ix]), op, cl, vol, valid,
                      pd.DataFrame(), self.lineage[ix], self.market.ogn, hi, lo)

    def extrema(self, j: int, first: int, last_received: int, factor: float) -> tuple[float, float]:
        start = int(np.searchsorted(self.times, first))
        end = int(np.searchsorted(self.times, last_received-3, side="right"))
        if end <= start:
            return np.nan, np.nan
        raw = self.raw[start:end, j, 1]
        values_raw = self.raw[start:end, j]
        valid = valid_ohlcv(values_raw[:, 0], values_raw[:, 3], values_raw[:, 4], raw, values_raw[:, 2])
        if not valid.any():
            return np.nan, np.nan
        day_indices = np.searchsorted(self.offsets, np.arange(start, end), side="right") - 1
        values = raw[valid] * self.factors[day_indices[valid], j] / factor
        return float(values.max()), float(values.min())
