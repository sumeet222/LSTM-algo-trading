"""Secondary evidence for the talk. These joins use the same frozen review populations."""

import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from shared import DATA, P1, P2, REF, T, IDS, POL, NAMES, chart, write_table, perf
from figures import load, PC, SC, short
from runs.hf20_final_p2_frozen_five_v1_0.forecasts import RAW
from synthesis import review_panel


def run():
    start = time.monotonic()
    e = pd.read_parquet(DATA / "COMPACT_EPISODES.parquet")
    e["period"] = np.where(e.entry_date < "2025", "Development", e.entry_date.str[:4])
    e["exit_period"] = np.where(
        e.exit_date.fillna("9999") < "2025", "Development", e.exit_date.str[:4]
    )
    src = load("NATIVE_SELECTION")
    s = load("PERIOD_SCORECARD")
    s = s[s.period.isin(PC) & (s.design != "FRESH")]
    gate = load("ENTRY_GATE_FUNNEL")
    gate["period"] = np.where(gate.year < 2025, "Development", gate.year.astype(str))
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.8))
    for ax, p in zip(axes, PC):
        g = gate[(gate.period == p) & (gate.design != "FRESH")]
        for policy in POL:
            y = (
                g[g.policy == policy]
                .groupby("event")["count"]
                .sum()
                .reindex(
                    [
                        "SOURCE_RANKABLE_NAMES",
                        "NATIVE_CANDIDATES",
                        "Z_OR_NATIVE_PASS",
                        "SUBMITTED_ENTRY",
                        "NEW_EPISODES",
                    ]
                )
                .fillna(0)
            )
            ax.plot(range(5), y, "o-", ms=3, label=short(policy))
            ax.set_yscale("symlog", linthresh=1)
        ax.set_xticks(
            range(5), ["Rankable", "Native", "Overlay", "Submitted", "Opened"], rotation=35
        )
        ax.set_title(p)
    axes[0].set_ylabel("Counts · symmetric log scale")
    axes[0].legend(fontsize=7)
    chart(
        fig,
        "entry_funnel",
        "From source support to actual opening fills",
        "All scheduled selections; observations may recur. Submitted counts discretionary entry orders only. Failed cost and resize checks are tabulated separately.",
    )
    fig, axes = plt.subplots(1, 3, figsize=(13, 5))
    for ax, p in zip(axes, PC):
        group = e[(e.exit_period == p) & (e.design != "FRESH")].dropna(subset=["net"])
        edges = np.histogram_bin_edges(group.net, bins=24)
        for side in SC:
            v = group[group.side == side].net
            ax.hist(
                v,
                bins=edges,
                histtype="step",
                lw=1.8,
                color=SC[side],
                label=f"{side.title()} n={len(v)}",
            )
            ax.axvline(v.median(), color=SC[side], ls=":", lw=1)
        ax.set(title=p, xlabel="Closed attributable P&L ($)")
        ax.legend(fontsize=8)
        ax.axvline(0, color=".5", lw=0.6)
    axes[0].set_ylabel("Episode count")
    chart(
        fig,
        "closed_trade_histograms",
        "Net-dollar payoff distributions by side",
        "Dashed marks show side medians. Later shapes apply to identifiable dollars only; use price-return curves for broader coverage.",
    )
    controls = load("CLASSICAL_FUNDED_COMPARISON")
    fig, axes = plt.subplots(1, 3, figsize=(13, 5))
    for ax, (p, design) in zip(
        axes, [("2025", "CONTINUOUS"), ("2026", "CONTINUOUS"), ("2026", "FRESH")]
    ):
        z = controls[(controls.period == p) & (controls.design == design)]
        for k, arm in enumerate(["S2C", "EQUAL", "ROLLING_RISK", "EWMA_RISK"]):
            v = z[z.sizing == arm].set_index("policy").loc[POL]
            ax.plot(np.arange(5), v.net_return * 100, "o", ms=7 - k * 0.8, label=arm)
        ax.axhline(0, color=".5", lw=0.7)
        ax.set_xticks(range(5), [short(k) for k in POL], rotation=35)
        ax.set_title(p + " · " + design.lower())
    axes[0].legend(fontsize=7)
    axes[0].set_ylabel("Funded NAV return (%)")
    chart(
        fig,
        "funded_sizing_controls",
        "How the original sizing controls performed on the same policies",
        "Different gross exposures. C exit still uses neural information in each BN-D04 control. Q1 2026 is partial-year.",
    )
    stop = e[(e.reason == "STOP") & (e.price_return < 0) & (e.design != "FRESH")].copy()
    stop["followthrough"] = np.select(
        [stop.post_exit_10.isna(), stop.post_exit_10 > 0, stop.post_exit_10 < 0],
        ["CENSORED", "FAVORABLE", "ADVERSE"],
        "FLAT",
    )
    r = (
        stop.groupby(["policy", "exit_period", "side", "followthrough"])
        .agg(
            n=("ticker", "size"),
            prior_MAE=("MAE", "median"),
            prior_MFE=("MFE", "median"),
            entry_h10=("entry_h10", "median"),
            post_exit_10=("post_exit_10", "median"),
        )
        .reset_index()
    )
    write_table("LOSS_STOP_OUTCOMES", r)
    fig, axes = plt.subplots(1, 3, figsize=(12, 5))
    for ax, p in zip(axes, PC):
        g = stop[stop.exit_period == p]
        for j, c in enumerate(["FAVORABLE", "ADVERSE"]):
            v = g[g.followthrough == c]
            if not len(v):
                continue
            ax.plot(
                range(3),
                [v.MAE.median() * 100, v.MFE.median() * 100, v.post_exit_10.median() * 100],
                "o-",
                label=f"{c.lower()} · {len(v)}",
                color=["#0e7b73", "#bc5c37"][j],
            )
        ax.axhline(0, color=".4", lw=0.7)
        ax.set_xticks(range(3), ["Prior MAE", "Prior MFE", "Post 10d"])
        ax.set_title(p)
        ax.legend(fontsize=8)
    axes[0].set_ylabel("Median signed log return (%)")
    chart(
        fig,
        "stop_cost_of_waiting",
        "Loss-making stop exits faced risk before subsequent moves",
        "Groups defined using future 10-session moves. MAE/MFE observed on received closes. A favorable later move was never guaranteed.",
    )
    pool = e[
        (e.design == "CONTINUOUS") & (e.reason == "STOP") & e.net.notna() & e.exit_minute.notna()
    ].copy()
    selected = []
    for policy, sgn in [(POL[1], 1), (POL[2], -1), (POL[3], 1), (POL[4], -1)]:
        sub = pool[(pool.policy == policy) & (pool.net * sgn > 0)]
        if len(sub):
            selected.append(sub.loc[(sub.net - sub.net.median()).abs().idxmin()])
    fig, axg = plt.subplots(2, 2, figsize=(12, 6.7))
    descriptions = []
    # Union of relevant month/ticker windows, a single projection per partition.
    tickers = [r.ticker for r in selected]
    frames = []
    for month in pd.period_range(
        min(r.entry_date for r in selected), max(r.exit_date for r in selected), freq="M"
    ):
        p = RAW / (str(month) + ".parquet")
        windows = [r for r in selected if r.entry_date[:7] <= str(month) <= r.exit_date[:7]]
        if not windows:
            continue
        filters = [
            [
                ("ticker", "==", r.ticker),
                ("timestamp", ">=", r.entry_ET.tz_convert("UTC")),
                ("timestamp", "<=", r.exit_ET.tz_convert("UTC")),
                ("is_rth", "==", True),
                ("is_genuine", "==", True),
            ]
            for r in windows
        ]
        frames.append(pd.read_parquet(p, columns=["ticker", "timestamp", "close"], filters=filters))
    source = pd.concat(frames)
    for ax, r in zip(axg.flat, selected):
        g = source[
            (source.ticker == r.ticker) & source.timestamp.between(r.entry_ET, r.exit_ET)
        ].sort_values("timestamp")
        ax.plot(g.timestamp, g.close, color="#155877", lw=0.8)
        ax.scatter(
            [r.entry_ET, r.exit_ET],
            [r.entry_external, r.exit_external],
            color=["#147d64", "#a34b35"],
            s=25,
        )
        ax.set_title(
            f"{short(r.policy)} · {r.side.lower()} {r.ticker} · ${r.net:+,.0f}", fontsize=11
        )
        ax.set_ylabel("Share price ($)")
        ax.tick_params(axis="x", labelrotation=15, labelsize=8)
        descriptions.append(
            dict(
                policy=r.policy,
                side=r.side,
                ticker=r.ticker,
                entry=str(r.entry_ET),
                exit=str(r.exit_ET),
                net=r.net,
                allocation=r.allocation,
            )
        )
    chart(
        fig,
        "later_trade_examples",
        "Four observed later trades with attributable dollars",
        "Cases nearest their policy’s median identified gain or loss. Dots are external fills. Hourly stop levels were absent from these later receipts.",
    )
    write_table("LATER_TRADE_CASES", descriptions)
    q = review_panel()
    q["year"] = q.session.str[:4]
    write_table(
        "MORNING_MODEL_READINESS",
        q.groupby("year")
        .agg(
            opportunities=("q", "size"),
            ready=("q", "count"),
            at_floor=("q", lambda v: (v == 0.5).sum()),
            at_ceiling=("q", lambda v: (v == 1.5).sum()),
            median_q=("q", "median"),
        )
        .reset_index(),
    )
    # Conditional diagnoses are pre-labelled slices of observed trades, never funded alternatives.
    rows = []
    for label, series in [
        (
            "observed outcome",
            np.select(
                [e.reason == "OPEN", e.net.isna(), e.net > 0, e.net < 0],
                ["open", "unallocated", "net gain", "net loss"],
                "flat",
            ),
        ),
        ("strength", pd.cut(e.selection_strength, [-np.inf, 0.5, 1, 2, np.inf]).astype(str)),
        (
            "relative6",
            np.select(
                [e.relative6.isna(), e.relative6 < 0], ["missing", "negative"], "nonnegative"
            ),
        ),
        (
            "pre-entry market",
            np.select(
                [e.prior_panel_20.isna(), e.prior_panel_20 < 0], ["missing", "declining"], "rising"
            ),
        ),
    ]:
        for k, g in e.assign(group=series).groupby(["policy", "period", "design", "side", "group"]):
            rows.append(
                dict(zip(("policy", "period", "design", "side", "group"), k))
                | dict(
                    dimension=label,
                    n=len(g),
                    signed_30=g.minute_30.median(),
                    signed_240=g.minute_240.median(),
                    signed_10sessions=g.entry_h10.median(),
                    supported_10=g.entry_h10.count(),
                    MAE=g.MAE.median(),
                    MFE=g.MFE.median(),
                    net_n=g.net.count(),
                    median_initial_notional=g.initial_notional.median(),
                )
            )
    write_table("DIRECTION_STRENGTH_REGIME_OUTCOME", rows)
    cost = load("EXECUTION_COSTS_AND_TURNOVER")
    side = load("SIDE_METRICS")
    score = load("PERIOD_SCORECARD")
    top = load("STOCK_SECTOR_CONTRIBUTION")
    evidence = []
    for r in side.itertuples():
        sc = score[
            (score.period == r.period) & (score.policy == r.policy) & (score.design == r.design)
        ].iloc[0]
        st = (
            top[
                (top.policy == r.policy)
                & (top.design == r.design)
                & top.year.between(int(sc.start_date[:4]), int(sc.last_date[:4]))
            ]
            .groupby("ticker")
            .net.sum()
        )
        stpos = st[st > 0]
        sel = src[(src.policy == r.policy) & src.date.between(sc.start_date, sc.last_date)]
        bb = load("LSTM_MATCHED_MAGNITUDE_BASELINES")
        v = bb[(bb.period == r.period) & (bb.benchmark == "b")].iloc[0]
        evidence.append(
            dict(
                policy=r.policy,
                period=r.period,
                design=r.design,
                side=r.side,
                source_selection_reviews=len(sel),
                mean_rankable=sel.rankable.mean(),
                top_ticker=st.idxmax() if len(stpos) else None,
                top_positive_concentration=stpos.max() / stpos.sum() if len(stpos) else np.nan,
                commission_book=sc.commission,
                spread_book=sc.spread,
                impact_book=sc.impact,
                borrow_side=sc.borrow if r.side == "SHORT" else 0.0,
                model_vintage="F24 transfer"
                if sc.start_date >= "2025"
                else "original annual folds",
                matched_baseline_skill=v.skill,
                matched_n=v.n,
            )
        )
    write_table(
        "FAILURE_ATTRIBUTION_MATRIX",
        side.merge(pd.DataFrame(evidence), on=["policy", "period", "design", "side"]),
    )
    # Direct original same-exit exploratory comparison for the frozen L2 arm.
    archived = pd.read_csv(REF / "ALL_ACCOUNT_SCORES.csv")
    selected_base = archived[archived.account_id == "MICRO-CROSS-60_W2-B"].iloc[0]
    l2 = s[(s.policy == POL[2]) & (s.period == "Development")].iloc[0]
    write_table(
        "EXPLORATORY_L2_BASE",
        [
            dict(
                arm="BASE",
                net=selected_base.net_USD,
                Sharpe=selected_base.Sharpe,
                drawdown=selected_base.max_drawdown,
            ),
            dict(arm="L2", net=l2.net_USD, Sharpe=l2.annualized_Sharpe, drawdown=l2.max_drawdown),
        ],
    )
    perf("supplements", start)


if __name__ == "__main__":
    run()
