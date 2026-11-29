"""Trace only the five original development lanes. Check every daily funded dollar."""

from decimal import Decimal as D
from tempfile import TemporaryDirectory
from pathlib import Path
import time
import numpy as np
import pandas as pd
from shared import P1, REF, DATA, IDS, FREEZE, sha, read, dump, write_table, perf
from trade_paths import Paths, SYMBOLS
from runs.hf20_final_p1_v1_2_recovery.engine import PolicyEngine, Lane
from runs.hf20_final_p1_v1_2_recovery.data import HistoricalData
from runs.hf20_final_p2_frozen_five_v1_0.report import MONEY


def balance(b, j):
    return [v[j] for v in (b.realized, b.actions, b.commissions, b.spreads, b.impacts, b.borrows)]


FIELDS = ["price", "actions", "commission", "spread", "impact", "borrow"]


class Trace(PolicyEngine):
    active: dict[tuple[int, int], dict]
    records: list[dict]
    levels: list[tuple[str, str, int, int, float]]

    def sample(self, n, kind, **kw):
        if kind not in ("FILL", "STOP_TRIGGER"):
            return
        j = kw["ticker"]
        b = self.books[n]
        key = (n, j)
        if kind == "STOP_TRIGGER":
            if key in self.active:
                self.active[key].update(
                    trigger=kw["at"], trigger_mark=kw["mark"], trigger_stop=kw["new_stop"]
                )
            return
        t = kw["effective"]
        order = b.pending[j]
        ix = self.current_ix
        if key not in self.active:
            assert order.kind == "ENTRY"
            initial = balance(b, j)
            for k in (2, 3, 4):
                initial[k] -= D(kw[FIELDS[k]])
            ep = self.episodes[n][j]
            self.active[key] = dict(
                policy=IDS[b.account_id],
                design="DEVELOPMENT",
                native=b.strategy,
                ticker=SYMBOLS[j],
                side="LONG" if ep.side > 0 else "SHORT",
                entry_date=self.data.dates[ix],
                entry_minute=t,
                entry_stop=ep.stop,
                initial_notional=0.0,
                initial_order=order.key,
                starting=initial,
                fill_portions=0,
                resizes=0,
                orders=set(),
                partial=False,
            )
        r = self.active[key]
        r["fill_portions"] += 1
        if order.key not in r["orders"]:
            r["resizes"] += int(order.kind == "RESIZE")
            r["orders"].add(order.key)
        if order.key == r["initial_order"]:
            r["initial_notional"] += abs(kw["quantity"]) * float(kw["external"])
        if order.remaining:
            r["partial"] = True
        if not b.quantity[j]:
            r.update(exit_date=self.data.dates[ix], exit_minute=t, reason=order.kind)
            self.finish_record(n, j)

    def finish_record(self, n, j):
        r = self.active.pop((n, j))
        b = self.books[n]
        initial = r.pop("starting")
        for k, a, v in zip(FIELDS, initial, balance(b, j)):
            r[k] = float(v - a)
        if b.quantity[j]:
            r["price"] += float(D(int(b.quantity[j])) * (D(str(self.marks[j])) - b.basis[j]))
        r["net"] = r["price"] + r["actions"] - sum(r[k] for k in FIELDS[2:])
        r["orders"] = len(r["orders"])
        r.pop("initial_order")
        self.records.append(r)

    def check_stops(self, ix, slot, t):
        super().check_stops(ix, slot, t)
        for (n, j), r in self.active.items():
            if j in self.episodes[n]:
                self.levels.append(
                    (r["policy"], r["ticker"], r["entry_minute"], t, self.episodes[n][j].stop)
                )


def run():
    start = time.monotonic()
    with TemporaryDirectory(prefix="hf20_diag_dev_") as tmp:
        d = HistoricalData(Path(tmp))
        d.prepare()
        assert sha(d.file) == read(P1 / "CACHE_RECEIPT.json")["raw_sha256"]
        e = Trace(
            d,
            [Lane(p["id"], p["cadence"], p["exit_method"]) for p in FREEZE],
            [p["arm"] for p in FREEZE],
            1.55,
        )
        e.active = {}
        e.records = []
        e.levels = []
        qa = e.run_days(list(range(len(d.dates))))
        for n, j in list(e.active):
            e.active[n, j].update(exit_date=None, exit_minute=None, reason="OPEN")
            e.finish_record(n, j)
        rep = pd.DataFrame(e.days).set_index(["account_id", "date"]).sort_index()
        for folder, ids in [(P1, [i for i in IDS if i != "M04_F4-B"]), (REF, ["M04_F4-B"])]:
            orig = (
                pd.read_parquet(folder / "DAILY_NAV.parquet", filters=[("account_id", "in", ids)])
                .set_index(["account_id", "date"])
                .sort_index()
            )
            for k in ["nav", *MONEY]:
                assert rep.loc[orig.index, k].map(D).equals(orig[k].map(D)), k
        paths = Paths(d)
        closes = pd.DataFrame(paths.closes, index=d.dates, columns=SYMBOLS)
        changes = pd.DataFrame(
            np.log(closes / closes.shift()), index=closes.index, columns=closes.columns
        )
        write_table(
            "DEV_PANEL_CONTEXT",
            pd.DataFrame(
                dict(
                    date=d.dates,
                    mean_log_move=changes.mean(axis=1),
                    dispersion=changes.std(axis=1),
                    valid_peers=changes.count(axis=1),
                )
            ),
        )
        write_table(
            "DEV_ORDERS",
            [
                dict(
                    policy=IDS[e.books[n].account_id],
                    design="DEVELOPMENT",
                    year=year,
                    orders=v[0],
                    turnover=v[4],
                    fill_portions=v[6],
                    zero_orders=v[8],
                )
                for (n, year), v in e.order_sums.items()
            ],
        )
        for r in e.records:
            paths.enrich(r)
        rows = pd.DataFrame(e.records)
        # Any special distribution retained outside a stock episode is identifiable separately.
        residual = {}
        for p in FREEZE:
            key = p["account_id"]
            sub = rows[rows.policy == IDS[key]]
            ending = rep.loc[key].iloc[-1]
            delta = float(ending.nav) - 100000 - sub.net.sum()
            residual[key] = delta
            if abs(delta) > 1e-6:
                for r in e.records:
                    if (
                        r["policy"] == IDS[key]
                        and r["ticker"] == "MRK"
                        and r["entry_date"] <= "2021-06-04"
                        and (r["exit_date"] or "9999") >= "2021-06-03"
                    ):
                        r["net"] = np.nan
                        r["allocation"] = "SPECIAL_DISTRIBUTION_NONUNIQUE"
        pd.DataFrame(e.records).to_parquet(
            DATA / "DEV_EPISODES.parquet", index=False, compression="zstd"
        )
        levels = pd.DataFrame(
            e.levels, columns=["policy", "ticker", "entry_minute", "minute", "stop"]
        )
        examples = []
        for policy, g in rows[rows.reason == "STOP"].groupby("policy"):
            typical = g.iloc[np.nanargmin(abs(g.net - g.net.median()).to_numpy())]
            j = SYMBOLS.index(typical.ticker)
            lo, hi = np.searchsorted(d.times, [typical.entry_minute, typical.exit_minute])
            clock = d.times[lo : hi + 1]
            price = d.raw[lo : hi + 1, j, 1].copy()
            price[-1] = typical.exit_external
            l = (
                levels[
                    (levels.policy == policy)
                    & (levels.ticker == typical.ticker)
                    & (levels.entry_minute == typical.entry_minute)
                ]
                .set_index("minute")
                .stop
            )
            stop = l.reindex(clock, method="ffill").fillna(typical.entry_stop)
            examples.append(
                pd.DataFrame(
                    dict(
                        policy=policy,
                        ticker=typical.ticker,
                        minute=clock,
                        close=price,
                        stop=stop.to_numpy(),
                        entry=typical.entry_external,
                        exit=typical.exit_external,
                        net=typical.net,
                    )
                )
            )
        pd.concat(examples).to_parquet(
            DATA / "EXAMPLE_STOP_PATHS.parquet", index=False, compression="zstd"
        )
        stock = []
        gates = []
        for (n, year, j), v in e.stock_year.items():
            stock.append(
                dict(
                    policy=IDS[e.books[n].account_id],
                    design="DEVELOPMENT",
                    year=year,
                    ticker=SYMBOLS[j],
                    sector=e.sectors[SYMBOLS[j]],
                    **dict(zip(FIELDS, v)),
                    net=v[0] + v[1] - sum(v[2:]),
                )
            )
        for (n, year, k), v in e.year_counts.items():
            gates.append(
                dict(
                    policy=IDS[e.books[n].account_id],
                    design="DEVELOPMENT",
                    year=year,
                    event=k,
                    count=v,
                )
            )
        write_table("DEV_STOCK", stock)
        write_table("DEV_GATE", gates)
        gates = []
        for ix, day in enumerate(d.dates):
            for p in FREEZE:
                if d.cadence[ix, ("F4", "W1", "W2").index(p["cadence"])]:
                    a, b, c = d.counts[ix][p["id"]]
                    gates.append(
                        dict(
                            date=day,
                            policy=IDS[p["account_id"]],
                            rankable=a,
                            native_candidates=b,
                            passed=c,
                        )
                    )
        write_table("DEV_SELECTION", gates)
        dump(
            "data/dev_qa.json",
            dict(
                daily_financial_parity_rows=len(rep),
                order_digest=qa["order_digest"],
                scratch_bytes=d.file.stat().st_size,
                episode_to_NAV_residual=residual,
            ),
        )
        perf("development", start)


if __name__ == "__main__":
    run()
