"""Small long-only option-package cash book; no neural, shorts, exercise or leverage."""

import resource
import time
from decimal import Decimal
from pathlib import Path

import exchange_calendars as xcals
import numpy as np
import pandas as pd

from .common import NAMES, ROOT, column, csv_out, frame, publish, verify
from .economics import package, selection

D = Decimal
SELECTORS = ("S2C", "HIST_MAG_CONTROL", "HIST_RANK_COUNT_MATCHED", "ALL_READY", "NO_TRADE")


def intended_names(rows: list[dict], kind: str, selector: str) -> set[str]:
    eligible = [r for r in rows if r["status"] == "READY" and not r.get("action_exclusion")]
    if selector == "NO_TRADE":
        return set()
    if selector == "ALL_READY":
        return {r["symbol"] for r in eligible}
    if selector == "S2C":
        return {r["symbol"] for r in eligible if selection(r["a_hat"], r["historical40"], kind)}
    if selector == "HIST_MAG_CONTROL":
        return {r["symbol"] for r in eligible if selection(r["ewma"], r["historical40"], kind)}
    if selector == "HIST_RANK_COUNT_MATCHED":
        count = len(intended_names(rows, kind, "S2C"))
        valid = [r for r in eligible if np.isfinite(r["ewma"])]
        valid.sort(key=lambda r: (-r["ewma"], NAMES.index(r["symbol"])))
        return {r["symbol"] for r in valid[:count]}
    raise ValueError("UNKNOWN_CONTROL")


def simulate(
    opps: pd.DataFrame, refs: pd.DataFrame, kind: str, selector: str, dates: list[str]
) -> dict:
    cash = D(100000)
    deployed = D(0)
    active = []
    ledger = []
    trades = []
    daily = []
    decisions = []
    maximum_deployed = D(0)
    unpriced = False
    raw_costs = []
    ref = {(r["day"], r["symbol"]): r for r in refs.to_dict("records") if r["mechanism"] == kind}
    for day in dates:
        rows = frame(opps.loc[column(opps, "day") == day]).to_dict("records")
        names = intended_names(rows, kind, selector)
        by_symbol = {r["symbol"]: r for r in rows}
        for symbol in NAMES:
            if symbol not in by_symbol:
                continue
            r = by_symbol[symbol]
            k = (day, symbol)
            price = ref.get(k, {})
            decision = {
                "day": day,
                "symbol": symbol,
                "mechanism": kind,
                "selector": selector,
                "causal_signal_selected": symbol in names,
                "status": "SIGNAL_NOT_SELECTED",
                "intended_quantity": 0,
                "filled_quantity": 0,
            }
            decisions.append(decision)
            if symbol not in names:
                if r["status"] != "READY":
                    decision["status"] = r["status"]
                elif r.get("action_exclusion"):
                    decision["status"] = r["action_exclusion"]
                continue
            if unpriced:
                decision["status"] = "HOLD_EXISTING_UNPRICED"
                continue
            if price.get("known_status") not in ("OBSERVED", "MODEL_GENERATED"):
                decision["status"] = price.get("known_status", "NO_CONTRACT_REFERENCE")
                continue
            known = [float(price["known_C"]), float(price["known_P"])]
            estimate = package(known, known)["entry_debit"]
            # Literal one package per underlying/day; budget is fixed from prior received prices.
            if estimate > 2000:
                decision["status"] = "PRIOR_PREMIUM_CAP"
                continue
            if deployed + D(str(estimate)) > 5000 or cash < D(str(estimate)) + D("1.30"):
                decision["status"] = "CAPITAL_OR_CONCURRENT_PREMIUM_CAP"
                continue
            decision["intended_quantity"] = 1
            decision["status"] = "PRE_SUBMITTED_DEBIT_LIMIT"
            if price.get("entry_status") not in ("OBSERVED", "OBSERVED_UNDERLYING_MODEL_OPTION"):
                decision["status"] = "ENTRY_PRICE_UNOBSERVED"
                continue
            if price.get("entry_status") == "OBSERVED":
                if min(float(price["entry_C_at"]), float(price["entry_P_at"])) <= float(
                    r["decision"]
                ):
                    raise ValueError("SAME_BAR_OR_PREORDER_OPTION_FILL")
                if (
                    price.get("exit_status") == "OBSERVED"
                    and min(float(price["exit_C_at"]), float(price["exit_P_at"]))
                    <= float(r["endpoint"]) + 2
                ):
                    raise ValueError("PREORDER_EXIT_FILL")
            entry = [float(price["entry_C"]), float(price["entry_P"])]
            debit = D(str(package(entry, entry)["entry_debit"]))
            if debit > 2000 or deployed + debit > 5000 or cash < debit + D("1.30"):
                decision["status"] = "MODELED_DEBIT_LIMIT_UNFILLED"
                continue
            cash -= debit
            deployed += debit
            maximum_deployed = max(maximum_deployed, deployed)
            decision["filled_quantity"] = 1
            decision["status"] = "ENTRY_FILLED_PROXY"
            trade = {
                **r,
                **price,
                "mechanism": kind,
                "selector": selector,
                "quantity": 1,
                "entry_debit": float(debit),
                "entry_debit_exact": str(debit),
                "contract_multiplier": 100,
                "pricing_basis": price.get("basis"),
                "order_placed_at": r["decision"],
                "entry_C_raw": entry[0],
                "entry_P_raw": entry[1],
            }
            active.append(trade)
            ledger.append(
                {
                    "day": day,
                    "symbol": symbol,
                    "event": "ENTRY_TWO_LONG_LEGS",
                    "cash_delta": str(-debit),
                    "cash_after": str(cash),
                    "deployed_after": str(deployed),
                    "order_at": r["decision"],
                    "entry_posted_at": price.get("entry_posted"),
                }
            )
        # All same-origin entries reserve overlapping capital before later exits release it.
        for trade in list(active):
            if trade["day"] != day:
                continue
            if trade.get("exit_status") not in ("OBSERVED", "OBSERVED_UNDERLYING_MODEL_OPTION"):
                unpriced = True
                trade["final_status"] = "EXIT_PRICE_UNOBSERVED_HOLD"
                trades.append(trade)
                continue
            result = package(
                [trade["entry_C_raw"], trade["entry_P_raw"]],
                [float(trade["exit_C"]), float(trade["exit_P"])],
            )
            original_debit = D(str(trade["entry_debit_exact"]))
            credit = D(str(result["exit_credit"]))
            cash += credit
            deployed -= original_debit
            trade.update(result)
            trade["final_status"] = "CLOSED"
            trade["net_PnL_exact"] = str(credit - original_debit)
            trades.append(trade)
            raw_costs.append(result)
            ledger.append(
                {
                    "day": day,
                    "symbol": trade["symbol"],
                    "event": "EXIT_TWO_LONG_LEGS",
                    "cash_delta": str(credit),
                    "cash_after": str(cash),
                    "deployed_after": str(deployed),
                    "order_at": float(trade["endpoint"]) + 2,
                    "exit_posted_at": trade.get("exit_posted"),
                }
            )
            active.remove(trade)
        daily.append(
            {
                "day": day,
                "NAV": str(cash) if not active else None,
                "cash": str(cash),
                "unpriced_packages": len(active),
                "deployed_entry_debit": str(deployed),
            }
        )
    closed = [t for t in trades if t["final_status"] == "CLOSED"]
    sums = {
        field: sum(t[field] for t in closed)
        for field in (
            "gross_price_PnL",
            "concession",
            "impact",
            "commission",
            "raw_entry_premium",
            "entry_debit",
            "net_PnL",
        )
    }
    if not active:
        delta = cash - D(100000)
        if abs(delta - sum((D(t["net_PnL_exact"]) for t in closed), D(0))) > D("1e-8"):
            raise ValueError("CASH_OPTION_LEDGER_RECONCILIATION")
        if (
            abs(
                float(delta)
                - (
                    sums["gross_price_PnL"]
                    - sums["concession"]
                    - sums["impact"]
                    - sums["commission"]
                )
            )
            > 1e-8
        ):
            raise ValueError("GROSS_COST_NET_RECONCILIATION")
    else:
        delta = None
    nav = np.asarray([float(d["NAV"]) for d in daily if d["NAV"] is not None])
    dd = (
        float(np.min(np.r_[100000, nav] / np.maximum.accumulate(np.r_[100000, nav]) - 1))
        if not active
        else None
    )
    pnl = np.asarray([t["net_PnL"] for t in closed])
    summary = {
        "mechanism": kind,
        "selector": selector,
        "status": "HOLD_UNPRICED_EXIT" if active else "COMPLETE" if closed else "NO_TRADES",
        "initial_NAV": 100000,
        "final_NAV": str(cash) if not active else None,
        "net_PnL_USD": str(delta) if delta is not None else None,
        "known_closed_net_PnL_NOT_certified_portfolio": float(pnl.sum()),
        "selected_signals": sum(d["causal_signal_selected"] for d in decisions),
        "entry_packages": sum(d["filled_quantity"] for d in decisions),
        "closed_packages": len(closed),
        "unpriced_packages": len(active),
        "legs_entered": 2 * sum(d["filled_quantity"] for d in decisions),
        "maximum_concurrent_debit_USD": str(maximum_deployed),
        "calendar_sessions": len(dates),
        "all_positions_intraday_intended": True,
        "max_drawdown_end_session": dd,
        "premium_return_net": float(pnl.sum()) / sums["raw_entry_premium"]
        if sums["raw_entry_premium"]
        else None,
        "portfolio_return": float(delta) / 100000 if delta is not None else None,
        "win_rate_closed_only": float(np.mean(pnl > 0)) if len(pnl) else None,
        "gross_winning_USD": sum(t["gross_price_PnL"] for t in closed if t["gross_price_PnL"] > 0),
        "gross_losing_USD": sum(t["gross_price_PnL"] for t in closed if t["gross_price_PnL"] < 0),
        "net_winning_USD": float(pnl[pnl > 0].sum()),
        "net_losing_USD": float(pnl[pnl < 0].sum()),
        **{"closed_" + k: v for k, v in sums.items()},
    }
    return {
        "summary": summary,
        "trades": trades,
        "decisions": decisions,
        "daily": daily,
        "ledger": ledger,
    }


def run(phase: str, run_id: str, smoke: bool = False) -> Path:
    started = time.perf_counter()
    if Path(run_id).name != run_id:
        raise ValueError("INVALID_RUN_ID")
    verify()
    out = ROOT / "runs" / run_id
    out.mkdir(parents=True, exist_ok=False)
    opps = pd.read_parquet(ROOT / "OPPORTUNITIES.parquet")
    if phase.startswith("TT") or phase == "M":
        opps = frame(opps.loc[column(opps, "scheduled_TT")])
    refs = pd.read_parquet(ROOT / ("references_" + phase) / "REFERENCES.parquet")
    dates = [
        str(x.date())
        for x in xcals.get_calendar("XNYS").schedule.loc["2024-07-01":"2024-12-31"].index
    ]
    if smoke:
        dates = [d for d in dates if d <= "2024-07-05"]
        opps = frame(
            opps.loc[(column(opps, "symbol") == "AAPL") & (column(opps, "day") <= "2024-07-05")]
        )
    summaries = []
    trades = []
    decisions = []
    daily = []
    ledger = []
    for kind in ("A", "B"):
        for selector in SELECTORS:
            result = simulate(opps, refs, kind, selector, dates)
            summaries.append(result["summary"])
            for name, target in [
                ("trades", trades),
                ("decisions", decisions),
                ("daily", daily),
                ("ledger", ledger),
            ]:
                target.extend({"mechanism": kind, "selector": selector, **r} for r in result[name])
    csv_out(out / "SUMMARY.csv", summaries)
    csv_out(out / "DECISIONS.csv", decisions)
    pd.DataFrame(trades).to_parquet(out / "PACKAGES.parquet", index=False, compression="zstd")
    pd.DataFrame(daily).to_parquet(out / "DAILY_NAV.parquet", index=False, compression="zstd")
    csv_out(out / "CASH_LEDGER.csv", ledger)
    publish(
        out / "RUN_RECEIPT.json",
        {
            "phase": phase,
            "run_id": run_id,
            "smoke": smoke,
            "tier": "MODEL_PRICED_OPTIONS_SCENARIO_ONLY"
            if phase == "M"
            else "OBSERVED_TRADE_PRINT_PROXY_BACKTEST",
            "source": "frozen references_" + phase,
            "accounts": len(summaries),
            "regenerated_forecasts": 0,
            "elapsed_seconds": time.perf_counter() - started,
            "peak_RSS_bytes_macOS": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        },
    )
    return out


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=["TT", "TT_SECONDARY", "ALL", "M"], required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    print(run(args.phase, args.run_id, args.smoke))
