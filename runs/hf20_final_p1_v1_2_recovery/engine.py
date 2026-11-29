from __future__ import annotations
from collections import Counter, defaultdict
import copy
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import pickle
import time
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from lstm_data.trading.track2.high_exposure_v1.book import Book as NativeBook, Ticket, D, ZERO, dec, YEAR_MICRO_MINUTES
from lstm_data.trading.track2.high_exposure_v1.engine import Engine as Native, utc, minute, midnight
from lstm_data.trading.track2.stage35.completion_v3.tapes import load_actions
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from lstm_data.trading.track2.hybrid_screen_v02.common import SECTOR_PATH, peak_rss
from .data import HistoricalData
from .rules import PolicyEpisode, distance
from lstm_data.trading.track2.hybrid_screen_v02.rules import roundtrip, whole_shares
from lstm_data.trading.track2.hybrid_screen_v02.engine import Engine, Lane




EXEMPT = {"BN-D05", "LULL-M04"}


class PolicyEngine(Engine):
    """Run the fixed six arms through the original physical funding kernel."""

    def __init__(self, data: HistoricalData, lanes: list[Lane], arms: list[str], locked_short: float, output: Path | None = None):
        super().__init__(data, lanes, output)
        self.historical_inputs = data
        self.arms = arms
        self.long_k = [2.85 if arm in ("L2", "J1") else 2.50 for arm in arms]
        self.short_k = [locked_short if arm in ("H2", "J1") else 1.80 for arm in arms]
        for book, arm in zip(self.books, arms, strict=True):
            if arm != "BASE":
                book.arm += "_" + arm

    def applies(self, n: int, side: int) -> bool:
        arm = self.arms[n]
        if side < 0:
            return arm in ("H1", "J1")
        return arm in ("L1", "J1") and self.lanes[n].strategy not in EXEMPT

    def coefficient(self, n: int, side: int) -> float:
        return .075 if side > 0 and self.arms[n] in ("S1", "J1") else .06

    def execute(self, day, t: int, session: int) -> None:
        offset = t-int(day.starts[0])
        for n in sorted(self.pending_accounts.copy()):
            b = self.books[n]
            jobs = sorted(list(b.pending), key=lambda j: (0 if b.pending[j].kind not in ("ENTRY", "RESIZE") else 1 if b.quantity[j]*b.pending[j].remaining < 0 else 2 if not b.quantity[j] else 3,
                                                            -self.order_priority.get(b.pending[j].key, 0.), j))
            for j in jobs:
                if j not in b.pending:
                    continue
                order = b.pending[j]
                if t > order.expiry:
                    self.finish_order(n, j, "EXPIRED")
                    continue
                if not 0 <= offset < len(day.starts) or t < order.earliest:
                    continue
                order.attempts += 1
                if self.mark_at[j] > order.volume_available and order.volume_cap == 0:
                    order.volume_available = int(self.mark_at[j])
                    order.volume_cap = int(self.volumes[j]*.01)
                    order.attempt_decision = t
                    order.earliest = t+1
                    continue
                if not day.valid[offset, j] or order.volume_cap <= 0:
                    order.earliest = t+1
                    self.bump(n, "NO_VALID_BAR_OR_PRIOR_VOLUME")
                    continue
                assert order.volume_available <= order.attempt_decision < t and order.decision < t
                old = int(b.quantity[j])
                amount = min(abs(order.remaining), order.volume_cap)*(1 if order.remaining > 0 else -1)
                if old*amount < 0:
                    amount = min(abs(amount), abs(old))*(1 if amount > 0 else -1)
                raw = float(day.opens[offset, j])
                if not self.fits(n, j, amount, raw, self.fee(order, amount)):
                    low, high = 0, abs(amount)
                    while low < high:
                        mid = (low+high+1)//2
                        if self.fits(n, j, mid*(1 if amount > 0 else -1), raw, self.fee(order, mid)):
                            low = mid
                        else:
                            high = mid-1
                    amount = low*(1 if amount > 0 else -1)
                    self.bump(n, "FILL_CAPITAL_OR_CAP_REDUCTION")
                if not amount:
                    order.earliest = t+1
                    self.bump(n, "CAPITAL_UNFILLABLE")
                    continue
                self.flush(n)
                row = b.trade(order, amount, dec(raw), t, session)
                self.cash_cache[n] = float(b.cash)
                self.audit_Q[n, j] += amount
                assert np.array_equal(self.audit_Q[n], b.quantity)
                for k, field in enumerate(("commission", "spread", "impact")):
                    self.audit_cost[n][k] += D(row[field])
                self.update_lots(n, j, old, amount, dec(raw), t)
                if old == 0 and b.quantity[j]:
                    atr, momentum, rank, pair = self.order_seed[order.key]
                    entry = float(row["external"])
                    dist, _, fallback = distance(int(np.sign(amount)), atr, momentum, entry, entry, rank, self.lanes[n].method, self.long_k[n], self.short_k[n])
                    self.episodes[n][j] = PolicyEpisode(int(np.sign(amount)), entry, entry, entry-dist if amount > 0 else entry+dist, dist, t, t, pair=pair, long_k=self.long_k[n], short_k=self.short_k[n])
                    self.origin[n, j] = order.origin
                    self.episode_starts[n, j] = t
                    self.bump(n, "NEW_EPISODES")
                    self.bump(n, "OPEN_LONG" if amount > 0 else "OPEN_SHORT")
                    self.bump(n, "INITIAL_C_FALLBACK", int(fallback))
                if old and b.quantity[j] == 0:
                    ep = self.episodes[n].pop(j)
                    key = (b.account_id, self.lanes[n].cadence, j, int(self.origin[n, j]))
                    self.episode_exits[key + (self.lanes[n].method,)] = (t, order.kind)
                    self.durations[n].append(t-ep.started)
                    self.bump(n, "CLOSED_EPISODES")
                    self.origin[n, j] = -1
                    self.episode_starts[n, j] = -1
                    if ep.pair >= 0:
                        self.pair_failed(n, j, t, ep.pair)
                self.sample(n, "FILL", ticker=j, order=order.key, decision=order.attempt_decision, effective=t,
                            posted=t+3, origin=order.origin, volume_available=order.volume_available, volume_cap=order.volume_cap, **row)
                self.bump(n, "FILL_PORTIONS")
                if not order.remaining:
                    self.finish_order(n, j, "FILLED")
                else:
                    order.earliest = t+4
                    order.volume_cap = 0
                    order.volume_available = int(self.mark_at[j])

    def entry_proposal(self, n: int, j: int, side: int, ix: int, t: int, pair: int, strength: float) -> bool:
        b = self.books[n]
        if j in b.pending or j in self.episodes[n] and self.episodes[n][j].pending:
            self.bump(n, "IN_FLIGHT_OR_EXIT_PENDING")
            return False
        old = int(b.quantity[j])
        if old and np.sign(old) != side:
            self.bump(n, "HELD_FLIP_IGNORED")
            return False
        if not old and self.applies(n, side):
            rel = self.historical_inputs.relative[ix, j]
            label = "LONG" if side > 0 else "SHORT"
            if not np.isfinite(rel) or side * rel <= 0:
                self.bump(n, label + ("_CONFIRM_FAIL" if np.isfinite(rel) else "_CONFIRM_SOURCE_MISSING"))
                return False
        q = float(self.data.q[ix, j])
        price = float(self.marks[j])
        if not math.isfinite(q) or not math.isfinite(price) or price <= 0 or t-self.mark_at[j] > 5:
            self.bump(n, "MISSING_Q_OR_FRESH_PRICE")
            return False
        nav = self.value(n, t)[0]
        target = nav*min(.10, self.coefficient(n, side)*q)
        target_shares = side*whole_shares(target, price)
        delta = target_shares-old
        current = abs(old)*price
        if old and not (abs(target-current) > .20*current and abs(target-current) > 1000):
            self.bump(n, "RESIZE_BAND")
            return False
        if not delta:
            return False
        atr = float(self.data.atr[ix, j])
        m = float(np.clip(side*self.data.momentum[ix, 1, j], -3, 3))
        rank = float(self.data.rank[ix, 1, j])
        increasing = not old or delta*old > 0
        if increasing and not (math.isfinite(atr) and atr > 0 and math.isfinite(m)):
            self.bump(n, "ATR_OR_MOMENTUM_MISSING")
            return False
        feasible = self.feasible_quantity(n, j, delta, price)
        if not feasible:
            self.bump(n, "CAPITAL_OR_HARD_CAP_AT_SUBMISSION")
            return False
        notional = abs(feasible)*price
        cost = roundtrip(notional, abs(feasible), side < 0 and increasing)
        if not old and notional < 2000:
            self.bump(n, "TICKET_LT2000")
            return False
        if cost >= .0035:
            self.bump(n, "ROUNDTRIP_COST_35BP")
            return False
        if old and increasing:
            ep = self.episodes[n][j]
            remaining = side*(price-ep.stop)
            if remaining < max(.50*atr, 2*cost*price):
                self.bump(n, "INCREASE_STOP_DISTANCE")
                return False
        self.bump(n, "COST_AND_SIZE_PASS")
        self.ticket(n, j, feasible, t, int(self.data.opens[ix])+60, "RESIZE" if old else "ENTRY",
                    (atr, m, rank, pair), strength)
        return True

    def review(self, ix: int, t: int) -> None:
        for n, lane in enumerate(self.lanes):
            b = self.books[n]
            select = bool(self.data.cadence[ix, ("F4", "W1", "W2").index(lane.cadence)])
            if select:
                self.bump(n, "SELECTION_EVENTS")
                rankable, native, overlay = self.data.counts[ix][lane.strategy]
                self.bump(n, "SOURCE_RANKABLE_NAMES", rankable)
                self.bump(n, "NATIVE_CANDIDATES", native)
                self.bump(n, "Z_OR_NATIVE_PASS", overlay)
            if t < b.locked_until:
                self.bump(n, "OWN_FILL_RECEIPT_WAIT")
                continue
            # Discretionary reductions precede candidates and increases; a skipped
            # selection never alters existing membership or resets an episode.
            held = [(j, int(np.sign(q))) for j, q in enumerate(b.quantity) if q]
            for j, side in held:
                if math.isfinite(float(self.data.q[ix, j])):
                    nav = self.value(n, t)[0]
                    if nav*min(.10, self.coefficient(n, side)*float(self.data.q[ix, j])) < abs(int(b.quantity[j]))*self.marks[j]:
                        self.entry_proposal(n, j, side, ix, t, self.episodes[n][j].pair, 0.)
            if select and ix > self.cooldown[n] and not self.liquidating[n]:
                candidates = self.data.candidates[ix][lane.strategy]
                if lane.strategy == "R05":
                    for pair in sorted(set(c.pair for c in candidates)):
                        legs = [c for c in candidates if c.pair == pair]
                        if len(legs) != 2 or any(b.quantity[c.ticker] or c.ticker in b.pending for c in legs):
                            continue
                        before = set(b.pending)
                        accepted = [self.entry_proposal(n, c.ticker, c.side, ix, t, pair, c.strength) for c in legs]
                        if not all(accepted):
                            for j in set(b.pending)-before:
                                self.finish_order(n, j, "PAIR_ATOMIC_ADMISSION_REJECT")
                            self.bump(n, "PAIR_ATOMIC_REJECT")
                else:
                    for c in candidates:
                        if not b.quantity[c.ticker]:
                            self.entry_proposal(n, c.ticker, c.side, ix, t, -1, c.strength)
                        elif np.sign(b.quantity[c.ticker]) != c.side:
                            self.bump(n, "HELD_FLIP_IGNORED")
            elif select:
                self.bump(n, "BREAKER_PAUSED_SELECTION")
            for j, side in held:
                if j in b.pending or self.episodes[n][j].pending:
                    continue
                if math.isfinite(float(self.data.q[ix, j])):
                    nav = self.value(n, t)[0]
                    if nav*min(.10, self.coefficient(n, side)*float(self.data.q[ix, j])) > abs(int(b.quantity[j]))*self.marks[j] and ix > self.cooldown[n] and not self.liquidating[n]:
                        self.entry_proposal(n, j, side, ix, t, self.episodes[n][j].pair, 0.)

