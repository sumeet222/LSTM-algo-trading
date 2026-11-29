"""Frozen directional baskets and capped within-side allocation, independent of outcomes."""
from __future__ import annotations

import numpy as np


def residual60(opens: np.ndarray, closes: np.ndarray, valid: np.ndarray, offset: int) -> np.ndarray:
    """Sixty completed intraday minutes; first window starts at the actual session open."""
    result = np.full(20, np.nan)
    if offset < 60 or offset > len(closes):
        return result
    base = opens[0] if offset == 60 else closes[offset-61]
    good = valid[max(0, offset-61):offset].all(axis=0) & (base > 0)
    returns = np.where(good, np.log(closes[offset-1]/base), np.nan)
    for j in range(20):
        peers = np.delete(returns, j)
        peers = peers[np.isfinite(peers)]
        if good[j] and len(peers) >= 8:
            result[j] = returns[j] - np.median(peers)
    return result


def momentum(history: list[np.ndarray]) -> np.ndarray:
    if len(history) < 126:
        return np.full(20, np.nan)
    a = np.asarray(history[-126:])
    good = np.isfinite(a).all(axis=0) & (a > 0).all(axis=0)
    return np.where(good, np.log(a[-22]/a[-126]), np.nan)


def basket(scores: np.ndarray, previous: dict[int, tuple[int, int]], session: int,
           minimum: int = 0) -> dict[int, tuple[int, int]]:
    """Rank1 best; stable ticker-index tie order. Retain then fill each extreme."""
    order = sorted(np.flatnonzero(np.isfinite(scores)), key=lambda j: (-scores[j], int(j)))
    if len(order) < 8:
        return {}
    k = min(5, len(order)//2)
    ranks = {int(j): n+1 for n, j in enumerate(order)}
    result = {}
    for j, (side, since) in sorted(previous.items()):
        if j in ranks and (session-since < minimum or (ranks[j] <= 8 if side > 0 else ranks[j] > len(order)-7)):
            result[j] = (side, since)
    for side, candidates in [(1, order), (-1, list(reversed(order)))]:
        for j in candidates:
            if sum(s == side for s, _ in result.values()) >= k:
                break
            if int(j) not in result:
                result[int(j)] = (side, session)
    return result if all(sum(s == side for s, _ in result.values()) == k for side in (1, -1)) else {}


def waterfill(q: np.ndarray, budget: float = .5, cap: float = .15) -> np.ndarray:
    if not np.isfinite(q).all() or (q <= 0).any():
        raise ValueError("POSITIVE_FINITE_Q_REQUIRED")
    if len(q)*cap < budget-1e-12:
        raise ValueError("CAPACITY_FAILURE")
    weights = np.zeros(len(q))
    free = np.ones(len(q), dtype=bool)
    while free.any():
        target = (budget-weights.sum())*q[free]/q[free].sum()
        capped = target > cap
        if not capped.any():
            weights[free] = target
            break
        ix = np.flatnonzero(free)[capped]
        weights[ix] = cap
        free[ix] = False
    assert abs(weights.sum()-budget) < 1e-12 and weights.max() <= cap+1e-12
    return weights


def discretionary(current: float, target: float, retail: bool, replacement: bool = False) -> bool:
    if replacement:
        return True
    change = abs(target-current)
    return change > .2*abs(current) and change > (2000 if retail else 1000)


def common_ready(g: np.ndarray, selected: dict[int, tuple[int, int]]) -> bool:
    return bool(selected) and bool(np.isfinite(g[list(selected)]).all()) and bool((g[list(selected)] > 0).all())
