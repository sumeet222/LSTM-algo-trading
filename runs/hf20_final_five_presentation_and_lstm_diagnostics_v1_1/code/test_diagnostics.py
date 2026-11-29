"""Focused regression checks on source identity, account semantics and diagnostic joins."""

from datetime import date
from decimal import Decimal as D
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from shared import P1, P2, REF, DATA, T, IDS, FREEZE, sha, read
from attribution import bridge_flow
from later_episodes import age_integral, alternatives
from runs.hf20_final_p1_v1_2_recovery.rules import PolicyEpisode
from runs.hf20_final_p2_frozen_five_v1_0.forecasts import Calendar, source_movements, SYMBOLS


def test_dependency_hashes_and_vintage():
    for p, v in read(P1 / "FROZEN_DEPENDENCY_CHECK.json")["deps"].items():
        assert sha(p) == v
    for part in (P1, P2):
        for name, rec in read(part / "HANDOFF_QA.json")["files"].items():
            expected = rec["sha256"] if isinstance(rec, dict) else rec
            assert sha(part / name) == expected
    meta = read(P2 / "FORECAST_READYNESS_AND_VINTAGE.json")
    assert meta["trained_through"] < "2025" and meta["latest_calibration_label_utc"] < "2025"
    assert sha(meta["bundle"]["checkpoint"]) == meta["bundle"]["sha256"][0]


def test_endpoint_holiday_and_censor():
    cal = Calendar()
    origin = pd.Timestamp("2025-11-28 17:30Z")
    assert pd.Timestamp(cal.endpoint(origin)) == pd.Timestamp("2025-12-01 18:00Z")
    f = pd.read_parquet(DATA / "LSTM_VALID_ORIGINS.parquet")
    held = f[f.scheduled_endpoint > pd.Timestamp("2026-03-31 23:59Z")]
    assert len(held) == 80 and held.A.isna().all() and set(held.label_status) == {"RIGHT_CENSORED"}
    assert (f.loc[f.year >= 2025, "received"] < f.loc[f.year >= 2025, "scheduled_endpoint"]).all()


def test_genuine_anchor_endpoint_exact():
    a = pd.Timestamp("2025-01-02 14:30Z")
    b = a + pd.Timedelta(hours=1)
    g = pd.DataFrame(
        dict(
            slot=["09:30", "10:30"],
            entry_end_utc=[a, b],
            exit_end_utc=[a + pd.Timedelta(hours=4), b + pd.Timedelta(hours=4)],
        )
    )
    k = [
        a,
        b - pd.Timedelta(minutes=1),
        a + pd.Timedelta(minutes=239),
        b + pd.Timedelta(minutes=239),
    ]
    p = pd.DataFrame(
        dict(
            timestamp=k,
            ticker=[SYMBOLS[0]] * 4,
            open=[100.0, 1.0, 1.0, 1.0],
            close=[80.0, 105.0, 110.0, 106.0],
        )
    )
    v = source_movements(g, p)
    np.testing.assert_allclose(v[:, 0], np.log([1.1, 106 / 105]))
    assert np.isnan(v[:, 1:]).all()


def test_scale_and_q():
    f = pd.read_parquet(DATA / "LSTM_VALID_ORIGINS.parquet", filters=[("year", "==", 2026)])
    mask = f.magnitude.notna()
    np.testing.assert_allclose(
        f.loc[mask, "q"],
        np.clip(
            f.loc[mask, "b"] / np.maximum(f.loc[mask, "magnitude"], f.loc[mask, "floor"]), 0.5, 1.5
        ),
    )
    bundle = read(P2 / "FORECAST_READYNESS_AND_VINTAGE.json")
    cs = bundle["C3_factors"]
    factor = np.where(
        f.origin.dt.date == f.scheduled_endpoint.dt.date, cs["INTRADAY"], cs["OVERNIGHT"]
    )
    np.testing.assert_allclose(
        f.magnitude, f.Mscale * np.maximum(np.exp(f.Mhat) * factor - 1, 0), equal_nan=True
    )


def test_nonunique_costs_and_observed_cut():
    edges = [("a", "x"), ("a", "y"), ("b", "x"), ("b", "y"), ("c", "y")]
    balances = {s: [D(v)] * 3 for s, v in zip("abcxy", [3, 7, 5, -4, -11])}
    assert bridge_flow(edges, balances) == {4: [D(5)] * 3}


def test_minute_identity_and_partial_clock():
    assert age_integral(100, 104, 97) == 3 + 4 + 5 + 6
    legs = [{"entry_minute": 0, "reason": "STOP"}]
    assert alternatives(legs, 0, 390, 12, True) == [(12,)]
    assert alternatives(legs, 0, 390, 12, False) == []


def test_signed_episodes_partials_splits_and_years():
    e = PolicyEpisode(1, 100.0, 105.0, 95.0, 10.0, 5, 5)
    e.split(2.0)
    assert (e.entry, e.watermark, e.stop) == (50.0, 52.5, 47.5)
    f = pd.read_parquet(DATA / "COMPACT_EPISODES.parquet")
    assert not f.duplicated(["policy", "design", "ticker", "entry_minute"]).any()
    multi = f[(f.design == "DEVELOPMENT") & f.partial.eq(True)]
    assert len(multi) > 0 and (multi.fill_portions > multi.orders).any()
    assert (f.loc[f.reason == "OPEN", "exit_minute"].isna()).all()
    cross = f[(f.entry_date < "2026") & f.exit_date.fillna("").str.startswith("2026")]
    assert len(cross) > 0 and set(cross.design) == {"CONTINUOUS"}


def test_funded_reconciliation_and_periods():
    scores = pd.read_csv(T / "PERIOD_SCORECARD.csv", dtype={"period": str})
    for pp in FREEZE:
        row = scores[
            (scores.period == "Development") & (scores.policy == IDS[pp["account_id"]])
        ].iloc[0]
        assert row.sessions == 1005 and abs(row.net_USD - pp["net_USD"]) < 0.01
    for y, file in [
        ("2025", "FINAL_FIVE_2025_SCORES.csv"),
        ("2026", "FINAL_FIVE_2026_YTD_SCORES.csv"),
    ]:
        orig = pd.read_csv(P2 / file)
        orig = orig[orig.sizing == "S2C"]
        for s in orig.to_dict("records"):
            row = scores[
                (scores.policy == s["policy"])
                & (scores.design == s["design"])
                & (scores.period == y)
            ].iloc[0]
            for key in ["net_USD", "max_drawdown", "mean_RTH_gross", "daily_ES95_loss"]:
                assert np.isclose(row[key], s[key], atol=1e-10)
    dormant = scores[(scores.policy == "BN-D04_W1-C_S1") & (scores.period == "2025")].iloc[0]
    assert dormant.net_USD == dormant.entries == dormant.closed == 0 and np.isnan(
        dormant.annualized_Sharpe
    )


def test_monthly_chain_and_stock_sums():
    score = pd.read_csv(T / "PERIOD_SCORECARD.csv", dtype={"period": str})
    m = pd.read_csv(T / "ANNUAL_MONTHLY_RETURNS.csv")
    stocks = pd.read_csv(T / "STOCK_SECTOR_CONTRIBUTION.csv")
    for r in score.to_dict("records"):
        g = m[
            (m.policy == r["policy"])
            & (m.design == r["design"])
            & (m.sizing == "S2C")
            & m.month.between(r["start_date"][:7], r["last_date"][:7])
        ]
        assert abs(np.prod(1 + g.net_return) - 1 - r["net_return"]) < 1e-10
        z = stocks[
            (stocks.policy == r["policy"])
            & (stocks.design == r["design"])
            & stocks.year.between(int(r["start_date"][:4]), int(r["last_date"][:4]))
        ]
        assert abs(z.net.sum() - r["net_USD"]) < 1e-6


def test_period_entry_close_census():
    tr = pd.read_csv(T / "TRADE_METRICS.csv", dtype={"period": str})
    original = pd.read_csv(P2 / "ENTRY_EXIT_COVERAGE.csv")
    for r in original[original.sizing == "S2C"].to_dict("records"):
        g = tr[
            (tr.policy == r["policy"]) & (tr.design == r["design"]) & (tr.period == str(r["year"]))
        ]
        assert g.closed.sum() == r["closed"] and g.open_at_end.sum() == r["right_censored_open"]
        assert g.loc[g.side == "SHORT", "entries"].item() == r["short_entries"]
        assert g.loc[g.side == "LONG", "entries"].item() == r["long_entries"]
