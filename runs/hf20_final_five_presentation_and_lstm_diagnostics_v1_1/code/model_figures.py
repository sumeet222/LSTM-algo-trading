"""Compare checkpoint vintages, matched magnitude baselines, and signed physical entry outcomes."""

import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from shared import DATA, P2, POL, T, chart, write_table, perf
from figures import PC, SC, load, short, heat


def run():
    start = time.monotonic()
    scores = load("LSTM_FORECAST_METRICS_BY_PERIOD").set_index("period")
    base = load("LSTM_MATCHED_MAGNITUDE_BASELINES")
    bins = load("LSTM_CALIBRATION_BINS")
    f = pd.read_parquet(DATA / "LSTM_VALID_ORIGINS.parquet")
    z = f[f.label_status == "MATCHED"].copy()
    z["period"] = np.where(z.year < 2025, "Development", z.year.astype(str))
    z["bias"] = z.magnitude - z.A
    z["abs_error"] = z.bias.abs()
    z["squared_error"] = z.bias**2
    ntext = "   ·   ".join(f"{p} N={scores.loc[p, 'n']:,}" for p in PC)
    note = "240 scheduled trading minutes. " + ntext + "."
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    xs = np.arange(3)
    for i, k in enumerate(("RMSE", "MAE")):
        axes[0].bar(
            xs + (i - 0.5) * 0.33,
            10000 * scores.loc[list(PC), k],
            0.33,
            color=["#284b75", "#5ca895"][i],
            label=k,
        )
    axes[0].set(
        xticks=xs, xticklabels=["Dev folds", "2025", "Q1 2026"], ylabel="Error (log-return bp)"
    )
    axes[0].legend()
    for i, (k, label) in enumerate(
        [("b", "Stock/slot"), ("rolling", "Trailing median"), ("ewma", "EWMA RMS")]
    ):
        v = base[base.benchmark == k].set_index("period").loc[list(PC)]
        axes[1].bar(
            xs + (i - 1) * 0.24,
            100 * v.skill,
            0.24,
            color=["#365580", "#348c87", "#c48c44"][i],
            label=label,
        )
    axes[1].set(
        xticks=xs, xticklabels=["Dev folds", "2025", "Q1 2026"], ylabel="Matched MSE reduction (%)"
    )
    axes[1].legend(fontsize=8)
    chart(
        fig,
        "forecast_skill",
        "The model retained magnitude skill on the later panel",
        note + " Baseline sample sizes vary.",
    )
    fig, ax = plt.subplots()
    for p in PC:
        g = bins[bins.period == p]
        ax.plot(g.mean_pred * 100, g.mean_actual * 100, "o-", color=PC[p], label=p)
    limit = ax.get_xlim()
    ax.plot(limit, limit, ls=":", color=".35", label="Perfect bin calibration")
    ax.set(xlabel="Mean forecast magnitude (%)", ylabel="Mean realized magnitude (%)")
    ax.legend()
    chart(
        fig,
        "forecast_calibration",
        "Reliability across fixed development forecast deciles",
        note + " No later calibration fit.",
    )
    ic = load("LSTM_RANK_IC_BY_ORIGIN")
    ic["month"] = pd.to_datetime(ic.origin, utc=True).dt.strftime("%Y-%m")
    fig, ax = plt.subplots()
    for p in PC:
        g = ic[(ic.year < 2025) if p == "Development" else (ic.year == int(p))]
        mean = g.groupby("month").spearman.mean()
        ax.plot(
            pd.to_datetime(mean.index),
            mean,
            "o-",
            label=f"{p} · {g.spearman.count():,} origins",
            color=PC[p],
            ms=3,
        )
    ax.set(ylabel="Mean within-origin Spearman IC", xlabel="Origin month")
    ax.axhline(0, color=".4", lw=0.8)
    ax.legend()
    chart(
        fig,
        "forecast_rank_ic",
        "Magnitude ranking remained positive but weakened",
        "240 scheduled trading minutes. At least 10 matched stocks per origin; overlapping observations. F21–F24 then fixed F24 transfer.",
    )
    fig, axes = plt.subplots(1, 2, figsize=(10, 7))
    for ax, k, title in zip(
        axes, ["bias", "abs_error"], ["Mean signed error", "Mean absolute error"]
    ):
        v = (
            z.pivot_table(index="ticker", columns="period", values=k, aggfunc="mean").loc[
                :, list(PC)
            ]
            * 10000
        )
        heat(ax, v, "log-return bp")
        ax.set_title(title)
    chart(
        fig,
        "forecast_ticker_errors",
        "Which stocks had the largest forecast errors?",
        note + " Bias = forecast less actual.",
    )
    fig, axes = plt.subplots(1, 3, figsize=(12, 5))
    for ax, p in zip(axes, PC):
        g = z[z.period == p]
        x = g.magnitude * 100
        y = g.A * 100
        ax.hexbin(x, y, gridsize=46, bins="log", mincnt=1, cmap="viridis", rasterized=True)
        ax.plot([0, x.max()], [0, x.max()], ls=":", color="#d37733")
        ax.set(title=f"{p} · {len(g):,}", xlabel="Predicted magnitude (%)")
        ax.set_ylim(bottom=0)
    axes[0].set_ylabel("Realized magnitude (%)")
    chart(
        fig,
        "forecast_density",
        "Large endpoint moves exceeded the forecast range",
        "240 scheduled trading minutes. Log-color counts; 1:1 reference. Full observed vertical range shown. Ex-post labels.",
        False,
    )
    fig, axes = plt.subplots(1, 2)
    e = pd.read_parquet(DATA / "COMPACT_EPISODES.parquet")
    e = e[e.design != "FRESH"].copy()
    e["period"] = np.where(e.entry_date < "2025", "Development", e.entry_date.str[:4])
    from synthesis import review_panel

    morning = review_panel()
    morning["period"] = np.where(morning.session < "2025", "Development", morning.session.str[:4])
    for ax, df, title in zip(
        axes, [morning, e], ["All 10:35 review inputs", "Actually opened episodes"]
    ):
        for p in PC:
            v = df.loc[df.period == p, "q"].dropna().sort_values()
            ax.step(
                v,
                np.arange(1, len(v) + 1) / len(v),
                where="post",
                color=PC[p],
                label=f"{p} · {len(v):,}",
            )
        ax.set(title=title, xlabel="Frozen size factor q", ylabel="Cumulative fraction")
        ax.legend(fontsize=8)
    chart(
        fig,
        "forecast_q",
        "How often inverse-magnitude sizing reached its clamps",
        "240 scheduled trading minutes. The same daily forecast can support several policies; right panel counts genuine physical entries.",
    )
    fig, axes = plt.subplots(1, 2)
    arr = []
    for i, p in enumerate(PC):
        g = e[e.period == p]
        xx = np.arange(2)
        for j, side in enumerate(SC):
            v = g[g.side == side].entry_h10.dropna()
            axes[0].scatter(
                j + (i - 1) * 0.16,
                (v > 0).mean() * 100,
                s=75,
                color=PC[p],
                label=p if j == 0 else None,
            )
            axes[0].annotate(
                str(len(v)),
                (j + (i - 1) * 0.16, (v > 0).mean() * 100),
                xytext=(0, 8),
                textcoords="offset points",
                ha="center",
                fontsize=8,
            )
        axes[1].bar(i, scores.loc[p, "rank_IC"], color=PC[p])
    axes[0].axhline(50, color=".4", ls=":")
    axes[0].set(
        xticks=[0, 1],
        xticklabels=["Long", "Short"],
        ylabel="Favorable signed 10-session outcome (%)",
        ylim=(10, 82),
    )
    axes[0].legend(fontsize=8)
    axes[1].set(
        xticks=range(3),
        xticklabels=["Dev folds", "2025", "Q1 2026"],
        ylabel="Unsigned rank IC (240 scheduled minutes)",
    )
    chart(
        fig,
        "forecast_vs_direction",
        "The direction test and the magnitude test answer different questions",
        note + " Entry-point labels show signed-test N.",
    )
    fig, axes = plt.subplots(1, 3, figsize=(12, 5))
    for ax, p in zip(axes, PC):
        part = e[e.period == p]
        for side in SC:
            g = (
                part[part.side == side]
                .groupby("q_bin")
                .direction_240_origin.agg(["mean", "count"])
                .reindex(["0.50 floor", "(0.50, 1.00)", "[1.00, 1.50)", "1.50 ceiling"])
            )
            ax.plot(range(4), 100 * g["mean"], "o-", color=SC[side], label=side.title())
            ax.text(
                0.03,
                0.02 + 0.065 * (side == "LONG"),
                side[0]
                + " n "
                + " / ".join(str(int(v)) if pd.notna(v) else "0" for v in g["count"]),
                transform=ax.transAxes,
                fontsize=7,
                color=SC[side],
            )
        ax.set_xticks(range(4), ["0.5", "<1", "<1.5", "1.5"])
        ax.set(title=p, xlabel="Position factor q bin")
        ax.axhline(0, color=".4", lw=0.6)
    axes[0].set_ylabel("Mean signed endpoint move (%)")
    axes[0].legend(fontsize=8)
    chart(
        fig,
        "forecast_trade_bins",
        "A larger q did not determine the direction of the move",
        "240 scheduled trading minutes from score origin. Physical-entry subset, next endpoint observed ex post. No q was recalculated.",
    )
    z["size_regime"] = np.where(
        z.A > scores.loc["Development", "tail_threshold"], "retrospective upper tail", "remaining"
    )
    stock = load("STOCK_SECTOR_CONTRIBUTION")[["ticker", "sector"]].drop_duplicates()
    z = z.merge(stock, on="ticker", validate="many_to_one")
    context = (
        pd.concat([load("DEV_PANEL_CONTEXT"), load("PANEL_CONTEXT")])
        .sort_values("date")
        .set_index("date")
    )
    trailing = context.mean_log_move.rolling(20, min_periods=20).sum().shift(1)
    z["prior_panel"] = z.origin.dt.strftime("%Y-%m-%d").map(trailing)
    z["prior_regime"] = np.select(
        [z.prior_panel.isna(), z.prior_panel < 0],
        ["unavailable", "prior panel falling"],
        "prior panel nonnegative",
    )
    rows = []
    for field in ["sector", "prior_regime", "size_regime", "slot"]:
        for (p, v), h in z.groupby(["period", field]):
            rows.append(
                dict(
                    period=p,
                    dimension=field,
                    group=v,
                    n=len(h),
                    MAE=h.abs_error.mean(),
                    MSE=h.squared_error.mean(),
                    bias=h.bias.mean(),
                    mean_actual=h.A.mean(),
                    mean_pred=h.magnitude.mean(),
                )
            )
    write_table("LSTM_REGIME_SECTOR_SLOT", rows)
    perf("model_figures", start)


if __name__ == "__main__":
    run()
