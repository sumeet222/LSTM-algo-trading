"""Join immutable C3 forecasts to their original scheduled endpoint and pairwise baselines."""

import time
import numpy as np
import pandas as pd
from shared import DATA, P1, P2, FOLDS, read, sha, dump, write_table, perf
from runs.hf20_final_p2_frozen_five_v1_0.forecasts import (
    RAW,
    Calendar,
    SYMBOLS,
    source_movements,
    inventory,
    INV,
)

RISK_FILE = "trading/track2/final_directional_slate_v1/SIGN_INDEPENDENT_RISK_INPUTS.npz"


def later():
    bundle = read(P2 / "FORECAST_READYNESS_AND_VINTAGE.json")
    for key, expected in zip(
        ("checkpoint", "recipe", "calibration", "phases"), bundle["bundle"]["sha256"], strict=True
    ):
        assert sha(bundle["bundle"][key]) == expected
    pieces = []
    for year in (2025, 2026):
        p = P2 / f"F24_TRANSFER_{year}.parquet"
        assert sha(p) == bundle["years"][str(year)]["output_sha256"]
        pieces.append(pd.read_parquet(p))
    f = pd.concat(pieces, ignore_index=True)
    g = f.drop_duplicates("origin")[["origin", "slot", "scheduled_endpoint"]].rename(
        columns={"origin": "entry_end_utc", "scheduled_endpoint": "exit_end_utc"}
    )
    clock = Calendar()
    assert all(
        pd.Timestamp(clock.endpoint(at)) == end for at, end in zip(g.entry_end_utc, g.exit_end_utc)
    )
    assert (f.received < f.scheduled_endpoint).all() and (f.origin < f.received).all()
    times = pd.DatetimeIndex(g.entry_end_utc) - pd.to_timedelta(
        np.where(g.slot == "09:30", 0, 1), unit="m"
    )
    keys = times.union(pd.DatetimeIndex(g.exit_end_utc) - pd.Timedelta(minutes=1))
    hashes = inventory(INV)
    pieces = []
    for month in sorted(set(keys.strftime("%Y-%m"))):
        if month > "2026-03":
            continue
        k = keys[keys.strftime("%Y-%m") == month]
        p = RAW / (month + ".parquet")
        assert sha(p) == hashes[str(p)]
        pieces.append(
            pd.read_parquet(
                p,
                columns=["ticker", "timestamp", "open", "close"],
                filters=[
                    ("timestamp", "in", k),
                    ("is_rth", "==", True),
                    ("is_genuine", "==", True),
                ],
            )
        )
    signed = source_movements(g, pd.concat(pieces))
    labels = (
        pd.DataFrame(signed, index=g.entry_end_utc, columns=list(SYMBOLS))
        .rename_axis(index="origin", columns="ticker")
        .stack()
        .rename("signed")
    )
    f = f.join(labels, on=["origin", "ticker"], validate="many_to_one")
    f["A"] = f.signed.abs()
    f["vintage"] = "F24 transfer"
    f["Mscale"] = bundle["C3_scale"]
    c = np.where(
        f.origin.dt.date == f.scheduled_endpoint.dt.date,
        bundle["C3_factors"]["INTRADAY"],
        bundle["C3_factors"]["OVERNIGHT"],
    )
    f["Mhat"] = np.where(f.magnitude > 0, np.log1p(f.magnitude / f.Mscale) - np.log(c), np.nan)
    return f


def historical():
    cache = np.load(RISK_FILE)
    origin = cache["origin"]
    parts = []
    for year in range(2021, 2025):
        folder = FOLDS / f"F{year % 100}"
        f = pd.read_parquet(folder / "oos_scores.parquet").rename(
            columns={
                "S2C-C3": "magnitude",
                "entry_end_utc": "origin",
                "exit_end_utc": "scheduled_endpoint",
                "session_date_et": "session",
            }
        )
        f["origin"] = pd.to_datetime(f.origin, utc=True)
        f["scheduled_endpoint"] = pd.to_datetime(f.scheduled_endpoint, utc=True)
        mins = pd.DatetimeIndex(f.origin).as_unit("ns").to_numpy(dtype="int64") // 60000000000
        i = np.searchsorted(origin, mins)
        assert np.array_equal(origin[i], mins)
        j = np.array([SYMBOLS.index(s) for s in f.ticker])
        for k in ("b", "floor", "rolling", "ewma"):
            f[k] = cache[k][i, j]
        f["q"] = cache["g"][i, j, 3]
        f["received"] = pd.to_datetime(
            np.where(cache["available"][i, j] >= 0, 60 * cache["available"][i, j], np.nan),
            unit="s",
            utc=True,
        )
        f["vintage"] = folder.name
        pars = pd.read_csv(folder / "calibration_coefficients.csv").set_index("group")
        f["Mscale"] = pars.scale.iloc[0]
        expected = f.Mscale * np.maximum(
            np.exp(f.Mhat.astype(float)) * f.category.map(pars.c_star) - 1, 0
        )
        np.testing.assert_allclose(expected, f.magnitude, atol=1e-12)
        parts.append(f)
    return pd.concat(parts, ignore_index=True)


def stats(f):
    e = f.magnitude - f.A
    return dict(
        n=len(f),
        mean_actual=f.A.mean(),
        median_actual=f.A.median(),
        mean_pred=f.magnitude.mean(),
        median_pred=f.magnitude.median(),
        MAE=e.abs().mean(),
        MSE=(e**2).mean(),
        RMSE=np.sqrt((e**2).mean()),
        bias=e.mean(),
        under_fraction=(e < 0).mean(),
        over_fraction=(e > 0).mean(),
        actual_over_pred=(f.A / f.magnitude.replace(0, np.nan)).median(),
        M_domain_MSE=((np.log1p(f.A / f.Mscale) - f.Mhat) ** 2).mean(),
    )


def run():
    start = time.monotonic()
    f = pd.concat([historical(), later()], ignore_index=True)
    for col in ("origin", "received", "scheduled_endpoint"):
        f[col] = pd.to_datetime(f[col], utc=True).astype("datetime64[ns, UTC]")
    f["year"] = f.origin.dt.year
    assert not f.duplicated(["origin", "ticker"]).any()
    cross = f.year != f.scheduled_endpoint.dt.year
    frontier = f.scheduled_endpoint > pd.Timestamp("2026-03-31 23:59Z")
    f["label_status"] = np.select(
        [frontier, cross & f.A.isna(), cross, f.A.isna(), f.magnitude.isna()],
        [
            "RIGHT_CENSORED",
            "CROSS_BOUNDARY_MISSING_MARK",
            "CROSS_BOUNDARY_MATURED",
            "MISSING_GENUINE_ENDPOINT_OR_ANCHOR",
            "MISSING_PREDICTION",
        ],
        "MATCHED",
    )
    f["ready"] = f.magnitude.notna()
    f["matched"] = f.label_status.eq("MATCHED")
    f["peers"] = f.groupby("origin").matched.transform("sum")
    write_table(
        "LSTM_FORECAST_COVERAGE",
        f.groupby(["year", "vintage", "slot", "ticker", "label_status"])
        .agg(
            opportunities=("ready", "size"),
            scores=("ready", "sum"),
            matched=("matched", "sum"),
            mean_matched_peers=("peers", "mean"),
        )
        .reset_index(),
    )
    z = f[f.matched].copy()
    assert (z.scheduled_endpoint <= pd.Timestamp("2026-03-31 23:59Z")).all()
    keys = [
        "origin",
        "ticker",
        "slot",
        "year",
        "vintage",
        "magnitude",
        "Mhat",
        "Mscale",
        "A",
        "signed",
        "received",
        "scheduled_endpoint",
        "q",
        "b",
        "floor",
        "rolling",
        "ewma",
        "label_status",
    ]
    f[keys].to_parquet(DATA / "LSTM_VALID_ORIGINS.parquet", index=False, compression="zstd")
    ranks = z[["origin", "magnitude", "A"]].copy()
    ranks[["rx", "ry"]] = ranks.groupby("origin")[["magnitude", "A"]].rank()

    def correlations(g):
        x = g[["magnitude", "A", "rx", "ry"]].to_numpy()
        if len(x) < 10 or np.any(x.std(axis=0) == 0):
            return (len(x), np.nan, np.nan)
        c = np.corrcoef(x.T)
        return (len(x), c[2, 3], c[0, 1])

    ic = pd.DataFrame(
        [(at, *correlations(g)) for at, g in ranks.groupby("origin")],
        columns=["origin", "peers", "spearman", "pearson"],
    )
    ic["year"] = ic.origin.dt.year
    write_table("LSTM_RANK_IC_BY_ORIGIN", ic)
    overall = []
    base = []
    bins = []
    by = []
    clamps = []
    for k, grp in z.groupby(["year", "ticker", "slot"]):
        by.append(dict(zip(("year", "ticker", "slot"), k)) | stats(grp))
    write_table("LSTM_FORECAST_METRICS_BY_STOCK_SLOT", by)
    dev = z[z.year < 2025]
    cut = np.unique(np.quantile(dev.magnitude, np.arange(0.1, 1, 0.1)))
    tail = dev.A.quantile(0.9)
    z["bin"] = np.searchsorted(cut, z.magnitude, side="left") + 1
    for p, years in [(str(y), [y]) for y in range(2021, 2027)] + [
        ("Development", [2021, 2022, 2023, 2024]),
        ("Zoom", [2023, 2024]),
        ("Later pooled", [2025, 2026]),
    ]:
        g = pd.DataFrame(z.loc[z.year.isin(years)])
        corr = ic[ic.year.isin(years)].spearman.dropna()
        large = g.A > tail
        overall.append(
            dict(
                period=p,
                **stats(g),
                origins_IC=len(corr),
                rank_IC=corr.mean(),
                median_IC=corr.median(),
                positive_IC=(corr > 0).sum(),
                negative_IC=(corr < 0).sum(),
                tail_threshold=tail,
                tail_N=large.sum(),
                tail_miss=(g.magnitude[large] <= tail).mean(),
            )
        )
        for b in ("b", "rolling", "ewma"):
            h = g.dropna(subset=[b])
            m = ((h.magnitude - h.A) ** 2).mean()
            v = ((h[b] - h.A) ** 2).mean()
            base.append(
                dict(
                    period=p,
                    benchmark=b,
                    n=len(h),
                    eligible=len(g),
                    model_MSE=m,
                    benchmark_MSE=v,
                    skill=1 - m / v if v else np.nan,
                    model_MAE=(h.magnitude - h.A).abs().mean(),
                    benchmark_MAE=(h[b] - h.A).abs().mean(),
                )
            )
        for b, h in g.groupby("bin"):
            bins.append(
                dict(
                    period=p,
                    bin=b,
                    n=len(h),
                    mean_pred=h.magnitude.mean(),
                    mean_actual=h.A.mean(),
                    actual_p10=h.A.quantile(0.1),
                    actual_p90=h.A.quantile(0.9),
                )
            )
        for slot, h in pd.DataFrame(f.loc[f.year.isin(years)]).groupby("slot"):
            q = h.q.dropna()
            clamps.append(
                dict(
                    period=p,
                    slot=slot,
                    opportunities=len(h),
                    ready=len(q),
                    lower=(q == 0.5).mean(),
                    upper=(q == 1.5).mean(),
                    mean_q=q.mean(),
                    median_b=h.b.median(),
                    median_floor=h.floor.median(),
                    mean_magnitude=h.magnitude.mean(),
                )
            )
    for name, rows in [
        ("LSTM_FORECAST_METRICS_BY_PERIOD", overall),
        ("LSTM_MATCHED_MAGNITUDE_BASELINES", base),
        ("LSTM_CALIBRATION_BINS", bins),
        ("LSTM_Q_CLIPPING_AND_SIZING", clamps),
    ]:
        write_table(name, rows)
    dump(
        "data/forecast_qa.json",
        dict(
            available_scores=int(f.ready.sum()),
            historical_scientific_rows=len(dev),
            later_opportunities=int((f.year >= 2025).sum()),
            cross_boundary=int(cross.sum()),
            frontier_censored=int(frontier.sum()),
            all_scheduled_later_endpoints_verified=True,
            checkpoint=sha(FOLDS / "F24/restricted_final.pt"),
            fixed_predicted_decile_edges=cut.tolist(),
            new_inference=0,
        ),
    )
    perf("forecast", start)


if __name__ == "__main__":
    run()
