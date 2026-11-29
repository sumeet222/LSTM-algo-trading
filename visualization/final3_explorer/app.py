"""Offline visual explorer of the frozen HF20 final-three matched accounts."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from charts import COLORS, display_bars, equity, et, price_figure, style
from prepare_data import ARMS, POLICIES, column, dates_et, numeric

HERE = Path(__file__).resolve().parent
CACHE = HERE / "cache"
CONFIG = {"displaylogo": False, "toImageButtonOptions": {"format": "png", "scale": 2}}
DESCRIPTIONS = {
    "R01-A": "6-minus-1-month momentum · weekly selection · original V3 conservative / H85 · dynamic exits · ≤10 sessions",
    "M04-T480": "Confirmed opening-gap continuation · original V2 · fixed 480 scheduled trading minutes, subject to native risk exits",
    "R07-PERSIST": "Volatility compression / channel breakout · conservative / H85 · two distinct valid completed-daily channel-failure checks · ≤10 sessions",
}


@st.cache_data(show_spinner=False)
def load(name: str) -> pd.DataFrame:
    path = CACHE / (name + ".parquet")
    return pd.read_parquet(path) if path.exists() else pd.DataFrame()


@st.cache_data(show_spinner=False, max_entries=24)
def price_window(symbol: str, start: str, end: str) -> pd.DataFrame:
    path = CACHE / "prices_15m.parquet"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_parquet(path, filters=[("symbol", "==", symbol), ("date", ">=", start), ("date", "<=", end)]).sort_values("timestamp")


@st.cache_data(show_spinner=False, max_entries=24)
def price_history(symbol: str) -> pd.DataFrame:
    """Read one stock from the existing compact cache, never the original archive."""
    path = CACHE / "prices_15m.parquet"
    return pd.read_parquet(path, filters=[("symbol", "==", symbol)]).sort_values("timestamp") if path.exists() else pd.DataFrame()


def set_price_dates(start: date, end: date, locked: bool) -> None:
    for key, value in {"price_start": start, "price_end": end,
                       "price_applied_start": start, "price_applied_end": end,
                       "price_dates_locked": locked}.items():
        st.session_state[key] = value


def date_controls(trade: dict, calendar: pd.DataFrame, history: pd.DataFrame) -> tuple[str, str]:
    """Keep applied custom dates stable across plot/cohort changes within one stock/book."""
    dates = [str(x.date()) for x in pd.DatetimeIndex(calendar.index)]
    first = str(trade["entry_at_utc"].tz_convert("America/New_York").date())
    last = str(trade["exit_at_utc"].tz_convert("America/New_York").date())
    low = date.fromisoformat(str(history.date.min()) if len(history) else dates[0])
    high = date.fromisoformat(str(history.date.max()) if len(history) else dates[-1])
    fit_start = max(low, min(high, date.fromisoformat(dates[max(0, dates.index(first)-1)] if first in dates else first)))
    fit_end = max(fit_start, min(high, date.fromisoformat(dates[min(len(dates)-1, dates.index(last)+1)] if last in dates else last)))
    context = str(trade["account_id"]) + "|" + str(trade["symbol"])
    if (st.session_state.get("price_nav_context") != context
        or (st.session_state.get("price_nav_cohort") != trade["key"] and not st.session_state.get("price_dates_locked", False))):
        set_price_dates(fit_start, fit_end, False)
    elif "price_start" not in st.session_state or "price_end" not in st.session_state:
        # Streamlit removes hidden widget keys after an empty trade filter; applied dates survive.
        set_price_dates(st.session_state["price_applied_start"], st.session_state["price_applied_end"],
                       bool(st.session_state.get("price_dates_locked", False)))
    st.session_state["price_nav_context"] = context
    st.session_state["price_nav_cohort"] = trade["key"]
    if history.empty:
        st.warning("Price history coverage is unavailable; date bounds below use XNYS metadata only. No multi-year price coverage is claimed.")
    else:
        st.caption(f"Local raw-price history: {low}–{high}. Dates are market dates in America/New_York.")
    c = st.columns([2, 1, 1])
    preset = c[0].selectbox("Price range preset", ["Selected holding", "1 month", "3 months", "1 year", "Full available history"] + [str(y) for y in range(low.year, high.year+1)], key="price_preset")
    apply_preset = c[1].button("Use preset", width="stretch")
    fit = c[2].button("Fit selected holding", width="stretch")
    if fit or (apply_preset and preset == "Selected holding"):
        set_price_dates(fit_start, fit_end, False)
    elif apply_preset:
        if preset == "Full available history":
            start, end = low, high
        elif preset.isdigit():
            start, end = max(low, date(int(preset), 1, 1)), min(high, date(int(preset), 12, 31))
        else:
            offset = pd.DateOffset(months={"1 month": 1, "3 months": 3, "1 year": 12}[preset])
            high_stamp = pd.Timestamp(high)
            if not isinstance(high_stamp, pd.Timestamp):
                raise ValueError("Invalid archive coverage endpoint")
            latest_start = date.fromisoformat(str((high_stamp-offset+pd.Timedelta(days=1)).date()))
            start = max(low, min(fit_start, latest_start))
            end = min(high, date.fromisoformat(str((pd.Timestamp(start)+offset-pd.Timedelta(days=1)).date())))
        set_price_dates(start, end, True)
    with st.form("price_dates"):
        c = st.columns(2)
        start_input = c[0].date_input("Start date (ET)", min_value=low, max_value=high, key="price_start")
        end_input = c[1].date_input("End date (ET)", min_value=low, max_value=high, key="price_end")
        submitted = st.form_submit_button("Apply dates", width="stretch")
    if submitted:
        if isinstance(start_input, date) and isinstance(end_input, date) and start_input <= end_input:
            st.session_state["price_applied_start"] = start_input
            st.session_state["price_applied_end"] = end_input
            st.session_state["price_dates_locked"] = True
        else:
            st.error("Start date must be on or before End date. The last valid applied interval is still shown.")
    return str(st.session_state["price_applied_start"]), str(st.session_state["price_applied_end"])


def chart(fig: go.Figure, caption: str) -> None:
    st.plotly_chart(fig, width="stretch", config=CONFIG)
    st.caption(caption)


def reset() -> None:
    for key in ["trade", "symbol_filter", "year_filter", "side_filter", "result_filter", "exit_filter", "search", "custom_window", "scope", "price_nav_context"]:
        st.session_state.pop(key, None)


def main() -> None:
    st.set_page_config(page_title="HF20 · Final Three", page_icon="◈", layout="wide")
    st.markdown("""<style>.block-container{padding-top:2rem;max-width:1550px}
    [data-testid=stMetric]{border:1px solid #94a3b840;border-radius:12px;padding:12px}
    [data-testid=stMetricValue]{font-size:1.55rem}
    [data-testid=stCaptionContainer]{line-height:1.45}h1{letter-spacing:-1.2px}
    </style>""", unsafe_allow_html=True)
    st.caption("HF20 RESEARCH ARCHIVE   /   TRACK 2   /   2021—2024")
    st.title("Three policies. Twelve separate accounts.")
    st.markdown("Explore the saved equity paths, simulated fills and entry-only magnitude sizing behind the frozen final slate.")
    if not (CACHE / "build.json").exists():
        st.error("Cache absent. Run `.venv/bin/python visualization/final3_explorer/prepare_data.py` from the repository root.")
        st.stop()
    build = json.loads((CACHE / "build.json").read_text())
    if build.get("finance_status") != "PASS":
        st.error("PARITY_HOLD — financial views disabled: " + build.get("error", "Unverified cache"))
        st.stop()
    with st.sidebar:
        st.header("Explore the archive")
        policy = st.selectbox("Frozen policy", list(POLICIES.values()), index=2, on_change=reset)
        arm = st.selectbox("Sizing account", ARMS, index=3, on_change=reset)
        st.caption(DESCRIPTIONS[policy])
        st.divider()
        st.button("Reset trade filters", on_click=reset, width="stretch")
        st.caption("Local files only · no model inference · no strategy replay")
        st.caption(f"Cache {build.get('cache_bytes', 0)/1e6:.2f} MB / 150 MB limit")
    st.warning("Retrospective illustrations of archived simulated trades. Repeatedly investigated 2021–2024, fixed 20-survivor U.S. equity universe; hypothetical costs, historical-action complications and no independent Stage 6 execution audit. No live trades, broker fills or fresh out-of-sample confirmation.", icon="⚠️")
    accounts, daily, metrics = load("accounts"), load("daily"), load("metrics")
    account = accounts.loc[accounts.policy.eq(policy) & accounts.arm.eq(arm)].iloc[0]
    account_id = str(account.account_id)
    selected_metrics = metrics.loc[metrics.account_id.eq(account_id)].iloc[0]
    ribbon = st.columns(5)
    for c, label, value in zip(ribbon, ["Active policy", "Initial capital", "Terminal NAV", "Net P&L", "Saved sessions"],
                               [policy, "$100,000", f"${numeric(account.final_NAV_USD):,.2f}", f"${numeric(account.net_PnL_USD):+,.2f}", "1,005"]):
        c.metric(label, value)
    st.caption(DESCRIPTIONS[policy] + "  |  " + arm + " · MATCHED · " + account_id)
    overview, trades_tab, risk_tab, info = st.tabs(["Equity & comparison", "Trade on price", "Risk & accounting", "Sources & methodology"])
    full_caption = f"2021-01-04–2024-12-31 · {policy} · MATCHED {build['run_id']} · full-book daily close NAV in USD · XNYS session dates / New York · saved account marks"
    with overview:
        left, right = st.columns([3, 1])
        with left:
            st.subheader("Compare the four sizing paths")
        with right:
            compare_all = st.checkbox("Show all three policies", value=False)
        table = metrics.copy() if compare_all else metrics.loc[metrics.policy.eq(policy)].copy()
        cols = ["policy", "arm", "final_NAV", "net_PnL_USD", "Sharpe", "Sortino", "annual_volatility", "max_drawdown", "ES95_loss", "turnover_over_mean_NAV", "physical_order_count", "total_cost_USD", "mean_RTH_gross_fraction"]
        percent_cols = ["annual_volatility", "max_drawdown", "ES95_loss", "mean_RTH_gross_fraction"]
        for k in percent_cols:
            table[k] = column(table, k)*100
        labels = {"final_NAV":"NAV ($)", "net_PnL_USD":"Net ($)", "Sharpe":"Sharpe", "Sortino":"Sortino",
                  "annual_volatility":"Vol / yr (%)", "max_drawdown":"Max DD (%)", "ES95_loss":"ES95 (%)",
                  "turnover_over_mean_NAV":"Turnover (×)", "physical_order_count":"Orders", "total_cost_USD":"Costs ($)",
                  "mean_RTH_gross_fraction":"RTH gross (%)"}
        st.dataframe(table[cols], hide_index=True, width="stretch", column_config={
            k: st.column_config.NumberColumn(labels[k], format="%d" if k == "physical_order_count" else "%.2f" if k in ["final_NAV", "net_PnL_USD", "total_cost_USD"] else "%.3f") for k in cols[2:]})
        st.caption("Volatility, drawdown, ES95 and exposure shown in percent. Turnover = executed side-notional / mean daily NAV. RTH gross measures filled virtual lots, not physically netted gross. Each arm has its own $100k funded path.")
        st.caption("MATCHED refers to common opportunity readiness across sizing arms within a policy. M04 retains its original MICRO_PRO execution-cost mode; R01/R07 retain RETAIL_CONSERVATIVE/H85. Cross-policy comparisons are descriptive.")
        c1, c2 = st.columns([1, 3])
        year = c1.selectbox("Equity display year", ["All", "2021", "2022", "2023", "2024"])
        shade = c2.checkbox("Shade alternate years", value=True)
        nav_fig, dd_fig = equity(daily.loc[daily.policy.eq(policy)], year, shade)
        chart(nav_fig, full_caption + " · year filtering never rebases NAV")
        chart(dd_fig, full_caption + " · peak includes original $100k; full-period peak retained under year filter")
        controls = metrics.loc[metrics.policy.eq(policy)].set_index("arm")
        delta = numeric(controls.loc["S2C_RISK", "net_PnL_USD"]) - numeric(controls.loc["ROLLING_RISK", "net_PnL_USD"])
        if policy == "R07-PERSIST":
            a = accounts.loc[accounts.policy.eq(policy)].set_index("arm")
            action_delta = numeric(a.loc["S2C_RISK", "gross_action_value_USD"]) - numeric(a.loc["ROLLING_RISK", "gross_action_value_USD"])
            price_delta = numeric(a.loc["S2C_RISK", "gross_signed_price_PnL_USD"]) - numeric(a.loc["ROLLING_RISK", "gross_signed_price_PnL_USD"])
            cost_delta = numeric(controls.loc["S2C_RISK", "total_cost_USD"]) - numeric(controls.loc["ROLLING_RISK", "total_cost_USD"])
            st.info(f"S2C versus rolling: net {delta:+.2f} USD = price {price_delta:+.2f} + signed actions {action_delta:+.2f} − extra costs {cost_delta:.2f}. This small, action-sensitive difference is not evidence of uniform risk improvement. Only 60 funded cohorts per arm.")
        elif policy == "R01-A":
            st.info("S2C loses less than EQUAL, but has a worse maximum drawdown and loses more than both classical risk controls.")
        else:
            st.info("S2C worsens net results versus EQUAL and rolling. These frozen policies are not presented as globally best algorithms.")
    with trades_tab:
        st.subheader("Inspect an archived holding")
        cohorts = load("cohorts")
        book = cohorts.loc[cohorts.account_id.eq(account_id)].copy()
        with st.form("trade_filters"):
            c = st.columns(4)
            symbol = c[0].selectbox("Stock", ["All"] + sorted(book.symbol.unique()), key="symbol_filter")
            trade_year = c[1].selectbox("Entry year", ["All", "2021", "2022", "2023", "2024"], key="year_filter")
            side = c[2].selectbox("Virtual side", ["All", "LONG", "SHORT"], key="side_filter")
            result = c[3].selectbox("Allocated cohort outcome", ["All", "Winner", "Loser"], key="result_filter")
            c = st.columns(3)
            exit_reason = c[0].selectbox("Final recorded cause", ["All"] + sorted(book.cause.unique()), key="exit_filter")
            scope = c[1].selectbox("Trade list", ["All archived cohorts", "Illustrative showcase"], key="scope")
            search = c[2].text_input("Search ticker / cohort ID", key="search")
            st.form_submit_button("Apply filters", width="stretch")
        filtered = book
        if symbol != "All": filtered = filtered.loc[filtered.symbol.eq(symbol)]
        if trade_year != "All": filtered = filtered.loc[filtered.entry_at_utc.dt.year.eq(int(trade_year))]
        if side != "All": filtered = filtered.loc[filtered.side.eq(side)]
        if result != "All": filtered = filtered.loc[filtered.cash_pnl.gt(0) if result == "Winner" else filtered.cash_pnl.lt(0)]
        if exit_reason != "All": filtered = filtered.loc[filtered.cause.eq(exit_reason)]
        if search: filtered = filtered.loc[(filtered.symbol + " " + filtered.key).str.contains(search, case=False, regex=False)]
        showcase = load("showcase")
        if scope == "Illustrative showcase":
            # Canonical origin/ticker keys transfer illustrations to other arms only if funded there.
            keys = set(showcase.loc[showcase.policy.eq(policy), "key"].str.split("|", n=1).str[1])
            filtered = filtered.loc[filtered.key.str.split("|", n=1).str[1].isin(keys)]
        st.caption(f"{len(filtered):,} of {len(book):,} virtual cohorts. Filters affect this detail view only; equity remains the full funded book. Showcase examples are deterministically cherry-picked for explanation, not representative evidence.")
        if filtered.empty:
            st.info("No archived cohort matches these filters. Reset filters to explore the full account.")
        else:
            labels = {str(r["key"]): f"{r['symbol']} · {r['side']} · {r['entry_at_utc'].tz_convert('America/New_York').isoformat(sep=' ', timespec='minutes')} · {r['cause']} · cohort ${r['cash_pnl']:+.2f}" for r in filtered.to_dict("records")}
            default_keys = list(showcase.loc[showcase.policy.eq(policy), "key"])
            options = list(labels)
            preferred = next((k for k in options if k.split("|", 1)[-1] in {d.split("|", 1)[-1] for d in default_keys}), options[0])
            if st.session_state.get("trade") not in options:
                st.session_state["trade"] = preferred
            chosen = st.selectbox("Selected cohort / holding interval", options, format_func=lambda k: labels[k], key="trade")
            trade = filtered.loc[filtered.key.eq(chosen)].iloc[0].to_dict()
            calendar = load("calendar")
            history = price_history(str(trade["symbol"]))
            required = {"date", "timestamp", "end", "open", "high", "low", "close", "volume", "observed_minutes", "quality", "action_flag"}
            if len(history) and not required.issubset(history.columns):
                st.warning("Price view unavailable: cache columns missing: " + ", ".join(sorted(required-set(history.columns))))
                history = pd.DataFrame()
            start, end = date_controls(trade, calendar, history)
            c = st.columns([1, 1, 1])
            candle = c[0].radio("Price", ["Candlesticks", "Raw close line"], horizontal=True, key="price_kind") == "Candlesticks"
            events = c[1].checkbox("Origin / decision events", value=True)
            segment = c[2].checkbox("Virtual holding segment", value=True)
            compressed = st.radio("Time axis", ["Compress gaps between observed candles", "Real elapsed time"], horizontal=True, key="price_axis_mode") == "Compress gaps between observed candles"
            requested_resolution = st.selectbox("Price resolution", ["Auto", "Intraday", "Daily", "Weekly"], key="price_resolution")
            source = history.loc[history.date.between(start, end)] if len(history) else history
            actions = load("actions")
            visible_actions = actions.loc[actions.symbol.eq(trade["symbol"]) & actions.date.between(start, end)] if len(actions) else pd.DataFrame(columns=["date", "action_type"])
            bars, resolution, notice = display_bars(source, calendar, visible_actions, requested_resolution)
            if notice:
                st.info(notice)
            expected_sessions = sum(start <= str(x.date()) <= end for x in pd.DatetimeIndex(calendar.index))
            st.caption(f"Applied interval {start}–{end} · {source.date.nunique() if len(source) else 0}/{expected_sessions} XNYS sessions with observations · {len(source):,} saved intraday bars → {len(bars):,} {resolution.lower()} display bars. Entire applied interval is represented; no first-1,000-bar truncation.")
            if compressed:
                st.caption("Compressed trading-bar axis: elapsed time between bars is not proportional; no missing candles were filled. Fractional event positions are display coordinates only; true ET/UTC times remain in hover. Aggregated markers use their containing observed daily/weekly bar.")
            else:
                st.caption("Real elapsed time: original UTC timestamps set spacing; tick labels and hover show New York time. Overnight, holiday and source gaps retain elapsed spacing.")
            fills = load("fills")
            physical_dates = pd.Series(dates_et(fills.effective_utc), index=fills.index)
            physical = fills.loc[fills.account_id.eq(account_id) & fills.symbol.eq(trade["symbol"])
                                 & physical_dates.between(start, end)]
            total_physical = len(physical)
            if len(physical) > 150:
                marker_page = st.number_input("Physical-fill page · ≤150 markers", min_value=1, max_value=(len(physical)-1)//150+1, value=1, key=f"markers:{account_id}:{trade['symbol']}:{start}:{end}")
                physical = physical.iloc[(marker_page-1)*150:marker_page*150]
            st.caption(f"Physical fills in applied interval: {total_physical:,}; selected marker page: {len(physical):,} portions. Every original fill remains in the ledger.")
            if bars.empty:
                st.warning("No real OHLCV in this window. Physical executions and true ledger P&L remain available; no market candles have been fabricated.")
            context = load("risk_context")
            joined = context.loc[context.origin.eq(trade["origin"]) & context.ticker.eq(trade["ticker"])] if len(context) else pd.DataFrame()
            if len(joined) == 1 and joined.iloc[0].join_status == "VERIFIED_ORIGINAL":
                trade["forecast_available_utc"] = pd.to_datetime(int(joined.iloc[0].available)*60, unit="s", utc=True)
            st.subheader(str(trade["symbol"]) + " — archived simulated executions")
            fig = price_figure(bars, physical, trade, visible_actions, candle, events, segment, compressed, resolution)
            chart(fig, f"{start}–{end} · {policy}/{arm} · MATCHED {account_id} · raw-share observations and execution prices, USD · New York axes / UTC identity in hover · physical buys/sells can serve several opposing virtual lots")
            meta = fig.to_dict()["layout"]["meta"]
            if meta["omitted_display_points"]:
                st.caption(f"{meta['omitted_display_points']} overlay endpoints/events could not be placed safely inside these observed bars and are omitted from the chart; ledger records remain visible. Fit selected holding to return to its context.")
            st.caption("Filled triangles = simulated physical BUY/SELL portions, not inferred long/short entries. Dashed open-diamond holding = teal LONG or purple SHORT, using verified virtual side; entry VWAP → last virtual exit, not a market series or full partial-inventory path. Holding shading is confined to price. Split-crossing price segments remain suppressed. PER_TRADE_NET_PNL_UNAVAILABLE at physical-order level.")
            if len(bars):
                st.caption(f"{int(bars.quality.str.startswith('PARTIAL').sum()):,} display candles have partial source coverage; missing minutes/sessions are not filled. Raw-share basis; weekly candles split at action dates. Dividends/splits are retrospective annotations, not alpha.")
            st.download_button("Export this chart · offline HTML", fig.to_html(include_plotlyjs=True).encode(), file_name="hf20_trade.html", mime="text/html")
            summary = st.columns(4)
            for c, label, value in zip(summary, ["Virtual side / requested", "Realized hold", "Allocated cohort net", "Final recorded cause"],
                [f"{trade['side']} / {trade['requested']} shares", f"{trade['scheduled_minutes']:,} scheduled min", f"${trade['cash_pnl']:+,.2f}", trade["cause"]]):
                c.metric(label, value)
            st.caption("Requested shares are saved intent, not an inferred physical position. Cohort net is the engine-allocated lifetime price + actions − costs − borrow − funding; reconciles in aggregate. Entry/exit prices alone cannot reproduce it.")
            st.subheader("Magnitude, then size — direction comes from the policy")
            if joined.empty or joined.iloc[0].join_status != "VERIFIED_ORIGINAL":
                st.warning("NOT_JOINABLE — exact verified original forecast identity is unavailable. No nearest-time match, imputation or reforecasting.")
            else:
                risk = joined.iloc[0]
                st.metric("Saved S2-C calibrated endpoint |log return| · 240 scheduled minutes", f"{risk.magnitude_c3*10000:.2f} bps")
                st.caption("Magnitude only: dimensionless absolute log movement ×10,000. No directional sign or ten-day variance interpretation. Frozen F21–F24 C-A FT16/CLOCK/C3; source archive verified against the executed entry-risk tensor.")
                all_sizes = cohorts.loc[cohorts.policy.eq(policy) & cohorts.origin.eq(trade["origin"]) & cohorts.ticker.eq(trade["ticker"]) & cohorts.direction.eq(trade["direction"])]
                context_rows = []
                for a in ARMS:
                    actual = all_sizes.loc[all_sizes.arm.eq(a)]
                    context_rows.append({"arm": a, "saved_multiplier": numeric(risk[a]),
                        "saved_risk_log_units": None if a == "EQUAL" else numeric(risk[{"ROLLING_RISK":"rolling", "EWMA_RISK":"ewma", "S2C_RISK":"magnitude_c3"}[a]]),
                        "requested_shares": int(actual.requested.iloc[0]) if len(actual) == 1 else None,
                        "entry_notional_raw_USD": numeric(actual.entry_notional_raw_USD.iloc[0]) if len(actual) == 1 else None,
                        "funded_join": "EXACT_ORIGIN_TICKER_DIRECTION" if len(actual) == 1 else "NOT_FUNDED_OR_NOT_JOINABLE"})
                st.dataframe(pd.DataFrame(context_rows), hide_index=True, width="stretch")
                st.caption(f"Origin {trade['origin_utc']} · issued {risk.issued_at} · latest complete source {risk.source_latest_completed} · assumed available {pd.to_datetime(int(risk.available)*60, unit='s', utc=True)} · saved entry decision {trade['decision_utc']}. EQUAL has no risk input. Desired pre-cap USD unavailable; requested shares and executed virtual entry notional are saved. Differing funded paths mean different holdings.")
                series = context.loc[context.symbol.eq(trade["symbol"])].sort_values("origin")
                small = go.Figure(go.Scatter(x=et(series.origin_utc), y=series.magnitude_c3*10000, mode="markers", marker=dict(color="#f59e0b", size=5), name="Saved magnitude at funded origins"))
                small.update_yaxes(title="Endpoint |log return| · bps")
                chart(style(small, "Saved magnitudes at archived entry origins", 230), f"2021–2024 · {trade['symbol']} · original forecasts at funded final-three entry keys, deduplicated across arms/policies · ET · no directional color · no inference")
            if policy in ("R01-A", "R07-PERSIST"):
                st.info("Entry-only short-horizon magnitude proxy; not validated full-hold variance. The 240 scheduled-minute LSTM endpoint is shorter than many realized R01/R07 holds, which can reach ten sessions.")
            else:
                st.caption("The magnitude endpoint is 240 scheduled minutes; the native M04-T480 holding rule is 480 scheduled minutes. These are different horizons.")
            with st.expander("Saved physical portions, virtual exits, and searchable cohort table"):
                st.dataframe(physical, hide_index=True, width="stretch")
                portions = load("exit_portions")
                partials = portions.loc[portions.lot.eq(chosen)] if len(portions) else pd.DataFrame()
                if len(partials):
                    st.caption("Saved dynamic virtual exit portions; external flag does not identify a one-to-one physical order. Remaining inventory is not reconstructed.")
                    st.dataframe(partials, hide_index=True, width="stretch")
                else:
                    st.caption("No saved dynamic exit tape for this cohort (fixed M04 partial path is unavailable). First/last times do not imply a single fill.")
                pages = max(1, (len(filtered)-1)//200+1)
                table_page = st.number_input("Cohort table page · 200 rows", min_value=1, max_value=pages, value=1)
                st.dataframe(filtered.iloc[(table_page-1)*200:table_page*200][["key", "symbol", "side", "entry_at_utc", "exit_at_utc", "entry_price", "exit_price", "scheduled_minutes", "cash_pnl", "gross_signed_price_pnl", "gross_action_cash", "cause"]], hide_index=True, width="stretch")
    with risk_tab:
        d = daily.loc[daily.account_id.eq(account_id)].copy()
        exposure = go.Figure()
        for key, label, color in [("RTH_virtual_gross_fraction", "RTH filled virtual gross / NAV", "#f59e0b"), ("close_physical_net_fraction", "Close signed physical net / NAV", "#06b6d4"), ("RTH_spendable_cash_proxy", "RTH spendable cash proxy / NAV", "#64748b")]:
            exposure.add_trace(go.Scatter(x=d.date, y=column(d, key)*100, name=label, line=dict(color=color, width=1.5)))
        exposure.update_yaxes(title="% of contemporaneous NAV")
        chart(style(exposure, "Exposure and cash · distinct from P&L"), full_caption + " · RTH integrals and close signed physical value; cash proxy is not reservation-complete buying power")
        costs = go.Figure()
        for key, label in [("commission", "Commission"), ("friction", "Embedded concession + impact"), ("borrow", "Borrow"), ("funding", "Funding")]:
            costs.add_trace(go.Scatter(x=d.date, y=column(d, key), stackgroup="cost", name=label))
        costs.update_yaxes(title="Cumulative USD · already in NAV")
        chart(style(costs, "Modeled costs · counted once"), full_caption + " · saved cumulative costs; concessions are embedded in executed prices, never subtracted again")
        c = load("cohorts")
        c = c.loc[c.account_id.eq(account_id)]
        axis = st.radio("Allocated lifetime attribution", ["Ticker", "Virtual side", "Final cause", "Exit year"], horizontal=True)
        key = {"Ticker": "symbol", "Virtual side": "side", "Final cause": "cause", "Exit year": "exit_year"}[axis]
        c = c.copy(); c["exit_year"] = c.exit_at_utc.dt.year.astype(str)
        attribution = c.groupby(key).cash_pnl.sum().sort_values()
        fig = go.Figure(go.Bar(x=attribution.index.astype(str), y=attribution.to_numpy(), marker_color=["#14b8a6" if v >= 0 else "#f43f5e" for v in attribution]))
        fig.update_yaxes(title="Allocated net USD")
        chart(style(fig, "Who contributed? · saved cohort allocation"), full_caption + " · lifetime virtual-cohort net, reconciled to full account; exit-year attribution differs from calendar-year NAV P&L; action credits are not standalone alpha")
        annual = metrics.loc[metrics.policy.eq(policy)]
        st.dataframe(annual[["arm", "gross_price_PnL_USD", "action_value_USD", "commission_USD", "print_concession_USD", "impact_USD", "borrow_USD", "funding_USD", "total_cost_USD", "net_PnL_USD"]], hide_index=True, width="stretch")
        with st.expander("Full physical execution ledger · includes special-asset disposals"):
            ledger = load("fills")
            ledger = ledger.loc[ledger.account_id.eq(account_id)]
            name = st.selectbox("Physical ledger symbol", ["All"] + sorted(ledger.symbol.unique()))
            if name != "All":
                ledger = ledger.loc[ledger.symbol.eq(name)]
            st.caption(f"{len(ledger):,} actual saved fill portions; {int((~ledger.raw_bar_backed).sum())} without chart-minute backing. Special OGN disposals remain included in full account accounting, without invented candles or cohort linkage.")
            page = st.number_input("Physical ledger page · 200 rows", min_value=1, max_value=max(1, (len(ledger)-1)//200+1), value=1)
            st.dataframe(ledger.iloc[(page-1)*200:page*200], hide_index=True, width="stretch")
    with info:
        st.subheader("What this archive can and cannot say")
        st.markdown("""This is an offline presentation of twelve already executed, separately funded MATCHED accounts. No signals, forecasts, features, trading rules or account paths are recomputed. S2-C supplies an **entry-only 240-minute endpoint absolute log-movement estimate**; policy rules supply direction. R01/R07 may hold for ten sessions. The universe is a fixed survivor sample and the period was repeatedly inspected.

Daily returns use previous saved NAV, with initial $100k included. Sharpe uses 252 sessions and zero risk-free rate; Sortino uses MAR=0 over all days; ES95 is the negative mean of the worst ceil(5% × 1,005)=51 daily returns. Drawdown includes initial capital. Floating display calculations reconcile to original Decimal terminal anchors within $1e-7.

Physical fills are external netting outcomes. Virtual cohorts can oppose one another; their allocated lifetime P&L reconciles at account level, but **exact physical order-to-lot linkage and physical per-trade net P&L are unavailable**. Actual receipt certification, complete remaining partial inventory, ticker-marked exposures, full daily action attribution and true NBBO/locates are unavailable. Realized 240-minute outcomes are not joined, so that diagnostic is disabled. No price chart repairs ledger P&L.

Raw candles use only genuine saved RTH observations plus the executed raw gap supplement, never forward filling. Aggregation splits at missing minutes and session boundaries. UTC ledger identity is retained; axes display ET with DST. Actions are flagged retrospectively; no adjustment is applied to market prices or fills. No Stage 6 audit is claimed.
""")
        st.json({k: v for k, v in build.items() if k != "prices"})
        st.json(build.get("prices", {}), expanded=False)
        manifest = CACHE / "source_manifest.json"
        if manifest.exists():
            sources = json.loads(manifest.read_text())
            st.success(f"{len(sources['files'])} source fingerprints unchanged before/after preparation.")
            st.dataframe(pd.DataFrame(sources["files"])[["path", "purpose", "sha256_before", "unchanged"]], hide_index=True, width="stretch")
            st.download_button("Source manifest · JSON", manifest.read_bytes(), "source_manifest.json", "application/json")
        st.caption("See README.md and VALIDATION.md beside app.py for exact preparation/run commands, provenance, missing fields, parity checks and measured timings. Plotly modebar exports PNG without Kaleido; the trade HTML export embeds Plotly for offline viewing.")


if __name__ == "__main__":
    main()
