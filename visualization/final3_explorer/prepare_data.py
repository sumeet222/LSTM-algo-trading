"""Build a bounded display cache from the exact archived MATCHED run; no simulation."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import time
from decimal import Decimal
from pathlib import Path

import exchange_calendars as xcals
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = Path("trading/track2/final_directional_slate_v1")
RUN = "sizing-matched-20261110-r1"
RAW = BASE / "runs" / RUN / "results"
ANALYSIS = Path("trading/track2/final3_risk_attribution_v1/runs/analysis_01")
V4 = Path("trading/track2/stage35/final_backtest_v4")
ARMS = ["EQUAL", "ROLLING_RISK", "EWMA_RISK", "S2C_RISK"]
POLICIES = {"F1": "R01-A", "F3": "M04-T480", "F4": "R07-PERSIST"}
SYMBOLS = "VZ COP BAC BA AAPL PEP MRK SBUX CVX MS AMD KO JNJ AMZN XOM WFC AVGO TSLA MA CSCO OGN".split()
LIMIT = 150_000_000


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(2**20), b""):
            h.update(block)
    return h.hexdigest()


def read_json(path: Path) -> dict:
    return json.loads(path.read_text())


def write_json(path: Path, value: object) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, default=str, allow_nan=False) + "\n")
    temporary.replace(path)


def column(frame: pd.DataFrame, name: str) -> pd.Series:
    """Require a unique named column at pandas boundaries."""
    result = frame[name]
    if not isinstance(result, pd.Series):
        raise ValueError("AMBIGUOUS_COLUMN " + name)
    return result


def utc(values: pd.Series) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(pd.to_datetime(values * 60, unit="s", utc=True))


def numeric(value: object) -> float:
    """Parse a validated scalar returned by pandas, rejecting nonfinite display values."""
    result = float(str(value))
    if not math.isfinite(result):
        raise ValueError("NONFINITE_DISPLAY_VALUE")
    return result


def epoch_minutes(values: pd.Series | pd.DatetimeIndex) -> np.ndarray:
    return pd.DatetimeIndex(values).to_numpy(dtype="datetime64[ns]").astype(np.int64) // 60_000_000_000


def dates_et(values: pd.Series) -> np.ndarray:
    """Vectorized market dates without per-row libc timezone formatting."""
    return pd.DatetimeIndex(values).tz_convert("America/New_York").tz_localize(None).to_numpy().astype("datetime64[D]").astype(str)


class Sources:
    """Before/after content seal for every original file actually consumed."""
    def __init__(self, root: Path):
        self.root = root
        self.files: dict[str, dict] = {}

    def add(self, relative: Path, purpose: str, expected: str | None = None) -> Path:
        path = self.root / relative
        name = relative.as_posix()
        if name in self.files:
            return path
        sha = digest(path)
        if expected is not None and sha != expected:
            raise ValueError("SOURCE_HASH_HOLD " + name)
        keys = pq.read_schema(path).names if path.suffix == ".parquet" else []
        if path.suffix == ".csv":
            keys = list(pd.read_csv(path, nrows=0).columns)
        if path.suffix == ".npz":
            with np.load(path, allow_pickle=False) as archive:
                keys = list(archive.files)
        if path.suffix == ".json":
            keys = list(read_json(path))[:100]
        if path.suffix == ".jsonl":
            with path.open() as stream:
                keys = list(json.loads(next(stream)))
        self.files[name] = {
            "path": name, "purpose": purpose, "sha256_before": sha,
            "bytes": path.stat().st_size, "mtime_ns_before": path.stat().st_mtime_ns,
            "keys": keys, "run_id": RUN, "matched": "canonical sources; price/action shared",
            "units_timezone": "USD/raw shares; epoch scheduled minutes UTC; display America/New_York",
            "quality": "hash verified; retrospective archive, not PIT execution audit",
            "missing_columns": [],
        }
        return path

    def finish(self) -> list[dict]:
        for name, row in self.files.items():
            path = self.root / name
            row["sha256_after"] = digest(path)
            row["unchanged"] = (row["sha256_after"] == row["sha256_before"]
                                and path.stat().st_mtime_ns == row["mtime_ns_before"])
            if not row["unchanged"]:
                raise ValueError("SOURCE_MUTATION " + name)
        return list(self.files.values())


def save(cache: Path, name: str, frame: pd.DataFrame) -> None:
    path = cache / (name + ".parquet")
    temporary = path.with_suffix(".tmp")
    frame.to_parquet(temporary, compression="zstd", index=False)
    temporary.replace(path)


def bind(frame: pd.DataFrame, accounts: pd.DataFrame) -> pd.DataFrame:
    """Use the authoritative case, never the overwritten raw book arm/population."""
    mapping = accounts.set_index("account_id")
    result = frame.copy()
    assert column(result, "case").isin(mapping.index).all(), "UNKNOWN_CASE"
    result["raw_arm"] = column(result, "arm")
    result["raw_population"] = column(result, "population")
    result["account_id"] = column(result, "case")
    for key in ("candidate", "policy", "arm"):
        result[key] = column(result, "case").map(column(mapping, key))
    result["population"] = "MATCHED"
    result["run_id"] = RUN
    result["symbol"] = column(result, "ticker").map(dict(enumerate(SYMBOLS)))
    return result


def finance(s: Sources, cache: Path, calendar: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, list[dict]]:
    manifest = read_json(s.add(BASE / "FINAL_SLATE_CONTENT_MANIFEST.json", "frozen source seal"))
    def source(relative: Path, purpose: str) -> Path:
        return s.add(relative, purpose, manifest["files"][relative.as_posix()]["sha256"])
    receipt = read_json(source(BASE / "runs" / RUN / "RUN_RECEIPT.json", "matched run identity"))
    assert receipt["population"] == "MATCHED" and receipt["sessions"] == 1005
    registry = read_json(source(BASE / "OVERLAY_RUN_REGISTRY.json", "frozen sizing policy"))
    assert registry["identity"] == receipt["registry"]
    source(BASE / "FIVE_ALGORITHM_REGISTRY.json", "frozen exact directional policy identities")
    accounts = pd.read_csv(source(RAW / "RESULTS.csv", "Decimal financial anchors"), dtype=str).fillna("")
    accounts["account_id"] = column(accounts, "strategy_id") + "_" + column(accounts, "variant")
    accounts["policy"] = column(accounts, "candidate").map(POLICIES)
    assert len(accounts) == 12 and set(zip(accounts.candidate, accounts.arm)) == {(p, a) for p in POLICIES for a in ARMS}
    assert accounts.population.eq("MATCHED").all() and accounts.status.eq("COMPLETE").all()
    assert accounts.label.eq(accounts.policy).all() and accounts.account_id.is_unique
    source(RAW / "OUTPUT_MANIFEST.json", "settled output hash catalog")
    daily = pd.read_parquet(source(RAW / "DAILY_NAV.parquet", "authoritative full-book daily NAV, capital, cumulative costs"))
    daily = daily.merge(accounts[["candidate", "arm", "account_id", "policy"]], on=["candidate", "arm"], validate="many_to_one")
    daily = daily.sort_values(["account_id", "date"]).reset_index(drop=True)
    metrics = pd.read_csv(s.add(ANALYSIS / "MATCHED_PORTFOLIO_RISK_TABLE.csv", "archived risk parity anchors"))
    checks = []
    for row in accounts.to_dict("records"):
        d = daily.loc[daily.account_id.eq(row["account_id"])]
        nav = column(d, "nav").to_numpy(float)
        expected = [str(x.date()) for x in calendar.index]
        assert list(d.date) == expected and len(d) == 1005 and np.isfinite(nav).all() and (nav > 0).all()
        assert row["initial_cash_USD"] == "100000"
        returns = nav / np.r_[100000., nav[:-1]] - 1
        dd = nav / np.maximum.accumulate(np.r_[100000., nav])[1:] - 1
        terminal = Decimal(row["initial_cash_USD"]) + Decimal(row["net_PnL_USD"])
        residual = float(Decimal(str(nav[-1])) - terminal)
        assert abs(residual) <= 1e-7 and not int(row["terminal_pending"]) and not int(row["terminal_stock_symbols"])
        bridge = (Decimal(row["gross_signed_price_PnL_USD"]) + Decimal(row["gross_action_value_USD"])
                  - sum((Decimal(row[k]) for k in ["commission_USD", "assumed_spread_USD", "assumed_impact_USD", "borrow_USD", "funding_USD"]), Decimal(0)))
        assert abs(bridge - Decimal(row["net_PnL_USD"])) < Decimal("1e-7")
        assert np.allclose(d.nav, d.cash + d.claims + d.physical_value + d.special, atol=1e-7, rtol=0)
        mask = daily.account_id.eq(row["account_id"])
        daily.loc[mask, "net_return"] = returns
        daily.loc[mask, "drawdown"] = dd
        archived = metrics.loc[metrics.account_id.eq(row["account_id"])].iloc[0]
        values = {"Sharpe": float(np.sqrt(252) * returns.mean() / returns.std(ddof=1)),
                  "Sortino": float(np.sqrt(252) * returns.mean() / np.sqrt(np.mean(np.minimum(returns, 0)**2))),
                  "annual_volatility": float(np.sqrt(252) * returns.std(ddof=1)),
                  "max_drawdown": float(dd.min()),
                  "ES95_loss": float(-np.sort(returns)[:math.ceil(.05 * len(returns))].mean())}
        metric_residual = max(abs(v - float(archived[k])) for k, v in values.items())
        assert metric_residual < 1e-10, "PARITY_HOLD " + row["account_id"]
        checks.append({"account_id": row["account_id"], "policy": row["policy"], "arm": row["arm"],
                       "days": len(d), "terminal_NAV_USD": nav[-1], "net_USD": float(row["net_PnL_USD"]),
                       "terminal_residual_USD": residual, "metric_max_residual": metric_residual, "status": "PASS"})
    daily["RTH_virtual_gross_fraction"] = daily.gross_NAV_minutes / daily.RTH_minutes
    daily["RTH_spendable_cash_proxy"] = daily.spendable_cash_NAV_minutes / daily.RTH_minutes
    daily["close_physical_net_fraction"] = daily.physical_value / daily.nav
    save(cache, "daily", daily)
    save(cache, "accounts", accounts)
    save(cache, "metrics", metrics)
    cohorts = bind(pd.read_parquet(source(RAW / "COHORTS.parquet", "virtual cohorts and allocated lifetime accounting")), accounts)
    fills = bind(pd.read_parquet(source(RAW / "PHYSICAL_FILLS.parquet", "actual simulated external physical fill portions")), accounts)
    portions = bind(pd.read_parquet(source(RAW / "DYNAMIC_EXIT_PORTIONS.parquet", "saved R01/R07 partial virtual exits")), accounts)
    save(cache, "exit_portions", portions)
    assert cohorts.key.is_unique and cohorts.entry_at.notna().all()
    assert (cohorts.entry_at >= cohorts.decision).all() and (cohorts.exit_at >= cohorts.entry_at).all()
    assert (fills.effective >= fills.decision).all() and (fills.posted >= fills.effective).all()
    assert (fills.external_price > 0).all() and (fills.shares != 0).all()
    for frame, keys in [(cohorts, ["origin", "decision", "entry_at", "exit_at"]), (fills, ["decision", "effective", "posted"])]:
        for key in keys:
            frame[key + "_utc"] = utc(column(frame, key))
    cohorts["side"] = np.where(cohorts.direction > 0, "LONG", "SHORT")
    fills["physical_side"] = np.where(fills.shares > 0, "BUY", "SELL")
    for row in accounts.to_dict("records"):
        c = cohorts.loc[cohorts.account_id.eq(row["account_id"])]
        assert abs(c.cash_pnl.sum() - float(row["net_PnL_USD"])) < 1e-7
        assert np.max(abs(c.gross_signed_price_pnl + c.gross_action_cash - c.cost - c.borrow - c.funding - c.cash_pnl)) < 1e-7
        f = fills.loc[fills.account_id.eq(row["account_id"])]
        assert f.order_id.nunique() == int(row["external_orders"])
    return accounts, cohorts, fills, checks


def risk_context(s: Sources, cache: Path, cohorts: pd.DataFrame) -> dict:
    """Exact origin/ticker join to the previously executed risk tensor, never nearest time."""
    path = BASE / "SIGN_INDEPENDENT_RISK_INPUTS.npz"
    readiness = read_json(s.add(BASE / "RISK_INPUT_READINESS.json", "original S2-C cache identity/semantics"))
    if not (s.root / path).exists():
        return {"status": "NOT_JOINABLE", "reason": str(path)}
    z = np.load(s.add(path, "executed original S2-C magnitudes/controls and entry multipliers", readiness["cache_sha256"]), allow_pickle=False)
    keys = pd.DataFrame(cohorts[["origin", "ticker"]]).drop_duplicates().sort_values(["origin", "ticker"])
    indexes = {int(t): i for i, t in enumerate(z["origin"])}
    rows = []
    for r in keys.to_dict("records"):
        i, j = indexes.get(int(r["origin"])), int(r["ticker"])
        if i is None or j >= 20:
            rows.append({**r, "join_status": "NOT_JOINABLE"})
            continue
        rows.append({**r, "join_status": "JOINED", "magnitude_c3": z["magnitude"][i, j],
                     "rolling": z["rolling"][i, j], "ewma": z["ewma"][i, j],
                     "b": z["b"][i, j], "floor": z["floor"][i, j],
                     "available": int(z["available"][i, j]), "control_latest": int(z["control_latest"][i]),
                     "control_count": int(z["control_count"][i, j]),
                     **{a: z["g"][i, j, k] for k, a in enumerate(ARMS)}})
    context = pd.DataFrame(rows)
    context["symbol"] = context.ticker.map(dict(enumerate(SYMBOLS)))
    context["origin_utc"] = utc(context.origin)
    # Cross-check every joined entry against the genuine original annual-bundle exports.
    coverage = read_json(s.add(Path("trading/track2/stage35/completion_v2/FULL_SIGNAL_COVERAGE_REPORT.json"), "original forecast partition provenance"))
    s.add(Path("trading/track2/stage012/original_bundles.json"), "F21–F24 C-A FT16/CLOCK/C3 original model identities; no model loaded")
    context["date"] = dates_et(context.origin_utc)
    originals = []
    for part in coverage["partitions"]:
        if part["date"] in set(context.date):
            frame = pd.read_parquet(s.add(Path(part["path"]), "original frozen signal archive, exact forecast parity", part["sha256"]),
                                    columns=["origin", "ticker", "magnitude_c3", "issued_at", "source_latest_completed", "input_eligible"])
            frame["origin"] = epoch_minutes(frame.origin)
            frame["symbol"] = frame.pop("ticker")
            originals.append(frame)
    original = pd.concat(originals, ignore_index=True)
    assert not original.duplicated(["origin", "symbol"]).any()
    joined = context.merge(original, on=["origin", "symbol"], how="left", suffixes=("", "_original"), validate="one_to_one", indicator=True)
    good = joined._merge.eq("both") & joined.input_eligible.fillna(False)
    good &= np.isclose(joined.magnitude_c3, joined.magnitude_c3_original, atol=1e-14, rtol=0)
    context["join_status"] = np.where(good, "VERIFIED_ORIGINAL", "NOT_JOINABLE")
    context["issued_at"] = joined.issued_at
    context["source_latest_completed"] = joined.source_latest_completed
    save(cache, "risk_context", context)
    return {"status": "PASS" if good.all() else "PARTIAL", "unique_entry_keys": len(context),
            "verified_original_keys": int(good.sum()), "not_joinable_keys": int((~good).sum()),
            "original_archive_forecasts": int(readiness["original_forecasts"]),
            "target": "240 scheduled-minute endpoint |log return|, dimensionless log units; bps = value*10000",
            "realized_endpoint_outcome": "UNAVAILABLE_IN_JOINED_ENTRY_EXPORT; not reconstructed"}


def aggregate(frame: pd.DataFrame, calendar: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Aggregate contiguous genuine minutes only, splitting every gap and session."""
    d = frame.sort_values(["ticker", "timestamp"]).copy()
    assert not d.duplicated(["ticker", "timestamp"]).any()
    d["minute"] = epoch_minutes(d.timestamp)
    d["date"] = dates_et(d.timestamp)
    opens = dict(zip(pd.DatetimeIndex(calendar.index).strftime("%Y-%m-%d"), epoch_minutes(column(calendar, "open"))))
    closes = dict(zip(pd.DatetimeIndex(calendar.index).strftime("%Y-%m-%d"), epoch_minutes(column(calendar, "close"))))
    valid = (np.isfinite(d[["open", "high", "low", "close", "volume"]]).all(axis=1)
             & (d.open > 0) & (d.close > 0) & (d.low > 0) & (d.volume >= 0)
             & (d.low <= d[["open", "close"]].min(axis=1)) & (d.high >= d[["open", "close"]].max(axis=1)))
    valid &= d.minute.ge(d.date.map(opens)) & d.minute.lt(d.date.map(closes))
    rejected = int((~valid).sum())
    d = d.loc[valid].copy()
    offset = d.minute - d.date.map(opens)
    d["bucket"] = offset // 15
    breaks = d.ticker.ne(d.ticker.shift()) | d.date.ne(d.date.shift()) | d.minute.diff().ne(1)
    d["run"] = breaks.cumsum()
    out = d.groupby(["ticker", "date", "bucket", "run"], sort=True).agg(
        timestamp=("timestamp", "first"), end=("timestamp", "last"), open=("open", "first"),
        high=("high", "max"), low=("low", "min"), close=("close", "last"),
        volume=("volume", "sum"), observed_minutes=("minute", "size"),
        supplement_minutes=("supplement", "sum")).reset_index()
    out["quality"] = np.where(out.observed_minutes.eq(15), "COMPLETE_15", "PARTIAL_REAL_MINUTES")
    # Independent sample QA against real rows in each source partition.
    sample = out.iloc[len(out) // 2]
    x = d.loc[d.ticker.eq(sample.ticker) & d.timestamp.ge(sample.timestamp) & d.timestamp.le(sample.end)]
    assert len(x) == sample.observed_minutes
    assert all(np.isclose(float(sample[k]), float(v), rtol=0, atol=1e-9) for k, v in {
        "open": x.open.iloc[0], "high": x.high.max(), "low": x.low.min(),
        "close": x.close.iloc[-1], "volume": x.volume.sum()}.items())
    return out.drop(columns=["bucket", "run"]), {"valid_minutes": len(d), "rejected": rejected,
        "partial_candles": int(out.observed_minutes.lt(15).sum()), "sample_aggregation": "PASS"}


def prices(s: Sources, cache: Path, fills: pd.DataFrame, calendar: pd.DataFrame) -> dict:
    inventory = read_json(s.add(Path("trading/track2/rapid_v1/audits/FROZEN_BOUNDARY_BASELINE.json"), "original raw OHLCV source identities"))
    parts = [r for r in inventory["files"] if "/canonical_observed/" in r["path"]
             and "2021-01" <= Path(r["path"]).stem <= "2024-12"]
    gap = read_json(s.add(V4 / "ECONOMIC_GAP_SUPPLEMENT_MANIFEST_V4.json", "executed raw missing-minute supplement identities"))
    action_path = Path("trading/track2/stage35/completion_v3/ACTION_PROVENANCE_V3.jsonl")
    actions = pd.DataFrame([json.loads(line) for line in s.add(action_path, "retrospective raw-share split/cash-action flags").read_text().splitlines()])
    actions["date"] = column(actions, "ex_date").fillna(column(actions, "effective_date"))
    actions = actions.loc[actions.date.between("2021-01-01", "2024-12-31") & actions.action_type.ne("NO_CASH_DIVIDEND")]
    save(cache, "actions", actions[["event_id", "symbol", "action_type", "date", "split_ratio_new_old", "amount_per_share_raw_basis", "status", "source_replay_receipt"]])
    pieces, stats = [], []
    fills["raw_bar_backed"] = False
    fills["raw_open_residual"] = np.nan
    for part in sorted(parts, key=lambda r: r["path"]):
        month = Path(part["path"]).stem
        print("Preparing raw-price month " + month, flush=True)
        if not (s.root / part["path"]).exists():
            stats.append({"month": month, "status": "SOURCE_ABSENT"})
            continue
        frame = pd.read_parquet(s.add(Path(part["path"]), "raw observed minute OHLCV, RTH-only projection", part["sha256"]),
                                columns=["ticker", "timestamp", "open", "high", "low", "close", "volume"],
                                filters=[("is_rth", "==", True), ("is_genuine", "==", True), ("is_imputed", "==", False)])
        frame["supplement"] = False
        existing = set(zip(frame.ticker, epoch_minutes(frame.timestamp)))
        extras = []
        for entry in gap["entries"]:
            if entry["date"][:7] != month:
                continue
            payload = read_json(s.add(Path(entry["path"]), "actual archived raw gap observations, never manufactured", entry["projected_sha256"]))
            assert payload["basis"] == "RAW_SHARE"
            for r in payload["bars"]:
                stamp = pd.Timestamp(r["t"])
                if (r["symbol"], stamp.value // 60_000_000_000) not in existing:
                    extras.append({"ticker": r["symbol"], "timestamp": stamp,
                        **{k: float(r[v]) for k, v in {"open":"o", "high":"h", "low":"l", "close":"c", "volume":"v"}.items()}, "supplement": True})
        if extras:
            frame = pd.concat([frame, pd.DataFrame(extras)], ignore_index=True)
        frame["timestamp"] = pd.to_datetime(column(frame, "timestamp"), utc=True)
        out, stat = aggregate(frame, calendar)
        out = out.rename(columns={"ticker": "symbol"})
        out["canonical_source_sha256"] = part["sha256"]
        event_map = actions.groupby(["symbol", "date"]).action_type.agg("|".join).to_dict()
        out["action_flag"] = [event_map.get((t, d), "") for t, d in zip(out.symbol, out.date)]
        pieces.append(out)
        stats.append({"month": month, **stat})
        frame["effective"] = epoch_minutes(frame.timestamp)
        fill_months = pd.DatetimeIndex(fills.effective_utc).tz_localize(None).to_numpy().astype("datetime64[M]").astype(str)
        f = fills.loc[fill_months == month, ["symbol", "effective", "raw_open"]].copy()
        f["fill_index"] = f.index
        linked = f.merge(frame[["ticker", "effective", "open"]], left_on=["symbol", "effective"], right_on=["ticker", "effective"], how="left", validate="many_to_one")
        fills.loc[linked.fill_index, "raw_bar_backed"] = linked.open.notna().to_numpy()
        fills.loc[linked.fill_index, "raw_open_residual"] = (linked.raw_open - linked.open).to_numpy()
    if pieces:
        all_prices = pd.concat(pieces, ignore_index=True).sort_values(["symbol", "timestamp"])
        save(cache, "prices_15m", all_prices)
    expected = int(((column(calendar, "close") - column(calendar, "open")).dt.total_seconds() / 60).sum()) * 20
    return {"status": "PASS" if len(pieces) == 48 else "PARTIAL", "monthly_partitions": len(pieces),
            "candles": sum(len(p) for p in pieces), "expected_regular_minutes_20_names": expected,
            "observed_valid_minutes": sum(r.get("valid_minutes", 0) for r in stats),
            "missing_minutes": expected - sum(r.get("valid_minutes", 0) for r in stats),
            "physical_fill_portions": len(fills), "raw_bar_backed_fills": int(fills.raw_bar_backed.sum()),
            "unbacked_fills_retained": int((~fills.raw_bar_backed).sum()),
            "max_backed_raw_open_residual": float(fills.raw_open_residual.abs().max()), "partitions": stats,
            "basis": "RAW_SHARE, no adjustment/interpolation; contiguous genuine observations only"}


def showcase(cohorts: pd.DataFrame, context: pd.DataFrame) -> pd.DataFrame:
    picks = []
    for policy in POLICIES.values():
        d = cohorts.loc[cohorts.policy.eq(policy) & cohorts.arm.eq("S2C_RISK")].sort_values("key")
        selections: list[tuple[str, pd.DataFrame]] = []
        for year in range(2021, 2025):
            y = d.loc[d.entry_at_utc.dt.year.eq(year)]
            selections.extend([(str(year) + " winner", y.sort_values(["cash_pnl", "key"], ascending=[False, True]).head(1)),
                               (str(year) + " loser", y.sort_values(["cash_pnl", "key"]).head(1))])
        selections += [("short illustration", d.loc[d.direction.lt(0)].head(1)),
                       ("action illustration", d.loc[d.gross_action_cash.ne(0)].head(1)),
                       ("short hold", d.sort_values(["scheduled_minutes", "key"]).head(1)),
                       ("long hold", d.sort_values(["scheduled_minutes", "key"], ascending=[False, True]).head(1))]
        if len(context):
            risk_d = d.merge(context[["origin", "ticker", "magnitude_c3"]], on=["origin", "ticker"], validate="many_to_one")
            # Reserve extreme-magnitude illustrations, then deduplicate to a strict 12-case cap.
            selections = [("small saved magnitude", risk_d.sort_values(["magnitude_c3", "key"]).head(1)),
                          ("large saved magnitude", risk_d.sort_values(["magnitude_c3", "key"], ascending=[False, True]).head(1))] + selections
        seen = set()
        for reason, selected in selections:
            for r in selected.to_dict("records"):
                if r["key"] not in seen and len(seen) < 12:
                    picks.append({"policy": policy, "key": r["key"], "reason": reason})
                    seen.add(r["key"])
    return pd.DataFrame(picks)


def build(root: Path = ROOT, cache: Path = HERE / "cache") -> dict:
    started = time.perf_counter()
    cache.mkdir(parents=True, exist_ok=True)
    s = Sources(root)
    calendar = xcals.get_calendar("XNYS").schedule.loc["2021-01-01":"2024-12-31"]
    calendar.to_parquet(cache / "calendar.parquet", compression="zstd")
    accounts, cohorts, fills, checks = finance(s, cache, calendar)
    try:
        forecast = risk_context(s, cache, cohorts)
    except (FileNotFoundError, KeyError) as exc:
        forecast = {"status": "NOT_JOINABLE", "reason": str(exc)}
    try:
        price = prices(s, cache, fills, calendar)
    except FileNotFoundError as exc:
        price = {"status": "UNAVAILABLE", "reason": str(exc)}
        fills["raw_bar_backed"] = False
    save(cache, "cohorts", cohorts.sort_values(["account_id", "entry_at", "key"]))
    save(cache, "fills", fills.sort_values(["account_id", "effective", "order_id"]))
    context = pd.read_parquet(cache / "risk_context.parquet") if forecast["status"] != "NOT_JOINABLE" else pd.DataFrame()
    save(cache, "showcase", showcase(cohorts, context))
    pd.DataFrame(checks).to_csv(cache / "parity.csv", index=False)
    sources = s.finish()
    write_json(cache / "source_manifest.json", {"files": sources, "all_unchanged": True})
    result = {"finance_status": "PASS", "accounts": len(accounts), "daily_rows": 12060,
              "cohorts": len(cohorts), "fills": len(fills), "run_id": RUN,
              "forecast": forecast, "prices": price, "prepare_seconds": time.perf_counter() - started,
              "per_physical_trade_net_PnL": "PER_TRADE_NET_PNL_UNAVAILABLE; no exact order-to-cohort allocation keys",
              "signal_receipt": "original issued/source-complete clocks; assumed available in executed risk tensor; no certified receipt",
              "budget_bytes": LIMIT}
    write_json(cache / "build.json", result)
    size = sum(p.stat().st_size for p in cache.rglob("*") if p.is_file())
    assert size <= LIMIT, "CACHE_BUDGET_HOLD"
    result["cache_bytes"] = size
    write_json(cache / "build.json", result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--cache", type=Path, default=HERE / "cache")
    args = parser.parse_args()
    try:
        result = build(args.root.resolve(), args.cache.resolve())
    except (AssertionError, ValueError, FileNotFoundError) as exc:
        args.cache.mkdir(parents=True, exist_ok=True)
        write_json(args.cache / "build.json", {"finance_status": "PARITY_HOLD", "error": str(exc) or type(exc).__name__})
        raise
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
