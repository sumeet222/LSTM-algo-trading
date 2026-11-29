"""One raw-source pass, exact float64 scratch mmap, shared causal features."""
from __future__ import annotations
from dataclasses import dataclass, replace
from pathlib import Path
import time
import numpy as np
import pandas as pd

from lstm_data.trading.track2.rapid_v1.sources import RawMarket, RawDay, valid_ohlcv
from lstm_data.trading.track2.rapid_v1.shared_features import FeatureCache, PAIRS
from lstm_data.trading.track2.rapid_v1.strategies import evaluate
from lstm_data.trading.track2.incremental_s2c_screen_v1.signals import daily_scores, micro_scores, ret, sd, append_clock_histories
from lstm_data.trading.track2.final_directional_slate.risk_inputs import RiskInputs
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from lstm_data.trading.track2.hybrid_screen_v02.common import CACHE, VALID, MICRO, DAILY, peak_rss
from lstm_data.trading.track2.hybrid_screen_v02.rules import cadence_flags, historical_atr, hourly_momentum, continuous_candidates, rho_rank


import json
from datetime import date
from lstm_data.trading.track2.hybrid_screen_v02.data import Data, Candidate

EVENTS = Path("configs/hf1m_p019_verified_event_facts_v1.json")
CUTOFF = date(2024, 12, 31)


def historical_events(path: Path) -> list[dict]:
    """Project only dated historical split terms from the known event-facts source."""
    terms = []
    for record in json.loads(path.read_text())["events"]:
        effective = date.fromisoformat(record["date"])
        if effective <= CUTOFF and record["kind"] == "SPLIT":
            terms.append({k: record[k] for k in ("date", "kind", "ticker", "factor_denominator")})
    return terms


def relative_six(hours: list[np.ndarray], eligible: np.ndarray) -> np.ndarray:
    """Six elapsed full-hour slots. Require received prices and ten eligible other names."""
    result = np.full(len(eligible), np.nan)
    if len(hours) < 7:
        return result
    first, last = hours[-7], hours[-1]
    valid = eligible & np.isfinite(first) & (first > 0) & np.isfinite(last) & (last > 0)
    if valid.sum() >= 11:
        returns = np.full(len(valid), np.nan)
        returns[valid] = np.log(last[valid] / first[valid])
        for j in np.flatnonzero(valid):
            peers = valid.copy()
            peers[j] = False
            result[j] = returns[j] - np.median(returns[peers])
    return result


class HistoricalData(Data):
    relative: np.ndarray

    def prepare(self) -> dict:
        started = time.perf_counter()
        history: list[dict] = []
        hours: list[np.ndarray] = []
        bn_hist: list[list[dict]] = [[], []]
        lull_hist: list[list[dict]] = [[], []]
        gap_hist = []
        opening_hist = []
        factor = np.ones(20)
        facts = historical_events(EVENTS)
        self.relative = np.full((len(self.dates), 20), np.nan)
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
                    if slot == 1:
                        self.relative[ix] = relative_six(hours, np.isfinite(self.q[ix]))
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

