"""Independent persistent books; inherited Decimal raw execution/action kernel.

Only orders already standing before a real raw-minute open may execute. Price
checks are hourly. Mandatory orders persist; the entry expiry never closes risk.
"""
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

from ..high_exposure_v1.book import Book as NativeBook, Ticket, D, ZERO, dec, YEAR_MICRO_MINUTES
from ..high_exposure_v1.engine import Engine as Native, utc, minute, midnight
from ..stage35.completion_v3.tapes import load_actions
from ..stage012.model_registry import SYMBOLS
from .common import SECTOR_PATH, peak_rss
from .data import Data, Candidate
from .rules import Episode, distance, roundtrip, whole_shares


class Book(NativeBook):
    @property
    def retail(self) -> bool:
        return True


@dataclass
class Lot:
    shares: D
    raw_basis: D
    at: int


@dataclass(frozen=True)
class Lane:
    strategy: str
    cadence: str
    method: str

    @property
    def name(self) -> str:
        return self.cadence + "-" + self.method


class Engine(Native):
    def __init__(self, data: Data, lanes: list[Lane], output: Path | None = None):
        # No parent initializer: original raw/forecast data are shared once.
        self.data = data
        self.market = data.market
        self.lanes = lanes
        self.N = len(lanes)
        self.Q = np.zeros((self.N, 20), np.int64)
        self.books = [Book(x.strategy, x.name) for x in lanes]
        for n, book in enumerate(self.books):
            book.quantity = self.Q[n]
        self.marks = data.warm_marks.copy()
        self.mark_at = data.warm_receipt.copy()
        self.volumes = data.warm_volume.copy()
        self.pending_borrow = np.zeros((self.N, 20), np.int64)
        self.last_time = int(data.warm_receipt.max())
        self.bin_index = np.zeros((self.N, 20), np.int8)
        self.bin_pnl = np.zeros((self.N, 3))  # compatibility only; never report bin NET
        self.cash_cache = np.full(self.N, 100000.)
        self.claim_cache = np.zeros(self.N)
        self.claim_liabilities = np.zeros(self.N)
        self.special_cache = np.zeros(self.N)
        self.actions = []
        for action in load_actions():
            if action.action_type not in ("CASH_DIVIDEND", "SPLIT"):
                continue
            date = action.ex_date or action.effective_date
            if date:
                self.actions.append((minute(midnight(date)), 0 if action.action_type == "SPLIT" else 1, "EX", action))
            if action.action_type == "CASH_DIVIDEND" and action.payable_date:
                self.actions.append((minute(midnight(action.payable_date)), 2, "PAY", action))
        self.actions.sort(key=lambda r: (r[0], r[1], r[3].event_id))
        self.action_cursor = 0
        self.special_pending = {}
        self.special_cursor = {}
        self.episodes: list[dict[int, Episode]] = [{} for _ in lanes]
        self.lots: list[dict[int, list[Lot]]] = [{} for _ in lanes]
        self.origin = np.full((self.N, 20), -1, np.int64)
        self.episode_starts = np.full((self.N, 20), -1, np.int64)
        self.aborting_pairs: set[tuple[int, int]] = set()
        self.sectors = json.loads(SECTOR_PATH.read_text())["publisher_sector_etfs"]
        self.sector_names = sorted(set(self.sectors[s] for s in SYMBOLS))
        self.sector_j = [np.asarray([j for j, s in enumerate(SYMBOLS) if self.sectors[s] == sector], dtype=np.int64) for sector in self.sector_names]
        self.sector_matrix = np.asarray([[float(self.sectors[s] == sector) for sector in self.sector_names] for s in SYMBOLS])
        self.current_sector = np.zeros((self.N, len(self.sector_names)))
        self.pending_accounts: set[int] = set()
        self.order_seed: dict[str, tuple[float, float, float, int]] = {}
        self.order_priority: dict[str, float] = {}
        self.order_digest = hashlib.sha256()
        self.counts: Counter = Counter()
        self.year_counts: Counter = Counter()
        self.samples: list[dict] = []
        self.sample_counts: Counter = Counter()
        self.order_sums = defaultdict(lambda: np.zeros(9))
        self.previous_stock = np.zeros((self.N, 20, 6))
        self.stock_year = defaultdict(lambda: np.zeros(6))
        self.episode_exits: dict[tuple[str, str, int, int, str], tuple[int, str]] = {}
        self.durations = defaultdict(list)
        self.audit_Q = np.zeros_like(self.Q)
        self.audit_cost = [[ZERO, ZERO, ZERO] for _ in lanes]
        self.audit_order_cost = [[ZERO, ZERO, ZERO] for _ in lanes]
        self.peak_eod = np.full(self.N, 100000.)
        self.cooldown = np.full(self.N, -1, np.int64)
        self.liquidating = np.zeros(self.N, bool)
        self.cover_until = np.full(20, -1, np.int64)
        self.statistics = np.zeros((self.N, 16))
        self.day_peaks = np.zeros((self.N, 6))
        self.days: list[dict] = []
        self.month_rows: list[dict] = []
        self.writer = None
        self.output = output
        self.current_ix = 0
        self.current_year = "2021"
        self.processed = 0
        self.max_residual = ZERO
        self.orders = []  # inherited special-event compatibility only
        self.failures: Counter = Counter()
        self.day_missing_minutes = 0
        self.runtime = 0.

    def bump(self, n: int, reason: str, number: int = 1) -> None:
        self.counts[n, reason] += number
        self.year_counts[n, self.current_year, reason] += number

    def sample(self, n: int, kind: str, **fields) -> None:
        key = (kind, self.current_year)
        if self.sample_counts[key] >= 20:
            return
        self.sample_counts[key] += 1
        self.samples.append({"account_id": self.books[n].account_id, "kind": kind, "date": self.data.dates[self.current_ix], **fields})

    def qmatrix(self) -> np.ndarray:
        return self.Q

    def advance(self, t: int) -> None:
        if self.last_time is not None and t > self.last_time:
            self.pending_borrow += np.maximum(-self.Q, 0) * np.rint(np.nan_to_num(self.marks) * 1e6).astype(np.int64) * (t-self.last_time)
        if self.last_time is not None and t < self.last_time:
            raise AssertionError("TIME_REVERSED")
        self.last_time = t

    def flush(self, n: int) -> None:
        if self.pending_borrow[n].any():
            self.books[n].accrue(self.pending_borrow[n])
            self.pending_borrow[n] = 0
        self.cash_cache[n] = float(self.books[n].cash)
        self.claim_cache[n] = float(self.books[n].claim_value())
        self.claim_liabilities[n] = sum(-float(v) for v, _, _ in self.books[n].claims.values() if v < 0)
        special = self.books[n].special_value(utc(self.last_time or 0))
        if special is None:
            self.special_cache[n] = np.nan
        else:
            self.special_cache[n] = float(special)

    def batch(self) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        values = self.Q * np.nan_to_num(self.marks)
        long = np.maximum(values, 0).sum(axis=1)
        short = np.maximum(-values, 0).sum(axis=1)
        cash = self.cash_cache - self.pending_borrow.sum(axis=1).astype(float) * .02 / float(YEAR_MICRO_MINUTES)
        nav = cash + self.claim_cache + self.special_cache + values.sum(axis=1)
        self.current_sector = abs(values) @ self.sector_matrix
        self.current_sector[:, self.sector_names.index(self.sectors["MRK"])] += abs(self.special_cache)
        return nav, long, short, cash, values

    def mark(self, close: np.ndarray, valid: np.ndarray, t: int, volume: np.ndarray) -> None:
        good = valid & np.isfinite(close) & (close > 0)
        self.marks[good] = close[good]
        self.mark_at[good] = t
        self.volumes[good] = volume[good]

    def ticket(self, n: int, j: int, delta: int, t: int, origin: int, kind: str,
               seed: tuple[float, float, float, int] | None = None, strength: float = 0.) -> None:
        b = self.books[n]
        if j in b.pending:
            old = b.pending[j]
            if old.kind in ("STOP", "HARD_RISK", "BREAKER", "PAIR_INTEGRITY_EXIT", "PAIR_ENTRY_FAILED"):
                return
            self.finish_order(n, j, "SUPERSEDED_BY_MANDATORY" if kind not in ("ENTRY", "RESIZE") else "SUPERSEDED")
        if not delta:
            return
        mandatory = kind not in ("ENTRY", "RESIZE")
        b.serial += 1
        order = Ticket(f"{b.account_id}:{b.serial}", j, t, 2**50 if mandatory else t+10,
                       delta, kind, origin, t+1, int(self.mark_at[j]), int(self.volumes[j]*.01))
        b.pending[j] = order
        self.order_priority[order.key] = strength
        if seed is not None:
            self.order_seed[order.key] = seed
        self.pending_accounts.add(n)
        self.bump(n, "SUBMITTED_" + kind)

    def finish_order(self, n: int, j: int, status: str) -> None:
        b = self.books[n]
        order = b.pending.pop(j)
        self.order_priority.pop(order.key, None)
        seed = self.order_seed.pop(order.key, None)
        for k, value in enumerate((order.paid, order.spread, order.impact)):
            self.audit_order_cost[n][k] += value
        row = {"account_id": b.account_id, "order": order.key, "ticker": j,
               "decision": order.decision, "origin": order.origin, "kind": order.kind,
               "status": status, "filled": order.cumulative, "remaining": order.remaining,
               "first_fill": order.first_fill, "last_fill": order.last_fill,
               "fee": str(order.paid), "spread": str(order.spread), "impact": str(order.impact)}
        self.order_digest.update(json.dumps(row, sort_keys=True).encode())
        self.bump(n, "ORDERS")
        self.bump(n, "ORDER_" + status)
        if not order.cumulative:
            self.bump(n, "ZERO_FILL")
        elif order.remaining:
            self.bump(n, "PARTIAL_ORDER")
        if order.portions > 1:
            self.bump(n, "MULTIPORTION_ORDER")
        if order.first_fill > order.decision + 1:
            self.bump(n, "LATE_FIRST_FILL")
        sums = self.order_sums[n, self.current_year]
        sums += [1, float(order.paid), float(order.spread), float(order.impact), float(order.raw_notional), order.cumulative, order.portions, int(bool(order.remaining)), int(order.cumulative == 0)]
        if status != "FILLED":
            self.sample(n, "ORDER_" + status, **{("order_kind" if k == "kind" else k): v for k, v in row.items() if k != "account_id"})
        if not b.pending:
            self.pending_accounts.discard(n)
        if b.strategy == "R05" and order.kind == "ENTRY" and order.remaining:
            self.pair_failed(n, j, self.last_time or order.decision, seed[3] if seed is not None else -1)

    def fee(self, order: Ticket, shares: int) -> float:
        total = max(D(1), dec(order.cumulative + abs(shares)) * D(".005")).quantize(D(".01"))
        return float(total-order.paid)

    def fits(self, n: int, j: int, amount: int, raw: float, fee: float, reserve_pending: bool = True) -> bool:
        b = self.books[n]
        nav, _, _, cash, special = self.value(n, self.last_time or 0)
        if not all(math.isfinite(v) for v in (nav, cash, special, raw)) or raw <= 0:
            return False
        old = int(b.quantity[j])
        external = float((dec(raw)*(1+D(".001")*(1 if amount > 0 else -1))).quantize(D(".01"), rounding="ROUND_UP" if amount > 0 else "ROUND_DOWN"))
        if old * amount < 0 and abs(amount) <= abs(old):
            return amount < 0 or cash-amount*external-fee >= -1e-7
        if nav <= 0:
            return False
        values = b.quantity * np.nan_to_num(self.marks)
        q = b.quantity.copy()
        q[j] += amount
        after = cash-amount*external-fee
        post_nav = nav+old*(raw-self.marks[j])-abs(amount)*abs(external-raw)-fee
        values[j] = q[j]*raw
        if reserve_pending:
            for k, order in b.pending.items():
                if k == j or order.remaining * b.quantity[k] < 0:
                    continue
                price = self.marks[k]
                if not math.isfinite(price) or price <= 0:
                    return False
                shares = order.remaining
                q[k] += shares
                values[k] = q[k]*price
                cost = self.fee(order, shares)
                after -= shares*price*(1+.001*np.sign(shares))+cost
                post_nav -= abs(shares)*price*.001+cost
        reserve = 1.5*(np.maximum(-values, 0).sum()+max(0., -special))
        liabilities = sum(-float(v) for v, _, _ in b.claims.values() if v < 0)
        long, short = np.maximum(values, 0).sum(), np.maximum(-values, 0).sum()
        sector = max(float(abs(values[js]).sum())+(abs(special) if "MRK" in [SYMBOLS[k] for k in js] else 0.) for js in self.sector_j)
        return bool(post_nav > 0 and long+short+abs(special) <= post_nav+1e-7
                    and long <= .85*post_nav+1e-7 and short <= .40*post_nav+1e-7
                    and abs(values).max() <= .10*post_nav+1e-7 and sector <= .30*post_nav+1e-7
                    and np.count_nonzero(q) <= 14 and (q > 0).sum() <= 10 and (q < 0).sum() <= 6
                    and after >= reserve+liabilities-1e-7)

    def feasible_quantity(self, n: int, j: int, delta: int, price: float) -> int:
        if not delta:
            return 0
        low, high = 0, abs(delta)
        while low < high:
            middle = (low+high+1)//2
            q = middle*(1 if delta > 0 else -1)
            fee = float(max(D(1), dec(abs(q))*D(".005")).quantize(D(".01")))
            if self.fits(n, j, q, price, fee):
                low = middle
            else:
                high = middle-1
        return low*(1 if delta > 0 else -1)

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
                    dist, _, fallback = distance(int(np.sign(amount)), atr, momentum, entry, entry, rank, self.lanes[n].method)
                    self.episodes[n][j] = Episode(int(np.sign(amount)), entry, entry, entry-dist if amount > 0 else entry+dist, dist, t, t, pair=pair)
                    self.origin[n, j] = order.origin
                    self.episode_starts[n, j] = t
                    self.bump(n, "NEW_EPISODES")
                    self.bump(n, "INITIAL_C_FALLBACK", int(fallback))
                if old and b.quantity[j] == 0:
                    ep = self.episodes[n].pop(j)
                    key = (b.strategy, self.lanes[n].cadence, j, int(self.origin[n, j]))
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

    def update_lots(self, n: int, j: int, old: int, amount: int, raw: D, t: int) -> None:
        lots = self.lots[n].setdefault(j, [])
        if old*amount < 0:
            remaining = dec(abs(old)-abs(amount))/dec(abs(old))
            for lot in lots:
                lot.shares *= remaining
            lots[:] = [lot for lot in lots if lot.shares]
        else:
            lots.append(Lot(dec(amount), raw, t))
        expected = dec(int(self.books[n].quantity[j]))
        if abs(sum((lot.shares for lot in lots), ZERO)-expected) > D("1e-7"):
            raise AssertionError("VIRTUAL_LOT_INVENTORY_PARITY")

    def pair_failed(self, n: int, j: int, t: int, pair: int | None = None) -> None:
        if self.books[n].strategy != "R05":
            return
        if pair is None:
            ep = self.episodes[n].get(j)
            pair = ep.pair if ep is not None else next((seed[3] for key, seed in self.order_seed.items() if key.startswith(self.books[n].account_id+":")), -1)
        if (n, pair) in self.aborting_pairs:
            return
        self.aborting_pairs.add((n, pair))
        for k, order in list(self.books[n].pending.items()):
            seed = self.order_seed.get(order.key)
            if order.kind == "ENTRY" and seed is not None and seed[3] == pair:
                self.finish_order(n, k, "PAIR_ENTRY_FAILED_CANCEL")
        for k, ep in list(self.episodes[n].items()):
            if ep.pair == pair and self.books[n].quantity[k]:
                ep.pending = True
                self.ticket(n, k, -int(self.books[n].quantity[k]), max(t, self.last_time or t), max(t, self.last_time or t), "PAIR_INTEGRITY_EXIT")
        self.aborting_pairs.discard((n, pair))

    def action_days(self, day, opened: int) -> None:
        splits = [(a, float(a.split_ratio_new_old)) for at, _, kind, a in self.actions[self.action_cursor:] if at <= opened and kind == "EX" and a.action_type == "SPLIT" and a.split_ratio_new_old is not None]
        for action, ratio in splits:
            j = SYMBOLS.index(action.symbol)
            for n, b in enumerate(self.books):
                if j in b.pending:
                    self.finish_order(n, j, "ACTION_CANCEL_REPLACE")
                if j in self.episodes[n]:
                    self.episodes[n][j].split(ratio)
                for lot in self.lots[n].get(j, []):
                    lot.shares *= dec(ratio)
                    lot.raw_basis /= dec(ratio)
                self.audit_Q[n, j] = int(dec(int(self.audit_Q[n, j]))*dec(ratio))
            self.volumes[j] *= ratio
        Native.action_days(self, day, opened)
        assert np.array_equal(self.audit_Q, self.Q)
        for n in range(self.N):
            self.flush(n)
            for j, ep in self.episodes[n].items():
                if ep.pending and j not in self.books[n].pending:
                    self.mandatory(n, j, opened, "STOP")

    def special_events(self, t: int, day) -> None:
        Native.special_events(self, t, day)
        for n, b in enumerate(self.books):
            self.cash_cache[n] = float(b.cash)
            self.claim_cache[n] = float(b.claim_value())
            self.claim_liabilities[n] = sum(-float(v) for v, _, _ in b.claims.values() if v < 0)
            value = b.special_value(utc(t))
            self.special_cache[n] = np.nan if value is None else float(value)

    def mandatory(self, n: int, j: int, t: int, kind: str) -> None:
        q = int(self.books[n].quantity[j])
        if q:
            if j in self.episodes[n]:
                self.episodes[n][j].pending = True
            self.ticket(n, j, -q, t, t, kind)
            ep = self.episodes[n].get(j)
            if ep is not None and ep.pair >= 0 and kind != "PAIR_INTEGRITY_EXIT":
                self.pair_failed(n, j, t, ep.pair)

    def hard_risk(self, t: int, state) -> None:
        nav, long, short, cash, values = state
        gross = long+short+abs(self.special_cache)
        sector = self.current_sector
        liabilities = self.claim_liabilities
        deficit = cash < 1.5*(short+np.maximum(0., -self.special_cache))+liabilities-1e-7
        bad = np.isfinite(nav) & ((nav <= 0) | (gross > nav+1e-7) | (long > .85*nav+1e-7) | (short > .40*nav+1e-7)
              | (abs(values) > .10*nav[:, None]+1e-7).any(axis=1) | (sector > .30*nav[:, None]+1e-7).any(axis=1) | deficit)
        for n in np.flatnonzero(bad):
            n = int(n)
            if t < self.books[n].locked_until:
                continue
            scale = min(1., nav[n]/gross[n] if gross[n] else 1., .85*nav[n]/long[n] if long[n] else 1., .40*nav[n]/short[n] if short[n] else 1.)
            if deficit[n] and long[n]+.5*short[n] > 0:
                scale = min(scale, (cash[n]+long[n]-short[n]-liabilities[n]-1.5*max(0., -self.special_cache[n]))/(long[n]+.5*short[n]))
            for j, q in enumerate(self.books[n].quantity):
                if not q:
                    continue
                s = self.sector_names.index(self.sectors[SYMBOLS[j]])
                local = min(scale, .30*nav[n]/sector[n, s] if sector[n, s] else 1.)
                value = max(0., min(abs(values[n, j])*max(0., local), .10*nav[n]))
                target = int(np.sign(q)*whole_shares(value, float(self.marks[j]))) if nav[n] > 0 else 0
                if abs(target) < abs(q):
                    self.ticket(n, j, target-int(q), t, t, "HARD_RISK")
                    self.bump(n, "HARD_CAP_REDUCTION")

    def check_stops(self, ix: int, slot: int, t: int) -> None:
        cache: dict[tuple[int, int], tuple[float, float]] = {}
        for n, lane in enumerate(self.lanes):
            if t < self.books[n].locked_until:
                continue
            for j, ep in list(self.episodes[n].items()):
                self.bump(n, "STOP_CHECKS")
                if ep.pending:
                    self.mandatory(n, j, t, "STOP")
                    continue
                first = max(ep.started, ep.last_check-2)
                key = (j, first)
                if key not in cache:
                    cache[key] = self.data.extrema(j, first, t, self.data.factors[ix, j])
                high, low = cache[key]
                favorable = high if ep.side > 0 else low
                m = float(np.clip(ep.side*self.data.momentum[ix, slot, j], -3, 3))
                atr = float(self.data.atr[ix, j])
                rank = float(self.data.rank[ix, slot, j])
                old = ep.stop
                if t-self.mark_at[j] > 5:
                    self.bump(n, "STALE_STOP_MARK")
                    m = math.nan
                stop, raw_changed, changed, fallback = ep.check(float(self.marks[j]), favorable, atr, m, rank, lane.method, t)
                assert ep.stop >= old if ep.side > 0 else ep.stop <= old
                self.bump(n, "STOP_LEVEL_UPDATES", int(changed))
                if lane.method == "C":
                    legal = math.isfinite(rank) and math.isfinite(m) and math.isfinite(atr)
                    self.bump(n, "C_LEGAL_RANK", int(legal))
                    self.bump(n, "C_RAW_DISTANCE_CHANGED", int(legal and abs(.15*rank*math.tanh(m)) > 1e-12))
                    self.bump(n, "C_B_FALLBACK", int(fallback))
                    self.bump(n, "C_AFTER_CLIP_DISTANCE_CHANGED", int(raw_changed))
                    if math.isfinite(m) and math.isfinite(atr) and atr > 0:
                        _, base, _ = distance(ep.side, atr, m, ep.entry, ep.watermark)
                        base_stop = max(old, ep.watermark-base) if ep.side > 0 else min(old, ep.watermark+base)
                        self.bump(n, "C_MINUS_B_LOCKED_LEVEL_CHANGED", int(abs(ep.stop-base_stop) > 1e-12))
                    if legal:
                        self.bump(n, "C_QUADRANT_" + ("POS" if rank >= 0 else "NEG") + "_" + ("POS" if m >= 0 else "NEG"))
                if stop:
                    self.sample(n, "STOP_TRIGGER", ticker=j, at=t, mark=float(self.marks[j]), old_stop=old, new_stop=ep.stop)
                    self.mandatory(n, j, t, "STOP")

    def entry_proposal(self, n: int, j: int, side: int, ix: int, t: int, pair: int, strength: float) -> bool:
        b = self.books[n]
        if j in b.pending or j in self.episodes[n] and self.episodes[n][j].pending:
            self.bump(n, "IN_FLIGHT_OR_EXIT_PENDING")
            return False
        old = int(b.quantity[j])
        if old and np.sign(old) != side:
            self.bump(n, "HELD_FLIP_IGNORED")
            return False
        q = float(self.data.q[ix, j])
        price = float(self.marks[j])
        if not math.isfinite(q) or not math.isfinite(price) or price <= 0 or t-self.mark_at[j] > 5:
            self.bump(n, "MISSING_Q_OR_FRESH_PRICE")
            return False
        nav = self.value(n, t)[0]
        target = nav*min(.10, .06*q)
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
                    if nav*min(.10, .06*float(self.data.q[ix, j])) < abs(int(b.quantity[j]))*self.marks[j]:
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
                    if nav*min(.10, .06*float(self.data.q[ix, j])) > abs(int(b.quantity[j]))*self.marks[j] and ix > self.cooldown[n] and not self.liquidating[n]:
                        self.entry_proposal(n, j, side, ix, t, self.episodes[n][j].pair, 0.)

    def exposure(self, t: int, state) -> None:
        nav, long, short, _, values = state
        good = np.isfinite(nav) & (nav > 0)
        safe = np.where(good, nav, 1.)
        gross = long+short+abs(self.special_cache)
        stale = ((t-self.mark_at > 5) & (self.Q != 0)).any(axis=1)
        covered = (abs(values)*(t < self.cover_until)).sum(axis=1)
        age_sum = np.where(self.Q != 0, t-self.episode_starts, 0).sum(axis=1)
        # Position age is sampled at hourly reviews separately; no full minute×book
        # persistence, and no minute-level virtual lot attribution is asserted.
        stats = np.column_stack([gross/safe, (long-short+self.special_cache)/safe, long/safe, short/safe,
                                 covered/safe, gross, gross > 0, good, stale, (self.Q > 0).sum(axis=1),
                                 (self.Q < 0).sum(axis=1), age_sum, (self.Q != 0).sum(axis=1),
                                 gross > safe+1e-7, (abs(values) > .10*safe[:, None]+1e-7).any(axis=1), np.ones(self.N)])
        self.statistics += np.where(good[:, None], stats, 0.)
        self.statistics[:, 15] += ~good  # retain every calendar minute in coverage denominator
        sector = self.current_sector.max(axis=1)
        peaks = np.column_stack([gross/safe, abs(values).max(axis=1)/safe, sector/safe, long/safe, short/safe, abs((long-short+self.special_cache)/safe)])
        self.day_peaks = np.maximum(self.day_peaks, np.where(good[:, None], peaks, 0.))

    def save_day(self, ix: int, t: int) -> None:
        for n, b in enumerate(self.books):
            self.flush(n)
            snap = b.snapshot(self.marks, utc(t))
            if snap["status"] != "OBSERVED" or abs(snap["residual"]) > D("1e-7"):
                raise AssertionError("DAILY_FINANCIAL_BRIDGE_HOLD: " + b.account_id)
            self.max_residual = max(self.max_residual, abs(snap["residual"]))
            row = {"account_id": b.account_id, "algorithm_id": b.strategy, "lane": self.lanes[n].name,
                   "date": self.data.dates[ix], **{k: str(v) if isinstance(v, D) else v for k, v in snap.items()}}
            names = ["gross_fraction_minutes", "net_fraction_minutes", "long_fraction_minutes", "short_fraction_minutes",
                     "forecast_context_gross_fraction_minutes", "gross_dollar_minutes", "invested_minutes", "measurable_minutes",
                     "stale_minutes", "long_names_minutes", "short_names_minutes", "age_wall_minutes_sum", "held_name_minutes",
                     "gross_cap_breach_minutes", "name_cap_breach_minutes", "scheduled_minutes"]
            row.update(dict(zip(names, map(float, self.statistics[n]))))
            row.update(dict(zip(["peak_gross", "peak_name", "peak_sector", "peak_long", "peak_short", "peak_abs_net"], map(float, self.day_peaks[n]))))
            for side in ("LONG", "SHORT"):
                realized = b.long_realized if side == "LONG" else b.short_realized
                price = sum(realized, ZERO)+sum((dec(int(q))*(dec(self.marks[j])-b.basis[j]) for j, q in enumerate(b.quantity) if (q > 0 if side == "LONG" else q < 0)), ZERO)
                action = b.side_actions[side]+(b.special_cash_gross+(b.special_value(utc(t)) or ZERO) if b.special_side == side else ZERO)
                row[side+"_price"] = str(price)
                row[side+"_actions"] = str(action)
                row[side+"_cost"] = str(b.side_costs[side])
            matrix = np.zeros((20, 6))
            special = float(b.special_value(utc(t)) or 0)+float(b.special_cash_gross)
            for j, q in enumerate(b.quantity):
                price = b.realized[j]+(dec(int(q))*(dec(self.marks[j])-b.basis[j]) if q else ZERO)
                matrix[j] = [float(price), float(b.actions[j])+(special if j == 6 else 0), float(b.commissions[j]), float(b.spreads[j]), float(b.impacts[j]), float(b.borrows[j])]
                self.stock_year[n, self.current_year, j] += matrix[j]-self.previous_stock[n, j]
            self.previous_stock[n] = matrix
            self.days.append(row) if self.output is None else self.month_rows.append(row)
            nav = float(snap["nav"])
            if nav <= .75*self.peak_eod[n] and ix > self.cooldown[n] and (b.quantity.any() or b.pending):
                self.liquidating[n] = True
                self.cooldown[n] = ix+5
                self.bump(n, "EOD_BREAKER")
                for j in list(b.pending):
                    if b.pending[j].kind in ("ENTRY", "RESIZE"):
                        self.finish_order(n, j, "BREAKER_CANCEL")
                for j in list(self.episodes[n]):
                    self.mandatory(n, j, t, "BREAKER")
            self.peak_eod[n] = max(self.peak_eod[n], nav)
            if not b.quantity.any() and not b.pending:
                self.liquidating[n] = False
        if self.output is not None and (ix == 1004 or ix+1 == len(self.data.dates) or self.data.dates[ix+1][:7] != self.data.dates[ix][:7]):
            table = pa.Table.from_pylist(self.month_rows)
            if self.writer is None:
                self.writer = pq.ParquetWriter(self.output, table.schema, compression="zstd")
            self.writer.write_table(table)
            self.month_rows.clear()

    def state_bytes(self) -> bytes:
        fields = ("Q", "books", "marks", "mark_at", "volumes", "pending_borrow", "last_time", "cash_cache", "claim_cache", "claim_liabilities", "special_cache",
                  "episodes", "lots", "origin", "episode_starts", "pending_accounts", "order_seed", "order_priority", "action_cursor", "special_pending", "special_cursor",
                  "peak_eod", "cooldown", "liquidating", "cover_until", "audit_Q", "audit_cost", "audit_order_cost", "previous_stock", "processed")
        return pickle.dumps({k: copy.deepcopy(getattr(self, k)) for k in fields}, protocol=5)

    def restore(self, payload: bytes, expected_sha: str) -> None:
        if hashlib.sha256(payload).hexdigest() != expected_sha:
            raise ValueError("RESTART_IDENTITY_HOLD")
        state = pickle.loads(payload)  # only own hash-verified in-process fixture, never external/untrusted input
        for key, value in state.items():
            setattr(self, key, value)
        for n, b in enumerate(self.books):
            b.quantity = self.Q[n]

    def run_days(self, indices: list[int], restart_check: bool = False) -> dict:
        started = time.perf_counter()
        for ix in indices:
            self.current_ix = ix
            self.current_year = self.data.dates[ix][:4]
            day = self.data.day(ix)
            opened, end = int(day.starts[0]), int(day.starts[-1])+1
            self.statistics[:] = 0
            self.day_peaks[:] = 0
            self.action_days(day, opened)
            for t in range(opened, end+3):
                self.advance(t)
                observed = t-opened-3
                if 0 <= observed < len(day.starts):
                    self.mark(day.closes[observed], day.valid[observed], t, day.volumes[observed])
                if day.date in ("2021-06-03", "2021-06-04"):
                    self.special_events(t, day)
                self.execute(day, t, ix)
                state = self.batch()
                if t < end:
                    self.hard_risk(t, state)
                offset = t-opened
                if offset >= 5 and (offset-5) % 60 == 0 and t < end:
                    slot = (offset-5)//60
                    origin = opened+slot*60
                    q, _ = self.data.forecasts(origin, t)
                    self.cover_until[np.isfinite(q)] = self.data.cover_end[ix, slot]
                    self.check_stops(ix, slot, t)
                    if slot == 1:
                        self.review(ix, t)
                if opened <= t < end:
                    self.exposure(t, state)
            for n in self.pending_accounts.copy():
                for order in self.books[n].pending.values():
                    order.volume_cap = 0  # no accidental fresh opening volume
            self.save_day(ix, end+2)
            self.processed += 1
            if restart_check and self.processed == 10:
                payload = self.state_bytes()
                self.restore(payload, hashlib.sha256(payload).hexdigest())
                assert self.state_bytes() == payload, "RESTART_EXACT_STATE_PARITY"
            if self.processed % 100 == 0:
                print("RUN", self.N, self.processed, day.date, "seconds", round(time.perf_counter()-started, 2), "RSS", peak_rss(), flush=True)
                if peak_rss() >= 2*2**30:
                    raise RuntimeError("RESOURCE_HOLD_RSS")
        if self.writer is not None:
            self.writer.close()
        assert np.array_equal(self.audit_Q, self.Q)
        for n, b in enumerate(self.books):
            for k, field in enumerate(("commissions", "spreads", "impacts")):
                # OGN special settlement uses inherited cash/action code; its
                # cost remains in the same total bridge, audited separately.
                expected = self.audit_cost[n][k]
                ordinary = self.audit_order_cost[n][k] + sum((getattr(o, ("paid", "spread", "impact")[k]) for o in b.pending.values()), ZERO)
                assert abs(expected-ordinary) < D("1e-7"), "ORDINARY_ORDER_COMPONENT_PARITY"
        self.runtime = time.perf_counter()-started
        return {"status": "COMPLETE", "accounts": self.N, "sessions": len(indices), "seconds": self.runtime,
                "max_financial_residual_USD": str(self.max_residual), "order_digest": self.order_digest.hexdigest(),
                "orders": sum(v for (n, name), v in self.counts.items() if name == "ORDERS"), "peak_RSS_bytes": peak_rss()}
