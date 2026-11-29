"""Exact saved-book checks and funded summaries, one account in memory at a time."""
from decimal import Decimal
from collections import Counter
import gzip
import json
import pickle
from types import SimpleNamespace
import numpy as np
import pandas as pd
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from lstm_data.trading.track2.hybrid_screen_v02.report import metrics, financial_verify, D, dec, ZERO, utc
from lstm_data.trading.track2.hybrid_screen_v02.common import csv_rows
from .common import OUT,REF,ARMS,save,sha


def report() -> None:
    receipt=json.loads((OUT/'FUNDED_RUN_RECEIPT.json').read_text())
    assert receipt['ending_sha256']==sha(OUT/'ENDING_AGGREGATE_STATE.pkl.gz') and receipt['daily_sha256']==sha(OUT/'DAILY_NAV.parquet')
    with gzip.GzipFile(filename=OUT/'ENDING_AGGREGATE_STATE.pkl.gz',mode='rb') as f:
        engine=SimpleNamespace(**pickle.load(f))
    engine.counts=Counter(engine.counts)
    dates=tuple(sorted(pd.read_parquet(REF/'DAILY_NAV.parquet',columns=['date']).date.unique()))
    assert len(dates)==1005
    score_rows,annual_rows,diagnostic_rows,ending=[],[],[],[]
    maximum=Decimal(0)
    for n, (b, lane) in enumerate(zip(engine.books, engine.lanes)):
        data = pd.read_parquet(OUT/'DAILY_NAV.parquet',filters=[('account_id','==',b.account_id)]).sort_values('date')
        assert tuple(data.date)==dates
        qa=financial_verify(data)
        maximum=max(maximum,Decimal(qa['maximum_residual_USD']))
        nav = data.nav.to_numpy(float)
        base = {"algorithm_id": b.strategy, "lane": lane.name, "cadence": lane.cadence,
                "method": lane.method, "period": "2021-2024", "account_id": b.account_id, "arm": b.arm.split("_")[-1]}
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
        positive_sum=np.maximum(contributions,0.).sum()
        result["top_stock_share"]=contributions[top]/positive_sum if positive_sum else 1.
        result["long_entries"]=engine.counts[n,"OPEN_LONG"]
        result["short_entries"]=engine.counts[n,"OPEN_SHORT"]
        result["turnover_per_gross_dollar_year"]=result["turnover_raw_USD"]/gross_years if gross_years else None
        result["cost_per_gross_dollar_year"]=result["total_cost"]/gross_years if gross_years else None
        score_rows.append(result)
        prior_nav = 100000.
        exact_previous=Decimal(100000)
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
            for side in ("long","short","net"):
                row["mean_RTH_"+side]=float(group[side+"_fraction_minutes"].sum()/denom)
            row["turnover_raw_USD"]=float(engine.order_sums.get((n, str(year)), np.zeros(9))[4])
            row["year_gross_dollar_years"]=float(group.gross_dollar_minutes.sum()/(252*390))
            row["annual_net_exact"]=str(Decimal(end["nav"])-exact_previous)
            exact_previous=Decimal(end["nav"])
            annual_rows.append(row)
            prior_nav = float(end["nav"])
        assert abs(sum(Decimal(a["annual_net_exact"]) for a in annual_rows[-4:])-Decimal(result["net_USD_exact"]))<Decimal("1e-19")
        for (account, year, reason), count in engine.year_counts.items():
            if account == n:
                diagnostic_rows.append({**base, "year": year, "diagnostic": reason, "count": count})
        for (account, year, j), values in engine.stock_year.items():
            if account == n:
                diagnostic_rows.append({**base, "year": year, "diagnostic": "ACTUAL_STOCK_ATTRIBUTION", "ticker": SYMBOLS[j], "sector": engine.sectors[SYMBOLS[j]],
                                        "price": values[0], "actions": values[1], "commission": values[2], "spread": values[3], "impact": values[4], "borrow": values[5], "net": values[0]+values[1]-sum(values[2:])})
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

    score=pd.DataFrame(score_rows)
    ann=pd.DataFrame(annual_rows)
    diag=pd.DataFrame(diagnostic_rows)
    assert len(score)==120 and score.account_id.nunique()==120 and len(ann)==480
    assert set(score.arm)==set(ARMS)
    score.to_csv(OUT/'NEW_VARIANT_ACCOUNT_SCORES.csv',index=False)
    ann.to_csv(OUT/'NEW_VARIANT_ANNUAL.csv',index=False)
    diag.loc[diag.diagnostic!='ACTUAL_STOCK_ATTRIBUTION',['account_id','year','diagnostic','count']].to_csv(OUT/'VARIANT_COUNTS.csv',index=False)
    diag[diag.diagnostic=='ACTUAL_STOCK_ATTRIBUTION'].dropna(axis=1,how='all').to_parquet(OUT/'STOCK_YEAR.parquet',index=False,compression='zstd')
    csv_rows(OUT/'OPEN_INVENTORY.csv',ending)
    sides=[]
    for r in score_rows:
        for side in ('LONG','SHORT'):
            sides.append(dict(account_id=r['account_id'],side=side,price=r[side+'_price'],actions=r[side+'_actions'],allocated_cost=r[side+'_cost'],allocated_net=r[side+'_price']+r[side+'_actions']-r[side+'_cost'],mean_RTH=r['mean_RTH_'+side.lower()],episodes=r[side.lower()+'_entries']))
    csv_rows(OUT/'SIDE_COST_EXPOSURE.csv',sides)
    save('FINANCIAL_RECONCILIATION.json',dict(status='PASS',accounts=len(score),rows=120*1005,distinct_dates=len(dates),max_decimal_residual=str(maximum),annual_chains_checked=120,open_positions=int(score.open_positions_2024.sum()),pending_orders=int(score.pending_orders_2024.sum()),terminal='marked inventory and outstanding claims carried; no fabricated future exit'))


if __name__=='__main__':
    report()
