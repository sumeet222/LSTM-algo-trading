"""Validate cached finance, causal joins, chart bounds and real Streamlit interactions."""
from __future__ import annotations

import json
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from streamlit.testing.v1 import AppTest

from charts import DisplayAxis, display_bars, equity, local_label, price_figure
from prepare_data import ARMS, HERE, POLICIES, ROOT, aggregate, column, digest, write_json


def presentation_checks(prices: pd.DataFrame, cohorts: pd.DataFrame, fills: pd.DataFrame,
                        calendar: pd.DataFrame, actions: pd.DataFrame, app: AppTest) -> dict:
    """Regression cases for geometry, genuine OHLC aggregation and persistent date controls."""
    history = prices.loc[prices.symbol.eq("TSLA")].sort_values("timestamp")
    action = actions.loc[actions.symbol.eq("TSLA")]
    book = cohorts.loc[cohorts.symbol.eq("TSLA") & cohorts.policy.eq("R07-PERSIST") & cohorts.arm.eq("S2C_RISK")]
    short = book.loc[book.side.eq("SHORT") & book.entry_at_utc.dt.year.eq(2021)].iloc[0].to_dict()
    assert local_label(short["entry_at_utc"]).startswith("2021-02-22 10:33")
    sample = history.loc[history.date.between("2021-02-19", "2021-03-02")]
    visible_actions = action.loc[action.date.between("2021-02-19", "2021-03-02")]
    bars, res, _ = display_bars(sample, calendar, visible_actions)
    assert res == "Intraday" and len(bars) == len(sample)
    physical = fills.loc[fills.account_id.eq(short["account_id"]) & fills.symbol.eq("TSLA")
                         & fills.effective_utc.between(bars.timestamp.min(), bars.end.max())]
    tick = time.perf_counter()
    packed = price_figure(bars, physical, short, visible_actions)
    normal_figure_seconds = time.perf_counter()-tick
    elapsed = price_figure(bars, physical, short, visible_actions, compressed=False)
    packed_data, elapsed_data = packed.to_dict(), elapsed.to_dict()
    layout = packed_data["layout"]
    assert not layout.get("title", {}).get("text") and not layout.get("annotations")
    assert layout["legend"]["y"] > 1 and layout["legend"]["yanchor"] == "bottom"
    assert layout["margin"]["t"] >= layout["legend"]["maxheight"] + 20
    assert np.array_equal(packed_data["data"][0]["x"], np.arange(len(bars)))
    assert pd.DatetimeIndex(elapsed_data["data"][0]["x"]).equals(pd.DatetimeIndex(bars.timestamp))
    volume = next(t for t in packed.select_traces() if isinstance(t, go.Bar)).to_plotly_json()
    candle_trace = next(t for t in packed.select_traces() if isinstance(t, go.Candlestick)).to_plotly_json()
    assert volume["marker"]["color"] == "#2563eb" and volume["opacity"] >= .75 and volume["yaxis"] == "y2"
    assert np.array_equal(volume["x"], candle_trace["x"]) and np.array_equal(volume["y"], bars.volume)
    assert layout["yaxis2"]["rangemode"] == "tozero"
    for figure in [packed, elapsed]:
        for side, color, shape in [("BUY", "#2563eb", "triangle-up"), ("SELL", "#e11d48", "triangle-down")]:
            trace = next(t for t in figure.select_traces() if isinstance(t, go.Scatter) and t.name == "Physical " + side).to_plotly_json()
            sourced = physical.loc[physical.physical_side.eq(side)]
            assert trace["marker"]["color"] == color and trace["marker"]["symbol"] == shape
            assert len(trace["x"]) == len(sourced) and np.allclose(trace["y"], sourced.external_price)
            assert [r[2] for r in trace["customdata"]] == [str(t) for t in sourced.effective_utc]
    # Friday→Monday source candles are adjacent ordinals, not newly generated prices.
    friday = np.flatnonzero(bars.date.to_numpy() == "2021-02-19")[-1]
    assert bars.date.iloc[friday+1] == "2021-02-22" and volume["x"][friday+1]-volume["x"][friday] == 1
    axis = DisplayAxis(bars, True, "Intraday")
    weekend = pd.Timestamp(year=2021, month=2, day=20, tz="UTC")
    assert isinstance(weekend, pd.Timestamp)
    gap_x, note = axis.point(weekend)
    assert gap_x is not None and "display x only" in note
    assert isinstance(gap_x, (float, np.floating)) and friday < gap_x < friday+1
    dst = history.loc[history.date.between("2021-03-12", "2021-03-15")]
    labels = [local_label(dst.loc[dst.date.eq(day)].iloc[0].timestamp) for day in ["2021-03-12", "2021-03-15"]]
    assert all("09:30" in x for x in labels) and labels[0].endswith("-05:00") and labels[1].endswith("-04:00")
    assert all("2021" in x for x in layout["xaxis2"]["ticktext"])
    # Independently compare one daily and one weekly candle with its actual source rows.
    daily, _, _ = display_bars(sample, calendar, visible_actions, "Daily")
    tick = time.perf_counter()
    weekly, active, _ = display_bars(history, calendar, action, "Auto")
    full_fig = price_figure(weekly, physical, short, action, resolution=active)
    full_figure_seconds = time.perf_counter()-tick
    assert active == "Weekly" and len(weekly) <= 1000
    assert weekly.timestamp.min() == history.timestamp.min() and weekly.end.max() == history.end.max()
    assert np.isclose(weekly.volume.sum(), history.volume.sum(), rtol=0, atol=1e-5)
    assert weekly.timestamp.dt.year.min() == 2021 and weekly.end.dt.year.max() == 2024
    for row in [daily.iloc[0], weekly.iloc[0]]:
        raw = history.loc[history.timestamp.ge(row.timestamp) & history.end.le(row.end)]
        for key, expected in {"open": raw.open.iloc[0], "high": raw.high.max(), "low": raw.low.min(), "close": raw.close.iloc[-1], "volume": raw.volume.sum()}.items():
            assert np.isclose(float(row[key]), float(expected), rtol=0, atol=1e-5)
    for split in action.loc[action.action_type.eq("SPLIT"), "date"]:
        assert not any(r["date"] < split <= str(r["end"].tz_convert("America/New_York").date()) for r in weekly.to_dict("records"))
    for requested in ["Intraday", "Daily"]:
        full, actual, note = display_bars(history, calendar, action, requested)
        assert actual == "Weekly" and note and full.end.max() == history.end.max()
    long = book.loc[book.side.eq("LONG") & book.unit_factor.eq(1)].iloc[0].to_dict()
    both = price_figure(weekly, physical, short, action, resolution="Weekly", other_trades=[long])
    for side, color in [("LONG", "#059669"), ("SHORT", "#9333ea")]:
        trace = next(t for t in both.select_traces() if isinstance(t, go.Scatter) and t.name == "Virtual " + side + " holding").to_plotly_json()
        assert trace["line"]["color"] == color and trace["line"]["dash"] == "dash" and trace["marker"]["symbol"] == "diamond-open"
    # Direct controls: exact disjoint interval, mode preservation, fit and whole-history presets.
    app.sidebar.selectbox[0].set_value("R07-PERSIST")
    app.sidebar.selectbox[1].set_value("S2C_RISK")
    app.run()
    app.selectbox(key="symbol_filter").set_value("TSLA")
    app.button(key="FormSubmitter:trade_filters-Apply filters").click().run()
    app.selectbox(key="trade").set_value(short["key"]).run()
    assert not app.exception
    app.button[0]  # Existing sidebar reset stays available.
    fit_button = next(b for b in app.button if b.label == "Fit selected holding")
    fit_button.click().run()
    fitted = (app.date_input(key="price_start").value, app.date_input(key="price_end").value)
    assert fitted == (date(2021, 2, 19), date(2021, 3, 2))
    app.date_input(key="price_start").set_value(date(2022, 1, 3))
    app.date_input(key="price_end").set_value(date(2022, 12, 30))
    app.button(key="FormSubmitter:price_dates-Apply dates").click().run()
    assert not app.exception
    app.radio(key="price_axis_mode").set_value("Real elapsed time").run()
    app.radio(key="price_kind").set_value("Raw close line").run()
    assert (app.date_input(key="price_start").value, app.date_input(key="price_end").value) == (date(2022, 1, 3), date(2022, 12, 30))
    another = next(k for k in book.key if k != short["key"])
    app.selectbox(key="trade").set_value(another).run()
    assert app.date_input(key="price_start").value == date(2022, 1, 3)
    # Invalid interval keeps the last valid applied year, and does not reset on a plot toggle.
    app.date_input(key="price_start").set_value(date(2023, 1, 3))
    app.date_input(key="price_end").set_value(date(2022, 12, 30))
    app.button(key="FormSubmitter:price_dates-Apply dates").click().run()
    assert not app.exception and any("Start date must" in e.value for e in app.error)
    assert app.session_state["price_applied_start"] == date(2022, 1, 3)
    app.selectbox(key="price_preset").set_value("1 year")
    next(b for b in app.button if b.label == "Use preset").click().run()
    year_start, year_end = app.date_input(key="price_start").value, app.date_input(key="price_end").value
    assert not app.exception and isinstance(year_start, date) and isinstance(year_end, date) and (year_end-year_start).days >= 364
    app.selectbox(key="price_preset").set_value("Full available history")
    tick = time.perf_counter()
    next(b for b in app.button if b.label == "Use preset").click().run()
    full_app_seconds = time.perf_counter()-tick
    assert not app.exception
    assert app.date_input(key="price_start").value == date(2021, 1, 4) and app.date_input(key="price_end").value == date(2024, 12, 31)
    assert any("weekly display bars" in x.value and "2024-12-31" in x.value for x in app.caption)
    app.selectbox(key="trade").set_value(short["key"]).run()
    next(b for b in app.button if b.label == "Fit selected holding").click().run()
    assert not app.exception and app.date_input(key="price_start").value == fitted[0]
    # Existing cache and source manifest are byte-identical, not merely numerically similar.
    before = json.loads((HERE / "validation/PRESENTATION_BEFORE.json").read_text())
    for name, expected in before["files"].items():
        assert digest(ROOT / name) == expected["sha256"]
    full_json, normal_json = full_fig.to_json(), packed.to_json()
    assert isinstance(full_json, str) and isinstance(normal_json, str)
    return {"status": "PASS", "cases": ["TSLA_SHORT_2021-02-22_1033_ET", "title-free layout/legend row", "weekend ordinal adjacency and display-only gap mapping", "elapsed timestamp/volume identity", "DST labels", "LONG/SHORT colors and physical BUY/SELL unchanged", "daily/weekly OHLCV and action splits", "manual disjoint/year/invalid date ranges", "cohort/mode date persistence and fit", "full 2021-2024 cache coverage, no truncation", "all existing cache SHA256 unchanged"],
        "normal_figure_seconds": normal_figure_seconds, "full_history_figure_and_aggregation_seconds": full_figure_seconds,
        "full_history_app_render_seconds": full_app_seconds, "full_history_display_bars": len(weekly),
        "full_history_source_bars": len(history), "source_first_date": str(history.date.min()), "source_last_date": str(history.date.max()),
        "full_history_figure_bytes": len(full_json.encode()), "normal_figure_bytes": len(normal_json.encode())}


def main() -> None:
    started = time.perf_counter()
    cache = HERE / "cache"
    build = json.loads((cache / "build.json").read_text())
    assert build["finance_status"] == "PASS", build
    daily = pd.read_parquet(cache / "daily.parquet")
    cohorts = pd.read_parquet(cache / "cohorts.parquet")
    fills = pd.read_parquet(cache / "fills.parquet")
    calendar = pd.read_parquet(cache / "calendar.parquet")
    risk = pd.read_parquet(cache / "risk_context.parquet") if (cache / "risk_context.parquet").exists() else pd.DataFrame()
    assert len(daily) == 12060 and daily.account_id.nunique() == 12
    assert set(zip(daily.policy, daily.arm)) == {(p, a) for p in POLICIES.values() for a in ARMS}
    assert daily.population.eq("MATCHED").all()
    for _, d in daily.groupby("account_id"):
        assert len(d) == 1005 and list(d.date) == list(pd.DatetimeIndex(calendar.index).strftime("%Y-%m-%d"))
        nav = column(d, "nav").to_numpy(float)
        assert np.allclose(d.net_return, nav / np.r_[100000., nav[:-1]] - 1, atol=1e-14)
        assert np.allclose(d.drawdown, nav / np.maximum.accumulate(np.r_[100000., nav])[1:] - 1, atol=1e-14)
    assert fills.external_price.gt(0).all() and fills.shares.ne(0).all()
    assert fills.effective.ge(fills.decision).all() and fills.posted.ge(fills.effective).all()
    assert cohorts.entry_at.ge(cohorts.decision).all() and cohorts.exit_at.ge(cohorts.entry_at).all()
    assert ((cohorts.direction > 0) == cohorts.side.eq("LONG")).all()
    assert ((fills.shares > 0) == fills.physical_side.eq("BUY")).all()
    assert len(cohorts) == build["cohorts"] and len(fills) == build["fills"]
    if len(risk):
        joined = cohorts.merge(risk, on=["origin", "ticker"], validate="many_to_one", suffixes=("", "_risk"))
        good = joined.join_status.eq("VERIFIED_ORIGINAL")
        assert joined.loc[good, "available"].le(joined.loc[good, "decision"]).all()
        assert joined.loc[good, "control_latest"].lt(joined.loc[good, "decision"]).all()
        assert joined.loc[good, "magnitude_c3"].ge(0).all()
        for arm in ARMS:
            assert joined.loc[good, arm].between(.5, 1.5).all()
    # ET conversion across actual DST boundary; never alter epoch identities.
    winter = pd.Timestamp("2021-03-12T14:33:00Z").tz_convert("America/New_York")
    summer = pd.Timestamp("2021-03-15T13:33:00Z").tz_convert("America/New_York")
    assert winter.hour == summer.hour == 9 and winter.strftime("%z") != summer.strftime("%z")
    prices = pd.read_parquet(cache / "prices_15m.parquet") if (cache / "prices_15m.parquet").exists() else pd.DataFrame()
    if len(prices):
        assert prices.observed_minutes.between(1, 15).all()
        assert not prices.duplicated(["symbol", "timestamp"]).any()
        assert prices.high.ge(prices[["open", "close"]].max(axis=1)).all()
        assert prices.low.le(prices[["open", "close"]].min(axis=1)).all()
        assert prices.end.sub(prices.timestamp).dt.total_seconds().eq((prices.observed_minutes-1)*60).all()
        assert fills.loc[fills.raw_bar_backed, "raw_open_residual"].abs().max() < 1e-7
    endpoint_backed = np.zeros(len(cohorts), dtype=bool)
    for symbol, group in cohorts.groupby("symbol"):
        bars = prices.loc[prices.symbol.eq(symbol)].sort_values("timestamp")
        if bars.empty:
            continue
        # Exact containment in a contiguous real-minute candle, never a causal nearest-time join.
        left = pd.DatetimeIndex(bars.timestamp).to_numpy(dtype="datetime64[ns]").astype(np.int64)
        right = pd.DatetimeIndex(bars.end).to_numpy(dtype="datetime64[ns]").astype(np.int64)
        backed = np.ones(len(group), dtype=bool)
        for key in ["entry_at_utc", "exit_at_utc"]:
            stamps = pd.DatetimeIndex(column(group, key)).to_numpy(dtype="datetime64[ns]").astype(np.int64)
            ix = np.searchsorted(left, stamps, side="right")-1
            backed &= (ix >= 0) & (stamps <= right[np.maximum(ix, 0)])
        endpoint_backed[group.index.to_numpy()] = backed
    # Minimal synthetic calendar-gap test checks aggregation mechanics, never chart data.
    example = pd.DataFrame({"ticker": ["QA"]*3,
        "timestamp": pd.to_datetime(["2021-01-04T14:30Z", "2021-01-04T14:31Z", "2021-01-04T14:33Z"]),
        "open": [10., 11., 13.], "high": [12., 13., 15.], "low": [9., 10., 12.],
        "close": [11., 12., 14.], "volume": [1., 2., 3.], "supplement": [False]*3})
    aggregated, _ = aggregate(example, calendar)
    assert len(aggregated) == 2 and list(aggregated.observed_minutes) == [2, 1]
    assert aggregated.iloc[0].open == 10 and aggregated.iloc[0].close == 12 and aggregated.iloc[0].volume == 3
    sources = json.loads((cache / "source_manifest.json").read_text())
    for row in sources["files"]:
        assert row["unchanged"] and digest(ROOT / row["path"]) == row["sha256_before"] == row["sha256_after"]
    # Actual app execution, every account and then a different specific cohort.
    st.cache_data.clear()
    initial = time.perf_counter()
    app = AppTest.from_file(str(HERE / "app.py"), default_timeout=60).run()
    initial_seconds = time.perf_counter() - initial
    assert not app.exception, [e.message for e in app.exception]
    assert len(app.get("plotly_chart")) >= 6
    timings = []
    for policy in POLICIES.values():
        for arm in ARMS:
            tick = time.perf_counter()
            app.sidebar.selectbox[0].set_value(policy)
            app.sidebar.selectbox[1].set_value(arm)
            app.run()
            assert not app.exception, [e.message for e in app.exception]
            assert len(app.get("plotly_chart")) >= 6
            selector = next(s for s in app.selectbox if s.label == "Selected cohort / holding interval")
            keys = list(selector.options)
            if len(keys) > 1:
                # AppTest .options are display labels; selecting index preserves true cohort key.
                selector.select_index(1).run()
                assert not app.exception, [e.message for e in app.exception]
            timings.append({"policy": policy, "arm": arm, "switch_and_select_seconds": time.perf_counter()-tick})
    # Empty filter and reset are functional, not a silent missing chart.
    app.text_input(key="search").input("NO_SUCH_ARCHIVED_TICKER")
    app.button(key="FormSubmitter:trade_filters-Apply filters").click().run()
    assert not app.exception and any("No archived cohort" in x.value for x in app.info)
    next(b for b in app.button if b.label == "Reset trade filters").click().run()
    assert not app.exception and len(app.get("plotly_chart")) >= 6
    selector = next(s for s in app.selectbox if s.label == "Selected cohort / holding interval")
    select_times = []
    for index in range(min(4, len(selector.options))):
        tick = time.perf_counter()
        selector.select_index(index).run()
        assert not app.exception
        select_times.append(time.perf_counter()-tick)
        selector = next(s for s in app.selectbox if s.label == "Selected cohort / holding interval")
    presentation = presentation_checks(prices, cohorts, fills, calendar, pd.read_parquet(cache / "actions.parquet"), app)
    # Run unchanged app with deliberately absent optional cached data in a temporary namespace.
    with tempfile.TemporaryDirectory(prefix="hf20-explorer-qa-") as temp:
        folder = Path(temp)
        (folder / "app.py").write_text((HERE / "app.py").read_text())
        (folder / "cache").mkdir()
        for path in cache.iterdir():
            if path.name not in {"risk_context.parquet", "actions.parquet", "prices_15m.parquet"} and path.is_file():
                (folder / "cache" / path.name).symlink_to(path)
        st.cache_data.clear()
        absent = AppTest.from_file(str(folder / "app.py"), default_timeout=60).run()
        assert not absent.exception, [e.message for e in absent.exception]
        assert any("NOT_JOINABLE" in x.value for x in absent.warning)
        assert any("No real OHLCV" in x.value for x in absent.warning)
    # Portable, entirely offline presentation snapshot with real overview and selected trade.
    exports = HERE / "exports"
    exports.mkdir(exist_ok=True)
    r = cohorts.loc[cohorts.policy.eq("R07-PERSIST") & cohorts.arm.eq("S2C_RISK")].iloc[0].to_dict()
    start = str((r["entry_at_utc"]-pd.Timedelta(days=2)).date())
    end = str((r["exit_at_utc"]+pd.Timedelta(days=2)).date())
    bars = prices.loc[prices.symbol.eq(r["symbol"]) & prices.date.between(start, end)].head(1000)
    physical = fills.loc[fills.account_id.eq(r["account_id"]) & fills.symbol.eq(r["symbol"])
                         & fills.effective_utc.ge(pd.Timestamp(start, tz="UTC")) & fills.effective_utc.lt(pd.Timestamp(end, tz="UTC")+pd.Timedelta(days=1))].head(150)
    actions = pd.read_parquet(cache / "actions.parquet")
    actions = actions.loc[actions.symbol.eq(r["symbol"]) & actions.date.between(start, end)]
    fig = price_figure(bars, physical, r, actions)
    nav, dd = equity(daily.loc[daily.policy.eq("R07-PERSIST")])
    header = """<!doctype html><meta charset='utf-8'><title>HF20 archived trade illustration</title>
    <body style='font:16px Arial;background:#f8fafc;color:#172033;max-width:1300px;margin:32px auto'>
    <h1>HF20 · Frozen final-three illustration</h1><p>R07-PERSIST / S2C_RISK detail; four independent MATCHED $100k accounts, 2021–2024.</p>
    <p>Repeated-use survivor sample, hypothetical costs, retrospective action complications; no Stage 6 audit or fresh OOS confirmation.
    Filled triangles are physical BUY/SELL portions; dashed teal LONG / purple SHORT segment is a virtual cohort entry VWAP → last exit, not a physical paired trade or market series.
    Raw-share OHLC, New York axis / UTC ledger. S2-C predicts entry-only 240-minute endpoint absolute log movement, not direction or multiday variance.</p>"""
    (exports / "presentation.html").write_text(header + nav.to_html(full_html=False, include_plotlyjs=True)
        + dd.to_html(full_html=False, include_plotlyjs=False) + "<h2>" + r["symbol"] + " — archived simulated executions</h2>"
        + fig.to_html(full_html=False, include_plotlyjs=False) + "</body>")
    cache_bytes = sum(p.stat().st_size for p in cache.rglob("*") if p.is_file())
    artifact_bytes = sum(p.stat().st_size for p in HERE.rglob("*") if p.is_file() and "__pycache__" not in str(p))
    assert artifact_bytes <= 150_000_000
    result = {"status": "PASS", "checks": ["12 canonical accounts/calendar/returns/DD", "physical and virtual timing/sign identities", "original forecasts/exact causal availability", "DST conversion", "OHLC/gap-split aggregation", "source before/after hashes", "12-account AppTest renders and selections", "empty filters/reset", "missing optional panels", "offline HTML export", "150MB budget"],
        "initial_app_render_seconds": initial_seconds, "trade_selection_seconds": select_times,
        "median_trade_selection_seconds": float(np.median(select_times)), "account_interactions": timings,
        "cache_bytes": cache_bytes, "total_artifact_bytes_before_QA_receipt": artifact_bytes,
        "export_bytes": (exports / "presentation.html").stat().st_size,
        "source_files_rehashed": len(sources["files"]), "qa_seconds": time.perf_counter()-started,
        "cohorts_with_real_entry_and_exit_minute_backing": int(endpoint_backed.sum()),
        "cohorts_without_endpoint_chart_backing_retained": int((~endpoint_backed).sum()),
        "presentation": presentation,
        "measurement_scope": "AppTest Python render including chart serialization; browser visual inspection/HTTP startup recorded separately"}
    write_json(HERE / "QA.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    main()
