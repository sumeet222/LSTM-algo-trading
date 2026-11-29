"""Fund the locked accounts with the original execution and policy implementation."""

from __future__ import annotations
from collections import Counter
import copy
from datetime import date
from decimal import Decimal
import gzip
import hashlib
from pathlib import Path
import pickle
import resource
import sys
import time

import numpy as np
import pandas as pd

from lstm_data.trading.track2.hybrid_screen_v02.engine import Lane, midnight, minute
from lstm_data.trading.track2.hybrid_sizing_v01.state import digest as state_digest
from lstm_data.trading.track2.stage35.completion_v3.actions import Action, Evidence, Truth
from lstm_data.trading.track2.stage_b_60pct_source_repair_v1.inputs import estimate, history_window
from lstm_data.trading.track2.final_directional_slate.risk_inputs import factor
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from runs.hf20_final_p1_v1_2_recovery.engine import PolicyEngine
from .forecasts import CACHE, ns
from .market import LaterData
from .preflight import OUT, P1, read, save, sha


def dividends(year: int):
    src = read(OUT / "ACTION_TERMS_2025.json")
    events = {
        (a["symbol"], a["ex_date"]): a
        for a in src["events"]["cash_dividends"]
        if a["ex_date"] >= "2025-01-01"
    }
    dec = read(OUT / "DECEMBER_EX_DATE_CROSSCHECK.json")
    for a in dec["rows"]:
        key = (a["symbol"], a["requested"])
        pay = pd.Timestamp(a["payment_Date"]).date().isoformat()
        if key in events:
            assert (events[key]["rate"], events[key]["payable_date"]) == (a["dividend_Rate"], pay)
        else:
            events[key] = dict(
                symbol=key[0],
                ex_date=key[1],
                payable_date=pay,
                rate=a["dividend_Rate"],
                id="Nasdaq:" + ":".join(key),
            )
    # Original corporate issuer announced the amount, record and pay dates in Nov 2025.
    # Ex-date corroborated separately. No inferred cash amount.
    events["MRK", "2025-12-15"] = dict(
        symbol="MRK",
        ex_date="2025-12-15",
        payable_date="2026-01-08",
        rate=0.85,
        id="MRK:2025-12-15",
    )
    if year == 2026:
        nxt = read(OUT / "ACTION_TERMS_2026.json")
        for a in nxt["events"]["cash_dividends"]:
            key = a["symbol"], a["ex_date"]
            if key in events:
                assert (a["rate"], a["payable_date"]) == (
                    events[key]["rate"],
                    events[key]["payable_date"],
                )
            elif key[1] >= "2026-01-01" and key[1] <= nxt["frontier"]:
                events[key] = a
        for k, records in nxt["events"].items():
            if k != "cash_dividends":
                for r in records:
                    if r.get("effective_date", r["process_date"]) <= nxt["frontier"]:
                        assert (
                            r.get("acquirer_symbol") in SYMBOLS
                            and r.get("acquiree_symbol") not in SYMBOLS
                        ), ("UNRESOLVED_ACTION", k, r["id"])
    out = []
    for (s, day), a in events.items():
        ex = date.fromisoformat(day)
        pay = date.fromisoformat(a["payable_date"])
        act = Action(
            a["id"],
            s,
            "CASH_DIVIDEND",
            ex,
            None,
            pay,
            Decimal(str(a["rate"])),
            Truth.OBSERVED_UNCORROBORATED,
            (),
        )
        act.validate()
        out.extend([(minute(midnight(ex)), 1, "EX", act), (minute(midnight(pay)), 2, "PAY", act)])
    return sorted(out, key=lambda r: (r[0], r[1], r[3].event_id))


def control_matrices(data: LaterData, year: int) -> dict[str, np.ndarray]:
    geo = pd.read_parquet(CACHE / "movement_geometry.parquet")
    idx = np.flatnonzero((geo.slot == "10:30") & (geo.session_date_et >= "2024-08-01"))
    past = np.load(CACHE / "matured_source_moves.npy", mmap_mode="r")[idx]
    starts = list(ns(geo.entry_end_utc.iloc[idx]) // 60000000000)
    avail = list(ns(geo.exit_end_utc.iloc[idx]) // 60000000000 + 2)
    moves = list(past)
    result = {
        k: np.full_like(data.q, np.nan) for k in ("S2C", "EQUAL", "ROLLING_RISK", "EWMA_RISK")
    }
    fs = pd.concat(
        [
            pd.read_parquet(OUT / f"F24_TRANSFER_{y}.parquet", filters=[("slot", "==", "10:30")])
            for y in range(2025, year + 1)
        ]
    )
    groups = {day: g.set_index("ticker").reindex(SYMBOLS) for day, g in fs.groupby("session")}
    for i, day in enumerate(data.dates):
        at = int(data.opens[i]) + 60
        row = groups[day]
        mask = row.q.notna().to_numpy()
        sel = history_window(
            np.array(starts), np.array(avail), np.full(len(starts), "10:30"), "10:30", at + 5
        )
        est = estimate(np.asarray(moves)[sel])
        result["S2C"][i] = row.q.to_numpy(float)
        result["EQUAL"][i] = np.where(mask, 1.0, np.nan)
        for arm, key in [("ROLLING_RISK", "rolling"), ("EWMA_RISK", "ewma")]:
            result[arm][i] = np.where(
                mask, factor(row.b.to_numpy(float), row.floor.to_numpy(float), est[key]), np.nan
            )
        end = int(data.cover_end[i, 1])
        starts.append(at)
        avail.append(end + 2)
        a, b = np.searchsorted(data.times, [at - 1, end - 1])
        m = np.full(20, np.nan)
        if b < len(data.times) and data.times[b] == end - 1:
            first, last = data.raw[a, :, 1], data.raw[b, :, 1]
            good = np.isfinite(first) & np.isfinite(last) & (first > 0) & (last > 0)
            m[good] = np.log(last[good] / first[good])
        moves.append(m)
    return result


def get_data(folder: Path, year: int):
    p = folder / f"market_{year}.pkl.gz"
    assert sha(p) == read(OUT / f"MARKET_{year}.json")["market_sha256"]
    with gzip.open(p, "rb") as stream:
        data: LaterData = pickle.load(stream)
    if year == 2026:
        old = get_data(folder, 2025)
        n = len(old.dates)
        for key in (
            "raw",
            "atr",
            "momentum",
            "factors",
            "rank",
            "q",
            "relative",
            "cover_end",
            "cadence",
            "counts",
            "lineage",
            "candidates",
        ):
            size = len(old.raw) if key == "raw" else n
            getattr(data, key)[:size] = getattr(old, key)
        data.context.update(old.context)
        for k, v in data.arm_q.items():
            v.update(old.arm_q[k])
        for k in ("warm_marks", "warm_volume", "warm_receipt"):
            setattr(data, k, getattr(old, k))
    return data


def engine_for(data, arm, actions):
    policies = read(P1 / "FINAL_FIVE_FREEZE.json")["five"]
    e = PolicyEngine(
        data,
        [Lane(p["id"], p["cadence"], p["exit_method"]) for p in policies],
        [p["arm"] for p in policies],
        1.55,
    )
    e.actions = actions
    return e


def fixture(data, actions):
    a = engine_for(data, "S2C", actions)
    full = a.run_days(list(range(8)))
    b = engine_for(data, "S2C", actions)
    b.run_days(list(range(4)))
    snap = b.state_bytes()
    b.restore(snap, hashlib.sha256(snap).hexdigest())
    assert state_digest(b.state_bytes()) == state_digest(snap)
    resumed = b.run_days(list(range(4, 8)))
    assert (
        full["orders"] > 0 and full["order_digest"] == resumed["order_digest"] and a.days == b.days
    )
    save(
        "FIXTURE_RESTART_PARITY.json",
        dict(
            status="PASS",
            sessions=8,
            accounts=5,
            account_days=len(a.days),
            orders=full["orders"],
            digest=full["order_digest"],
            identical_all_daily_fields=True,
        ),
    )


def run(folder: Path, year: int):
    started = time.perf_counter()
    data = get_data(folder, year)
    matrices = control_matrices(data, year)
    actions = dividends(year)
    ix = [n for n, d in enumerate(data.dates) if d.startswith(str(year))]
    if year == 2025:
        fixture(data, actions)
    all_rows = []
    mechanism = []
    inventory = []
    stocks = []
    proof = {}
    for arm, values in matrices.items():
        for design in ["CONTINUOUS"] if year == 2025 else ["CONTINUOUS", "FRESH"]:
            view = copy.copy(data)
            view.q = values
            # As in the 648 archive, classical sizing changes the morning target only.
            # Original neural rank, admission, relative-six and hourly coverage remain shared.
            e = engine_for(view, arm, actions)
            if year == 2026:
                if design == "CONTINUOUS":
                    path = folder / f"{arm}_G1.state"
                    expected = read(OUT / "G1_SEAL.json")["states"][arm]
                    assert sha(path) == expected
                    e.restore(path.read_bytes(), expected)
                    # Re-index ex/pay tape after adding 2026 actions. Preserve outstanding signed claims.
                    e.action_cursor = sum(at <= e.last_time for at, _, _, _ in e.actions)
                else:
                    prior = data.day(ix[0] - 1)
                    for j in range(20):
                        seen = np.flatnonzero(prior.valid[:, j])
                        if len(seen):
                            k = seen[-1]
                            e.marks[j], e.mark_at[j], e.volumes[j] = (
                                prior.closes[k, j],
                                int(prior.starts[k]) + 3,
                                prior.volumes[k, j],
                            )
                    e.last_time = int(e.mark_at.max())
                    e.action_cursor = sum(at <= e.last_time for at, _, _, _ in e.actions)
            qa = e.run_days(ix)
            proof[arm + "_" + design] = qa
            if year == 2025:
                path = folder / f"{arm}_G1.state"
                with path.open("xb") as f:
                    f.write(e.state_bytes())
            for row in e.days:
                all_rows.append(dict(**row, sizing=arm, design=design))
            for n, b in enumerate(e.books):
                idx = e.order_sums[n, str(year)]
                counts = {
                    k: int(v) for (i, y, k), v in e.year_counts.items() if i == n and y == str(year)
                }
                durations = [z for z in b.durations if z["exit_session"] in ix]
                mechanism.append(
                    dict(
                        account_id=b.account_id,
                        sizing=arm,
                        design=design,
                        counts=counts,
                        ordersums=idx.tolist(),
                        durations=durations,
                        open_episodes=len(e.episodes[n]),
                        open_pending=len(b.pending),
                        pending_shares=sum(abs(o.remaining) for o in b.pending.values()),
                        claims=b.claims,
                    )
                )
                for j, q in enumerate(b.quantity):
                    if q:
                        ep = e.episodes[n][j]
                        inventory.append(
                            dict(
                                account_id=b.account_id,
                                sizing=arm,
                                design=design,
                                year=year,
                                ticker=SYMBOLS[j],
                                quantity=int(q),
                                basis=str(b.basis[j]),
                                mark=e.marks[j],
                                last_receipt=int(e.mark_at[j]),
                                entry_minute=ep.started,
                                locked_stop=ep.stop,
                                exit_pending=ep.pending,
                            )
                        )
                for j, s in enumerate(SYMBOLS):
                    price = b.realized[j] + (
                        Decimal(int(b.quantity[j])) * (Decimal(str(e.marks[j])) - b.basis[j])
                        if b.quantity[j]
                        else Decimal(0)
                    )
                    stocks.append(
                        dict(
                            account_id=b.account_id,
                            sizing=arm,
                            design=design,
                            ticker=s,
                            sector=e.sectors[s],
                            price=str(price),
                            actions=str(b.actions[j]),
                            commission=str(b.commissions[j]),
                            spread=str(b.spreads[j]),
                            impact=str(b.impacts[j]),
                            borrow=str(b.borrows[j]),
                        )
                    )
    frame = pd.DataFrame(all_rows)
    assert len(frame) == len(ix) * len(proof) * 5
    base = f"DAILY_{year}.parquet"
    frame.to_parquet(OUT / base, compression="zstd", index=False)
    for name, rows in [("INVENTORY", inventory), ("STOCK", stocks)]:
        pd.DataFrame(rows).to_csv(OUT / f"{name}_{year}.csv", index=False)
    save(f"MECHANISM_{year}.json", dict(accounts=mechanism))
    score = {k: int(np.isfinite(v[ix]).sum()) for k, v in matrices.items()}
    seal = dict(
        status="COMPLETE",
        sessions=len(ix),
        first=data.dates[ix[0]],
        last=data.dates[ix[-1]],
        proof=proof,
        daily_sha256=sha(OUT / base),
        source_valid_review_stock_counts=score,
        seconds=time.perf_counter() - started,
        process=tuple(resource.getrusage(resource.RUSAGE_SELF))[:3],
        states={a: sha(folder / f"{a}_G1.state") for a in matrices},
        scratch_bytes=sum(p.stat().st_size for p in folder.iterdir()),
    )
    save("G1_SEAL.json" if year == 2025 else "G2_SEAL.json", seal)
    print(year, len(frame), len(proof) * 5, flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]), int(sys.argv[2]))
