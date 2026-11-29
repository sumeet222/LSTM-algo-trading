"""Build compact offline slide assets from the reconciled diagnostic tables."""

import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from shared import T, FIG, DATA, P2, NAMES, POL, COL, chart, perf

SC = {"LONG": "#007f75", "SHORT": "#bb5235"}
PC = {"Development": "#5b549b", "2025": "#007e80", "2026": "#bb5934"}


def load(name):
    return pd.read_csv(T / (name + ".csv"), dtype={"period": str})


def short(p):
    return NAMES[p].replace("MICRO-CROSS-60", "MICRO-60")


def select(df):
    return df[(df.period.isin(PC)) & (df.design != "FRESH")]


def heat(ax, v, unit, limit=None, labels=False):
    x = v.to_numpy(float)
    span = max(1e-12, limit or np.nanmax(np.abs(x)))
    im = ax.imshow(np.ma.masked_invalid(x), aspect="auto", cmap="RdBu", vmin=-span, vmax=span)
    ax.set_xticks(range(len(v.columns)), [str(c) for c in v.columns])
    ax.set_yticks(range(len(v)), list(v.index))
    ax.grid(False)
    ax.figure.colorbar(im, ax=ax, shrink=0.8, label=unit)
    if labels:
        for i, j in zip(*np.where(np.isfinite(x))):
            ax.text(
                j,
                i,
                f"{x[i, j]:.1f}",
                ha="center",
                va="center",
                fontsize=8,
                color="white" if abs(x[i, j]) > 0.55 * span else "#122837",
            )


def run():
    start = time.monotonic()
    d = pd.read_parquet(DATA / "PLOT_SERIES.parquet")
    d["date"] = pd.to_datetime(d.date)
    scores = load("PERIOD_SCORECARD")
    s = select(scores)
    e = pd.read_parquet(DATA / "COMPACT_EPISODES.parquet")
    tr = select(load("TRADE_METRICS"))
    src = load("NATIVE_SELECTION")
    fig, ax = plt.subplots()
    for p in POL:
        g = d[(d.policy == p) & (d.design == "DEVELOPMENT")]
        ax.plot(
            g.date,
            g.nav / 1000,
            label=f"{short(p)}  {g.nav.iloc[-1] / 1000 - 100:+.1f}%",
            color=COL[p],
        )
    ax.set_ylabel("Growth index · initial capital = 100")
    ax.legend(ncol=2)
    chart(
        fig,
        "equity_growth_index",
        "Growth of 100  ·  development",
        "Index equals closing whole-book NAV divided by $1,000. Each policy was selected on this history.",
    )
    mo = load("ANNUAL_MONTHLY_RETURNS")
    mo = mo[(mo.sizing == "S2C") & (mo.design != "FRESH")].copy()
    mo["year"] = mo.month.str[:4]
    mo["month_n"] = mo.month.str[-2:]
    mo["pct"] = 100 * mo.net_return
    fig, axes = plt.subplots(1, 5, figsize=(14, 4.8), sharey=True)
    for ax, p in zip(axes, POL):
        v = mo[mo.policy == p].pivot(index="year", columns="month_n", values="pct")
        ax.set_facecolor("#c8ced2")
        im = ax.imshow(
            v,
            aspect="auto",
            vmin=-5,
            vmax=5,
            cmap="RdBu",
        )
        ax.set_title(short(p))
        ax.set_xticks([0, 3, 6, 9], ["J", "A", "J", "O"])
        ax.set_yticks(range(6), v.index)
        ax.grid(False)
    chart(
        fig,
        "monthly_returns",
        "Monthly funded returns  ·  2021–March 2026",
        "Red = loss, white = flat, blue = gain. Color saturates at ±5%. Gray Q2–Q4 2026 cells have no evaluation.",
    )
    fig, ax = plt.subplots()
    v = (
        scores[(scores.period.str.fullmatch(r"20\d\d")) & (scores.design != "FRESH")]
        .pivot(index="policy", columns="period", values="net_return")
        .reindex(POL)
        * 100
    )
    v.index = [short(p) for p in v.index]
    heat(ax, v, "Return (%)", labels=True)
    chart(
        fig,
        "annual_returns",
        "Calendar returns across the five policies",
        "2021–24 repeatedly selected development. 2025 starts a new account. 2026 is carried January–March only.",
    )
    for name, fields, units, title in [
        (
            "drawdown_exposure",
            ["drawdown", "gross"],
            ["Drawdown (%)", "Gross exposure (%)"],
            "Drawdown and capital at risk",
        ),
        (
            "rolling_risk",
            ["sharpe21", "vol63"],
            ["21-session Sharpe", "63-session vol (%)"],
            "Rolling risk on the continuous later books",
        ),
        (
            "rolling_risk_complements",
            ["sharpe63", "vol21"],
            ["63-session Sharpe", "21-session vol (%)"],
            "Two horizons for later return variability",
        ),
        (
            "net_exposure",
            ["long", "short", "net"],
            ["Long (%)", "Short (%)", "Signed net (%)"],
            "How much capital each side deployed",
        ),
    ]:
        fig, axes = plt.subplots(len(fields), 1, sharex=True, figsize=(11, 6.2))
        for ax, key, unit in zip(axes, fields, units):
            for p in POL:
                g = d[(d.policy == p) & (d.design == "CONTINUOUS")]
                ax.plot(
                    g.date,
                    g[key] * (1 if "sharpe" in key else 100),
                    color=COL[p],
                    label=short(p),
                    lw=1.15,
                )
            ax.axvline(pd.Timestamp("2025-12-31"), ls=":", color=".4")
            ax.set_ylabel(unit)
        axes[0].legend(ncol=5, fontsize=8)
        chart(
            fig,
            name,
            title,
            "2025 through March 2026. Daily marked books. Rolling annualized estimates are noisy at these horizons.",
        )
    fig, axes = plt.subplots(1, 2)
    for p in POL:
        for per, mark in zip(PC, ["o", "s", "^"]):
            g = s[(s.policy == p) & (s.period == per)].iloc[0]
            axes[0].scatter(
                g.max_drawdown * 100,
                g.net_return * 100,
                color=COL[p],
                marker=mark,
                s=65,
                label=short(p) if per == "Development" else None,
            )
            axes[1].scatter(
                g.mean_RTH_gross * 100, g.annualized_Sharpe, color=COL[p], marker=mark, s=65
            )
    axes[0].set(xlabel="Maximum drawdown (%)", ylabel="Cumulative return (%)")
    axes[1].set(xlabel="Mean RTH gross exposure (%)", ylabel="Annualized Sharpe")
    axes[0].legend(fontsize=8)
    chart(
        fig,
        "risk_return",
        "Return, drawdown and exposure",
        "Circles = development (4 years), squares = 2025, triangles = carried Q1 2026. Flat-book Sharpe is undefined.",
    )
    for per in PC:
        fig, axes = plt.subplots(1, 5, figsize=(13, 4.8), sharey=True)
        for ax, p in zip(axes, POL):
            r = s[(s.policy == p) & (s.period == per)].iloc[0]
            vv = (
                np.array(
                    [r.price_pnl, r.action_pnl, -r.commission, -r.spread, -r.impact, -r.borrow]
                )
                / 1000
            )
            base = np.r_[0, np.cumsum(vv)[:-1]]
            ax.bar(
                range(6), vv, bottom=base, color=["#087e84" if x >= 0 else "#b55639" for x in vv]
            )
            ax.bar(6, r.net_USD / 1000, color="#314860")
            ax.set_xticks(range(7), ["Px", "Act", "Fee", "Spr", "Imp", "Bor", "Net"], rotation=60)
            ax.set_title(short(p))
            ax.axhline(0, color=".4", lw=0.7)
        axes[0].set_ylabel("$ thousands")
        chart(
            fig,
            "cost_bridge_" + per,
            "From raw stock P&L to net  ·  " + per,
            "From left: marked price, actions, commissions, spread, impact, borrow, net. 2026 is carried Q1.",
        )
    fig, axes = plt.subplots(1, 3, figsize=(12, 5))
    for ax, per in zip(axes, PC):
        g = s[s.period == per].set_index("policy").loc[POL]
        xx = np.arange(5)
        ax.barh(xx + 0.17, g.long_net / 1000, 0.34, color=SC["LONG"], label="Long")
        ax.barh(xx - 0.17, g.short_net / 1000, 0.34, color=SC["SHORT"], label="Short")
        ax.set_yticks(xx, [short(p) for p in POL])
        ax.set(title=per, xlabel="Contribution ($k)")
        ax.axvline(0, color=".4", lw=0.7)
    axes[0].legend()
    chart(
        fig,
        "side_contributions",
        "Long and short contributions change across periods",
        "Price, action and actual costs allocated within each funded book. Each subplot uses its own dollar range. 2026 = carried Q1.",
    )
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.8))
    for ax, per in zip(axes, PC):
        g = tr[tr.period == per]
        xx = np.arange(5)
        for side, off in [("LONG", -0.18), ("SHORT", 0.18)]:
            v = g[g.side == side].set_index("policy").loc[POL]
            ax.barh(xx + off, v.entries_per_100, 0.35, color=SC[side], label=side)
        ax.set_yticks(xx, [short(p) for p in POL])
        ax.set(title=per, xlabel="Entries / 100 sessions")
    axes[0].legend(fontsize=8)
    chart(
        fig,
        "entry_activity",
        "How often the five books opened positions",
        "Entry requires an executed physical opening. Development N = 1,005 sessions, 2025 N = 250, Q1 2026 N = 61.",
    )
    e["period"] = np.where(e.entry_date < "2025", "Development", e.entry_date.str[:4])
    e["exit_period"] = np.where(
        e.exit_date.fillna("9999") < "2025", "Development", e.exit_date.str[:4]
    )
    obs = e[(e.design != "FRESH") & (e.reason != "OPEN")]
    for name, col, title, xunit in [
        ("episode_net", "net", "Closed episode net P&L", "Attributed dollars"),
        (
            "holding_time",
            "held_sessions",
            "How long positions remained open",
            "Exchange-session intervals",
        ),
        (
            "episode_price",
            "price_return",
            "Price moves between actual fills",
            "Signed external log return (%)",
        ),
    ]:
        fig, axes = plt.subplots(1, 3, figsize=(12, 4.9))
        for ax, per in zip(axes, PC):
            for side in SC:
                v = obs[(obs.exit_period == per) & (obs.side == side)][
                    col
                ].dropna().sort_values() * (100 if col == "price_return" else 1)
                if len(v):
                    ax.step(
                        v,
                        np.arange(1, len(v) + 1) / len(v),
                        color=SC[side],
                        label=f"{side.title()} · {len(v)}",
                        where="post",
                    )
            ax.set(title=per, xlabel=xunit)
            ax.legend(fontsize=8)
            ax.axvline(0, color=".4", ls=":")
        axes[0].set_ylabel("Cumulative share of observed closes")
        chart(
            fig,
            name,
            title,
            "All policies pooled; shared tickers and dates. Later dollar curves include uniquely attributable episodes only. 2026 carried.",
        )
    fig, axes = plt.subplots(1, 3, figsize=(12, 5))
    for ax, per in zip(axes, PC):
        for i, side in enumerate(SC):
            v = obs[(obs.exit_period == per) & (obs.side == side)].net.dropna()
            w = v[v > 0]
            l = v[v < 0]
            ax.barh(i, w.mean(), color="#087e84")
            ax.barh(i, l.mean(), color="#b55639")
            if len(w) + len(l):
                ax.text(
                    0.04,
                    0.14 + i * 0.5,
                    f"{side.title()}   {len(w)}/{len(w) + len(l)} wins",
                    transform=ax.transAxes,
                    fontsize=9,
                )
        ax.set_yticks([])
        ax.set(title=per, xlabel="Average loss / gain ($)")
    chart(
        fig,
        "win_loss_payoff",
        "Average gain and loss among attributable closes",
        "Net-dollar winner counts exclude flat episodes. Later samples omit overlapping trades with unidentified net charges.",
    )
    for name, prefix, hs, title in [
        ("entry_direction", "entry_h", [1, 5, 10, 20], "Directional outcomes after actual entry"),
        ("stop_followthrough", "post_exit_", [1, 5, 10], "Where price went after a stop fill"),
        (
            "entry_timing",
            "minute_",
            [-240, -60, -30, 30, 60, 240],
            "Price before and after the first fill",
        ),
    ]:
        if name == "entry_direction":
            fig, grid = plt.subplots(2, 3, figsize=(13, 7.5))
            axes = grid[0]
        else:
            fig, axes = plt.subplots(1, 3, figsize=(13, 5))
            grid = None
        for panel, (ax, per) in enumerate(zip(axes, PC)):
            for si, side in enumerate(SC):
                by = "exit_period" if prefix == "post_exit_" else "period"
                g = e[(e[by] == per) & (e.side == side) & (e.design != "FRESH")]
                if by == "exit_period":
                    g = g[g.reason == "STOP"]
                vs = [g[prefix + str(h)].dropna() * 100 for h in hs]
                xx = np.arange(len(hs))
                med = [v.median() for v in vs]
                ax.plot(xx, med, "o-", color=SC[side], label=side.title())
                if grid is not None:
                    lower = grid[1, panel]
                    lower.plot(xx, [(v > 0).mean() * 100 for v in vs], "o-", color=SC[side])
                    lower.set(xticks=xx, xticklabels=hs, xlabel="Sessions ahead", ylim=(20, 80))
                    lower.axhline(50, color=".5", ls=":", lw=0.65)
                    if panel == 0:
                        lower.set_ylabel("Favorable share (%)")
                ax.fill_between(
                    xx,
                    [v.quantile(0.25) for v in vs],
                    [v.quantile(0.75) for v in vs],
                    color=SC[side],
                    alpha=0.09,
                )
                ax.text(
                    0.01,
                    0.02 + 0.065 * si,
                    side[0] + " n " + " / ".join(str(len(v)) for v in vs),
                    transform=ax.transAxes,
                    fontsize=7,
                    color=SC[side],
                )
            ax.set_xticks(range(len(hs)), hs)
            ax.set(
                title=per, xlabel="Scheduled minutes" if prefix == "minute_" else "Sessions ahead"
            )
            ax.axhline(0, color=".45", lw=0.7)
        axes[0].set_ylabel("Signed log return (%)")
        axes[0].legend(fontsize=8)
        chart(
            fig,
            name,
            title,
            "Median and interquartile band. N by horizon in each panel. Positive means favorable for the held side. Ex-post observations.",
        )
    fig, ax = plt.subplots()
    for p in POL:
        g = src[src.policy == p]
        ax.scatter(
            pd.to_datetime(g.date), g.rankable, s=4, color=COL[p], alpha=0.55, label=short(p)
        )
    ax.axhline(10, color="black", ls="--", lw=1)
    ax.set_ylabel("Source-rankable stocks")
    ax.legend(ncol=3, fontsize=8)
    chart(
        fig,
        "source_quorum",
        "How many stocks could enter each native ranking?",
        "Points are scheduled selections. Ten-stock minimum applies to the three continuous-score rules. M04/M05 count raw available names.",
    )
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    g = src[src.policy == POL[0]].copy()
    g["year"] = g.date.str[:4]
    for yr in ("2024", "2025", "2026"):
        v = g.loc[g.year == yr, "rankable"]
        axes[0].step(
            v.sort_values(),
            np.arange(1, len(v) + 1) / len(v),
            where="post",
            label=f"{yr} · {len(v)} weeks",
        )
    axes[0].axvline(10, color="black", ls="--")
    axes[0].set(
        xlabel="BN-D04 names with a complete range", ylabel="Cumulative fraction of weekly reviews"
    )
    axes[0].legend(fontsize=8)
    fc = pd.read_parquet(P2 / "SOURCE_COVERAGE.parquet")
    fc["year"] = fc.date.str[:4]
    ready = fc.groupby("year")[["forecast_issued", "scheduled_reviews"]].sum()
    axes[1].bar(ready.index, 100 * ready.forecast_issued / ready.scheduled_reviews, color="#087e84")
    axes[1].set(ylim=(0, 105), ylabel="Issued / scheduled stock forecasts (%)")
    chart(
        fig,
        "bn_d04_gate",
        "BN-D04 stayed in cash despite broad model coverage",
        "Weekly range completeness and all-hour model readiness have different denominators. 2026 ends March 31.",
    )
    stock = load("STOCK_SECTOR_CONTRIBUTION")
    stock = stock[stock.design != "FRESH"].copy()
    stock["period"] = np.where(stock.year < 2025, "Development", stock.year.astype(str))
    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    for ax, per in zip(axes, PC):
        v = (
            stock[stock.period == per]
            .pivot_table(index="sector", columns="policy", values="net", aggfunc="sum")
            .reindex(columns=POL)
            / 1000
        )
        v.columns = [short(p) for p in POL]
        heat(ax, v, "$k")
        ax.tick_params(axis="x", rotation=55)
        ax.set_title(per)
    chart(
        fig,
        "sector_concentration",
        "Where stock contributions accumulated",
        "Sector × policy, five independent books. Each panel uses a symmetric local color scale. Negative = red.",
    )
    fig, axes = plt.subplots(2, 1, sharex=True)
    context = load("PANEL_CONTEXT")
    dates = pd.to_datetime(context.date)
    axes[0].plot(
        dates,
        100 * context.mean_log_move.rolling(20).sum(),
        label="20-session sum",
        color="#314b83",
    )
    axes[0].set_ylabel("Panel log move (%)")
    axes[1].plot(dates, 100 * context.dispersion.rolling(20).mean(), color="#087e84")
    axes[1].set_ylabel("Daily dispersion (%)")
    chart(
        fig,
        "market_context",
        "The stock panel during the later evaluation",
        "Equally weighted genuine close-to-close log moves on available names; 20-session smoothing. Fixed survivor panel, ex post.",
    )
    fig, ax = plt.subplots()
    examples = pd.read_parquet(DATA / "EXAMPLE_STOP_PATHS.parquet")
    plt.close(fig)
    fig, axes = plt.subplots(2, 3, figsize=(13, 6.5))
    axes.flat[-1].axis("off")
    for ax, p in zip(axes.flat, POL):
        z = examples[examples.policy == p]
        x = np.arange(len(z))
        ax.plot(x, z.close, color="#185a71", lw=0.8)
        ax.step(x, z.stop, color="#b45d30", lw=1, where="post")
        ax.scatter([0, len(z) - 1], [z.entry.iloc[0], z.exit.iloc[0]], c=["#0d8268", "#923b35"])
        ax.set_title(f"{short(p)} · {z.ticker.iloc[0]} · ${z.net.iloc[0]:+.0f}", fontsize=10)
        ax.set(xlabel="RTH minutes", ylabel="Share price ($)")
    chart(
        fig,
        "stop_examples",
        "Five physical stop exits near each policy’s median net outcome",
        "Blue = observed close, orange = legally locked stop; dots = entry and exit fills. Session gaps compressed. Development only.",
    )
    for p in POL:
        fig, axes = plt.subplots(3, 2, figsize=(11, 9))
        color = COL[p]
        sub = d[d.policy == p]
        for design, style in [("DEVELOPMENT", "-"), ("CONTINUOUS", "-"), ("FRESH", "--")]:
            g = sub[sub.design == design]
            axes[0, 0].plot(g.date, g.nav / 1000, ls=style, label=design.lower())
            axes[0, 1].plot(g.date, 100 * g.drawdown, ls=style)
        axes[0, 0].set_ylabel("NAV ($k)")
        axes[0, 0].legend(fontsize=7)
        axes[0, 1].set_ylabel("Whole-NAV drawdown (%)")
        v = tr[tr.policy == p]
        x = np.arange(3)
        for i, side in enumerate(SC):
            y = v[v.side == side].set_index("period").loc[list(PC)]
            axes[1, 0].bar(
                x + (i - 0.5) * 0.34, y.entries, 0.34, color=SC[side], label=side.title()
            )
            axes[1, 1].bar(
                x + (i - 0.5) * 0.34,
                s[s.policy == p].set_index("period").loc[list(PC), side.lower() + "_net"] / 1000,
                0.34,
                color=SC[side],
            )
        for ax in axes[1]:
            ax.set_xticks(x, ["Development", "2025", "Q1 2026"])
        axes[1, 0].set_ylabel("New episodes")
        axes[1, 0].legend(fontsize=8)
        axes[1, 1].set_ylabel("Net side contribution ($k)")
        for design, style in [("DEVELOPMENT", "-"), ("CONTINUOUS", "-"), ("FRESH", "--")]:
            g = sub[sub.design == design]
            axes[2, 0].plot(g.date, 100 * g.gross, lw=0.8, ls=style, label=design.lower())
        axes[2, 0].set_ylabel("Mean daily gross (%)")
        for i, side in enumerate(SC):
            y = v[v.side == side].set_index("period").loc[list(PC)]
            xx = x + (i - 0.5) * 0.34
            axes[2, 1].bar(xx, 100 * y.price_win_rate, 0.32, color=SC[side])
            for loc, (_, row) in zip(xx, y.iterrows()):
                if np.isfinite(row.price_win_rate):
                    axes[2, 1].text(
                        loc,
                        row.price_win_rate * 100 + 2,
                        str(int(row.price_wins + row.price_losses)),
                        ha="center",
                        fontsize=7,
                    )
        axes[2, 1].set(
            xticks=x,
            xticklabels=["Development", "2025", "Q1 2026"],
            ylabel="Price win rate (%) · N above bars",
            ylim=(0, 100),
        )
        chart(
            fig,
            "profile_" + NAMES[p],
            p,
            "Independent starts for development and 2025; dashed line starts fresh in Q1. Bars use carried Q1. Details in the policy profile.",
        )
    perf("trading_figures", start)


if __name__ == "__main__":
    run()
