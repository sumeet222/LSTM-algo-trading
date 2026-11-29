from dataclasses import dataclass
import math
import numpy as np
from lstm_data.trading.track2.hybrid_screen_v02.rules import Episode

def distance(side: int, atr: float, momentum: float, entry: float, watermark: float,
             rank: float = math.nan, method: str = "B", long_k: float = 2.50, short_k: float = 1.80) -> tuple[float, float, bool]:
    if side not in (-1, 1) or not all(math.isfinite(v) for v in (atr, momentum, entry, watermark)) or min(atr, entry, watermark) <= 0:
        raise ValueError("UNSUPPORTED_STOP_INPUT")
    gain = max(0., watermark / entry - 1 if side > 0 else 1 - watermark / entry)
    lock = 1 - .10 * min(1., gain / .30)
    k = long_k + .40 * math.tanh(momentum) if side > 0 else short_k + .25 * math.tanh(momentum)
    uncapped = lock * k * atr
    low, high = (.025, .20) if side > 0 else (.02, .15)
    base = float(np.clip(uncapped, low * watermark, high * watermark))
    fallback = method == "C" and not math.isfinite(rank)
    factor = 1 + .15 * rank * math.tanh(momentum) if method == "C" and not fallback else 1.
    value = float(np.clip(uncapped * factor, low * watermark, high * watermark))
    return value, base, fallback


@dataclass
class PolicyEpisode(Episode):
    """Original episode lifecycle with frozen side coefficients."""
    long_k: float = 2.50
    short_k: float = 1.80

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
            self.distance, base, fallback = distance(self.side, atr, momentum, self.entry, self.watermark, rank, method, self.long_k, self.short_k)
            changed = abs(self.distance - base) > 1e-12
        target = self.watermark - self.distance if self.side > 0 else self.watermark + self.distance
        self.stop = max(old, target) if self.side > 0 else min(old, target)
        self.last_check = now
        self.pending = self.breached(mark)
        return self.pending, changed, self.stop != old, fallback


