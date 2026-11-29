"""Synthetic adversarial v0.2 fixtures, never historical strategy results."""
from __future__ import annotations
from pathlib import Path
from datetime import timedelta, date
from types import SimpleNamespace
import hashlib
import math
import numpy as np
import pandas as pd
import pytest

from lstm_data.trading.track2.hybrid_screen_v02.rules import (
    Episode, cadence_flags, continuous_candidates, distance, historical_atr,
    hourly_momentum, rho_rank, roundtrip, whole_shares,
)
from lstm_data.trading.track2.hybrid_screen_v02.data import Data, Candidate
from lstm_data.trading.track2.hybrid_screen_v02.engine import Engine, Lane, Book, Lot
from lstm_data.trading.track2.high_exposure_v1.book import Ticket, D, ZERO
from lstm_data.trading.track2.high_exposure_v1.book import Book as NativeBook
from lstm_data.trading.track2.rapid_v1.sources import RawDay, RawMarket
from lstm_data.trading.track2.stage012.calendar_schedule import MarketClock
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from lstm_data.trading.track2.hybrid_screen_v02.fixtures import is_2024_dividend


class Synthetic(Data):
    """Explicitly synthetic prices; calendar metadata only, no raw source read."""
    def __init__(self):
        self.market = RawMarket.__new__(RawMarket)
        self.market.clock = MarketClock("2020-01-01", "2025-01-10")
        cal = self.market.clock.calendar.loc["2021-01-04":"2021-02-05"]
        self.dates = [str(s)[:10] for s in cal.index]
        self.opens = np.asarray([int(x.timestamp()//60) for x in cal["open"]])
        self.ends = np.asarray([int(x.timestamp()//60) for x in cal["close"]])
        self.atr = np.ones((len(cal), 20))
        self.momentum = np.zeros((len(cal), 7, 20))
        self.q = np.ones((len(cal), 20))
        self.rank = np.zeros((len(cal), 7, 20))
        self.cover_end = np.tile(self.ends[:, None], (1, 7))
        self.factors = np.ones((len(cal), 20))
        self.warm_marks = np.full(20, 100.)
        self.warm_receipt = np.full(20, self.opens[0]-60, np.int64)
        self.warm_volume = np.full(20, 10000.)
        self.candidates = [{"BN-M02": [Candidate(0, 1, 1.)], "R05": [Candidate(11, 1, 1., 0), Candidate(5, -1, 1., 0)]} for _ in cal.index]
        self.counts = [{"BN-M02": (20, 10, 1), "R05": (20, 2, 2)} for _ in cal.index]
        self.cadence = np.ones((len(cal), 3), bool)

    def forecasts(self, origin: int, decision: int) -> tuple[np.ndarray, np.ndarray]:
        return np.ones(20), np.zeros(20)

    def day(self, ix: int) -> RawDay:
        slots = np.arange(self.opens[ix], self.ends[ix])
        price = np.full((len(slots), 20), 100.)
        volume = np.full_like(price, 10000.)
        return RawDay(self.dates[ix], slots, price.copy(), price.copy(), volume, np.ones_like(price, bool), pd.DataFrame(), "SYNTHETIC_ONLY", {}, price.copy(), price.copy())

    def extrema(self, j: int, first: int, last_received: int, factor: float) -> tuple[float, float]:
        return 100., 100.


@pytest.fixture
def data() -> Synthetic:
    return Synthetic()


def engine(data: Synthetic, policy: str = "BN-M02", method: str = "B") -> Engine:
    e = Engine(data, [Lane(policy, "F4", method)])
    e.actions = []  # fixture is synthetic, not a reconstruction of historical actions
    return e


def test_exact_selection_cadences_year_roll_and_weekend() -> None:
    assert cadence_flags("2021-01-04", 0, None) == (True, True, True)
    assert cadence_flags("2021-01-05", 1, "2021-01-04") == (False, False, False)
    assert cadence_flags("2021-01-11", 5, "2021-01-08") == (False, True, False)
    assert cadence_flags("2021-01-19", 10, "2021-01-15") == (False, True, True)
    assert cadence_flags("2022-01-03", 252, "2021-12-31")[1]


@pytest.mark.parametrize("side", [1, -1])
@pytest.mark.parametrize("rank", [-1., 0., 1.])
@pytest.mark.parametrize("momentum", [-3., 0., 3.])
def test_C_exact_fixed_interaction(side: int, rank: float, momentum: float) -> None:
    c, b, fallback = distance(side, 3., momentum, 100., 100., rank, "C")
    factor = 1+.15*rank*math.tanh(momentum)
    assert c == pytest.approx(b*factor)
    assert .85 <= factor <= 1.15
    assert not fallback


def test_C_negative_rank_adverse_M_widens_as_registered() -> None:
    c, b, _ = distance(1, 3., -2., 100., 100., -1., "C")
    assert c > b


def test_rank_ties_minimum_and_missing_peer_fallback() -> None:
    assert np.array_equal(rho_rank(np.ones(20), np.ones(20), np.ones(20, bool)), np.zeros(20))
    assert np.isnan(rho_rank(np.ones(20), np.ones(20), np.arange(20) < 9)).all()
    c, b, fallback = distance(1, 3., 1., 100., 100., np.nan, "C")
    assert fallback and c == b


@pytest.mark.parametrize("side", [1, -1])
def test_stop_monotonic_no_retrospective_interval_touch(side: int) -> None:
    ep = Episode(side, 100., 100., 95. if side > 0 else 105., 5., 0, 0)
    old = ep.stop
    # Current mark is safe: an unreviewed adverse touch is not an execution.
    hit, _, _, _ = ep.check(100., 110. if side > 0 else 90., 2., 1., 0., "B", 60)
    assert ep.stop >= old if side > 0 else ep.stop <= old
    if hit:
        assert ep.pending  # prospective new-level trigger, not earlier fill
    protected = ep.stop
    ep.check(120. if side > 0 else 80., 120. if side > 0 else 80., 50., 3., 0., "B", 120)
    assert ep.stop >= protected if side > 0 else ep.stop <= protected


def test_missing_M_checks_existing_stop_without_inventing_update() -> None:
    ep = Episode(1, 100., 100., 95., 5., 0, 0)
    hit, _, _, _ = ep.check(94., 110., np.nan, np.nan, np.nan, "C", 60)
    assert hit and ep.stop == 95.


def test_split_preserves_economic_stop_equivalence() -> None:
    ep = Episode(1, 100., 120., 110., 10., 0, 0)
    ep.split(4.)
    assert (ep.entry, ep.watermark, ep.stop, ep.distance) == (25., 30., 27.5, 2.5)


def history_row(full: bool = True, missing: bool = False) -> dict:
    high = np.full(20, 103.)
    if missing:
        high[0] = np.nan
    return {"full": full, "high": high, "low": np.full(20, 99.), "previous_close": np.full(20, 100.)}


def test_ATR_exact_14_full_sessions_no_missing_window_expansion() -> None:
    history = [history_row() for _ in range(14)]
    assert np.array_equal(historical_atr(history, np.ones(20)), np.full(20, 4.))
    history.append(history_row(False))
    assert np.array_equal(historical_atr(history, np.ones(20)), np.full(20, 4.))
    history.append(history_row(missing=True))
    assert np.isnan(historical_atr(history, np.ones(20))[0])
    assert np.isnan(historical_atr(history[:13], np.ones(20))).all()


def test_hourly_history_uses_positions_not_last_valid_compression() -> None:
    hours = [np.full(20, 100.+k) for k in range(25)]
    valid = hourly_momentum(hours, np.ones(20), np.full(20, 100.), np.ones(20))
    assert np.isfinite(valid).all()
    hours[-7][0] = np.nan
    assert np.isnan(hourly_momentum(hours, np.ones(20), np.full(20, 100.), np.ones(20))[0])
    assert np.isnan(hourly_momentum(hours[:24], np.ones(20), np.full(20, 100.), np.ones(20))).all()


def test_continuous_overlay_not_binary_event_MAD() -> None:
    candidates, _, _ = continuous_candidates(np.ones(20), SYMBOLS)
    assert not candidates
    candidates, n, native = continuous_candidates(np.arange(20, dtype=float), SYMBOLS)
    assert n == 20 and native == 10 and candidates
    assert all(side in (-1, 1) for _, side, _ in candidates)


def test_whole_share_and_strict_cost_screen() -> None:
    assert whole_shares(2000., 333.) == 6
    assert whole_shares(2000., 0.) == 0
    assert roundtrip(2000., 20, False) == pytest.approx(.003)
    assert roundtrip(6000., 2000, False) > .0035


def test_cumulative_retail_minimum_partial_fills() -> None:
    b = Book("fixture", "B")
    o = Ticket("x", 0, 0, 10, 100, "ENTRY", 0, 1, -1, 100)
    b.trade(o, 20, D("100"), 1, 0)
    b.trade(o, 30, D("100"), 5, 0)
    assert o.paid == D(1)
    assert b.quantity[0] == 50
    assert abs(b.snapshot(np.full(20, 100.), pd.Timestamp("2021-01-04", tz="UTC"))["residual"]) < D("1e-7")


def test_real_standing_order_time_previous_volume_and_expiry(data: Synthetic) -> None:
    e = engine(data)
    day = data.day(0)
    t = int(day.starts[0])+65
    e.advance(t)
    e.mark_at[:] = t
    e.volumes[:] = 1000
    e.ticket(0, 0, 50, t, t-5, "ENTRY", (1., 0., 0., -1))
    e.execute(day, t, 0)
    assert e.Q[0, 0] == 0
    e.execute(day, t+1, 0)
    assert e.Q[0, 0] == 10  # current/future minute volume cannot enlarge old capacity
    entry = e.episodes[0][0].entry
    e.execute(day, t+11, 0)
    assert not e.books[0].pending and e.Q[0, 0] == 10
    assert e.episodes[0][0].entry == entry  # expired entry != fictitious exit


def test_mandatory_small_order_not_blocked_by_cost_ticket_floor(data: Synthetic) -> None:
    e = engine(data)
    day = data.day(0)
    t = int(day.starts[0])+65
    e.advance(t)
    e.ticket(0, 0, 1, t, t-5, "ENTRY", (1., 0., 0., -1))
    e.execute(day, t+1, 0)
    assert e.Q[0, 0] == 1
    e.mandatory(0, 0, t+4, "STOP")
    assert e.books[0].pending[0].expiry > t+100000
    e.execute(day, t+20, 0)
    assert e.Q[0, 0] == 0


def test_same_side_add_reduce_keeps_episode_entry_and_lot_basis(data: Synthetic) -> None:
    e = engine(data)
    day = data.day(0)
    t = int(day.starts[0])+65
    e.advance(t)
    e.ticket(0, 0, 20, t, t-5, "ENTRY", (1., 0., 0., -1))
    e.execute(day, t+1, 0)
    original = e.episodes[0][0]
    e.ticket(0, 0, 5, t+4, t-5, "RESIZE", (1., 0., 0., -1))
    e.execute(day, t+5, 0)
    assert e.episodes[0][0] is original and len(e.lots[0][0]) == 2
    e.ticket(0, 0, -7, t+8, t-5, "RESIZE", (1., 0., 0., -1))
    e.execute(day, t+9, 0)
    assert e.episodes[0][0] is original and e.Q[0, 0] == 18
    assert abs(sum((lot.shares for lot in e.lots[0][0]), ZERO)-D(18)) < D("1e-7")


def test_pair_atomic_admission_with_missing_one_forecast(data: Synthetic) -> None:
    e = engine(data, "R05")
    t = int(data.opens[0])+65
    e.advance(t)
    e.mark_at[:] = t
    data.q[0, 5] = np.nan
    e.review(0, t)
    assert not e.books[0].pending and not e.Q.any()


def test_no_spendable_short_sale_proceeds_or_sector_overfill(data: Synthetic) -> None:
    e = engine(data)
    # A proposed full-NAV short is prohibited despite its positive cash proceeds.
    assert not e.fits(0, 0, -1000, 100., 5.)
    e.books[0].cash = D(100)
    e.cash_cache[0] = 100.
    assert not e.fits(0, 0, -50, 100., 1.)


@pytest.mark.parametrize("side", [1, -1])
def test_signed_dividend_settles_once_and_split_creates_no_wealth(side: int) -> None:
    b = Book("fixture", "B")
    o = Ticket("x", 0, 0, 10, 10*side, "ENTRY", 0, 1, -1, 100)
    b.trade(o, 10*side, D(100), 1, 0)
    prior = b.cash+D(int(b.quantity[0]))*D(100)
    b.split(0, D(4))
    assert b.cash+D(int(b.quantity[0]))*D(25) == prior
    b.dividend("div", 0, D(1), 5)
    assert b.claim_value() == D(40*side)
    b.pay("div")
    cash = b.cash
    b.pay("div")
    assert b.cash == cash


def test_resume_continuity_overnight_and_no_forced_age_exit(data: Synthetic) -> None:
    e = engine(data)
    receipt = e.run_days(list(range(20)), restart_check=True)
    assert receipt["sessions"] == 20 and e.Q[0, 0] > 0
    assert len(e.episodes[0]) == 1
    assert e.counts[0, "NEW_EPISODES"] == 1
    payload = e.state_bytes()
    with pytest.raises(ValueError, match="RESTART_IDENTITY"):
        e.restore(payload, hashlib.sha256(b"wrong").hexdigest())


def test_EOD_drawdown_breaker_prospective_five_sessions(data: Synthetic) -> None:
    e = engine(data)
    b = e.books[0]
    o = Ticket("adversarial_old_inventory", 0, 0, 10, 800, "ENTRY", 0, 1, -1, 1000)
    b.trade(o, 800, D(100), int(data.opens[0]), 0)
    e.Q[0, 0] = e.audit_Q[0, 0] = 800
    e.episodes[0][0] = Episode(1, 100., 100., 95., 5., int(data.opens[0]), int(data.opens[0]))
    e.marks[0] = 60.
    e.cash_cache[0] = float(b.cash)
    t = int(data.ends[0])+2
    e.advance(t)
    e.save_day(0, t)
    assert e.cooldown[0] == 5 and e.liquidating[0]
    assert b.quantity[0] == 800  # no invented EOD execution
    assert b.pending[0].decision == t and b.pending[0].earliest > t


def test_calendar_DST_and_halfday_checks_metadata_only(data: Synthetic) -> None:
    clock = data.market.clock
    for day, hour in (("2021-03-12", 14), ("2021-03-15", 13)):
        opened = pd.Timestamp(str(clock.calendar.loc[day, "open"]))
        assert isinstance(opened, pd.Timestamp)
        assert opened.hour == hour
    row = clock.calendar.loc["2024-11-29"]
    length = int((row["close"]-row["open"]).total_seconds()//60)
    assert length == 210 and [k for k in range(7) if 5+k*60 < length] == [0, 1, 2, 3]


@pytest.mark.parametrize("side", [1, -1])
def test_OGN_financial_parity_ignores_expected_cohort_name_difference(data: Synthetic, side: int) -> None:
    at = pd.Timestamp("2021-06-03T13:33:00Z").to_pydatetime()
    a, b = Book("HYBRID_COMPONENT", "B"), NativeBook("LONG-HORIZON-CROSS", "EQUAL")
    for book in (a, b):
        order = Ticket("synthetic", 6, 0, 10, 23*side, "ENTRY", 0, 1, -1, 100)
        book.trade(order, 23*side, D(77), 1, 0)
        book.distribute(data.market.clock)
        known, cap, _ = book.special_tick({"o": 35, "c": 35.1, "v": 100000}, 0, at, None, None, at)
        book.special_tick({"o": 35.2, "c": 35.3, "v": 100000}, 4, at+timedelta(minutes=4), known, cap, at)
        assert book.special is not None
        book.special_payment(book.special.pay_at)
    assert a.special != b.special  # intentional different account/cohort identifiers
    assert a.cash == b.cash
    assert a.special is not None and b.special is not None
    assert a.snapshot(np.full(20, 77.), a.special.pay_at) == b.snapshot(np.full(20, 77.), b.special.pay_at)


def test_canonical_action_date_objects_are_not_string_methods() -> None:
    action = SimpleNamespace(action_type="CASH_DIVIDEND", ex_date=date(2024, 3, 1), payable_date=date(2024, 3, 10), amount=D(".5"))
    assert is_2024_dividend(action)
    action.ex_date = date(2023, 3, 1)
    assert not is_2024_dividend(action)
