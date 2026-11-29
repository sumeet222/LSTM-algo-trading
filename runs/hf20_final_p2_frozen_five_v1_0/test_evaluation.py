"""Small falsification checks against the published, fixed-year outputs."""

import hashlib
from decimal import Decimal
from pathlib import Path

import numpy as np
import pandas as pd

from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from .forecasts import gather
from .preflight import OUT, P1, read, sha, canonical


def test_locked_inputs_and_development_authority():
    f = read(P1 / "FINAL_FIVE_FREEZE.json")
    for name, value in f["funded_code"].items():
        assert sha(P1 / (f["funded_engine_file"] if name == "engine.py" else name)) == value
    assert sha(P1 / "engine.py") == f["replication_engine_sha256"]
    assert sha(P1 / "FINAL_FIVE_FREEZE.json") == sha(OUT / "FINAL_FIVE_FREEZE.snapshot.json")
    assert all(
        canonical({k: v for k, v in r.items() if k != "policy_sha256"}) == r["policy_sha256"]
        for r in f["five"]
    )
    assert (
        sha(OUT / "P2_PRE_OUTCOME_LOCK.json")
        == (OUT / "P2_PRE_OUTCOME_LOCK.sha256").read_text().strip()
    )


def test_future_inputs_do_not_change_issued_tensor():
    rng = np.random.default_rng(42)
    common = rng.normal(size=(55, 20, 15)).astype(np.float32)
    m2 = rng.normal(size=(55, 20, 7)).astype(np.float32)
    ends = (
        pd.date_range("2025-01-01", periods=55, freq="h", tz="UTC")
        .to_numpy(dtype="datetime64[ns]")
        .view("int64")
    )
    r = pd.DataFrame({"entry_end_utc": [pd.Timestamp(ends[49], tz="UTC")], "context": [3]})
    x, k = gather(common, m2, ends, r)
    common[50:] = 1e5
    m2[50:] = -1e5
    y, other = gather(common, m2, ends, r)
    np.testing.assert_array_equal(x, y)
    assert k[0] == other[0] == 49


def test_calendar_receipt_and_year_frontier():
    for year in (2025, 2026):
        f = pd.read_parquet(OUT / f"F24_TRANSFER_{year}.parquet")
        assert not f.duplicated(["origin", "ticker"]).any()
        assert (
            len(set(f.ticker)) == len(SYMBOLS)
            and f.session.max() == read(OUT / f"FORECAST_SOURCE_{year}.json")["through"]
        )
        minutes = (f.received - f.origin).dt.total_seconds() / 60
        assert np.array_equal(minutes, np.where(f.slot.eq("09:30"), 3, 2))
        assert (f.received < f.origin + pd.Timedelta(minutes=5)).all()
        assert np.array_equal(f.q.isna(), f.magnitude.isna())
        q = np.clip(f.b / np.maximum(f.magnitude, f.floor), 0.5, 1.5)
        np.testing.assert_array_equal(q, f.q)
        rank_ready = f.magnitude.notna().groupby(f.origin).transform("sum") >= 10
        assert not (f["rank"].notna() & ~rank_ready).any()


def test_ledger_monthly_carry_and_side_identity():
    d = pd.read_parquet(OUT / "DAILY_NAV.parquet")
    a = pd.read_csv(OUT / "ANNUAL_AND_MONTHLY.csv", dtype=str)
    for key, g in d.groupby(["policy", "sizing", "design"]):
        sub = a.loc[(a.policy == key[0]) & (a.sizing == key[1]) & (a.design == key[2])]
        monthly = sub[sub.period.str.fullmatch(r"\d{4}-\d{2}")].sort_values("period")
        prior = Decimal(100000)
        for r in monthly.itertuples():
            assert Decimal(str(r.start_NAV)) == prior
            prior = Decimal(str(r.end_NAV))
        assert prior == Decimal(g.iloc[-1].nav)
        y2 = sub[sub.period.str.startswith("2026_")].iloc[0]
        actual = (
            Decimal(g.loc[g.date == "2025-12-31", "nav"].iloc[0])
            if key[2] == "CONTINUOUS"
            else Decimal(100000)
        )
        assert actual == Decimal(y2.start_NAV)
    assert len(d) == 7440 and len(d[d.sizing == "S2C"]) == 1860


def test_source_valid_zero_and_restart_fixture():
    scores = pd.read_csv(OUT / "FINAL_FIVE_2025_SCORES.csv")
    zero = scores.loc[scores.funding_status.eq("NO_TRADE_SOURCE_VALID")]
    assert len(zero) == 1 and zero.iloc[0].net_USD == 0 and pd.isna(zero.iloc[0].annualized_Sharpe)
    receipts = read(OUT / "FIXTURE_RESTART_PARITY.json")
    assert receipts["identical_all_daily_fields"] and receipts["orders"] > 0
    assert sha(OUT / "G1_SEAL.json") == read(OUT / "G2_FRONTIER.json")["prior_g1_sha256"]
