"""Bounded real-source technical witnesses, never economic parameter selection."""
from __future__ import annotations
from datetime import timedelta
import math
import numpy as np

from ..high_exposure_v1.book import Book as OriginalBook, Ticket, D, ZERO, dec
from ..high_exposure_v1.engine import utc
from ..stage012.model_registry import SYMBOLS
from .data import Data
from .engine import Book, Engine, Lane
from .rules import hourly_momentum


def price(data: Data, ix: int, offset: int, j: int) -> float:
    day = data.day(ix)
    if not day.valid[offset, j]:
        raise ValueError("FIXTURE_SOURCE_BAR_MISSING")
    return float(day.opens[offset, j])


def is_2024_dividend(action) -> bool:
    """The canonical action loader parses dates; preserve its terms unchanged."""
    return bool(action.action_type == "CASH_DIVIDEND" and action.ex_date and str(action.ex_date).startswith("2024") and action.payable_date and action.amount is not None)


def verify(data: Data) -> dict:
    checks: list[dict] = []
    # Independent prior-full-session true ranges, including actual missingness.
    ix = data.dates.index("2022-03-14")
    full = [k for k in range(ix) if data.lengths[k] == 390][-14:]
    rows = []
    for k in full:
        day, prior = data.day(k), data.day(k-1)
        good = day.valid.all(axis=0) & prior.valid[-1]
        high = day.highs.max(axis=0)*data.factors[k]
        low = day.lows.min(axis=0)*data.factors[k]
        close = prior.closes[-1]*data.factors[k-1]
        rows.append(np.where(good, np.maximum.reduce([high-low, abs(high-close), abs(low-close)]), np.nan))
    expected = np.mean(np.asarray(rows), axis=0)/data.factors[ix]
    assert np.allclose(expected, data.atr[ix], rtol=0, atol=1e-11, equal_nan=True)
    checks.append({"check": "REAL_PRIOR14_FULL_SESSION_ATR", "date": data.dates[ix], "full_sessions": [data.dates[k] for k in full], "finite_names": int(np.isfinite(expected).sum()), "status": "PASS"})
    hours = []
    for k in range(ix-6, ix):
        day = data.day(k)
        for end in range(60, len(day.starts)+1, 60):
            good = day.valid[end-60:end].all(axis=0)
            hours.append(np.where(good, day.closes[end-1]*data.factors[k], np.nan))
    prior_close = data.day(ix-1).closes[-1]*data.factors[ix-1]
    expected_m = hourly_momentum(hours, data.atr[ix], prior_close, data.factors[ix])
    assert np.allclose(expected_m, data.momentum[ix, 0], rtol=0, atol=1e-11, equal_nan=True)
    checks.append({"check": "REAL_0935_PREVIOUS_FULL_HOUR_DST", "date": data.dates[ix], "partial_opening_hour_used": False, "status": "PASS"})
    for date in ("2021-03-12", "2021-03-15", "2024-11-29", "2024-12-24"):
        k = data.dates.index(date)
        assert data.ends[k] > data.opens[k]+65
        q, _ = data.forecasts(int(data.opens[k])+60, int(data.opens[k])+65)
        original = data.risk.values(int(data.opens[k])+60, int(data.opens[k])+65)[:, 3]
        assert np.allclose(q, original, rtol=0, atol=1e-14, equal_nan=True)
        checks.append({"check": "EXACT_SOURCE_Q_DST_HALFDAY", "date": date, "original_ready_names": int(np.isfinite(q).sum()), "RTH_minutes": int(data.lengths[k]), "status": "PASS"})
    # Actual2022split plus distinct raw lot bases and side liability; both book
    # classes use the same original cost/action arithmetic, not adjusted fills.
    k = data.dates.index("2022-06-06")
    j = SYMBOLS.index("AMZN")
    raw = price(data, k-1, 66, j)
    for side in (1, -1):
        b = Book("HYBRID_COMPONENT_ONLY", "B")
        old = OriginalBook("LONG-HORIZON-CROSS", "EQUAL")
        for book in (b, old):
            order = Ticket("source-AMZN", j, int(data.opens[k-1])+65, int(data.opens[k-1])+75, side*2, "ENTRY", int(data.opens[k-1])+60, int(data.opens[k-1])+66, int(data.opens[k-1])+65, 100)
            book.trade(order, side*2, dec(raw), int(data.opens[k-1])+66, k-1)
            book.split(j, D(20))
        assert b.cash == old.cash and np.array_equal(b.quantity, old.quantity) and b.basis == old.basis
        marks = np.full(20, 100.)
        marks[j] = price(data, k, 66, j)
        assert b.snapshot(marks, utc(int(data.opens[k])+69)) == old.snapshot(marks, utc(int(data.opens[k])+69))
        checks.append({"check": "ACTUAL_AMZN_SPLIT_NATIVE_FINANCE_PARITY", "date": data.dates[k], "side": side, "source_entry": int(data.opens[k-1])+66, "source_raw_open": raw, "ratio": 20, "status": "PASS"})
    # Signed MRK/OGN original conditional contract, actual saved quote bars and
    # receipt chronology.23shares ensures a genuine fractional entitlement test.
    k = data.dates.index("2021-06-02")
    j = SYMBOLS.index("MRK")
    raw = price(data, k, 66, j)
    quotes = sorted(data.market.ogn.items())
    assert len(quotes) >= 5
    first_t, first_bar = quotes[0]
    second_t, second_bar = next((t, bar) for t, bar in quotes if t > first_t+3)
    for side in (1, -1):
        b = Book("HYBRID_ACTION_COMPONENT_ONLY", "B")
        original = OriginalBook("LONG-HORIZON-CROSS", "EQUAL")
        for book in (b, original):
            order = Ticket("MRK-fixed-source", j, int(data.opens[k])+65, int(data.opens[k])+75, side*23, "ENTRY", int(data.opens[k])+60, int(data.opens[k])+66, int(data.opens[k])+65, 100)
            book.trade(order, side*23, dec(raw), int(data.opens[k])+66, k)
            book.distribute(data.market.clock)
            assert book.special is not None and book.special.physical_fraction == D(".3")*side
            known, cap, _ = book.special_tick(first_bar, first_t, utc(first_t+3), None, None, utc(first_t+3))
            book.special_tick(second_bar, second_t, utc(second_t+3), known, cap, utc(first_t+3))
            assert book.special is not None and book.special.whole_settled
            book.special_payment(book.special.pay_at)
        assert b.cash == original.cash, "OGN_NATIVE_CASH_PARITY"
        assert b.special is not None and original.special is not None
        assert b.special.physical_whole == original.special.physical_whole
        assert b.special.physical_fraction == original.special.physical_fraction
        assert sum((v for _, v in b.special.fee_allocations), ZERO) == sum((v for _, v in original.special.fee_allocations), ZERO)
        assert sum((v for _, v in b.special.cost_allocations), ZERO) == sum((v for _, v in original.special.cost_allocations), ZERO)
        marks = np.full(20, 100.)
        marks[j] = price(data, k+1, 66, j)
        assert b.special is not None
        assert b.snapshot(marks, b.special.pay_at) == original.snapshot(marks, original.special.pay_at), "OGN_COMPLETE_FINANCIAL_SNAPSHOT_PARITY"
        checks.append({"check": "ACTUAL_MRK_OGN_SIGNED_RAW_QUOTES_PARITY", "side": side, "first_source_bar": first_t, "first_receipt": first_t+3, "later_execution_bar": second_t, "fraction": ".3", "status": "PASS", "scope": "cash/action/settlement component, not a new strategy/stop source admission"})
    # A source-backed failed/partial opening, with real volume prior to the order.
    found = None
    for k in range(20):
        day = data.day(k)
        for offset in range(65, min(150, len(day.starts)-12)):
            for j in range(20):
                cap = int(day.volumes[offset-3, j]*.01) if day.valid[offset-3, j] else 0
                if not day.valid[offset+1, j] or cap < 1:
                    continue
                p = float(day.opens[offset+1, j])
                if (cap+1)*p < 8000 and (cap+1)*p > 2000 and np.isfinite(data.atr[k, j]) and np.isfinite(data.momentum[k, 1, j]):
                    found = (k, offset, j, cap)
                    break
            if found:
                break
        if found:
            break
    if found is None:
        raise AssertionError("REQUIRED_REAL_PARTIAL_FIXTURE_NOT_FOUND")
    k, offset, j, cap = found
    day = data.day(k)
    e = Engine(data, [Lane("BN-M02", "F4", "B")])
    e.current_ix = k
    e.current_year = day.date[:4]
    decision = int(day.starts[0])+offset
    e.advance(decision)
    e.marks[j] = float(day.closes[offset-3, j])
    e.mark_at[j] = decision
    e.volumes[j] = float(day.volumes[offset-3, j])
    e.ticket(0, j, cap+1, decision, decision-5, "ENTRY", (float(data.atr[k, j]), float(data.momentum[k, 1, j]), 0., -1))
    e.execute(day, decision, k)
    assert not e.Q.any()
    e.execute(day, decision+1, k)
    assert e.Q[0, j] == cap and e.books[0].pending[j].remaining == 1
    checks.append({"check": "REAL_PARTIAL_FILL_PRIOR_VOLUME_STANDING", "date": day.date, "ticker": SYMBOLS[j], "decision": decision,
                   "effective": decision+1, "source_volume_bar": decision-3, "source_volume_receipt": decision, "capacity": cap, "remaining": 1, "status": "PASS"})
    # Real dividend terms from the unchanged action tape, opposite liability signs.
    action = next(a for _, _, kind, a in e.actions if kind == "EX" and is_2024_dividend(a))
    for side in (1, -1):
        b = Book("DIVIDEND_COMPONENT_ONLY", "B")
        index = SYMBOLS.index(action.symbol)
        b.quantity[index] = side*10  # fixed component inventory, not an executed strategy book
        assert action.amount is not None and action.payable_date is not None
        b.dividend(action.event_id, index, action.amount, 0)
        assert b.claim_value() == D(side*10)*action.amount
        b.pay(action.event_id)
        checks.append({"check": "ACTUAL2024_DIVIDEND_TERMS_SIGNED_CLAIM", "event_id": action.event_id, "symbol": action.symbol,
                       "ex_date": action.ex_date, "payable_date": action.payable_date, "amount": str(action.amount), "side": side, "status": "PASS"})
    return {"status": "PASS", "checks": checks, "all_fixed_source_or_synthetic_component_scope_declared": True, "not_new_strategy_performance": True}
