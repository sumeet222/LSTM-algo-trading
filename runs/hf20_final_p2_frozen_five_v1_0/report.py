"""Reconcile signed exact dollar bridges and summarize all primary and secondary paths."""

from __future__ import annotations
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from .fund import get_data
from .market import SYMBOLS
from .preflight import OUT, P1, read, save, sha

GROUP = ["policy", "sizing", "design"]
MONEY = [
    "price_pnl",
    "action_pnl",
    "commission",
    "spread",
    "impact",
    "borrow",
    "funding",
    "LONG_price",
    "SHORT_price",
    "LONG_actions",
    "SHORT_actions",
    "LONG_cost",
    "SHORT_cost",
]
STOCK = ["price", "actions", "commission", "spread", "impact", "borrow"]
ZERO = D(0)
CAP = D(100000)


def percent(a, b):
    return float(a / b) if b else None


def frame_stats(g: pd.DataFrame, initial: dict, key: dict, period: str) -> dict:
    last = g.iloc[-1]
    base = initial.get("nav", CAP)
    nav = np.array([float(base), *g.nav.astype(float)])
    returns = nav[1:] / nav[:-1] - 1
    vol = np.std(returns, ddof=1)
    negative = np.sqrt(np.mean(np.minimum(returns, 0) ** 2))
    change = {m: last[m] - initial.get(m, ZERO) for m in MONEY}
    net = last.nav - base
    assert abs(
        net
        - change["price_pnl"]
        - change["action_pnl"]
        + sum((change[k] for k in ("commission", "spread", "impact", "borrow")), ZERO)
    ) < D("1e-7")
    ret = pd.Series(returns, index=pd.DatetimeIndex(g.date))
    week = (1 + ret).groupby(pd.DatetimeIndex(ret.index).to_period("W-FRI")).prod() - 1
    month = (1 + ret).groupby(pd.DatetimeIndex(ret.index).to_period("M")).prod() - 1
    days = g.measurable_minutes.sum()
    gy = g.gross_dollar_minutes.sum() / (390 * 252)
    result = dict(
        **key,
        period=period,
        sessions=len(g),
        start_date=g.date.iloc[0],
        last_date=g.date.iloc[-1],
        start_NAV=base,
        end_NAV=last.nav,
        net_USD=net,
        net_return=float(net / base),
        annualized_Sharpe=percent(np.sqrt(252) * returns.mean(), vol),
        annualized_Sortino=percent(np.sqrt(252) * returns.mean(), negative),
        annualized_volatility=vol * np.sqrt(252),
        max_drawdown=float(np.max(1 - nav / np.maximum.accumulate(nav))),
        daily_ES95_loss=-float(np.sort(returns)[: int(np.ceil(0.05 * len(g)))].mean()),
        worst_week=str(week.idxmin()),
        worst_week_return=week.min(),
        worst_month=str(month.idxmin()),
        worst_month_return=month.min(),
        **change,
        long_net=change["LONG_price"] + change["LONG_actions"] - change["LONG_cost"],
        short_net=change["SHORT_price"] + change["SHORT_actions"] - change["SHORT_cost"],
        end_cash=last.cash,
        end_signed_claims=last.claims,
        end_inventory_value=last.physical_value,
        end_restricted_cash=last.restricted,
        max_name=g.peak_name.max(),
        max_sector=g.peak_sector.max(),
        min_EOD_cash_less_collateral_and_net_claim_liability=min(
            float(a - b + min(c, ZERO)) for a, b, c in zip(g.cash, g.restricted, g.claims)
        ),
        invested_days=int((g.invested_minutes > 0).sum()),
        zero_exposure_days=int((g.invested_minutes == 0).sum()),
        gross_dollar_years=gy,
        return_per_gross_dollar_year=percent(float(net), gy),
        stale_mark_minutes=int(g.stale_minutes.sum()),
        gross_cap_breach_days=int((g.gross_cap_breach_minutes > 0).sum()),
        name_cap_breach_days=int((g.name_cap_breach_minutes > 0).sum()),
        scheduled_minutes=int(g.scheduled_minutes.sum()),
    )
    for side in ("gross", "net", "long", "short"):
        result["mean_RTH_" + side] = g[side + "_fraction_minutes"].sum() / days
    assert abs(
        change["LONG_price"]
        + change["SHORT_price"]
        + change["LONG_actions"]
        + change["SHORT_actions"]
        - change["LONG_cost"]
        - change["SHORT_cost"]
        - net
    ) < D("1e-7")
    return result


def publish(folder: Path):
    frozen = read(P1 / "FINAL_FIVE_FREEZE.json")["five"]
    labels = {
        r["account_id"]: r["id"] + "_" + r["cadence"] + "-" + r["exit_method"] + "_" + r["arm"]
        for r in frozen
    }
    frames = []
    meta = {}
    inventory = []
    stock_rows = []
    entries = []
    moneys = [
        "nav",
        "cash",
        "claims",
        "physical_value",
        "special_value",
        "restricted",
        "long_value",
        "short_value",
        "residual",
        *MONEY,
    ]
    max_res = ZERO
    for year in (2025, 2026):
        seal = read(OUT / ("G1_SEAL.json" if year == 2025 else "G2_SEAL.json"))
        p = OUT / f"DAILY_{year}.parquet"
        assert sha(p) == seal["daily_sha256"]
        d = pd.read_parquet(p)
        d["policy"] = d.account_id.map(labels)
        assert d.policy.notna().all()
        frames.append(d)
        inv = pd.read_csv(OUT / f"INVENTORY_{year}.csv", dtype={"basis": str})
        inv["policy"] = inv.account_id.map(labels)
        inventory.append(inv)
        sy = pd.read_csv(OUT / f"STOCK_{year}.csv", dtype={k: str for k in STOCK})
        sy["policy"] = sy.account_id.map(labels)
        for k in STOCK:
            sy[k] = sy[k].map(D)
        sy["year"] = year
        stock_rows.append(sy)
        for rec in read(OUT / f"MECHANISM_{year}.json")["accounts"]:
            pol = labels[rec["account_id"]]
            key = (pol, rec["sizing"], rec["design"], year)
            meta[key] = rec
            counts = rec["counts"]
            holding = np.array([x["exit_session"] - x["entry_session"] for x in rec["durations"]])
            ex = Counter(r["reason"] for r in rec["durations"])
            shares = [ex.get("STOP", 0), ex.get("HARD_RISK", 0)]
            entries.append(
                dict(
                    policy=pol,
                    sizing=rec["sizing"],
                    design=rec["design"],
                    year=year,
                    long_entries=counts.get("OPEN_LONG", 0),
                    short_entries=counts.get("OPEN_SHORT", 0),
                    closed=len(holding),
                    stop_closures=shares[0],
                    hard_risk_closures=shares[1],
                    median_holding_elapsed_sessions=np.median(holding) if len(holding) else None,
                    p90_holding_elapsed_sessions=np.quantile(holding, 0.9)
                    if len(holding)
                    else None,
                    right_censored_open=rec["open_episodes"],
                    pending_orders=rec["open_pending"],
                    pending_unfilled_shares=rec["pending_shares"],
                    partially_filled_orders_with_remainder=counts.get("PARTIAL_ORDER", 0),
                    multiple_fill_portions=counts.get("MULTIPORTION_ORDER", 0),
                    zero_fill_orders=counts.get("ZERO_FILL", 0),
                    filled_external_orders=int(rec["ordersums"][0] - rec["ordersums"][-1]),
                    number_fill_portions=int(rec["ordersums"][6]),
                    raw_turnover=rec["ordersums"][4],
                    current_C_fallback=counts.get("C_B_FALLBACK", 0),
                    initial_C_fallback=counts.get("INITIAL_C_FALLBACK", 0),
                    breaker_events=counts.get("EOD_BREAKER", 0),
                    selection_sessions=counts.get("SELECTION_EVENTS", 0),
                    native_candidates=counts.get("NATIVE_CANDIDATES", 0),
                    confirmation_and_overlay_pass=counts.get("Z_OR_NATIVE_PASS", 0),
                    ATR_or_momentum_missing=counts.get("ATR_OR_MOMENTUM_MISSING", 0),
                )
            )
    daily = pd.concat(frames, ignore_index=True).sort_values(GROUP + ["date"])
    assert not daily.duplicated(GROUP + ["date"]).any()
    daily.to_parquet(OUT / "DAILY_NAV.parquet", compression="zstd", index=False)
    for k in moneys:
        daily[k] = daily[k].map(D)
    for row in daily.to_dict("records"):
        nav = row["nav"]
        err = max(
            abs(nav - row["cash"] - row["claims"] - row["physical_value"] - row["special_value"]),
            abs(
                nav
                - CAP
                - row["price_pnl"]
                - row["action_pnl"]
                + row["commission"]
                + row["spread"]
                + row["impact"]
                + row["borrow"]
            ),
            abs(
                nav
                - CAP
                - row["LONG_price"]
                - row["SHORT_price"]
                - row["LONG_actions"]
                - row["SHORT_actions"]
                + row["LONG_cost"]
                + row["SHORT_cost"]
            ),
        )
        max_res = max(max_res, err)
    assert max_res < D("1e-7")
    annual = []
    combined = []
    months = []
    lanes = []
    for key, g in daily.groupby(GROUP, sort=False):
        info = dict(zip(GROUP, key))
        prior = {}
        for y, sub in g.groupby(g.date.str[:4], sort=True):
            year = int(y)
            period = (
                "2025"
                if year == 2025
                else "2026_" + ("FRESH_START_YTD" if key[2] == "FRESH" else "CONTINUOUS_YTD")
            )
            a = frame_stats(sub, prior, info, period)
            rec = meta[(*key, year)]
            turnover = rec["ordersums"][4]
            costs = a["commission"] + a["spread"] + a["impact"] + a["borrow"]
            a.update(
                turnover=turnover,
                cost_per_turnover=percent(float(costs), turnover),
                cost_per_gross_dollar_year=percent(float(costs), a["gross_dollar_years"]),
                funding_status="NO_TRADE_SOURCE_VALID"
                if a["invested_days"] == 0 and turnover == 0
                else "COMPLETE",
            )
            annual.append(a)
            prior = sub.iloc[-1].to_dict()
        if key[2] == "CONTINUOUS":
            all_w = frame_stats(g, {}, info, "2025_2026_CONTINUOUS")
            all_w["turnover"] = sum(meta[(*key, yr)]["ordersums"][4] for yr in (2025, 2026))
            combined.append(all_w)
        prev = {}
        for month, sub in g.groupby(g.date.str[:7], sort=True):
            start = prev.get("nav", CAP)
            end = sub.iloc[-1].nav
            months.append(
                dict(
                    **info,
                    period=month,
                    start_NAV=start,
                    end_NAV=end,
                    net_USD=end - start,
                    net_return=float(end / start - 1),
                    sessions=len(sub),
                )
            )
            prev = sub.iloc[-1].to_dict()
        lanes.append(
            dict(
                **info,
                start=g.date.iloc[0],
                end=g.date.iloc[-1],
                sessions=len(g),
                status="COMPLETE" if g.invested_minutes.sum() > 0 else "NO_TRADE_SOURCE_VALID",
            )
        )
    scores = pd.DataFrame(annual)
    stocks = pd.concat(stock_rows, ignore_index=True)
    stock_index = stocks.set_index(GROUP + ["ticker", "year"])
    values = []
    for r in stocks.to_dict("records"):
        prev = {k: ZERO for k in STOCK}
        if r["year"] == 2026 and r["design"] == "CONTINUOUS":
            prev = stock_index.loc[
                (r["policy"], r["sizing"], r["design"], r["ticker"], 2025), :
            ].to_dict()
        vals = {k: r[k] - prev[k] for k in STOCK}
        values.append(
            dict(
                **{k: r[k] for k in GROUP + ["ticker", "sector", "year"]},
                **vals,
                net=vals["price"] + vals["actions"] - sum((vals[k] for k in STOCK[2:]), ZERO),
            )
        )
    stock = pd.DataFrame(values)
    stock.to_csv(OUT / "STOCK_ATTRIBUTION.csv", index=False)
    stock.groupby(GROUP + ["sector", "year"])[STOCK + ["net"]].sum().reset_index().to_csv(
        OUT / "SECTOR_ATTRIBUTION.csv", index=False
    )
    for i, s in scores.iterrows():
        sub = stock.loc[
            (stock.policy == s.policy)
            & (stock.sizing == s.sizing)
            & (stock.design == s.design)
            & (stock.year == int(s.period[:4]))
        ]
        assert abs(sum(sub.net, ZERO) - s.net_USD) < D("1e-7")
        pos = sub.loc[sub.net.gt(0)].sort_values("net", ascending=False)
        scores.loc[i, "largest_positive_ticker"] = pos.iloc[0].ticker if len(pos) else None
        scores.loc[i, "top_share_positive_ticker_net"] = (
            float(pos.iloc[0].net / sum(pos.net, ZERO)) if len(pos) else None
        )
        m = [
            r
            for r in months
            if all(r[k] == s[k] for k in GROUP)
            and r["period"][:4] == s.period[:4]
            and r["net_USD"] > 0
        ]
        scores.loc[i, "top_share_positive_month_net"] = (
            float(max(r["net_USD"] for r in m) / sum((r["net_USD"] for r in m), ZERO))
            if m
            else None
        )
    main = scores[scores.sizing == "S2C"]
    main.loc[main.period == "2025"].to_csv(OUT / "FINAL_FIVE_2025_SCORES.csv", index=False)
    main.loc[main.period != "2025"].to_csv(OUT / "FINAL_FIVE_2026_YTD_SCORES.csv", index=False)
    comb = pd.DataFrame(combined)
    comb[comb.sizing == "S2C"].to_csv(
        OUT / "FINAL_FIVE_2025_2026_CONTINUOUS_SCORES.csv", index=False
    )
    pd.concat(
        [scores[scores.sizing != "S2C"], comb[comb.sizing != "S2C"]], ignore_index=True
    ).to_csv(OUT / "CLASSICAL_SIZING_CONTROLS.csv", index=False)
    pd.concat(
        [
            pd.DataFrame(months),
            scores[GROUP + ["period", "start_NAV", "end_NAV", "net_USD", "net_return", "sessions"]],
        ],
        ignore_index=True,
    ).to_csv(OUT / "ANNUAL_AND_MONTHLY.csv", index=False)
    scores[
        GROUP
        + [
            "period",
            *MONEY,
            "long_net",
            "short_net",
            "mean_RTH_gross",
            "mean_RTH_net",
            "mean_RTH_long",
            "mean_RTH_short",
            "turnover",
            "cost_per_turnover",
            "cost_per_gross_dollar_year",
        ]
    ].to_csv(OUT / "LONG_SHORT_COST_EXPOSURE.csv", index=False)
    pd.DataFrame(entries).to_csv(OUT / "ENTRY_EXIT_COVERAGE.csv", index=False)
    pd.concat(inventory, ignore_index=True).to_csv(OUT / "END_OPEN_POSITIONS.csv", index=False)
    pd.DataFrame(lanes).to_csv(OUT / "LANE_STATUS.csv", index=False)
    data = get_data(folder, 2026)
    coverage = []
    candidate_stats = []
    forecasts = pd.concat(
        [pd.read_parquet(OUT / f"F24_TRANSFER_{y}.parquet") for y in (2025, 2026)],
        ignore_index=True,
    )
    support = forecasts.groupby(["session", "ticker"]).agg(
        issued=("q", "count"), scheduled=("q", "size"), rank=("rank", "count")
    )
    for i, day in enumerate(data.dates):
        raw = data.day(i)
        for j, s in enumerate(SYMBOLS):
            r = support.loc[(day, s), :]
            coverage.append(
                dict(
                    date=day,
                    ticker=s,
                    venue="XNYS",
                    scheduled_minutes=len(raw.starts),
                    genuine_valid_minutes=int(raw.valid[:, j].sum()),
                    scheduled_reviews=int(r["scheduled"]),
                    forecast_issued=int(r["issued"]),
                    legal_C_ranks=int(r["rank"]),
                    morning_ATR_eligible=bool(np.isfinite(data.atr[i, j])),
                    rel6_available=bool(np.isfinite(data.relative[i, j])),
                )
            )
        for p in frozen:
            if data.cadence[i, ("F4", "W1", "W2").index(p["cadence"])]:
                n, native, passed = data.counts[i][p["id"]]
                candidate_stats.append(
                    dict(
                        date=day,
                        policy=labels[p["account_id"]],
                        rankable=n,
                        native_candidates=native,
                        passed=passed,
                    )
                )
    pd.DataFrame(coverage).to_parquet(
        OUT / "SOURCE_COVERAGE.parquet", index=False, compression="zstd"
    )
    pd.DataFrame(candidate_stats).to_csv(OUT / "NATIVE_SELECTION_COVERAGE.csv", index=False)
    save(
        "FINANCIAL_RECONCILIATION.json",
        dict(
            status="PASS",
            funded_paths=len(lanes),
            daily_rows=len(daily),
            primary_daily_rows=int((daily.sizing == "S2C").sum()),
            max_abs_daily_bridge_USD=str(max_res),
            tolerance_USD="1e-7",
            checks=[
                "every daily cash+claims+marked inventory equals NAV",
                "each cumulative price+signed action less three execution costs and borrow equals NAV change",
                "side-attributed net equals funded account change",
                "each annual stock sum bridges to funded net",
                "monthly path chains and actual last 2025 NAV anchor",
                "unreset continuous state, separate fresh $100000",
            ],
            executed_external_orders=sum(x["filled_external_orders"] for x in entries),
            fill_portions=sum(x["number_fill_portions"] for x in entries),
            primary_executed_external_orders=sum(
                x["filled_external_orders"] for x in entries if x["sizing"] == "S2C"
            ),
            account_segments=len(entries),
        ),
    )


def cap_and_cost_details() -> None:
    """Calculate cap contact and explicit execution cost without mixing borrow into fees."""
    scores = pd.concat(
        [
            pd.read_csv(OUT / name, dtype={"period": str})
            for name in (
                "FINAL_FIVE_2025_SCORES.csv",
                "FINAL_FIVE_2026_YTD_SCORES.csv",
                "CLASSICAL_SIZING_CONTROLS.csv",
            )
        ],
        ignore_index=True,
    )
    daily = pd.read_parquet(OUT / "DAILY_NAV.parquet")
    limits = {"gross": 1.0, "long": 0.85, "short": 0.40, "sector": 0.30, "name": 0.10}
    result = []
    for r in scores.to_dict("records"):
        if r["period"] == "2025_2026_CONTINUOUS":
            continue
        g = daily.loc[
            (daily.policy == r["policy"])
            & (daily.sizing == r["sizing"])
            & (daily.design == r["design"])
            & daily.date.str.startswith(str(r["period"])[:4])
        ]
        tx = r["commission"] + r["spread"] + r["impact"]
        item = {k: r[k] for k in ["policy", "sizing", "design", "period"]}
        item.update(
            transaction_cost_USD=tx,
            borrow_USD=r["borrow"],
            transaction_cost_share_of_raw_turnover=percent(tx, r["turnover"]),
            transaction_cost_per_gross_dollar_year=percent(tx, r["gross_dollar_years"]),
            max_marked_name=g.peak_name.max(),
            max_marked_sector=g.peak_sector.max(),
            restricted_collateral_peak_EOD=max(g.restricted.map(D)),
        )
        for k, limit in limits.items():
            item[k + "_at_or_above_cap_days"] = int((g["peak_" + k] >= limit - 1e-9).sum())
        result.append(item)
    assert len(result) == 60
    pd.DataFrame(result).to_csv(OUT / "CAP_AND_COST_DIAGNOSTICS.csv", index=False)


if __name__ == "__main__":
    publish(Path(sys.argv[1]))
    cap_and_cost_details()
