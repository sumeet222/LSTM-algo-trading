"""Identify episode-dollar amounts only when both archived subtotal constraints determine them."""

from collections import defaultdict
from decimal import Decimal as D
from itertools import chain
import numpy as np
import pandas as pd
from shared import P2

ZERO = D(0)


def bridge_flow(edges, balances):
    """An edge amount is identified by the balance on either side of a graph cut."""
    adj = defaultdict(list)
    for i, (a, b) in enumerate(edges):
        adj[a].append((b, i))
        adj[b].append((a, i))
    out = {}
    for i, (a, b) in enumerate(edges):
        seen = {a}
        stack = [a]
        while stack:
            for node, k in adj[stack.pop()]:
                if k != i and node not in seen:
                    seen.add(node)
                    stack.append(node)
        if b not in seen:
            out[i] = [sum((balances[n][j] for n in seen), ZERO) for j in range(3)]
    return out


def recover(ep):
    daily = pd.read_parquet(P2 / "DAILY_NAV.parquet", filters=[("sizing", "==", "S2C")])
    stocks = pd.read_csv(P2 / "STOCK_ATTRIBUTION.csv", dtype=str)
    for (policy, design), sub in ep.groupby(["policy", "design"]):
        g = (
            daily[(daily.policy == policy) & (daily.design == design)]
            .sort_values("date")
            .set_index("date")
        )
        end = str(g.index[-1])
        balances = {}
        edges = []
        ids = []
        stock = stocks[
            (stocks.policy == policy) & (stocks.design == design) & (stocks.sizing == "S2C")
        ]
        for s in stock.itertuples():
            balances[s.year, s.ticker] = [
                -D(s.price),
                -D(s.actions),
                -sum(map(D, [s.commission, s.spread, s.impact, s.borrow])),
            ]
        for side, z in sub.groupby("side"):
            cols = [side + k for k in ("_price", "_actions", "_cost")]
            cumul = g[cols].map(D)
            flow = cumul.diff()
            flow.iloc[0] = cumul.iloc[0]
            for year in sorted(set(g.index.str[:4])):
                dates = g.index[g.index.str.startswith(year)]
                start = str(dates[0])
                stop = str(dates[-1])
                seg = []
                for r in z.itertuples():
                    lo = max(start, r.entry_date)
                    hi = min(stop, r.exit_date if isinstance(r.exit_date, str) else end)
                    if lo <= hi:
                        seg.append((lo, hi, r.Index, r.ticker))
                blocks = []
                for lo, hi, i, t in sorted(seg):
                    if not blocks or lo > blocks[-1][1]:
                        blocks.append([lo, hi, []])
                    blocks[-1][1] = max(hi, blocks[-1][1])
                    blocks[-1][2].append((i, t))
                for lo, hi, records in blocks:
                    node = (side, lo, hi)
                    balances[node] = flow.loc[lo:hi].sum().tolist()
                    for i, t in records:
                        ids.append(i)
                        edges.append((node, (year, t)))
        recovered = bridge_flow(edges, balances)
        mapping = defaultdict(list)
        for i, k in enumerate(ids):
            mapping[k].append(i)
        for k, ix in mapping.items():
            if not all(i in recovered for i in ix):
                continue
            price, actions, cost = (sum((recovered[i][j] for i in ix), ZERO) for j in range(3))
            net = float(price + actions - cost)
            prior = ep.at[k, "net"]
            assert pd.isna(prior) or abs(net - prior) < 1e-6
            ep.loc[k, ["net", "price", "actions", "total_cost"]] = [
                net,
                float(price),
                float(actions),
                float(cost),
            ]
            if pd.isna(ep.at[k, "allocation"]):
                ep.at[k, "allocation"] = "UNIQUE_LEDGER_CUT"
    return ep
