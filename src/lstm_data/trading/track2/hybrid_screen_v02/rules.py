"""Frozen v0.2 rules. No fitted parameters, future prices or model execution."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import date
import math
import numpy as np


def cadence_flags(day: str, index: int, previous: str | None) -> tuple[bool, bool, bool]:
    today = date.fromisoformat(day)
    monday = today.toordinal() - today.weekday()
    first = previous is None or (date.fromisoformat(previous).toordinal() - date.fromisoformat(previous).weekday()) != monday
    elapsed = (monday - date(2021, 1, 4).toordinal()) // 7
    return index % 4 == 0, first, first and elapsed % 2 == 0


def rho_rank(magnitude: np.ndarray, reference: np.ndarray, ready: np.ndarray) -> np.ndarray:
    valid = ready & np.isfinite(magnitude) & (magnitude >= 0) & np.isfinite(reference) & (reference > 0)
    out = np.full(len(magnitude), np.nan)
    if int(valid.sum()) < 10:
        return out
    js = np.flatnonzero(valid)
    ratios = magnitude[js] / reference[js]
    for j, ratio in zip(js, ratios):
        rank = 1 + int((ratios < ratio).sum()) + (int((ratios == ratio).sum()) - 1) / 2
        out[j] = 2 * (rank - 1) / (len(js) - 1) - 1
    return out


def distance(side: int, atr: float, momentum: float, entry: float, watermark: float,
             rank: float = math.nan, method: str = "B") -> tuple[float, float, bool]:
    if side not in (-1, 1) or not all(math.isfinite(v) for v in (atr, momentum, entry, watermark)) or min(atr, entry, watermark) <= 0:
        raise ValueError("UNSUPPORTED_STOP_INPUT")
    gain = max(0., watermark / entry - 1 if side > 0 else 1 - watermark / entry)
    lock = 1 - .10 * min(1., gain / .30)
    k = 2.50 + .40 * math.tanh(momentum) if side > 0 else 1.80 + .25 * math.tanh(momentum)
    uncapped = lock * k * atr
    low, high = (.025, .20) if side > 0 else (.02, .15)
    base = float(np.clip(uncapped, low * watermark, high * watermark))
    fallback = method == "C" and not math.isfinite(rank)
    factor = 1 + .15 * rank * math.tanh(momentum) if method == "C" and not fallback else 1.
    value = float(np.clip(uncapped * factor, low * watermark, high * watermark))
    return value, base, fallback


@dataclass
class Episode:
    side: int
    entry: float
    watermark: float
    stop: float
    distance: float
    started: int
    last_check: int
    pending: bool = False
    pair: int = -1

    def split(self, ratio: float) -> None:
        if not math.isfinite(ratio) or ratio <= 0:
            raise ValueError("BAD_SPLIT")
        self.entry /= ratio
        self.watermark /= ratio
        self.stop /= ratio
        self.distance /= ratio

    def breached(self, mark: float) -> bool:
        return mark <= self.stop if self.side > 0 else mark >= self.stop

    def check(self, mark: float, favorable_close: float, atr: float, momentum: float,
              rank: float, method: str, now: int) -> tuple[bool, bool, bool, bool]:
        """Prior stop vs latest mark first; interval extrema never backdate fills."""
        if self.pending:
            return True, False, False, False
        if not math.isfinite(mark) or mark <= 0:
            return False, False, False, False
        if self.breached(mark):
            self.pending = True
            self.last_check = now
            return True, False, False, False
        old = self.stop
        if math.isfinite(favorable_close) and favorable_close > 0:
            self.watermark = max(self.watermark, favorable_close) if self.side > 0 else min(self.watermark, favorable_close)
        changed = fallback = False
        if math.isfinite(atr) and atr > 0 and math.isfinite(momentum):
            self.distance, base, fallback = distance(self.side, atr, momentum, self.entry, self.watermark, rank, method)
            changed = abs(self.distance - base) > 1e-12
        target = self.watermark - self.distance if self.side > 0 else self.watermark + self.distance
        self.stop = max(old, target) if self.side > 0 else min(old, target)
        self.last_check = now
        self.pending = self.breached(mark)
        return self.pending, changed, self.stop != old, fallback


def roundtrip(notional: float, shares: int, short: bool) -> float:
    if notional <= 0 or shares <= 0:
        return math.inf
    return 2 * (max(1., .005 * shares) + .001 * notional) / notional + (.02 * 5 / 365 if short else 0.)


def whole_shares(notional: float, price: float) -> int:
    if not all(math.isfinite(x) and x > 0 for x in (notional, price)):
        return 0
    return math.floor(notional / price)


def continuous_candidates(scores: np.ndarray, tickers: tuple[str, ...]) -> tuple[list[tuple[int, int, float]], int, int]:
    js = [int(j) for j in np.flatnonzero(np.isfinite(scores))]
    if len(js) < 10:
        return [], len(js), 0
    values = scores[js]
    med = float(np.median(values))
    mad = float(np.median(abs(values - med)))
    if not math.isfinite(mad) or mad <= 0:
        return [], len(js), 0
    ordered = sorted(js, key=lambda j: (-scores[j], tickers[j]))
    result = []
    for side, chosen in ((1, ordered[:5]), (-1, list(reversed(ordered))[:5])):
        for j in chosen:
            z = float((scores[j] - med) / (1.4826 * mad))
            if (side > 0 and z >= .50) or (side < 0 and z <= -.85):
                result.append((j, side, abs(z)))
    return sorted(result, key=lambda x: (-x[2], tickers[x[0]])), len(js), 10


def historical_atr(history: list[dict], current_factor: np.ndarray) -> np.ndarray:
    full = [r for r in history if r["full"]][-14:]
    if len(full) < 14:
        return np.full(20, np.nan)
    rows = []
    for row in full:
        high, low, prior = row["high"], row["low"], row["previous_close"]
        valid = np.isfinite(high) & np.isfinite(low) & np.isfinite(prior) & (prior > 0) & (low > 0) & (high >= low)
        rows.append(np.where(valid, np.maximum.reduce([high-low, abs(high-prior), abs(low-prior)]), np.nan))
    values = np.asarray(rows)
    return np.where(np.isfinite(values).all(axis=0), values.mean(axis=0) / current_factor, np.nan)


def hourly_momentum(hours: list[np.ndarray], atr: np.ndarray, prior_close: np.ndarray, factor: np.ndarray) -> np.ndarray:
    if len(hours) < 25:
        return np.full(20, np.nan)
    p, p6, p24 = hours[-1], hours[-7], hours[-25]
    good = np.isfinite(p) & np.isfinite(p6) & np.isfinite(p24) & (p > 0) & (p6 > 0) & (p24 > 0) & np.isfinite(atr) & (prior_close > 0)
    scale = np.maximum(atr * factor / prior_close, .002)
    with np.errstate(invalid="ignore", divide="ignore"):
        raw = .60 * np.log(p / p6) / scale + .40 * np.log(p / p24) / (2 * scale)
    return np.where(good, raw, np.nan)
