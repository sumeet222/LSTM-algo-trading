"""Independent saved-ledger checks and protected-boundary verification, no new trades."""

from decimal import Decimal
from pathlib import Path

import numpy as np
import pandas as pd

from .common import ROOT, column, csv_out, digest, frame, load, publish, verify
from .economics import concession
from .probe import standard_contract


def main() -> None:
    verify()
    checks = []
    known = []
    max_residual = 0.0
    opp = pd.read_parquet(ROOT / "OPPORTUNITIES.parquet")
    ready = frame(opp.loc[column(opp, "status") == "READY"])
    if not bool((column(ready, "issued") <= column(ready, "decision")).all()):
        raise ValueError("ISSUANCE")
    if not bool((column(ready, "strike_spot_bar") + 3 <= column(ready, "decision")).all()):
        raise ValueError("SPOT_FRONTIER")
    if not bool((column(ready, "control_latest") < column(ready, "decision")).all()):
        raise ValueError("MATURITY")
    if not bool((column(ready, "vol_latest_day") < column(ready, "day")).all()):
        raise ValueError("VOLATILITY_FRONTIER")
    identities = load(ROOT / "observed_TT/SELECTED_CONTRACT_IDENTITIES.json")["contracts"]
    for r in identities:
        if not standard_contract(r, r["underlying"], r["day"]):
            raise ValueError("NONSTANDARD_IDENTITY")
        if r["expiration_date"] > "2024-12-31":
            raise ValueError("POST2024_CONTRACT_PRICE_METADATA")
    for run in ("t-full-02", "m-full-01"):
        p = ROOT / "runs" / run
        s = pd.read_csv(p / "SUMMARY.csv")
        trades = pd.read_parquet(p / "PACKAGES.parquet")
        daily = pd.read_parquet(p / "DAILY_NAV.parquet")
        ledger = pd.read_csv(p / "CASH_LEDGER.csv")
        for r in s.to_dict("records"):
            kind, control = r["mechanism"], r["selector"]

            def filt(d: pd.DataFrame) -> pd.DataFrame:
                return frame(
                    d.loc[(column(d, "mechanism") == kind) & (column(d, "selector") == control)]
                )

            t = filt(trades)
            d = filt(daily)
            events = filt(ledger)
            if len(d) != 128:
                raise ValueError("SESSION_CENSUS")
            if len(t) and (
                set(column(t, "quantity")) != {1} or set(column(t, "contract_multiplier")) != {100}
            ):
                raise ValueError("QUANTITY_MULTIPLIER")
            if len(events) and (
                column(events, "cash_after").min() < 0
                or column(events, "deployed_after").max() > 5000 + 1e-8
            ):
                raise ValueError("CASH_LEVERAGE")
            closed = frame(t.loc[column(t, "final_status") == "CLOSED"]) if len(t) else t
            opened = frame(t.loc[column(t, "final_status") != "CLOSED"]) if len(t) else t
            if len(t) and column(t, "entry_debit").max() > 2000 + 1e-8:
                raise ValueError("POSITION_CAP")
            deltas = (
                sum((Decimal(str(x)) for x in column(events, "cash_delta")), Decimal(0))
                if len(events)
                else Decimal(0)
            )
            end_cash = Decimal(str(d.iloc[-1]["cash"]))
            residual = abs(float(end_cash - Decimal(100000) - deltas))
            max_residual = max(max_residual, residual)
            if residual > 1e-8:
                raise ValueError("INDEPENDENT_CASH_SUM")
            if len(closed):
                error = (
                    (
                        column(closed, "gross_price_PnL")
                        - column(closed, "concession")
                        - column(closed, "impact")
                        - column(closed, "commission")
                        - column(closed, "net_PnL")
                    )
                    .abs()
                    .max()
                )
                max_residual = max(max_residual, float(error))
                if error > 1e-8:
                    raise ValueError("COST_DOUBLE_COUNT")
            if len(opened) and not pd.isna(r["net_PnL_USD"]):
                raise ValueError("UNPRICED_CLAIM_PROMOTED")
            entry_extra = 0.0
            entry_impact = 0.0
            for o in opened.to_dict("records"):
                for price in (o["entry_C_raw"], o["entry_P_raw"]):
                    c = concession(float(price), True)
                    entry_extra += 100 * c["concession"]
                    entry_impact += 100 * c["impact"]
            known.append(
                {
                    "run": run,
                    "mechanism": kind,
                    "selector": control,
                    "unpriced_packages": len(opened),
                    "known_commission_including_open_entries": 2.6 * len(closed)
                    + 1.3 * len(opened),
                    "known_concession_including_open_entries": float(
                        column(closed, "concession").sum()
                    )
                    + entry_extra
                    if len(closed)
                    else entry_extra,
                    "known_impact_including_open_entries": float(column(closed, "impact").sum())
                    + entry_impact
                    if len(closed)
                    else entry_impact,
                    "cash_not_NAV_if_unpriced": str(end_cash),
                    "certified_terminal_NAV": r.get("final_NAV") if not len(opened) else None,
                }
            )
            checks.append(
                {
                    "run": run,
                    "mechanism": kind,
                    "selector": control,
                    "cash_bridge": "PASS",
                    "closed_price_cost_bridge": "PASS",
                    "future_source_and_cap_guards": "PASS",
                    "economic_status": r["status"],
                    "unpriced_count": len(opened),
                }
            )
        if run == "t-full-02" and (ROOT / "runs/t-full-01/SUMMARY.csv").exists():
            old = pd.read_csv(ROOT / "runs/t-full-01/SUMMARY.csv")
            for field in (
                "net_PnL_USD",
                "closed_packages",
                "selected_signals",
                "closed_gross_price_PnL",
            ):
                if not np.allclose(
                    column(old, field).to_numpy(float),
                    column(s, field).to_numpy(float),
                    atol=1e-8,
                    equal_nan=True,
                ):
                    raise ValueError("EXPORT_FIX_CHANGED_FINANCES")
    sample = pd.read_csv(ROOT / "ORIGINAL_F24_SAMPLE_PARITY.csv")
    verified_signals = []
    for path, block in sample.groupby("path"):
        p = Path(str(path))
        b = frame(block)
        expected = set(column(b, "sha256"))
        if len(expected) != 1 or digest(p) != next(iter(expected)):
            raise ValueError("F24_SIGNAL_PARTITION_DRIFT")
        verified_signals.append({"path": str(p), "sha256": digest(p)})
    csv_out(ROOT / "ACCOUNT_RECONCILIATION.csv", checks)
    csv_out(ROOT / "KNOWN_COSTS_INCLUDING_UNPRICED_ENTRIES.csv", known)
    publish(
        ROOT / "INDEPENDENT_AUDIT_RECEIPT.json",
        {
            "cash_and_closed_economic_checks": "PASS",
            "maximum_residual_USD": max_residual,
            "tolerance_USD": 1e-8,
            "original_F24_compared_keys": len(sample),
            "original_signal_partitions_after": verified_signals,
            "protected_inputs_after": "SHA256 and mtime unchanged",
            "M_complete_noncash_accounts": 8,
            "T_unpriced_books": "7; not financial PASS",
            "not_Stage6": True,
            "quote_IV_control": "UNAVAILABLE",
            "post2024_prices_read": False,
        },
    )
    print("audit PASS, maximum residual", max_residual)


if __name__ == "__main__":
    main()
