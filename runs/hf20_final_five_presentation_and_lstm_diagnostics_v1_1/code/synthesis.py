"""Summarize retrospective physical episodes against frozen account outcomes."""

from pathlib import Path
import time
import numpy as np
import pandas as pd
from shared import P1, P2, REF, T, DATA, POL, NAMES, IDS, read, write_table, dump, perf
from attribution import recover
from forecast import RISK_FILE, SYMBOLS
from runs.hf20_final_p2_frozen_five_v1_0.forecasts import CACHE


def review_panel():
    cache = np.load(RISK_FILE)
    t = pd.to_datetime(cache["origin"] * 60, unit="s", utc=True)
    sel = t.tz_convert("America/New_York").strftime("%H:%M") == "10:30"
    keys = pd.MultiIndex.from_product([t[sel], list(SYMBOLS)], names=["origin", "ticker"])
    f = pd.DataFrame({k: cache[k][sel].ravel() for k in ("b", "floor", "magnitude")}, index=keys)
    f["q"] = cache["g"][sel, :, 3].ravel()
    geo = pd.read_parquet(CACHE / "movement_geometry.parquet")
    ix = np.flatnonzero(geo.slot.eq("10:30"))
    moves = np.load(CACHE / "matured_source_moves.npy", mmap_mode="r")
    hist = pd.DataFrame(
        moves[ix], index=pd.DatetimeIndex(geo.entry_end_utc.iloc[ix]), columns=list(SYMBOLS)
    )
    f["signed"] = hist.rename_axis(index="origin", columns="ticker").stack().reindex(keys)
    later = pd.read_parquet(
        DATA / "LSTM_VALID_ORIGINS.parquet", filters=[("year", ">=", 2025), ("slot", "==", "10:30")]
    )
    later.loc[later.label_status != "MATCHED", "signed"] = np.nan
    z = pd.concat(
        [f.reset_index(), later[["origin", "ticker", "b", "floor", "magnitude", "q", "signed"]]]
    )
    z["session"] = pd.to_datetime(z.origin, utc=True).dt.strftime("%Y-%m-%d")
    return z.drop(columns="origin")


def run():
    start = time.monotonic()
    later = recover(pd.read_parquet(DATA / "LATER_EPISODES.parquet"))
    dev = pd.read_parquet(DATA / "DEV_EPISODES.parquet")
    dev["allocation"] = "TICKER_LEDGER_DELTA"
    hist = review_panel()
    e = pd.concat([dev, later], ignore_index=True).merge(
        hist.rename(columns={"q": "review_q"}),
        left_on=["entry_date", "ticker"],
        right_on=["session", "ticker"],
        how="left",
        validate="many_to_one",
    )
    np.testing.assert_allclose(e.q, e.review_q, rtol=0, atol=1e-12)
    e["direction_240_origin"] = np.where(e.side == "LONG", 1, -1) * e.signed
    e["error_abs"] = e.magnitude - e.signed.abs()
    e["q_bin"] = np.select(
        [e.q == 0.5, e.q < 1, e.q < 1.5],
        ["0.50 floor", "(0.50, 1.00)", "[1.00, 1.50)"],
        "1.50 ceiling",
    )
    e["price_only_status"] = np.select(
        [e.reason == "OPEN", e.price_return.isna()], ["OPEN", "CLOCK_AMBIGUOUS"], "OBSERVED"
    )
    e["net_status"] = np.select(
        [e.reason == "OPEN", e.net.isna()],
        ["MARKED_OPEN", "NOT_OBSERVABLE_AT_SAVED_GRAIN"],
        "ATTRIBUTABLE",
    )
    e["entry_ET"] = pd.to_datetime(e.entry_minute * 60, unit="s", utc=True).dt.tz_convert(
        "America/New_York"
    )
    e["exit_ET"] = pd.to_datetime(e.exit_minute * 60, unit="s", utc=True).dt.tz_convert(
        "America/New_York"
    )
    e.to_parquet(DATA / "COMPACT_EPISODES.parquet", index=False, compression="zstd")
    scores = pd.read_csv(T / "PERIOD_SCORECARD.csv", dtype={"period": str})
    forecast = pd.read_csv(
        T / "LSTM_FORECAST_METRICS_BY_PERIOD.csv", dtype={"period": str}
    ).set_index("period")
    control = pd.read_csv(T / "CLASSICAL_FUNDED_COMPARISON.csv", dtype={"period": str})
    gate = pd.concat([pd.read_csv(T / "DEV_GATE.csv"), pd.read_csv(T / "LATER_GATE.csv")])
    write_table("ENTRY_GATE_FUNNEL", gate)
    sel = pd.concat(
        [pd.read_csv(T / "DEV_SELECTION.csv"), pd.read_csv(P2 / "NATIVE_SELECTION_COVERAGE.csv")]
    )
    write_table("NATIVE_SELECTION", sel)
    stocks = pd.concat(
        [
            pd.read_csv(T / "DEV_STOCK.csv"),
            pd.read_csv(P2 / "STOCK_ATTRIBUTION.csv").query("sizing == 'S2C'"),
        ]
    )
    write_table("STOCK_SECTOR_CONTRIBUTION", stocks)
    context = pd.concat(
        [pd.read_csv(T / "DEV_PANEL_CONTEXT.csv"), pd.read_csv(T / "PANEL_CONTEXT.csv")]
    ).sort_values("date")
    daily = pd.read_parquet(DATA / "PLOT_SERIES.parquet").merge(
        context, on="date", validate="many_to_one"
    )
    trade = []
    events = []
    ranks = []
    cause = []
    sidefacts = []
    bins = []
    sizing = []
    costs = []
    hedge = []
    timebins = []
    dates = []
    devorders = pd.read_csv(T / "DEV_ORDERS.csv")
    latorders = (
        pd.read_csv(P2 / "ENTRY_EXIT_COVERAGE.csv")
        .query("sizing=='S2C'")
        .rename(
            columns={
                "raw_turnover": "turnover",
                "number_fill_portions": "fill_portions",
                "zero_fill_orders": "zero_orders",
                "filled_external_orders": "executed_orders",
            }
        )
    )
    latorders["orders"] = latorders.executed_orders + latorders.zero_orders
    orders = pd.concat([devorders, latorders])
    for ix, s in scores.iterrows():
        lo, hi = s.start_date, s.last_date
        common = dict(policy=s.policy, design=s.design, period=s.period)
        subset = e[(e.policy == s.policy) & (e.design == s.design)]
        entered = subset[subset.entry_date.between(lo, hi)]
        closed = subset[subset.exit_date.fillna("9999").between(lo, hi)]
        still = subset[(subset.entry_date <= hi) & (subset.exit_date.fillna("9999") > hi)]
        h = daily[
            (daily.policy == s.policy) & (daily.design == s.design) & daily.date.between(lo, hi)
        ]
        scores.loc[ix, ["entries", "closed", "open_at_end"]] = [
            len(entered),
            len(closed),
            len(still),
        ]
        m = h.groupby(h.date.str[:7]).daily_return.apply(lambda r: (1 + r).prod() - 1)
        yr = h.groupby(h.date.str[:4]).daily_return.apply(lambda r: (1 + r).prod() - 1)
        for label, x in [("months", m), ("years", yr)]:
            for key, b in [("positive", x > 0), ("negative", x < 0), ("flat", x == 0)]:
                scores.loc[ix, key + "_" + label] = b.sum()
        ords = orders[
            (orders.policy == s.policy)
            & (orders.design == s.design)
            & orders.year.between(int(lo[:4]), int(hi[:4]))
        ]
        burden = s.commission + s.spread + s.impact + s.borrow
        turn = ords.turnover.sum()
        costs.append(
            common
            | dict(
                turnover=turn,
                orders=ords.orders.sum(),
                fills=ords.fill_portions.sum(),
                zero_fills=ords.zero_orders.sum(),
                commission=s.commission,
                spread=s.spread,
                impact=s.impact,
                borrow=s.borrow,
                cost_per_10k=10000 * burden / turn if turn else np.nan,
                cost_per_fill=burden / ords.fill_portions.sum()
                if ords.fill_portions.sum()
                else np.nan,
                cost_fraction_positive_price=burden / s.price_pnl if s.price_pnl > 0 else np.nan,
            )
        )
        hedge.append(
            common
            | dict(
                down_NAV_days=(h.daily_return < 0).sum(),
                short_gains_on_down_days=((h.daily_return < 0) & (h.SHORT > 0)).sum(),
                panel_down_days=(h.mean_log_move < 0).sum(),
                short_gain_panel_down=((h.mean_log_move < 0) & (h.SHORT > 0)).sum(),
                short_dollars_on_NAV_down=h.loc[h.daily_return < 0, "SHORT"].sum(),
                mean_gross=s.mean_RTH_gross,
            )
        )
        for label, hh in [
            ("NAV_DOWN_SHORT_GAIN", h[(h.daily_return < 0) & (h.SHORT > 0)]),
            ("WORST_NAV_DAY", h.nsmallest(1, "daily_return")),
        ]:
            if s.period in ("Development", "2025", "2026"):
                dates.extend(
                    common
                    | dict(
                        date=a.date,
                        kind=label,
                        short_dollars=a.SHORT,
                        long_dollars=a.LONG,
                        gross=a.gross,
                        net=a.net,
                        panel_return=a.mean_log_move,
                    )
                    for a in hh.itertuples()
                )
        for side in ("LONG", "SHORT"):
            group = common | dict(side=side)
            a = entered[entered.side == side]
            c = closed[closed.side == side]
            net = c.net.dropna()
            w = net[net > 0]
            l = net[net < 0]
            price = c.price_return.dropna()
            record = group | dict(
                entries=len(a),
                entries_per_100=100 * len(a) / s.sessions,
                closed=len(c),
                open_at_end=(still.side == side).sum(),
                stop=(c.reason == "STOP").sum(),
                other_close=(c.reason != "STOP").sum(),
                repeat_entries=len(a) - a.ticker.nunique(),
                active_days=(h[side.lower()] > 0).sum(),
                net_n=len(net),
                wins=len(w),
                losses=len(l),
                flat=(net == 0).sum(),
                net_win_rate=len(w) / (len(w) + len(l)) if len(w) + len(l) else np.nan,
                gross_signed_price_n=len(price),
                price_wins=(price > 0).sum(),
                price_losses=(price < 0).sum(),
                price_flat=(price == 0).sum(),
                price_win_rate=(price > 0).sum() / (price != 0).sum()
                if (price != 0).any()
                else np.nan,
                identified_closed_net=net.sum() if len(net) else np.nan,
                mean_win=w.mean(),
                median_win=w.median(),
                mean_loss=l.mean(),
                median_loss=l.median(),
                expectancy=net.mean(),
                net_median=net.median(),
                profit_factor=-w.sum() / l.sum() if len(l) else np.nan,
                payoff=-w.mean() / l.mean() if len(l) else np.nan,
                net_p10=net.quantile(0.1),
                net_p90=net.quantile(0.9),
                winner_median_hours=c.loc[c.net > 0, "hours"].median(),
                loser_median_hours=c.loc[c.net < 0, "hours"].median(),
                median_entry_notional=a.initial_notional.median(),
                entry_notional_n=a.initial_notional.count(),
                partial_closures=c.partial.sum() if s.design == "DEVELOPMENT" else np.nan,
            )
            for key in ("hours", "held_sessions"):
                for pct in (0.1, 0.5, 0.9, 0.95):
                    record[key + "_p" + str(int(pct * 100))] = c[key].quantile(pct)
                record[key + "_mean"] = c[key].mean()
                record[key + "_n"] = c[key].count()
            for field in ("orders", "fill_portions", "resizes"):
                record["closed_lifecycle_" + field] = c[field].sum(min_count=1)
            trade.append(record)
            for field in (
                "minute_-240",
                "minute_-60",
                "minute_-30",
                "minute_30",
                "minute_60",
                "minute_240",
                "entry_h1",
                "entry_h5",
                "entry_h10",
                "entry_h20",
                "peer_relative_h10",
                "post_exit_1",
                "post_exit_5",
                "post_exit_10",
                "MFE",
                "MAE",
            ):
                g = (
                    c[c.reason == "STOP"]
                    if field.startswith("post_exit")
                    else c
                    if field in ("MFE", "MAE")
                    else a
                )
                v = g[field].dropna()
                events.append(
                    group
                    | dict(
                        window=field,
                        population=len(g),
                        n=len(v),
                        missing=len(g) - len(v),
                        positive=(v > 0).sum(),
                        negative=(v < 0).sum(),
                        median=v.median(),
                        mean=v.mean(),
                        p10=v.quantile(0.1),
                        p90=v.quantile(0.9),
                    )
                )
            for basis, col in [("net_USD", "net"), ("signed_external_log_return", "price_return")]:
                obs = c.dropna(subset=[col])
                for label, rr in [("best", obs.nlargest(5, col)), ("worst", obs.nsmallest(5, col))]:
                    for k, r in enumerate(rr.itertuples(), 1):
                        ranks.append(
                            group
                            | dict(
                                basis=basis,
                                rank=k,
                                tail=label,
                                ticker=r.ticker,
                                entry_ET=r.entry_ET,
                                exit_ET=r.exit_ET,
                                price=r.price,
                                net=r.net,
                                price_return=r.price_return,
                                actions=r.actions,
                                commission=r.commission,
                                spread=r.spread,
                                impact=r.impact,
                                borrow=r.borrow,
                                entry_notional=r.initial_notional,
                                held_sessions=r.held_sessions,
                                reason=r.reason,
                                observed_pool=len(obs),
                                closed=len(c),
                            )
                        )
            for qb, part in a.groupby("q_bin"):
                bins.append(
                    group
                    | dict(
                        q_bin=qb,
                        n=len(part),
                        endpoint_n=part.direction_240_origin.count(),
                        signed_240=part.direction_240_origin.mean(),
                        mean_error=part.error_abs.mean(),
                        actual_240=part.signed.abs().mean(),
                        mean_entry_notional=part.initial_notional.mean(),
                        mean_q=part.q.mean(),
                    )
                )
            for day, part in a.groupby(a.entry_ET.dt.day_name()):
                timebins.append(
                    group
                    | dict(
                        weekday=day,
                        n=len(part),
                        median_latency=part.entry_latency_min.median(),
                        median_native_strength=part.selection_strength.median(),
                        median_q=part.q.median(),
                    )
                )
            f = forecast.loc[s.period]
            price_usd = s[side + "_price"]
            cost = s[side + "_cost"]
            sidefacts.append(
                group
                | dict(
                    entries=len(a),
                    price_USD=price_usd,
                    actions_USD=s[side + "_actions"],
                    cost_USD=cost,
                    net_USD=s[side.lower() + "_net"],
                    signed_h10_n=a.entry_h10.count(),
                    signed_h10_median=a.entry_h10.median(),
                    post_stop_10_median=c.post_exit_10.median(),
                    MAE_median=c.MAE.median(),
                    MFE_median=c.MFE.median(),
                    median_sessions=c.held_sessions.median(),
                    median_latency=a.entry_latency_min.median(),
                    q_mean=a.q.mean(),
                    exposure=s["mean_RTH_" + side.lower()],
                    model_MAE=f.MAE,
                    model_IC=f.rank_IC,
                    accounting_evidence="SUPPORTED",
                    exit_counterfactual="PLAUSIBLE_NOT_CAUSAL" if len(c) else "NOT_APPLICABLE",
                    driver_evidence="UNRESOLVED_OR_UNOBSERVABLE" if len(a) else "NOT_APPLICABLE",
                    source="COMPACT_EPISODES.parquet; PERIOD_SCORECARD.csv; LSTM_FORECAST_METRICS_BY_PERIOD.csv",
                )
            )
        paired = control[
            (control.policy == s.policy)
            & (control.design == s.design)
            & (control.period == s.period)
            & (control.sizing == "EQUAL")
        ]
        category = (
            "DATA_GATE_OR_NO_TRADE"
            if not len(entered) and s.invested_days == 0
            else "COSTS_OR_SHORTS_DOMINATED"
            if s.net_USD < 0 and (s.long_net > 0 > s.short_net or s.price_pnl + s.action_pnl > 0)
            else "MIXED"
        )
        cause.append(
            common
            | dict(
                category=category,
                entries=len(entered),
                net_USD=s.net_USD,
                long_net=s.long_net,
                short_net=s.short_net,
                mean_gross=s.mean_RTH_gross,
                forecast_IC=forecast.loc[s.period].rank_IC,
                forecast_MAE=forecast.loc[s.period].MAE,
                direction10_n=entered.entry_h10.count(),
                direction10_favorable=(entered.entry_h10.dropna() > 0).mean(),
                equal_net=paired.net_USD.iloc[0] if len(paired) else np.nan,
                evidence="SUPPORTED"
                if category.startswith("DATA_GATE")
                else "PLAUSIBLE_NOT_CAUSAL",
                source="PERIOD_SCORECARD, ENTRY_EXIT_EVENT_STUDIES, CLASSICAL_FUNDED_COMPARISON, LSTM_FORECAST_METRICS_BY_PERIOD",
            )
        )
        sizing.append(
            common
            | dict(
                entries=len(entered),
                low_q=(entered.q == 0.5).sum(),
                high_q=(entered.q == 1.5).sum(),
                median_q=entered.q.median(),
                mean_q=entered.q.mean(),
                mean_b=entered.b.mean(),
                mean_floor=entered.floor.mean(),
                closed=len(closed),
                closed_over_240=(closed.held_trading_minutes > 240).sum(),
                closed_duration_measured=closed.held_trading_minutes.count(),
                gross=s.mean_RTH_gross,
            )
        )
    for name, tab in [
        ("PERIOD_SCORECARD", scores),
        ("TRADE_METRICS", trade),
        ("SIDE_METRICS", sidefacts),
        ("ENTRY_EXIT_EVENT_STUDIES", events),
        ("TOP_AND_BOTTOM_TRADES", ranks),
        ("MODEL_VS_SIGNAL_CAUSE_MATRIX", cause),
        ("ENTRY_FORECAST_Q_BINS", bins),
        ("MODEL_SIZING_AND_COVERAGE", sizing),
        ("EXECUTION_COSTS_AND_TURNOVER", costs),
        ("HEDGE_ASSOCIATIONS", hedge),
        ("HEDGE_AND_WORST_DAYS", dates),
        ("ENTRY_TIMING", timebins),
    ]:
        write_table(name, tab)
    perf("synthesis", start)


if __name__ == "__main__":
    run()
