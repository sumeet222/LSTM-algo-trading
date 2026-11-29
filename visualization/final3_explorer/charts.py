"""Bounded Plotly display functions; values come exclusively from the saved cache."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from prepare_data import column

COLORS = {"EQUAL": "#64748b", "ROLLING_RISK": "#06b6d4", "EWMA_RISK": "#a78bfa", "S2C_RISK": "#f59e0b"}


def style(fig: go.Figure, title: str, height: int = 350) -> go.Figure:
    fig.update_layout(title=dict(text=title, font=dict(size=17)), height=height,
                      template="plotly_white", paper_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=20, r=20, t=50, b=30), hovermode="x unified",
                      legend=dict(orientation="h", y=1.13, x=0),
                      font=dict(family="Arial, sans-serif", size=12))
    return fig


def equity(daily: pd.DataFrame, year: str = "All", shade: bool = False) -> tuple[go.Figure, go.Figure]:
    nav, dd = go.Figure(), go.Figure()
    for arm, group in daily.groupby("arm", sort=False):
        d = group if year == "All" else group.loc[group.date.str.startswith(year)]
        nav.add_trace(go.Scatter(x=d.date, y=d.nav, name=str(arm), line=dict(color=COLORS[str(arm)], width=2)))
        dd.add_trace(go.Scatter(x=d.date, y=d.drawdown * 100, name=str(arm), line=dict(color=COLORS[str(arm)], width=1.5)))
    if shade and year == "All":
        for y in (2021, 2023):
            for fig in (nav, dd):
                fig.add_vrect(x0=f"{y}-01-01", x1=f"{y+1}-01-01", fillcolor="#94a3b8", opacity=.08, line_width=0, layer="below")
    nav.update_yaxes(title="Net NAV · USD")
    dd.update_yaxes(title="Drawdown · %")
    return style(nav, "Four independently funded accounts", 340), style(dd, "Underwater from full-history peak", 220)


def et(values: pd.Series | pd.DatetimeIndex | list) -> pd.DatetimeIndex:
    """Naive ET is for axis display only; hovers retain aware UTC identity."""
    return pd.DatetimeIndex(values).tz_convert("America/New_York").tz_localize(None)


HOLDING_COLORS = {"LONG": "#059669", "SHORT": "#9333ea"}


def display_bars(source: pd.DataFrame, calendar: pd.DataFrame, actions: pd.DataFrame,
                 requested: str = "Auto") -> tuple[pd.DataFrame, str, str]:
    """Display-only session/week aggregation, with gaps and action regimes retained."""
    if source.empty:
        return source.copy(), "Intraday", "No real OHLCV in the selected interval."
    d = source.sort_values("timestamp").copy()
    sessions = column(d, "date").nunique()
    resolution = requested
    if requested == "Auto":
        resolution = "Intraday" if sessions <= 15 and len(d) <= 1000 else "Daily" if sessions <= 300 else "Weekly"
    notice = ""
    if resolution == "Intraday" and len(d) > 1000:
        resolution = "Daily" if sessions <= 1000 else "Weekly"
        notice = f"Intraday exceeds 1,000 bars; using {resolution.lower()} bars for the entire requested interval. Narrow dates for intraday."
    if resolution == "Daily" and sessions > 1000:
        resolution = "Weekly"
        notice = "Daily exceeds 1,000 bars; using weekly bars for the entire requested interval."
    if resolution == "Intraday":
        d["gap_before"] = column(d, "timestamp").ne(column(d, "end").shift() + pd.Timedelta(minutes=1))
        d["expected_minutes"] = 15
        d["source_sessions"] = 1
        return d, resolution, notice
    schedule = pd.DataFrame({"date": pd.DatetimeIndex(calendar.index).to_numpy(dtype="datetime64[D]").astype(str),
        "expected_minutes": ((column(calendar, "close") - column(calendar, "open")).dt.total_seconds()/60).to_numpy()})
    schedule = schedule.loc[schedule.date.between(str(d.date.min()), str(d.date.max()))].copy()
    # No weekly candle straddles even a cash-action date, let alone a raw split regime.
    event_dates = sorted(set(actions.date)) if len(actions) else []
    for frame in (schedule, d):
        frame["regime"] = np.searchsorted(event_dates, column(frame, "date").to_numpy(), side="right")
        frame["period"] = (pd.to_datetime(column(frame, "date")).dt.to_period("W-SUN").astype(str)
                           if resolution == "Weekly" else column(frame, "date"))
    keys = ["period", "regime"]
    expected = schedule.groupby(keys, sort=True).agg(expected_minutes=("expected_minutes", "sum"), expected_sessions=("date", "size")).reset_index()
    expected["sequence"] = np.arange(len(expected))
    out = d.groupby(keys, sort=True).agg(timestamp=("timestamp", "first"), end=("end", "last"),
        date=("date", "first"), open=("open", "first"), high=("high", "max"), low=("low", "min"),
        close=("close", "last"), volume=("volume", "sum"), observed_minutes=("observed_minutes", "sum"),
        source_sessions=("date", "nunique"), action_flag=("action_flag", lambda x: "|".join(sorted(set(v for v in x if v))))).reset_index()
    out = out.merge(expected, on=keys, how="left", validate="one_to_one").sort_values("timestamp").reset_index(drop=True)
    complete = out.observed_minutes.eq(out.expected_minutes) & out.source_sessions.eq(out.expected_sessions)
    out["quality"] = np.where(complete, "COMPLETE_OBSERVED_" + resolution.upper(), "PARTIAL_SOURCE_COVERAGE")
    out["gap_before"] = (out.sequence.diff().ne(1) | out.regime.ne(out.regime.shift())
                         | ~complete | ~complete.shift(fill_value=False))
    assert len(out) <= 1000, "DISPLAY_BUDGET_HOLD: narrow the date range"
    return out, resolution, notice


class DisplayAxis:
    """Ordinal geometry only. Never modify source times/prices or create observations."""
    def __init__(self, bars: pd.DataFrame, compressed: bool, resolution: str):
        self.bars, self.compressed, self.resolution = bars, compressed, resolution
        self.starts = pd.DatetimeIndex(bars.timestamp).to_numpy(dtype="datetime64[ns]").astype(np.int64) if len(bars) else np.array([], dtype=np.int64)
        self.ends = (pd.DatetimeIndex(bars.end).to_numpy(dtype="datetime64[ns]").astype(np.int64) + 60_000_000_000) if len(bars) else np.array([], dtype=np.int64)
        self.x = np.arange(len(bars), dtype=float).tolist() if compressed else list(bars.timestamp)
        self.omitted = 0
        self.between = 0

    def point(self, stamp: pd.Timestamp) -> tuple[object | None, str]:
        t = stamp.value
        if not len(self.starts):
            self.omitted += int(self.compressed)
            return (None, "No observed bars for compressed placement") if self.compressed else (stamp, "Actual timestamp; no price-bar backing")
        if t < self.starts[0] or t >= self.ends[-1]:
            self.omitted += 1
            return None, "Outside observed display interval; ledger retained"
        i = int(np.searchsorted(self.starts, t, side="right")-1)
        inside = t < self.ends[i]
        if not self.compressed:
            return stamp, "Actual timestamp on elapsed-time axis"
        if self.resolution != "Intraday" and inside:
            return float(i), "Aggregated-resolution marker — underlying timestamp unchanged"
        if inside:
            # Within the source candle's observed interval; adjacent bars remain 0,1,2,... .
            span = self.ends[i] - self.starts[i]
            width = 1.0 if i+1 < len(self.starts) and self.ends[i] == self.starts[i+1] else .8
            return i + width * (t-self.starts[i])/span, "Within observed candle; fractional display x only"
        if i+1 < len(self.starts):
            self.between += 1
            return i+.8+.2*(t-self.ends[i])/(self.starts[i+1]-self.ends[i]), "Between observed bars: interpolated display x only; no price/time interpolation"
        self.omitted += 1
        return None, "No safe compressed placement; ledger retained"


def local_label(stamp: pd.Timestamp) -> str:
    return stamp.tz_convert("America/New_York").isoformat(sep=" ", timespec="minutes")


def price_figure(bars: pd.DataFrame, fills: pd.DataFrame, trade: dict,
                 actions: pd.DataFrame, candle: bool = True, events: bool = True,
                 segment: bool = True, compressed: bool = True, resolution: str = "Intraday",
                 other_trades: list[dict] | None = None) -> go.Figure:
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[.73, .27], vertical_spacing=.09)
    axis = DisplayAxis(bars, compressed, resolution)
    if len(bars):
        custom = [[local_label(r["timestamp"]), local_label(r["end"]), str(r["timestamp"]),
                   r["observed_minutes"], r["quality"], r.get("action_flag", "")] for r in bars.to_dict("records")]
        if candle:
            text = [f"{c[0]} ET → {c[1]}<br>UTC {c[2]}<br>O {r['open']:.4f} H {r['high']:.4f} L {r['low']:.4f} C {r['close']:.4f}<br>Observed minutes {c[3]} · {c[4]}<br>{c[5]}" for c, r in zip(custom, bars.to_dict("records"))]
            fig.add_trace(go.Candlestick(x=axis.x, open=bars.open, high=bars.high, low=bars.low, close=bars.close,
                text=text, hoverinfo="text", name=f"Raw observed {resolution.lower()} OHLC",
                increasing_line_color="#14b8a6", decreasing_line_color="#f43f5e"), row=1, col=1)
        else:
            xx, yy, hover = [], [], []
            for i, r in enumerate(bars.to_dict("records")):
                gap = r.get("gap_before", i == 0 or r["timestamp"] != bars.end.iloc[i-1] + pd.Timedelta(minutes=1))
                if gap:
                    xx.append(axis.x[i]); yy.append(None); hover.append(custom[i])
                xx.append(axis.x[i]); yy.append(r["close"]); hover.append(custom[i])
            fig.add_trace(go.Scatter(x=xx, y=yy, customdata=hover, mode="lines+markers", marker=dict(size=3), name="Raw close · gaps preserved", connectgaps=False,
                hovertemplate="%{customdata[0]} ET<br>UTC %{customdata[2]}<br>Raw close $%{y:.4f}<extra></extra>", line=dict(color="#06b6d4")), row=1, col=1)
        fig.add_trace(go.Bar(x=axis.x, y=bars.volume, name="Observed volume · shares", marker_color="#2563eb", opacity=.85,
            customdata=custom, hovertemplate="%{customdata[0]} ET<br>UTC %{customdata[2]}<br>Observed volume %{y:,.0f} shares<br>Real minutes %{customdata[3]} · %{customdata[4]}<br>%{customdata[5]}<extra></extra>"), row=2, col=1)
    for side, color, symbol in [("BUY", "#2563eb", "triangle-up"), ("SELL", "#e11d48", "triangle-down")]:
        xx, yy, custom = [], [], []
        for r in fills.loc[fills.physical_side.eq(side)].to_dict("records"):
            x, note = axis.point(r["effective_utc"])
            if x is None:
                continue
            xx.append(x); yy.append(r["external_price"])
            custom.append([str(r[k]) for k in ["order_id", "shares", "effective_utc", "posted_utc", "decision_utc", "commission", "print_slippage", "impact", "source", "raw_bar_backed"]] + [local_label(r["effective_utc"]), note])
        fig.add_trace(go.Scatter(x=xx, y=yy, mode="markers", name="Physical " + side,
            marker=dict(color=color, size=11, symbol=symbol, line=dict(color="white", width=1)), customdata=custom,
            hovertemplate=("%{customdata[10]} ET · actual fill $%{y:.4f}<br>Order %{customdata[0]}<br>Signed shares %{customdata[1]}"
                "<br>Effective UTC %{customdata[2]}<br>Posted UTC %{customdata[3]}<br>Decision UTC %{customdata[4]}"
                "<br>Commission $%{customdata[5]}<br>Concession $%{customdata[6]}<br>Impact $%{customdata[7]}"
                "<br>Source %{customdata[8]}<br>Raw minute backed %{customdata[9]}<br>%{customdata[11]}<extra></extra>")), row=1, col=1)
    seen_sides = set()
    for holding in [trade] + (other_trades or []):
        side = str(holding["side"])
        color = HOLDING_COLORS[side]
        x0, note0 = axis.point(holding["entry_at_utc"])
        x1, note1 = axis.point(holding["exit_at_utc"])
        crossed_split = any(str(holding["entry_at_utc"].tz_convert("America/New_York").date()) <= r["date"] <= str(holding["exit_at_utc"].tz_convert("America/New_York").date()) for r in actions.to_dict("records") if r["action_type"] == "SPLIT")
        if segment and x0 is not None and x1 is not None:
            if not crossed_split:
                custom = [[side, holding["key"], local_label(holding[k]), str(holding[k]), holding.get("scheduled_minutes", "unavailable"), holding.get("cash_pnl", "unavailable"), note] for k, note in [("entry_at_utc", note0), ("exit_at_utc", note1)]]
                fig.add_trace(go.Scatter(x=[x0, x1], y=[holding["entry_price"], holding["exit_price"]], mode="lines+markers",
                    line=dict(color=color, width=2, dash="dash"), marker=dict(color=color, symbol="diamond-open", size=10),
                    name="Virtual " + side + " holding", legendgroup=side, showlegend=side not in seen_sides, customdata=custom,
                    hovertemplate="Virtual %{customdata[0]} · %{customdata[1]}<br>%{customdata[2]} ET<br>UTC %{customdata[3]}<br>Entry VWAP / last-exit price $%{y:.4f}<br>Hold %{customdata[4]} scheduled min<br>Allocated cohort net USD %{customdata[5]}<br>%{customdata[6]}<br>Not a physical paired order<extra></extra>"), row=1, col=1)
                seen_sides.add(side)
            fig.add_shape(type="rect", x0=x0, x1=x1, y0=0, y1=1, xref="x", yref="y domain", fillcolor=color, opacity=.06, line_width=0, layer="below")
    # Hover-only event rail in normalized coordinates; no price or top-border text is invented.
    event_x, event_text, event_colors = [], [], []
    if events:
        clocks = [("origin_utc", "Signal origin", "#a78bfa"), ("decision_utc", "Saved entry decision", "#06b6d4")]
        if "forecast_available_utc" in trade:
            clocks.append(("forecast_available_utc", "Assumed forecast availability", "#64748b"))
        for key, label, color in clocks:
            x, note = axis.point(trade[key])
            if x is not None:
                fig.add_shape(type="line", x0=x, x1=x, y0=0, y1=1, xref="x", yref="y domain", line=dict(color=color, dash="dot", width=1))
                event_x.append(x); event_text.append(f"{label}<br>{local_label(trade[key])} ET<br>UTC {trade[key]}<br>{note}"); event_colors.append(color)
    for r in actions.to_dict("records"):
        stamp = pd.Timestamp(r["date"], tz="America/New_York").tz_convert("UTC")
        if not isinstance(stamp, pd.Timestamp):
            continue
        x, note = axis.point(stamp)
        if x is not None:
            event_x.append(x); event_text.append(f"Retrospective {r['action_type']}<br>Date ET {r['date']}<br>{note}"); event_colors.append("#94a3b8")
    fig.add_trace(go.Scatter(x=event_x, y=[.98]*len(event_x), xaxis="x", yaxis="y3", mode="markers",
        marker=dict(symbol="diamond", size=6, color=event_colors), text=event_text, hoverinfo="text", name="Clocks / actions · hover"))
    fig.update_layout(height=750, autosize=True, title=None, template="plotly_white", paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=65, r=55, t=130, b=90), hovermode="closest", modebar=dict(orientation="v"),
        legend=dict(orientation="h", y=1.03, yanchor="bottom", x=0, xanchor="left", font=dict(size=11), entrywidth=220, entrywidthmode="pixels", maxheight=110),
        font=dict(family="Arial, sans-serif", size=12), yaxis3=dict(overlaying="y", range=[0, 1], visible=False),
        meta=dict(omitted_display_points=axis.omitted, between_bar_display_points=axis.between, resolution=resolution))
    fig.update_yaxes(title="Raw USD / share", row=1, col=1)
    fig.update_yaxes(title="Volume · shares", rangemode="tozero", row=2, col=1)
    label = "Observed-bar sequence · ET labels, unequal elapsed time" if compressed else "Real elapsed time · New York labels"
    fig.update_xaxes(rangeslider_visible=False, title=label, row=2, col=1)
    if len(bars):
        ticks = np.unique(np.linspace(0, len(bars)-1, min(7, len(bars))).astype(int))
        fig.update_xaxes(type="linear" if compressed else "date", tickmode="array", tickvals=[axis.x[i] for i in ticks],
            ticktext=[local_label(bars.timestamp.iloc[i]).replace(" ", "<br>", 1) for i in ticks],
            range=[-.6, len(bars)-.1] if compressed else [bars.timestamp.iloc[0], bars.end.iloc[-1] + pd.Timedelta(minutes=1)])
    return fig
