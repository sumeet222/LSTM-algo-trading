"""Independently reconcile recorded daily ledgers and derive full-calendar scorecards."""
from decimal import Decimal as D
import sys
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from lstm_data.trading.track2.hybrid_screen_v02.report import MONEY
from runs.hf20_final_p2_frozen_five_v1_0.report import frame_stats
from .design import TREND
from .shared import OUT,SCRATCH,read,save,sha

def stack(stage,kind):
    files=sorted(OUT.glob(f"{stage}_20??_{kind}.parquet"))
    return pd.concat([pd.read_parquet(p) for p in files],ignore_index=True)

def merge(stages,name):
    path=OUT/name
    if path.exists():return
    paths=[(s,p) for s in stages for p in sorted(OUT.glob(f"{s}_20??_daily.parquet"))]
    assert paths
    writer=None
    SCRATCH.mkdir(exist_ok=True)
    temporary=SCRATCH/(name+".partial")
    for s,p in paths:
        year=p.name.split("_")[1]
        assert sha(p)==read(OUT/f"{s}_{year}_YEAR.json")["ledger"]
        src=pq.ParquetFile(p)
        for i in range(src.num_row_groups):
            table=src.read_row_group(i)
            table=table.append_column("design",pa.array([s]*len(table)))
            if writer is None:writer=pq.ParquetWriter(temporary,table.schema,compression="zstd",compression_level=15)
            writer.write_table(table)
    assert writer is not None
    writer.close()
    final=pq.ParquetFile(temporary);idx=0
    for _,p in paths:
        src=pq.ParquetFile(p)
        for j in range(src.num_row_groups):
            assert src.read_row_group(j).equals(final.read_row_group(idx).drop(["design"]));idx+=1
    assert idx==final.num_row_groups
    import shutil
    shutil.move(str(temporary),str(path))
    for _,p in paths:p.unlink()  # this run's redundant, verified staging files only

def finance(g):
    maximum=D(0)
    for a in g.itertuples(index=False):
        cash=a.cash+a.claims+a.physical_value+a.special_value-a.nav
        net=a.nav-D(100000)-a.price_pnl-a.action_pnl+a.commission+a.spread+a.impact+a.borrow+a.funding
        side=a.LONG_price+a.SHORT_price+a.LONG_actions+a.SHORT_actions-a.LONG_cost-a.SHORT_cost-a.nav+D(100000)
        coll=a.restricted-D("1.5")*(a.short_value+max(D(0),-a.special_value))
        maximum=max(maximum,abs(cash),abs(net),abs(side),abs(coll),abs(a.residual))
    assert maximum<D("1e-7") and min(g.cash)>=0
    return maximum

def score(stages):
    dev=len(stages)==1
    tag=stages[0] if dev else "REPLAY"
    size={"SCREEN":216,"VARIANT":120,"REPLAY":5}[tag]
    src=tag+"_DAILY_NAV.parquet"
    merge(stages,src)
    allscores=[];annual=[];side=[];coverage=[];signal=[]
    maxres=D(0);days=0;calendar={}
    for stage in stages:
        counters=stack(stage,"counts").fillna(0)
        stock=stack(stage,"stock")
        cov=stack(stage,"coverage").fillna(0)
        for k in ("EXACT_ORIGINAL","OBSERVED_DAY_PROXY","STAT_ATR_PROXY","EXACT_RECOVERED_ASOF","attempts","MISSING_UNSAFE","first_MISSING_ATR","first_MISSING_GENUINE_M","first_LONG_CONFIRM_SOURCE_MISSING","first_SHORT_CONFIRM_SOURCE_MISSING","first_LONG_CONFIRM_FAIL","first_SHORT_CONFIRM_FAIL","source_eligible_stop_reviews","neutral_stop_reviews","opened"):
            if k not in cov:cov[k]=0
        cov["original_atr_valid"]=cov.EXACT_ORIGINAL
        cov["repaired_atr_valid"]=cov.attempts-cov.MISSING_UNSAFE
        cov["confirmation_unavailable_first_reject"]=cov.first_LONG_CONFIRM_SOURCE_MISSING+cov.first_SHORT_CONFIRM_SOURCE_MISSING
        cov["confirmation_wrong_sign_first_reject"]=cov.first_LONG_CONFIRM_FAIL+cov.first_SHORT_CONFIRM_FAIL
        for k in ("original_atr_valid","repaired_atr_valid","OBSERVED_DAY_PROXY","STAT_ATR_PROXY","first_MISSING_ATR","confirmation_unavailable_first_reject","opened"):
            cov[k+"_per_attempt"]=cov[k]/cov.attempts.replace(0,np.nan)
        cov["neutral_per_eligible_stop_review"]=cov.neutral_stop_reviews/cov.source_eligible_stop_reviews.replace(0,np.nan)
        from .quality import enrich
        coverage.append(enrich(stage,cov));signal.append(counters)
        ids=sorted(counters.account_id.unique());assert len(ids)==size
        expected=1005 if dev else 311 if stage=="CONTINUOUS" else 61
        for start in range(0,len(ids),8):
            batch=pd.read_parquet(OUT/src,filters=[("design","==",stage),("account_id","in",ids[start:start+8])])
            for col in MONEY:batch[col]=batch[col].map(D)
            for acct,group in batch.groupby("account_id"):
                g=group.sort_values("date")
                dates=tuple(g.date)
                if stage not in calendar:calendar[stage]=dates
                assert len(dates)==len(set(dates))==expected and dates==calendar[stage]
                maxres=max(maxres,finance(g));days+=len(g)
                ev=counters[counters.account_id==acct];ticker=stock[stock.account_id==acct]
                first=ev.iloc[0];keys={k:first[k] for k in ("native","account_id","cadence","method","arm","design")}
                rule_same=keys["arm"]=="L1" and keys["native"] not in TREND
                def summarize(part,initial,period,events,contrib):
                    out=frame_stats(part,initial,keys,period)
                    out["Sharpe"]=out["annualized_Sharpe"]
                    out["finance_pass"]=True
                    out["long_entries"]=int(events.get("OPEN_LONG",pd.Series(dtype=float)).sum())
                    out["short_entries"]=int(events.get("OPEN_SHORT",pd.Series(dtype=float)).sum())
                    out["entries"]=out["long_entries"]+out["short_entries"]
                    out["both_sides"]=min(out["long_entries"],out["short_entries"],out["mean_RTH_long"],out["mean_RTH_short"])>0
                    out["status"]="SAME_RULE" if rule_same else "COMPLETE" if out["entries"] or events.turnover.sum()>0 or out["invested_days"] else "NO_TRADE"
                    out["turnover"]=events.turnover.sum()
                    cost=sum(out[k] for k in ("commission","spread","impact","borrow","funding"))
                    out["total_cost"]=cost
                    out["turnover_cost_ratio"]=out["turnover"]/float(cost) if cost else None
                    by_name=contrib.groupby("ticker").net.sum().abs()
                    out["concentration"]=by_name.max()/by_name.sum() if by_name.sum() else None
                    assert abs(float(out["net_USD"])-contrib.net.sum())<1e-6
                    out["orders"]=int(events.get("ORDERS",pd.Series(dtype=float)).sum())
                    out["end_positions"]=int(events.sort_values("year").iloc[-1].open_positions)
                    for k in ("peak_gross","peak_short","peak_long","peak_sector","peak_name"):
                        out[k]=part[k].max()
                    for label in ("long","short"):
                        side.append(dict(**keys,period=period,side=label,entries=out[label+"_entries"],mean_exposure=out["mean_RTH_"+label],price=out[label.upper()+"_price"],actions=out[label.upper()+"_actions"],cost=out[label.upper()+"_cost"],net=out[label+"_net"],short_borrow=out["borrow"] if label=="short" else 0))
                    return out
                prior={};year_results=[]
                for y,grp in g.groupby(g.date.str[:4],sort=True):
                    year=int(y)
                    r=summarize(grp,prior,y,ev[ev.year==year],ticker[ticker.year==year]);r["year"]=year
                    annual.append(r);year_results.append(r);prior=grp.iloc[-1].to_dict()
                total=summarize(g,{},"FULL",ev,ticker)
                total["positive_years"]=sum(r["net_USD"]>0 for r in year_results)
                assert abs(sum(r["net_USD"] for r in year_results)-total["net_USD"])<D("1e-7")
                allscores.append(total)
    fname=tag+"_"+str(size) if dev else "REPLAY_2025_Q1_2026"
    pd.DataFrame(allscores).to_csv(OUT/(fname+"_ACCOUNT_SCORES.csv"),index=False)
    pd.DataFrame(annual).to_csv(OUT/(fname+"_ANNUAL.csv" if dev else "REPLAY_ANNUAL_QUARTER.csv"),index=False)
    pd.DataFrame(side).to_csv(OUT/({"SCREEN":"SCREEN_SIDE_COST_EXPOSURE","VARIANT":"VARIANT_SIDE_COST_AND_EXPOSURE","REPLAY":"REPLAY_SIDE_COST_EXPOSURE"}[tag]+".csv"),index=False)
    pd.concat(signal,ignore_index=True).to_csv(OUT/(tag+"_SIGNAL_AND_SIDE_COUNTS.csv"),index=False)
    pd.concat(coverage,ignore_index=True).to_parquet(OUT/(tag+"_COVERAGE.parquet"),compression="zstd",index=False)
    save(tag+("_FINANCIAL_RECONCILIATION.json" if dev else "_RECONCILIATION.json"),dict(status="PASS",books=len(allscores),account_days=days,max_residual_USD=str(maxres),daily_sha256=sha(OUT/src),start_funding=100000,bridges=["cash+claims+signed ordinary shares+special value","price+actions-costs","long plus short net","150% short collateral","20-name contribution total","annual continuous changes"],calendar={k:[v[0],v[-1],len(v)] for k,v in calendar.items()}))
if __name__=="__main__":score(sys.argv[1:])
