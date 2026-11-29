"""Descriptive minute and session marks for identified physical episodes."""

import math
import numpy as np
from runs.hf20_final_p1_v1_2_recovery.episodes import external
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from lstm_data.trading.track2.rapid_v1.sources import valid_ohlcv


class Paths:
    def __init__(self, data):
        self.d = data
        self.closes = np.full((len(data.dates), 20), np.nan)
        for i in range(len(data.dates)):
            day = data.day(i)
            self.closes[i] = np.where(day.valid[-1], day.closes[-1] * data.factors[i], np.nan)

    def enrich(self, r):
        d = self.d
        j = SYMBOLS.index(r["ticker"])
        side = 1 if r["side"] == "LONG" else -1
        i = d.dates.index(r["entry_date"])
        t = int(r["entry_minute"])
        pos = int(np.searchsorted(d.times, t))
        assert d.times[pos] == t
        ep = external(float(d.raw[pos, j, 0]), side)
        basis = ep * d.factors[i, j]
        r["entry_external"] = ep
        end_year = r["entry_date"][:4]

        # Development is one continuous path. Later primary annual comparisons censor within year.
        def allowed(k, anchor):
            return 0 <= k < len(d.dates) and (end_year < "2025" or d.dates[k][:4] == anchor)

        r["q"] = d.q[i, j]
        r["relative6"] = d.relative[i, j]
        r["atr"] = d.atr[i, j]
        r["selection_strength"] = next(
            (c.strength for c in d.candidates[i][r["native"]] if c.ticker == j and c.side == side),
            np.nan,
        )
        r["entry_latency_min"] = t - int(d.opens[i]) - 65
        for h in (-240, -60, -30, 30, 60, 240):
            k = pos + h - 1
            dayidx = np.searchsorted(d.offsets, k, side="right") - 1
            if 0 <= k < len(d.times) and allowed(dayidx, end_year):
                raw = d.raw[k, j]
                close = raw[1] if valid_ohlcv(raw[0], raw[3], raw[4], raw[1], raw[2]) else np.nan
                r[f"minute_{h}"] = side * np.log(close * d.factors[dayidx, j] / basis)
        for h in (1, 5, 10, 20):
            if allowed(i + h, end_year):
                r[f"entry_h{h}"] = side * np.log(self.closes[i + h, j] / basis)
                anchors = d.raw[pos, :, 0] * d.factors[i]
                panel = np.log(self.closes[i + h] / anchors)
                if np.isfinite(panel).sum() >= 10:
                    r[f"peer_relative_h{h}"] = r[f"entry_h{h}"] - side * np.nanmean(panel)
        if i >= 21:
            v = np.log(self.closes[i - 1] / self.closes[i - 21])
            if np.isfinite(v).sum() >= 10:
                r["prior_panel_20"] = np.nanmean(v)
        x = r.get("exit_date")
        end = r.get("exit_minute")
        if not isinstance(x, str) or end is None or not np.isfinite(end):
            return
        ix = d.dates.index(x)
        end = int(end)
        stop = int(np.searchsorted(d.times, end))
        assert d.times[stop] == end
        xp = external(float(d.raw[stop, j, 0]), -side)
        xb = xp * d.factors[ix, j]
        r.update(
            exit_external=xp,
            price_return=side * math.log(xb / basis),
            hours=(end - t) / 60,
            held_sessions=ix - i,
            held_trading_minutes=stop - pos,
        )
        if stop > pos:
            z = d.raw[pos:stop, j]
            valid = valid_ohlcv(z[:, 0], z[:, 3], z[:, 4], z[:, 1], z[:, 2])
            factors = d.factors[
                np.searchsorted(d.offsets, np.arange(pos, stop), side="right") - 1, j
            ]
            a = side * np.log(z[valid, 1] * factors[valid] / basis)
            if len(a):
                r.update(MAE=min(0.0, a.min()), MFE=max(0.0, a.max()))
        for h in (1, 5, 10):
            if allowed(ix + h, x[:4]):
                r[f"post_exit_{h}"] = side * np.log(self.closes[ix + h, j] / xb)
