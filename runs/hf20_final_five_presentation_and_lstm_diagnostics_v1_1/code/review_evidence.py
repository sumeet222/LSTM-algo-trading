"""Cross-check financial witnesses, measurement denominators and original fold weights."""

import gzip
import pickle
import numpy as np
import pandas as pd
from shared import DATA, T, REF, P1, P2, FOLDS, IDS, POL, FREEZE, read, sha, dump, write_table
from forecast import RISK_FILE, SYMBOLS


def run():
    sources = []
    for year in (2025, 2026):
        archive = read(P2 / f"FORECAST_SOURCE_{year}.json")
        for path, expected in archive["source_hashes"].items():
            sources.append(
                dict(
                    period=year,
                    path=path,
                    sha256=expected,
                    authority="frozen transfer source receipt",
                )
            )
        for item in read(P2 / f"MARKET_{year}.json")["sources"]:
            sources.append(
                dict(
                    period=year,
                    path=item["path"],
                    sha256=item["sha256"],
                    authority="funded market receipt",
                )
            )
    for path, expected in read(P1 / "FROZEN_DEPENDENCY_CHECK.json")["deps"].items():
        sources.append(
            dict(
                period="development",
                path=path,
                sha256=expected,
                authority="frozen dependency receipt",
            )
        )
    write_table("RECEIPTED_MODEL_AND_MARKET_INPUTS", sources)
    z = pd.read_parquet(DATA / "COMPACT_EPISODES.parquet")
    bookdates = sorted(
        pd.read_parquet(
            DATA / "PLOT_SERIES.parquet",
            filters=[("design", "==", "DEVELOPMENT")],
            columns=["date"],
        ).date.unique()
    )
    proofs = []
    for folder in [P1, REF]:
        p = folder / "ENDING_AGGREGATE_STATE.pkl.gz"
        witness = (
            read(P1 / "FUNDED_RUN_RECEIPT.json")["ending_sha256"]
            if folder == P1
            else read(REF / "HANDOFF_QA.json")["current_artifact_SHA256"][p.name]
        )
        assert sha(p) == witness
        with gzip.open(p, "rb") as stream:
            state = pickle.load(stream)
        for n, b in enumerate(state["books"]):
            if b.account_id not in IDS or (folder == REF) != (b.account_id == "M04_F4-B"):
                continue
            sub = z[(z.policy == IDS[b.account_id]) & (z.design == "DEVELOPMENT")]
            closed = sub[sub.reason != "OPEN"]
            a = sorted(
                (
                    r["ticker"],
                    r["side"],
                    bookdates[r["entry_session"]],
                    bookdates[r["exit_session"]],
                    r["reason"],
                )
                for r in b.durations
            )
            calc = sorted(
                (SYMBOLS.index(r.ticker), r.side, r.entry_date, r.exit_date, r.reason)
                for r in closed.itertuples()
            )
            assert a == calc and len(state["episodes"][n]) == len(sub) - len(closed)
            proofs.append(
                dict(
                    policy=IDS[b.account_id],
                    closure_records=len(a),
                    open_positions=len(sub) - len(closed),
                    source=str(p),
                )
            )
    dump("data/closure_qa.json", proofs)
    risk = np.load(RISK_FILE)
    t = pd.to_datetime(risk["origin"] * 60, unit="s", utc=True).tz_convert("America/New_York")
    index = pd.MultiIndex.from_product([t, list(SYMBOLS)], names=["origin", "ticker"])
    f = pd.DataFrame(
        dict(q=risk["g"][:, :, 3].ravel(), magnitude=risk["magnitude"].ravel()), index=index
    ).reset_index()
    f["year"] = f.origin.dt.year
    f["slot"] = f.origin.dt.strftime("%H:%M")
    write_table(
        "ORIGINAL_OPERATIONAL_MODEL_COVERAGE",
        f.groupby(["year", "ticker", "slot"])
        .agg(opportunities=("q", "size"), issued=("magnitude", "count"), q_ready=("q", "count"))
        .reset_index(),
    )
    rows = []
    for p in sorted(FOLDS.glob("F*/oos_scores.parquet")):
        f = pd.read_parquet(p)
        s = pd.read_csv(p.parent / "calibration_coefficients.csv").scale.iloc[0]
        loss = (np.log1p(f.A / s) - f.Mhat) ** 2
        rows.append(
            dict(
                vintage=p.parent.name,
                n=len(f),
                weight_sum=f.weight.sum(),
                original_weighted_transformed_MSE=np.average(loss, weights=f.weight),
                unweighted_transformed_MSE=loss.mean(),
                original_weighted_decoded_MSE=np.average(
                    (f["S2C-C3"] - f.A) ** 2, weights=f.weight
                ),
            )
        )
    write_table("ORIGINAL_WEIGHTED_LOSS", rows)
    gate = pd.read_csv(T / "ENTRY_GATE_FUNNEL.csv")
    rows = []
    for (p, design, y), g in gate.groupby(["policy", "design", "year"]):
        c = g.set_index("event")["count"]
        rows.append(
            dict(
                policy=p,
                design=design,
                year=y,
                resize_band_blocks=c.get("RESIZE_BAND", 0),
                roundtrip_cost_blocks=c.get("ROUNDTRIP_COST_35BP", 0),
                missing_q_or_mark=c.get("MISSING_Q_OR_FRESH_PRICE", 0),
                resize_submitted=c.get("SUBMITTED_RESIZE", 0),
                increase_near_stop=c.get("INCREASE_STOP_DISTANCE", 0),
                C_legal=c.get("C_LEGAL_RANK", 0),
                C_fallback=c.get("C_B_FALLBACK", 0),
                initial_C_fallback=c.get("INITIAL_C_FALLBACK", 0),
                long_confirmation_fail=c.get("LONG_CONFIRM_FAIL", 0),
                short_confirmation_fail=c.get("SHORT_CONFIRM_FAIL", 0),
                capital_submission=c.get("CAPITAL_OR_HARD_CAP_AT_SUBMISSION", 0),
            )
        )
    write_table("RESIZE_CONFIRMATION_AND_STOP_USE", rows)
    # Compare stock totals to account-period whole-book dollars; fail closed at the funded tolerance.
    risks = pd.read_csv(T / "PERIOD_SCORECARD.csv", dtype={"period": str})
    stocks = pd.read_csv(T / "STOCK_SECTOR_CONTRIBUTION.csv")
    for r in risks.itertuples():
        g = stocks[
            (stocks.policy == r.policy)
            & (stocks.design == r.design)
            & stocks.year.between(int(str(r.start_date)[:4]), int(str(r.last_date)[:4]))
        ]
        assert abs(g.net.sum() - float(str(r.net_USD))) < 1e-6
    months = pd.read_csv(T / "ANNUAL_MONTHLY_RETURNS.csv")
    months = months[months.sizing == "S2C"]
    worst = months.loc[months.groupby(["policy", "design"]).net_return.idxmin()]
    write_table("WORST_MONTHS", worst)


if __name__ == "__main__":
    run()
