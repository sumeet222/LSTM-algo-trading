"""Recover later trade clocks from archived duration and minute-integral constraints, without funding accounts."""

from decimal import Decimal as D
from itertools import product
import time
import numpy as np
import pandas as pd
from shared import P2, DATA, IDS, NAMES, read, write_table, dump, perf
from trade_paths import Paths, SYMBOLS
from runs.hf20_final_p2_frozen_five_v1_0.market import LaterData, prepare


def age_integral(start, stop, entry):
    n = stop - start
    return n * (start - entry) + n * (n - 1) // 2


def alternatives(closing, opening, length, total, multiple):
    if not closing:
        return [()] if total == 0 else []
    axes = []
    for r in closing:
        low = max(0, r["entry_minute"] - opening)
        choices = range(low, length)
        if not multiple and r["reason"] == "STOP":
            choices = sorted({1, *range(6, length, 60)} & set(choices))
        axes.append(choices)
    if len(closing) == 1:
        return [(total,)] if total in axes[0] else []
    result = []
    for head in product(*axes[:-1]):
        last = total - sum(head)
        if last in axes[-1]:
            result.append((*head, last))
    return result


def recover_clocks(records, days, data, multi):
    for ix, row in days.iterrows():
        i = data.dates.index(row.date)
        start = int(data.opens[i])
        end = int(data.ends[i])
        length = end - start
        active = [r for r in records if r["entry_ix"] <= i <= r["last_ix"]]
        closing = [r for r in active if r["exit_date"] == row.date]
        total_age = int(row.age_wall_minutes_sum)
        choices = []
        lists = []
        for side in ("LONG", "SHORT"):
            duration = int(row[side.lower() + "_names_minutes"])
            legs = [r for r in active if r["side"] == side]
            exits = [r for r in closing if r["side"] == side]
            for r in legs:
                first = max(start, r["entry_minute"])
                if r in exits:
                    duration += first - start
                else:
                    duration -= end - first
                    total_age -= age_integral(first, end, r["entry_minute"])
            options = alternatives(exits, start, length, duration, multi.get(row.date[:4], False))
            assert options, (row.date, side, duration)
            choices.append(options)
            lists.append(exits)
        solutions = []
        for a, b in product(*choices):
            offsets = a + b
            group = lists[0] + lists[1]
            observed = sum(
                age_integral(max(start, r["entry_minute"]), start + x, r["entry_minute"])
                for r, x in zip(group, offsets)
            )
            if observed == total_age:
                solutions.append(offsets)
        assert solutions, (row.date, total_age)
        for j, r in enumerate(lists[0] + lists[1]):
            possible = {s[j] for s in solutions}
            r["exit_clock_solutions"] = len(possible)
            if len(possible) == 1:
                r["exit_minute"] = start + possible.pop()


def isolated_net(records, days, stocks):
    for side in ("LONG", "SHORT"):
        side_rows = [r for r in records if r["side"] == side]
        cash = (
            days[side + "_price"].map(D)
            + days[side + "_actions"].map(D)
            - days[side + "_cost"].map(D)
        )
        delta = cash.diff().fillna(cash.iloc[0])
        for r in side_rows:
            same = [
                s
                for s in side_rows
                if r["entry_ix"] <= s["last_ix"] and s["entry_ix"] <= r["last_ix"]
            ]
            if len(same) == 1:
                end = r["exit_date"] or days.date.max()
                r["net"] = float(delta[(days.date >= r["entry_date"]) & (days.date <= end)].sum())
                r["allocation"] = "UNIQUE_SIDE_DAILY"
    for ticker in set(r["ticker"] for r in records):
        items = [r for r in records if r["ticker"] == ticker]
        for y in sorted(set(days.date.str[:4])):
            group = [
                r
                for r in items
                if r["entry_date"][:4] <= y <= (r["exit_date"] or days.date.max())[:4]
            ]
            if len(group) != 1:
                continue
            r = group[0]
            if r["entry_date"][:4] != y or (r["exit_date"] or days.date.max())[:4] != y:
                continue
            s = stocks[(stocks.ticker == ticker) & (stocks.year == int(y))].iloc[0]
            if "net" in r:
                assert abs(r["net"] - s.net) < 1e-6
            for k in ("price", "actions", "commission", "spread", "impact", "borrow", "net"):
                r[k] = s[k]
            r["allocation"] = "UNIQUE_STOCK_YEAR"


def run():
    start = time.monotonic()
    d = LaterData("2024-02-01", "2026-03-31")
    d.add_forecast(2025)
    d.add_forecast(2026)
    prepare(d)
    assert np.all(d.factors == d.factors[0])
    paths = Paths(d)
    daily = pd.read_parquet(P2 / "DAILY_NAV.parquet", filters=[("sizing", "==", "S2C")])
    stocks = pd.read_csv(P2 / "STOCK_ATTRIBUTION.csv")
    inv = pd.read_csv(P2 / "END_OPEN_POSITIONS.csv")
    rows = []
    gates = []
    proof = []
    for (p, design), g in daily.groupby(["policy", "design"]):
        g = g.sort_values("date")
        book = g.account_id.iloc[0]
        records = []
        multi = {}
        for y in sorted(set(g.date.str[:4])):
            archive = read(P2 / f"MECHANISM_{y}.json")["accounts"]
            a = next(
                z
                for z in archive
                if (z["account_id"], z["design"], z["sizing"]) == (book, design, "S2C")
            )
            assert a["counts"].get("LATE_FIRST_FILL", 0) == 0 and a["open_pending"] == 0
            multi[y] = a["counts"].get("MULTIPORTION_ORDER", 0) > 0
            for k, v in a["counts"].items():
                gates.append(dict(policy=p, design=design, year=y, event=k, count=v))
            for r in a["durations"]:
                i = r["entry_session"]
                x = r["exit_session"]
                records.append(
                    dict(
                        ticker=SYMBOLS[r["ticker"]],
                        side=r["side"],
                        entry_ix=i,
                        last_ix=x,
                        entry_minute=int(d.opens[i]) + 66,
                        entry_date=d.dates[i],
                        exit_date=d.dates[x],
                        exit_minute=None,
                        held_sessions=x - i,
                        reason=r["reason"],
                    )
                )
        for r in inv[
            (inv.policy == p) & (inv.design == design) & (inv.sizing == "S2C") & (inv.year == 2026)
        ].itertuples():
            i = np.searchsorted(d.opens, int(str(r.entry_minute)), side="right") - 1
            assert int(str(r.entry_minute)) == d.opens[i] + 66
            records.append(
                dict(
                    ticker=r.ticker,
                    side="LONG" if int(str(r.quantity)) > 0 else "SHORT",
                    entry_ix=i,
                    last_ix=len(d.dates) - 1,
                    entry_minute=int(str(r.entry_minute)),
                    entry_date=d.dates[i],
                    exit_date=None,
                    exit_minute=None,
                    held_sessions=len(d.dates) - 1 - i,
                    reason="OPEN",
                )
            )
        recover_clocks(records, g, d, multi)
        isolated_net(
            records,
            g,
            stocks[(stocks.policy == p) & (stocks.design == design) & (stocks.sizing == "S2C")],
        )
        for r in records:
            r.update(policy=p, native=NAMES[p], design=design)
            paths.enrich(r)
        proof.append(
            dict(
                policy=p,
                design=design,
                matched_integral_days=len(g),
                closed=sum(r["reason"] != "OPEN" for r in records),
                unique_exits=sum(r["exit_minute"] is not None for r in records),
            )
        )
        rows.extend(records)
    pd.DataFrame(rows).to_parquet(DATA / "LATER_EPISODES.parquet", index=False, compression="zstd")
    npanel = pd.DataFrame(paths.closes, index=d.dates, columns=SYMBOLS)
    write_table(
        "PANEL_CONTEXT",
        pd.DataFrame(
            dict(
                date=d.dates,
                mean_log_move=np.log(npanel / npanel.shift()).mean(axis=1),
                dispersion=np.log(npanel / npanel.shift()).std(axis=1),
                valid_peers=(npanel.notna() & npanel.shift().notna()).sum(axis=1),
            )
        ),
    )
    write_table("LATER_GATE", gates)
    dump("data/later_qa.json", proof)
    perf("later", start)


if __name__ == "__main__":
    run()
