"""Synthetic fixtures only: no fabricated historical observations or network calls."""

from copy import deepcopy
from datetime import datetime
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from lstm_data.trading.track3.options_pilot_v1.book import intended_names, simulate
from lstm_data.trading.track3.options_pilot_v1.common import stamp
from lstm_data.trading.track3.options_pilot_v1.economics import (
    bs,
    concession,
    package,
    quote_reference,
    selection,
    virtual_strikes,
)
from lstm_data.trading.track3.options_pilot_v1.inputs import action_gate, next_observed
from lstm_data.trading.track3.options_pilot_v1.probe import standard_contract
from lstm_data.trading.track3.options_pilot_v1.references import (
    paired_after,
    prior_pair,
    trade_observations,
)


def synthetic_rows():
    rows = []
    refs = []
    for s in ("AAPL", "AMD", "TSLA"):
        r = {
            "day": "2024-07-02",
            "symbol": s,
            "status": "READY",
            "a_hat": 0.02,
            "historical40": 0.01,
            "ewma": 0.015,
            "action_exclusion": "",
            "decision": 100,
            "endpoint": 340,
        }
        rows.append(r)
        refs.append(
            {
                **r,
                "mechanism": "A",
                "basis": "SYNTHETIC_UNIT_FIXTURE",
                "known_status": "OBSERVED",
                "entry_status": "OBSERVED",
                "exit_status": "OBSERVED",
                "known_C": 9.0,
                "known_P": 9.0,
                "entry_C": 9.0,
                "entry_P": 9.0,
                "exit_C": 10.0,
                "exit_P": 9.0,
                "entry_C_at": 101.0,
                "entry_P_at": 101.0,
                "exit_C_at": 343.0,
                "exit_P_at": 343.0,
            }
        )
    return rows, refs


def test_cash_cap_and_concurrent_entries_before_exits():
    rows, refs = synthetic_rows()
    r = simulate(pd.DataFrame(rows), pd.DataFrame(refs), "A", "S2C", ["2024-07-02"])
    assert r["summary"]["closed_packages"] == 2
    assert float(r["summary"]["maximum_concurrent_debit_USD"]) <= 5000
    assert r["summary"]["closed_commission"] == pytest.approx(5.2)
    assert sum(d["filled_quantity"] for d in r["decisions"]) == 2
    assert r["ledger"][0]["event"] == r["ledger"][1]["event"] == "ENTRY_TWO_LONG_LEGS"
    assert float(r["summary"]["final_NAV"]) == pytest.approx(
        100000 + r["summary"]["closed_net_PnL"]
    )


def test_exit_mutation_changes_only_outcome_not_initial_intents_or_fills():
    rows, refs = synthetic_rows()
    before = deepcopy(refs)
    for r in refs:
        r["exit_C"] = 1.0
    a = simulate(pd.DataFrame(rows), pd.DataFrame(before), "A", "S2C", ["2024-07-02"])
    b = simulate(pd.DataFrame(rows), pd.DataFrame(refs), "A", "S2C", ["2024-07-02"])
    assert a["decisions"] == b["decisions"]
    assert a["ledger"][:2] == b["ledger"][:2]
    assert a["summary"]["net_PnL_USD"] != b["summary"]["net_PnL_USD"]


def test_unpriced_exit_is_hold_never_zero_or_expiry_payoff():
    rows, refs = synthetic_rows()
    refs[0]["exit_status"] = "UNAVAILABLE"
    r = simulate(pd.DataFrame(rows), pd.DataFrame(refs), "A", "S2C", ["2024-07-02"])
    assert r["summary"]["status"] == "HOLD_UNPRICED_EXIT"
    assert r["summary"]["net_PnL_USD"] is None and r["summary"]["final_NAV"] is None
    assert r["summary"]["unpriced_packages"] == 1


def test_same_bar_execution_is_rejected():
    rows, refs = synthetic_rows()
    refs[0]["entry_C_at"] = 100.0
    with pytest.raises(ValueError, match="SAME_BAR"):
        simulate(pd.DataFrame(rows), pd.DataFrame(refs), "A", "S2C", ["2024-07-02"])


def test_price_components_once_and_nonnegative_exit():
    p = package([5.0, 4.0], [5.5, 4.5])
    assert p["commission"] == 2.60
    assert p["net_PnL"] == pytest.approx(
        p["gross_price_PnL"] - p["concession"] - p["impact"] - 2.60
    )
    assert concession(0.001, False)["price"] == 0
    assert p["entry_debit"] > p["raw_entry_premium"]


def test_quote_bid_ask_without_extra_halfspread():
    assert quote_reference(9.5, 10.0, 1, 1, 0, True) == 10.0
    assert quote_reference(9.5, 10.0, 1, 1, 0, False) == 9.5


@pytest.mark.parametrize(
    "args",
    [
        (10, 9, 1, 1, 0, True),
        (-1, 2, 1, 1, 0, True),
        (1, 2, 0, 1, 0, True),
        (9, 10, 1, 1, 6, True),
        (1, 3, 1, 1, 0, True),
    ],
)
def test_invalid_crossed_or_stale_quote(args):
    with pytest.raises(ValueError):
        quote_reference(*args)


def test_strike_geometry_and_model_put_call_parity():
    assert virtual_strikes(100.5, "A") == (101.0, 101.0)
    c, p = virtual_strikes(100.5, "B")
    assert c >= 101.505 and p <= 99.495
    assert bs(102, 100, 14 / 365, 0.3, "C") - bs(102, 100, 14 / 365, 0.3, "P") == pytest.approx(2.0)
    assert bs(102, 100, 0, 0.3, "P") == 0
    with pytest.raises(ValueError):
        bs(100, 100, -1, 0.3, "C")


def test_future_label_and_2026_chain_cannot_select():
    rows, _ = synthetic_rows()
    before = intended_names(rows, "A", "S2C")
    for r in rows:
        r.update(future_return=-9, option_exit=999, F09=False)
    assert before == intended_names(rows, "A", "S2C")
    assert not standard_contract(
        {"expiration_date": "2024-07-19", "size": 100}, "AAPL", "2026-07-02"
    )
    assert not selection(np.nan, 0.01, "A")


def test_standard_deliverable_and_expiry_gate():
    c = {
        "symbol": "AAPL240719C00100000",
        "strike_price": "100",
        "underlying_symbol": "AAPL",
        "root_symbol": "AAPL",
        "type": "call",
        "size": "100",
        "multiplier": "100",
        "expiration_date": "2024-07-19",
        "deliverables": [{"symbol": "AAPL", "amount": "100"}],
    }
    assert standard_contract(c, "AAPL", "2024-07-02")
    c["size"] = "10"
    assert not standard_contract(c, "AAPL", "2024-07-02")


def test_reference_delay_missing_leg_and_fractional_timestamp():
    a = pd.DataFrame(
        {"minute": [101.25, 104.0], "o": [1.0, 2.0], "c": [1.0, 2.0], "available": [103.25, 106.0]}
    )
    b = pd.DataFrame({"minute": [102.5], "o": [3.0], "c": [3.0], "available": [104.5]})
    r = paired_after([a, b], 100)
    assert r["times"] == [101.25, 102.5]
    assert paired_after([a, pd.DataFrame()], 100)["status"] != "OBSERVED"
    assert prior_pair([a, b], 102)["status"] != "OBSERVED"
    assert prior_pair([a, b], 105)["status"] == "OBSERVED"


def test_corrections_complex_and_future_trades_rejected():
    rows = [
        {"symbol": "X", "c": code, "t": date, "p": 1.0, "s": 1}
        for code, date in [
            ("I", "2024-07-02T14:33:00.123Z"),
            ("A", "2024-07-02T14:33Z"),
            ("f", "2024-07-02T14:33Z"),
            ("I", "2025-01-02T14:33Z"),
        ]
    ]
    d = trade_observations(rows, "X")
    assert len(d) == 1
    assert d.iloc[0].observation_type == "HISTORICAL_TRADE_I"


def test_missing_stock_no_interpolation_and_cutoff():
    assert next_observed(np.array([12, 25]), np.array([100.0, 101.0]), 13) is None
    assert next_observed(np.array([12, 20]), np.array([100.0, 101.0]), 13) == (20, 101.0)
    future = int(datetime.fromisoformat("2025-01-02T15:00:00+00:00").timestamp() / 60)
    assert next_observed(np.array([future]), np.array([100.0]), future - 1) is None


def test_actions_use_prior_declaration_not_future_realized_returns():
    actions = [
        {
            "symbol": "AAPL",
            "ex_date": "2024-08-12",
            "declared_at": "2024-08-01",
            "action_type": "CASH_DIVIDEND",
            "event_id": "SYNTHETIC",
        }
    ]
    assert action_gate("AAPL", "2024-08-02", "2024-08-16", actions)
    assert not action_gate("AAPL", "2024-07-30", "2024-08-13", actions)


def test_http_401_429_cache_and_no_order_endpoint(tmp_path, monkeypatch):
    from lstm_data.trading.track3.options_pilot_v1 import acquisition as a

    monkeypatch.setattr(a, "ROOT", tmp_path)
    monkeypatch.setattr(a, "credentials", lambda: ("FIXTUREKEY", "FIXTURESECRET"))
    monkeypatch.setattr(a.time, "sleep", lambda n: None)
    responses = iter([429, 401])

    def get(*args, **kwargs):
        status = next(responses)
        return SimpleNamespace(
            status_code=status, content=b"fixture", json=lambda: {"message": "FIXTUREKEY forbidden"}
        )

    monkeypatch.setattr(a.requests, "get", get)
    c = a.Client()
    r = c.get(a.BARS, {"symbols": "SYNTHETIC"})
    assert r["status"] == 401 and c.count == 2
    assert c.get(a.BARS, {"symbols": "SYNTHETIC"})["status"] == 401 and c.count == 2
    assert "FIXTUREKEY" not in c.journal.read_text()
    with pytest.raises(ValueError):
        c.get("https://paper-api.alpaca.markets/v2/orders", {})


def test_mixed_closed_and_unpriced_packages_serialize_losslessly(tmp_path):
    rows, refs = synthetic_rows()
    refs[0]["exit_status"] = "UNAVAILABLE"
    r = simulate(pd.DataFrame(rows), pd.DataFrame(refs), "A", "S2C", ["2024-07-02"])
    path = tmp_path / "synthetic_partial.parquet"
    pd.DataFrame(r["trades"]).to_parquet(path, index=False)
    decoded = pd.read_parquet(path)
    assert len(decoded) == 2
    assert set(decoded.final_status) == {"CLOSED", "EXIT_PRICE_UNOBSERVED_HOLD"}
    assert decoded.entry_debit_exact.notna().all()


def test_calendar_dst_holiday_halfday_and_next_session():
    import exchange_calendars as xcals

    c = xcals.get_calendar("XNYS").schedule.loc["2024-07-01":"2024-12-31"]
    assert pd.Timestamp("2024-07-04") not in c.index
    assert (
        stamp(c.loc["2024-11-29", "close"]).timestamp()
        - stamp(c.loc["2024-11-29", "open"]).timestamp()
    ) / 60 == 210
    assert pd.Timestamp("2024-10-31 10:30", tz="America/New_York").tz_convert("UTC").hour == 14
    assert pd.Timestamp("2024-11-05 10:30", tz="America/New_York").tz_convert("UTC").hour == 15
