"""Read the original financial ledgers. Difference cumulative dollars within funding paths."""

from decimal import Decimal
import pyarrow.parquet as pq
from shared import (
    OUT,
    T,
    DATA,
    P1,
    P2,
    REF,
    CTRL,
    FOLDS,
    IDS,
    POL,
    NAMES,
    COL,
    read,
    sha,
    dump,
    write_table,
    chart,
    perf,
)
import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.dates import date2num
from runs.hf20_final_p2_frozen_five_v1_0.report import MONEY, frame_stats


def inventory():
    sources = []
    for folder in (P1, P2, REF, CTRL):
        for p in sorted(folder.iterdir()):
            if p.suffix in (".csv", ".parquet", ".json", ".gz", ".md", ".py") and p.is_file():
                n = (
                    pq.read_metadata(p).num_rows
                    if p.suffix == ".parquet"
                    else sum(1 for _ in p.open()) - 1
                    if p.suffix == ".csv"
                    else None
                )
                sources.append(dict(path=str(p), rows=n, sha256=sha(p), population=folder.name))
    for p in sorted(FOLDS.glob("F*/oos_scores.parquet")):
        sources.append(
            dict(
                path=str(p),
                rows=pq.read_metadata(p).num_rows,
                sha256=sha(p),
                population=p.parent.name,
            )
        )
    write_table("INPUT_ARTIFACTS", sources)
    (OUT / "INPUT_INVENTORY.md").write_text("""# Source inventory

[File-level record counts, paths and SHA-256](tables/INPUT_ARTIFACTS.csv) cover both final runs, the archived neural books, the classical control archive and original fold panels. Account IDs are mapped in the [freeze](../hf20_final_p1_v1_2_recovery/FINAL_FIVE_FREEZE.json).

| Source and period | Grain, keys and use |
|---|---|
| P1 DAILY_NAV and original 216-account DAILY_NAV, 2021–24 | Account × XNYS session. Four intervention IDs from P1, M04_F4-B from the original archive. Cumulative exact dollars, marked inventory and minute exposure integrals. |
| P1 and original ending state | Funded book × ticker, closure ordering, signed physical duration, open positions, annual counters. P1 BASE event studies describe a different population for four finalists. |
| P2 DAILY_NAV and stock, mechanism, inventory tables | Policy × sizing × funding design × session/year/ticker. 2025 and Q1 2026. Counts, receipts and side-dollar attribution. |
| P2 F24_TRANSFER, source coverage, native selection | Origin × ticker, or selection date × policy. Actual prediction, assumed receipt, native quorum, frozen baseline and position factor. |
| F21–F24 oos_scores | Original fold × origin × ticker on the original scientific evaluation grid. Actual endpoint magnitude and decoded C3 prediction. |
| Original canonical minute partitions | Genuine RTH ticker × UTC minute. Month-filtered retrospective label and trade path joins through March 2026. |
| P1/P2 freeze, parity, financial and handoff receipts | File hashes, chronology, reconciliation and original engine contracts. |
""")


def run():
    start = time.monotonic()
    inventory()
    frames = []
    for folder, ids in [(P1, [i for i in IDS if i != "M04_F4-B"]), (REF, ["M04_F4-B"])]:
        f = pd.read_parquet(folder / "DAILY_NAV.parquet", filters=[("account_id", "in", ids)])
        f["policy"] = f.account_id.map(IDS)
        f["design"] = "DEVELOPMENT"
        f["sizing"] = "S2C"
        frames.append(f)
    frames.append(pd.read_parquet(P2 / "DAILY_NAV.parquet"))
    all_days = pd.concat(frames, ignore_index=True)
    daily = []
    scores = []
    months = []
    dds = []
    checks = 0
    for (policy, design, sizing), g in all_days.groupby(["policy", "design", "sizing"]):
        g = g.sort_values("date").reset_index(drop=True)
        assert g.date.is_unique and g.date.max() <= "2026-03-31"
        for c in ["nav", "cash", "claims", "physical_value", "special_value", "restricted", *MONEY]:
            g[c] = g[c].map(Decimal)
        r = g.nav.astype(float).pct_change()
        r.iloc[0] = float(g.nav.iloc[0]) / 100000 - 1
        h = pd.DataFrame(
            dict(
                date=g.date,
                policy=policy,
                design=design,
                sizing=sizing,
                nav=g.nav.astype(float),
                daily_return=r,
            )
        )
        for k in ("gross", "net", "long", "short"):
            h[k] = g[k + "_fraction_minutes"] / g.measurable_minutes
        h["drawdown"] = 1 - h.nav / h.nav.cummax().clip(lower=100000)
        for k in (21, 63):
            v = r.rolling(k).std()
            h[f"vol{k}"] = v * np.sqrt(252)
            h[f"sharpe{k}"] = r.rolling(k).mean() / v.replace(0, np.nan) * np.sqrt(252)
        for side in ("LONG", "SHORT"):
            p = g[side + "_price"] + g[side + "_actions"] - g[side + "_cost"]
            h[side] = p.diff().fillna(p.iloc[0]).astype(float)
        residual = (
            g.nav
            - 100000
            - g.price_pnl
            - g.action_pnl
            + g.commission
            + g.spread
            + g.impact
            + g.borrow
        ).abs()
        sides = (
            g.nav
            - 100000
            - g.LONG_price
            - g.SHORT_price
            - g.LONG_actions
            - g.SHORT_actions
            + g.LONG_cost
            + g.SHORT_cost
        ).abs()
        assert residual.max() < Decimal("1e-7") and sides.max() < Decimal("1e-7")
        checks += len(g)
        daily.append(h)
        names = {y: g.date.str.startswith(y) for y in sorted(set(g.date.str[:4]))}
        if design == "DEVELOPMENT":
            names.update(Development=g.date.notna(), Zoom=g.date >= "2023")
        if design == "CONTINUOUS":
            names["Later pooled"] = g.date.notna()
        for name, ok in names.items():
            idx = np.flatnonzero(ok)
            first = idx[0]
            part = g.loc[ok]
            row = frame_stats(
                part,
                g.iloc[first - 1].to_dict() if first else {},
                dict(policy=policy, design=design, sizing=sizing),
                name,
            )
            a = h.loc[ok]
            prior = float(row["start_NAV"])
            peak = a.nav.cummax().clip(lower=prior)
            dd = 1 - a.nav / peak
            low = dd.idxmax()
            before = a.loc[:low]
            top = before.nav.idxmax()
            row.update(
                worst_trough=a.date.loc[low] if dd.max() > 0 else None,
                prior_peak=before.date.loc[top]
                if dd.max() > 0 and before.nav.max() >= prior
                else "opening capital",
                underwater_days=int((dd > 0).sum()),
                down_days=int((a.daily_return < 0).sum()),
                short_gain_on_down_days=int(((a.SHORT > 0) & (a.daily_return < 0)).sum()),
            )
            scores.append(row)
        for m, part in h.groupby(h.date.str[:7]):
            months.append(
                dict(
                    policy=policy,
                    design=design,
                    sizing=sizing,
                    month=m,
                    net_return=np.prod(1 + part.daily_return) - 1,
                    sessions=len(part),
                )
            )
        if sizing == "S2C":
            for _, part in h[h.drawdown > 0].groupby((h.drawdown == 0).cumsum()):
                i = part.drawdown.idxmax()
                dds.append(
                    dict(
                        policy=policy,
                        design=design,
                        first_underwater=part.date.iloc[0],
                        trough=part.date.loc[i],
                        last_underwater=part.date.iloc[-1],
                        sessions=len(part),
                        depth=part.drawdown.loc[i],
                        censored_end=part.index[-1] == len(h) - 1,
                    )
                )
    d = pd.concat(daily)
    d[d.sizing == "S2C"].to_parquet(DATA / "PLOT_SERIES.parquet", index=False, compression="zstd")
    s = pd.DataFrame(scores)
    write_table("PERIOD_SCORECARD", s[s.sizing == "S2C"])
    write_table("CLASSICAL_FUNDED_COMPARISON", s[s.design != "DEVELOPMENT"])
    write_table("ANNUAL_MONTHLY_RETURNS", months)
    write_table("DRAWDOWN_EPISODES", dds)
    write_table(
        "LONG_SHORT_ACCOUNT_ATTRIBUTION",
        s.loc[
            s.sizing == "S2C",
            ["policy", "design", "period", *MONEY, "long_net", "short_net", "net_USD"],
        ],
    )
    equity_panels(d)
    dump(
        "data/account_qa.json",
        dict(
            account_days=checks,
            exact_decimal_bridge_tolerance="1e-7",
            primary_days=len(d[d.sizing == "S2C"]),
        ),
    )
    perf("accounts", start)


def equity_panels(d):
    for name, design, a, b in [
        ("development", "DEVELOPMENT", "2021", "2025"),
        ("zoom", "DEVELOPMENT", "2023", "2025"),
        ("2025", "CONTINUOUS", "2025", "2026"),
        ("carried", "CONTINUOUS", "2025", "2027"),
        ("fresh", "FRESH", "2026", "2027"),
    ]:
        fig, ax = plt.subplots()
        for policy in POL:
            sample = d[
                (d.policy == policy)
                & (d.design == design)
                & (d.sizing == "S2C")
                & (d.date >= a)
                & (d.date < b)
            ]
            ax.plot(
                pd.to_datetime(sample.date),
                sample.nav / 1000,
                label=NAMES[policy],
                color=COL[policy],
            )
        boundaries = {
            "development": ["2024-12-31"],
            "zoom": ["2024-12-31"],
            "2025": ["2025-12-31"],
            "carried": ["2025-12-31", "2026-03-31"],
            "fresh": ["2026-03-31"],
        }
        for boundary in boundaries[name]:
            at = float(date2num(pd.Timestamp(boundary).to_pydatetime()))
            ax.axvline(at, ls=":", color="#6c7580", linewidth=0.8)
            ax.annotate(
                boundary,
                xy=(at, 0),
                xycoords=ax.get_xaxis_transform(),
                xytext=(-2, 4),
                textcoords="offset points",
                ha="right",
                va="bottom",
                fontsize=8,
                color="#3e4952",
            )
        ax.set_ylabel("Marked NAV ($ thousands)")
        ax.legend(ncol=3)
        chart(
            fig,
            "equity_" + name,
            "Funded equity  ·  "
            + dict(
                development="2021–24 development",
                zoom="2023–24 detail",
                carried="2025 through March 2026",
                fresh="Q1 2026 fresh start",
            ).get(name, name),
            "Five independently funded books. Inventory is marked at the end of each window.",
        )


if __name__ == "__main__":
    run()
