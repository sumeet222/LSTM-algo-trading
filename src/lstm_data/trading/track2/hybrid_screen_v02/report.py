"""Reconciled funded scorecards, paired exits and explicit held roster rows."""
from __future__ import annotations
from collections import Counter
from pathlib import Path
import json
import math
import numpy as np
import pandas as pd

from ..high_exposure_v1.book import D, ZERO, dec
from ..high_exposure_v1.engine import utc
from ..stage012.model_registry import SYMBOLS
from .common import IDS, LANES, HELD, csv_rows, write_json, budget
from .engine import Engine


MONEY = ("nav", "cash", "claims", "physical_value", "special_value", "price_pnl", "action_pnl", "commission", "spread", "impact", "borrow", "funding", "restricted", "long_value", "short_value", "residual", "LONG_price", "SHORT_price", "LONG_actions", "SHORT_actions", "LONG_cost", "SHORT_cost")


def metrics(nav: np.ndarray, previous: float = 100000.) -> dict:
    prior = np.r_[previous, nav[:-1]]
    returns = nav/prior-1
    drawdown = nav/np.maximum.accumulate(np.r_[previous, nav])[1:]-1
    vol = float(np.std(returns, ddof=1)) if len(returns) > 1 else math.nan
    downside = float(np.sqrt(np.mean(np.minimum(returns, 0.)**2)))
    mean = float(np.mean(returns))
    return {"net_USD": float(nav[-1]-previous), "return": float(nav[-1]/previous-1),
            "final_NAV": float(nav[-1]), "Sharpe": float(np.sqrt(252)*mean/vol) if vol > 0 else None,
            "Sortino": float(np.sqrt(252)*mean/downside) if downside > 0 else None,
            "annualized_volatility": float(np.sqrt(252)*vol), "max_drawdown": float(-drawdown.min()),
            "ES95": float(-np.sort(returns)[:max(1, math.ceil(.05*len(returns)))].mean()),
            "ES99": float(-np.sort(returns)[:max(1, math.ceil(.01*len(returns)))].mean()), "sessions": len(nav)}


def financial_verify(frame: pd.DataFrame) -> dict:
    maximum = ZERO
    for row in frame.to_dict("records"):
        cash_bridge = D(row["cash"])+D(row["claims"])+D(row["physical_value"])+D(row["special_value"])-D(row["nav"])
        attribution = D(row["nav"])-D(100000)-D(row["price_pnl"])-D(row["action_pnl"])+sum((D(row[k]) for k in ("commission", "spread", "impact", "borrow", "funding")), ZERO)
        maximum = max(maximum, abs(cash_bridge), abs(attribution))
        if maximum > D("1e-7"):
            raise AssertionError("INDEPENDENT_SAVED_FINANCIAL_HOLD")
    counts = frame.groupby("account_id").size()
    if not (counts == 1005).all():
        raise AssertionError("CONTINUOUS_1005_CALENDAR_HOLD")
    calendars = frame.groupby("account_id")["date"].apply(tuple)
    if len(set(calendars)) != 1:
        raise AssertionError("MATCHED_CALENDAR_HOLD")
    if frame.duplicated(["account_id", "date"]).any():
        raise AssertionError("DUPLICATE_ACCOUNT_DAY")
    return {"status": "PASS", "accounts": len(counts), "rows": len(frame), "maximum_residual_USD": str(maximum),
            "start_cash_USD": 100000, "calendar_sessions": 1005, "annual_resets": False,
            "limitation": "Decimal stored bridge and online fill/split tests, not independent Stage6execution audit"}


def finish(run: Path, engine: Engine, gates: dict) -> dict:
    frame = pd.read_parquet(run / "DAILY_NAV.parquet")
    qa = financial_verify(frame)
    score_rows = []
    annual_rows = []
    diagnostic_rows = []
    c_rows = []
    ending = []
    by_account = {str(k): v.sort_values("date") for k, v in frame.groupby("account_id")}
    for n, (b, lane) in enumerate(zip(engine.books, engine.lanes)):
        data = by_account[b.account_id]
        nav = data.nav.to_numpy(float)
        base = {"algorithm_id": b.strategy, "lane": lane.name, "cadence": lane.cadence,
                "method": lane.method, "period": "2021-2024", "account_id": b.account_id}
        result = {**base, **metrics(nav)}
        last = data.iloc[-1]
        for field in ("price_pnl", "action_pnl", "commission", "spread", "impact", "borrow", "funding", "LONG_price", "SHORT_price", "LONG_actions", "SHORT_actions", "LONG_cost", "SHORT_cost"):
            result[field] = float(last[field])
        result["net_USD_exact"] = str(D(str(last["nav"]))-D(100000))
        result["total_cost"] = sum(result[k] for k in ("commission", "spread", "impact", "borrow", "funding"))
        denominator = float(data.measurable_minutes.sum())
        for field, column in (("mean_RTH_gross", "gross_fraction_minutes"), ("mean_RTH_net", "net_fraction_minutes"),
                              ("mean_RTH_long", "long_fraction_minutes"), ("mean_RTH_short", "short_fraction_minutes"),
                              ("mean_forecast_context_gross", "forecast_context_gross_fraction_minutes")):
            result[field] = float(data[column].sum()/denominator) if denominator else None
        result["measured_RTH_minutes"] = denominator
        result["scheduled_RTH_minutes"] = int(data.scheduled_minutes.sum())
        result["unmeasurable_minutes"] = result["scheduled_RTH_minutes"]-denominator
        result["stale_mark_minutes"] = int(data.stale_minutes.sum())
        result["invested_sessions"] = int((data.invested_minutes > 0).sum())
        result["zero_trade_sessions"] = int((data.invested_minutes == 0).sum())
        result["mean_position_age_wall_minutes"] = float(data.age_wall_minutes_sum.sum()/data.held_name_minutes.sum()) if data.held_name_minutes.sum() else None
        result["mean_long_names"] = float(data.long_names_minutes.sum()/denominator)
        result["mean_short_names"] = float(data.short_names_minutes.sum()/denominator)
        result["peak_name"] = float(data.peak_name.max())
        result["peak_sector"] = float(data.peak_sector.max())
        result["gross_cap_breach_minutes"] = int(data.gross_cap_breach_minutes.sum())
        result["name_cap_breach_minutes"] = int(data.name_cap_breach_minutes.sum())
        gross_years = float(data.gross_dollar_minutes.sum()/(252*390))
        result["gross_dollar_years"] = gross_years
        result["net_per_gross_dollar_year"] = result["net_USD"]/gross_years if gross_years > 1000 else None
        result["efficiency_status"] = "OBSERVED_FUNDED_EXPOSURE_DENOMINATOR" if gross_years > 1000 else "UNSTABLE_DENOMINATOR"
        for reason in ("ORDERS", "FILL_PORTIONS", "ZERO_FILL", "PARTIAL_ORDER", "MULTIPORTION_ORDER", "LATE_FIRST_FILL", "SELECTION_EVENTS", "SOURCE_RANKABLE_NAMES", "NATIVE_CANDIDATES", "Z_OR_NATIVE_PASS", "COST_AND_SIZE_PASS", "SUBMITTED_ENTRY", "SUBMITTED_RESIZE", "STOP_CHECKS", "NEW_EPISODES", "CLOSED_EPISODES", "EOD_BREAKER", "HARD_CAP_REDUCTION"):
            result[reason] = engine.counts[n, reason]
        result["open_positions_2024"] = int(np.count_nonzero(b.quantity))
        result["pending_orders_2024"] = len(b.pending)
        result["pending_physical_exits_2024"] = sum(ep.pending for ep in engine.episodes[n].values())
        result["unpaid_signed_claims_2024"] = str(b.claim_value())
        result["unrealized_raw_price_PnL"] = float(sum((dec(int(q))*(dec(engine.marks[j])-b.basis[j]) for j, q in enumerate(b.quantity) if q), ZERO))
        result["realized_raw_price_PnL"] = float(sum(b.realized, ZERO))
        result["turnover_raw_USD"] = float(sum(v[4] for (account, _), v in engine.order_sums.items() if account == n)+sum((float(o.raw_notional) for o in b.pending.values()), 0.))
        result["executed_physical_orders"] = sum(int(v[0]-v[8]) for (account, _), v in engine.order_sums.items() if account == n)+sum(o.cumulative > 0 for o in b.pending.values())
        durations = np.asarray(engine.durations[n], dtype=float)
        result["closed_duration_P5_wall_minutes"] = float(np.quantile(durations, .05)) if len(durations) else None
        result["closed_duration_P95_wall_minutes"] = float(np.quantile(durations, .95)) if len(durations) else None
        contributions = np.zeros(20)
        for (account, _, j), values in engine.stock_year.items():
            if account == n:
                contributions[j] += values[0]+values[1]-sum(values[2:])
        top = int(np.argmax(contributions))
        result["top_contributor"] = SYMBOLS[top]
        result["top_contributor_net_USD"] = float(contributions[top])
        result["worst_contributor"] = SYMBOLS[int(np.argmin(contributions))]
        result["worst_contributor_net_USD"] = float(contributions.min())
        result["net_ex_top_contributor_NONEXECUTED"] = result["net_USD"]-float(contributions[top])
        low_evidence = (result["mean_RTH_gross"] or 0) < .05 or result["CLOSED_EPISODES"] < 20 or result["net_USD"] > 0 and contributions[top] > result["net_USD"]
        result["evidence"] = "LOW_EVIDENCE" if low_evidence else "RETROSPECTIVE_EXPLORATORY"
        result["safety"] = "HIGH_LOSS_OR_FRICTION" if result["max_drawdown"] >= .5 or result["total_cost"] >= 50000 else "NOT_A_FINANCING_APPROVAL"
        result["status"] = "COMPLETE_EXPLORATORY" if result["executed_physical_orders"] else "VALID_NO_TRADE"
        score_rows.append(result)
        prior_nav = 100000.
        previous_money = {k: 0. for k in ("price_pnl", "action_pnl", "commission", "spread", "impact", "borrow", "LONG_price", "SHORT_price", "LONG_actions", "SHORT_actions", "LONG_cost", "SHORT_cost")}
        for year, group in data.groupby(data.date.str[:4]):
            row = {**base, "period": str(year), "year": year, **metrics(group.nav.to_numpy(float), prior_nav)}
            end = group.iloc[-1]
            for key in previous_money:
                row[key] = float(end[key])-previous_money[key]
                previous_money[key] = float(end[key])
            row["total_cost"] = sum(row[k] for k in ("commission", "spread", "impact", "borrow"))
            denom = float(group.measurable_minutes.sum())
            row["mean_RTH_gross"] = float(group.gross_fraction_minutes.sum()/denom)
            row["mean_forecast_context_gross"] = float(group.forecast_context_gross_fraction_minutes.sum()/denom)
            row["invested_sessions"] = int((group.invested_minutes > 0).sum())
            annual_rows.append(row)
            prior_nav = float(end["nav"])
        for (account, year, reason), count in engine.year_counts.items():
            if account == n:
                diagnostic_rows.append({**base, "year": year, "diagnostic": reason, "count": count})
        for (account, year, j), values in engine.stock_year.items():
            if account == n:
                diagnostic_rows.append({**base, "year": year, "diagnostic": "ACTUAL_STOCK_ATTRIBUTION", "ticker": SYMBOLS[j], "sector": engine.sectors[SYMBOLS[j]],
                                        "price": values[0], "actions": values[1], "commission": values[2], "spread": values[3], "impact": values[4], "borrow": values[5], "net": values[0]+values[1]-sum(values[2:])})
        c_rows.append({**base, **{reason: engine.counts[n, reason] for reason in ("C_LEGAL_RANK", "C_B_FALLBACK", "INITIAL_C_FALLBACK", "C_RAW_DISTANCE_CHANGED", "C_AFTER_CLIP_DISTANCE_CHANGED", "C_MINUS_B_LOCKED_LEVEL_CHANGED", "STOP_LEVEL_UPDATES")},
                       "rank_scope": "current original received hourly origin only; no carried C rank"})
        for j, q in enumerate(b.quantity):
            if q:
                ep = engine.episodes[n][j]
                ending.append({**base, "row_type": "OPEN_PHYSICAL_POSITION", "ticker": SYMBOLS[j], "shares": int(q), "raw_mark": float(engine.marks[j]),
                               "mark_received_UTC": utc(int(engine.mark_at[j])).isoformat(), "basis_raw": str(b.basis[j]), "stop": ep.stop,
                               "episode_entry_external": ep.entry, "watermark": ep.watermark, "entry_effective_UTC": utc(ep.started).isoformat(),
                               "EXIT_PENDING": ep.pending, "pending_order": b.pending[j].kind if j in b.pending else "",
                               "unrealized_price_USD": str(dec(int(q))*(dec(engine.marks[j])-b.basis[j])), "censored": True})
        for key, (value, due, j) in b.claims.items():
            ending.append({**base, "row_type": "UNPAID_SIGNED_CLAIM", "ticker": SYMBOLS[j], "claim_id": key, "signed_claim_USD": str(value), "due_UTC": utc(due).isoformat(), "censored": True})
    for sid, status in HELD.items():
        for lane in LANES:
            score_rows.append({"algorithm_id": sid, "lane": lane, "period": "2022-2024" if sid.startswith("T") else "2021-2024", "status": status,
                               "primary_reason": "native late-day source, no authenticated10:35variant" if status == "HOLD_TIME" else "original per-origin classifier scores/probabilities not persisted; no refit/inference authorized"})
    lookup = {(r["algorithm_id"], r["lane"]): r for r in score_rows}
    assert len(lookup) == len(score_rows) == 240
    pairs = []
    all_rows = score_rows+annual_rows
    for period in ("2021-2024", "2021", "2022", "2023", "2024"):
        subset = {(r["algorithm_id"], r["lane"]): r for r in all_rows if r["period"] == period}
        for sid in IDS:
            for cadence in ("F4", "W1", "W2"):
                b = subset.get((sid, cadence+"-B"))
                c = subset.get((sid, cadence+"-C"))
                if b is None or c is None or b.get("net_USD") is None or c.get("net_USD") is None:
                    continue
                row = {"algorithm_id": sid, "cadence": cadence, "period": period, "B_net_USD": b["net_USD"], "C_net_USD": c["net_USD"]}
                for metric in ("net_USD", "Sharpe", "Sortino", "max_drawdown", "ES95", "ES99", "mean_RTH_gross", "total_cost"):
                    row["C_minus_B_"+metric] = c.get(metric)-b.get(metric) if c.get(metric) is not None and b.get(metric) is not None else None
                row["status"] = "MATCHED_ALGORITHM_CADENCE_CALENDAR; independent post-exit physical paths"
                pairs.append(row)
    for row in c_rows:
        sid, cadence = row["algorithm_id"], row["cadence"]
        keys = {k[:4] for k in engine.episode_exits if k[0] == sid and k[1] == cadence}
        both = [(engine.episode_exits[k+("B",)], engine.episode_exits[k+("C",)]) for k in keys if k+("B",) in engine.episode_exits and k+("C",) in engine.episode_exits]
        row["matched_closed_entry_origin_ticker_episodes"] = len(both)
        row["actual_exit_time_changed"] = sum(a[0] != b[0] for a, b in both)
        row["unmatched_or_censored_episodes"] = len(keys)-len(both)
    scores = pd.DataFrame(score_rows)
    scores.to_csv(run / "ALL_ACCOUNT_SCORES.csv", index=False)
    csv_rows(run / "ANNUAL_RESULTS.csv", annual_rows)
    csv_rows(run / "PAIRED_B_C.csv", pairs)
    csv_rows(run / "EXPOSURE_COST_DIAGNOSTICS.csv", diagnostic_rows)
    csv_rows(run / "C_MECHANISM.csv", c_rows)
    csv_rows(run / "END_2024_OPEN_BOOKS.csv", ending, None if ending else ["account_id", "row_type", "ticker", "shares", "censored"])
    scores[[c for c in ("algorithm_id", "lane", "period", "status", "primary_reason", "net_USD", "final_NAV") if c in scores]].to_csv(run / "LANE_STATUS.csv", index=False)
    if engine.samples:
        pd.DataFrame(engine.samples).to_parquet(run / "SAMPLED_EVENT_TRACES.parquet", index=False, compression="zstd")
    positive = scores[scores.net_USD > 0].sort_values("net_USD", ascending=False)
    executed = scores[scores.net_USD.notna()]
    full_pairs = [r for r in pairs if r["period"] == "2021-2024"]
    summary = {"G4": "COMPLETE_EXPLORATORY", "executed": len(executed), "funded": int((executed.executed_physical_orders > 0).sum()),
               "valid_no_trade": int((executed.status == "VALID_NO_TRADE").sum()), "held_primary": dict(Counter(scores[scores.net_USD.isna()].status)),
               "positive_net_books": len(positive), "comparable_B_C_pairs": len(full_pairs),
               "C_positive_net_delta_pairs": sum(r["C_minus_B_net_USD"] > 0 for r in full_pairs), "financial_QA": qa,
               "top5": positive.head(5).where(pd.notna(positive.head(5)), None).to_dict("records")}
    lines = ["# HF20 hybrid v0.2 — actual retrospective funded screen", "",
             f"G0 amended PASS; G1 PASS; G2 source-backed PASS; G3 COMPLETE; G4 reconciled. {len(executed)}/240executed, {summary['funded']}funded, {summary['valid_no_trade']}valid-no-trade, {240-len(executed)}held. All executed books2021–2024/1005sessions; T2/T3not run. {len(full_pairs)}comparable B/Cpairs. {len(positive)}positive-net books; CbeatsBnet in{summary['C_positive_net_delta_pairs']}pairs.", "",
             "Six original document hashes + exact v1.1amendment + waived historical prerequisite in FROZEN_RUN_CONTRACT; optional partner document now separately observed, no seven-required-file claim. Both oldzero-economicsG0receipts unchanged. All fixedv0.2rules locked before pilot outcomes. No parameter variants or PnLshortlist.", "", "## Top five positive net books", "",
             "|ID|Lane|Net USD|Sharpe|DD|Mean RTH gross|Costs USD|Evidence|", "|---|---|---:|---:|---:|---:|---:|---|"]
    for row in summary["top5"]:
        lines.append(f"|{row['algorithm_id']}|{row['lane']}|{row['net_USD']:.2f}|{row['Sharpe']}|{row['max_drawdown']:.3%}|{row['mean_RTH_gross']:.3%}|{row['total_cost']:.2f}|{row['evidence']}|")
    if not summary["top5"]:
        lines.append("NONE")
    lines += ["", "## Negative evidence", "", "|ID|Lane|Net USD|DD|Costs USD|", "|---|---|---:|---:|---:|"]
    for row in executed.sort_values("net_USD").head(5).to_dict("records"):
        lines.append(f"|{row['algorithm_id']}|{row['lane']}|{row['net_USD']:.2f}|{row['max_drawdown']:.3%}|{row['total_cost']:.2f}|")
    lines += ["", "## Meaning and limitations", "",
              "BothB/Cuse original S2Cq sizing: C-Btests only incremental relative-magnitude-conditioned exit adjustment. Different stop exits lawfully change later inventory/cash/missed entries; no forced paired trade identity. Fullpairs are sameID/cadence/calendar, matched closed-origin exit comparisons are a narrower subset. Annual long/short price/action/cost contributions and stock/sector/year concentration are in annual/diagnostic tables. Top contributors and net-ex-top arithmetic are NONEXECUTED sensitivity, not rerun books. Open2024inventory/unpaidclaims are marked/censored, no invented2025 liquidation.", "",
              "RTHgross uses received marks and includes zero periods; stale/unmeasurable minutes remain flagged. Forecastcontextgross uses genuine current received240mforecasts, not full-hold variance or signed alpha. No fixed30/30book/minimumgross. Age uses actual physical episode wallclock minutes and separately closed-duration quantiles. Per-lot exact netcost attribution remains UNOBSERVABLE_AT_SAVED_GRAIN; pro-rata virtual reductions preserve separate fill bases and physical totals. BIN_NET_HOLD. Counterfactual localBstop changes inside aCstate are distinguished from actual independent B/Cexit-time differences.", "",
              "Conditionalshorts/locates, hypotheticalraw-print5+5bps/retailfees with inheritedcent rounding, approximate2minreceipt, retrospectiveactions/20survivors and repeatedly inspected2021–24. 25%EODbreaker is prospective and cannot guarantee a25%loss bound. No new models/forward passes, no options,2025price/label or protected2026access, NBBO certification or independentStage6audit. Results are exploratory, not expectedfutureprofit or independent significance. No financedfollowup or automaticnextstage."]
    (run / "SCREEN_SUMMARY.md").write_text("\n".join(lines)+"\n")
    write_json(run / "RESULT_QA.json", {**gates, **summary})
    budget(run)
    return summary
