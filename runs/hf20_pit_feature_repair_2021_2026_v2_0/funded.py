"""Independent funded paths using sealed indicators and authentic original fills."""
from __future__ import annotations
import copy
import hashlib
from decimal import Decimal
import sys
import time
import resource
import numpy as np
import pandas as pd
from lstm_data.trading.track2.hybrid_screen_v02.data import Candidate
from lstm_data.trading.track2.hybrid_screen_v02.rules import continuous_candidates
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from runs.hf20_final_p2_frozen_five_v1_0.fund import dividends
from runs.hf20_final_p2_frozen_five_v1_0.report import MONEY, frame_stats
from .contract import OUT,P2,ARMS,POLICIES,read,save,sha
from .native import later_data
from .trace import Trace,export_trace
from .store import partition


def adapted(d,arm):
    view=copy.copy(d)
    view.atr=d.atr.copy();view.momentum=d.momentum.copy()
    view.q=d.q.copy();view.relative=d.relative.copy();view.rank=d.rank.copy()
    view.counts=[dict(c) for c in d.counts];view.candidates=[dict(c) for c in d.candidates]
    for year in (2025,2026):
        daily=partition("daily",year);hourly=partition("hourly",year);risk=partition("risk",year)
        native=partition("native",year)
        for date,g in daily.groupby("date",sort=False):
            i=d.dates.index(date)
            assert g.ticker.tolist()==list(SYMBOLS)
            h=hourly[hourly.date==date];r=risk[risk.date==date];n=native[native.date==date]
            assert h[["slot","ticker"]].reset_index(drop=True).equals(r[["slot","ticker"]].reset_index(drop=True))
            mor=r[r.slot==1]
            view.relative[i]=mor.rel6;view.q[i]=mor.q
            slots=len(h)//20
            view.rank[i,:slots]=r["rank"].to_numpy().reshape(slots,20)
            if arm in ("R0","R1"):
                view.atr[i]=mor.original_atr
                view.momentum[i,:slots]=r.original_m.to_numpy().reshape(slots,20)
            else:
                suffix=arm[-1]
                # Exact shared source cells retain the canonical float representation.
                view.atr[i]=np.where(np.isfinite(mor.original_atr),mor.original_atr,g["atr_r"+suffix])
                view.momentum[i,:slots]=np.where(np.isfinite(r.original_m),r.original_m,h["m"+suffix]).reshape(slots,20)
            for p in POLICIES:
                sid=p["id"]
                if sid=="BN-D04" and arm in ("R2","R3"):
                    intents,names,base=continuous_candidates(g.score_r2.to_numpy(),SYMBOLS)
                    view.candidates[i][sid]=[Candidate(j,s,v) for j,s,v in intents]
                    view.counts[i][sid]=(names,base,len(intents))
                else:
                    ordered=n[n.native==sid].sort_values("priority")
                    view.candidates[i][sid]=[Candidate(SYMBOLS.index(ticker),int(side),float(strength)) for ticker,side,strength in zip(
                        ordered.ticker.to_numpy(str),ordered.side.to_numpy(int),ordered.strength.to_numpy(float),strict=True)]
    return view


def fresh_marks(engine,d,i):
    prior=d.day(i-1)
    for j in range(20):
        seen=np.flatnonzero(prior.valid[:,j])
        if len(seen):
            k=seen[-1]
            engine.marks[j],engine.mark_at[j],engine.volumes[j]=prior.closes[k,j],int(prior.starts[k])+3,prior.volumes[k,j]
    engine.last_time=int(engine.mark_at.max())
    engine.action_cursor=sum(at<=engine.last_time for at,_,_,_ in engine.actions)


def evaluate(d,arm,design):
    tag=arm+"_"+design
    receipt=OUT/f"FUNDED_{tag}.json"
    if receipt.exists():
        return
    start=time.monotonic()
    engine=Trace(d,arm,design)
    engine.actions=dividends(2025 if design=="CONTINUOUS" else 2026)
    first26=next(i for i,s in enumerate(d.dates) if s.startswith("2026"))
    if design=="FRESH":
        fresh_marks(engine,d,first26)
    annual=[];stock=[];qa={}
    for y,ix in [(2025,list(range(first26))),(2026,list(range(first26,len(d.dates))))]:
        if y==2025 and design=="FRESH":
            continue
        if y==2026 and design=="CONTINUOUS":
            engine.actions=dividends(2026)
            engine.action_cursor=sum(at<=engine.last_time for at,_,_,_ in engine.actions)
            engine.order_digest=hashlib.sha256()
        qa[str(y)]=engine.run_days(ix)
        qa[str(y)]["orders"]=sum(engine.year_counts[n,str(y),"ORDERS"] for n in range(len(POLICIES)))
        for n,b in enumerate(engine.books):
            row=dict(policy=POLICIES[n]["account_id"],year=y,treatment=arm,design=design)
            ctr={k:int(v) for (num,year,k),v in engine.year_counts.items() if num==n and year==str(y)}
            annual.append(dict(**row,**ctr,open_inventory=len(engine.episodes[n]),pending=len(b.pending),orders=engine.order_sums[n,str(y)][0],turnover=engine.order_sums[n,str(y)][4]))
            for j,s in enumerate(SYMBOLS):
                px=b.realized[j]+(Decimal(int(b.quantity[j]))*(Decimal(str(engine.marks[j]))-b.basis[j]) if b.quantity[j] else Decimal(0))
                total=px+b.actions[j]-b.commissions[j]-b.spreads[j]-b.impacts[j]-b.borrows[j]
                stock.append(dict(**row,ticker=s,cumulative_net=float(total)))
    ledger=pd.DataFrame(engine.days)
    if arm in ("R0","R1"):
        orig=pd.read_parquet(P2/"DAILY_NAV.parquet",filters=[("sizing","==","S2C"),("design","==",design)])
        for key in ["date","account_id"]:
            assert set(ledger[key])==set(orig[key])
        idx=["account_id","date"]
        left,right=ledger.set_index(idx).sort_index(),orig.set_index(idx).sort_index()
        for k in ["nav","cash","claims","physical_value","restricted",*MONEY]:
            assert left[k].map(Decimal).equals(right[k].map(Decimal)),(tag,k)
        for y,proof in qa.items():
            seal=read(P2/("G1_SEAL.json" if y=="2025" else "G2_SEAL.json"))
            assert proof["orders"]==seal["proof"]["S2C_"+design]["orders"]
            assert proof["order_digest"]==seal["proof"]["S2C_"+design]["order_digest"]
    for n,p in enumerate(POLICIES):
        ledger.loc[ledger.account_id==p["account_id"],"policy"]=p["account_id"]
    export_trace(engine,OUT,tag)
    ledger.to_parquet(OUT/f"ledger_{tag}.parquet",compression="zstd",index=False)
    pd.DataFrame(annual).to_csv(OUT/f"counters_{tag}.csv",index=False)
    pd.DataFrame(stock).to_csv(OUT/f"stock_{tag}.csv",index=False)
    # Ex-post prices are computed only after completion and never passed to the engine.
    events=pd.DataFrame(engine.proposals)
    labels=[]
    for row in events[events.kind.isin(["ENTRY","NATIVE_HELD"])].drop_duplicates(["minute","ticker"]).itertuples():
        j=SYMBOLS.index(row.ticker);i=d.dates.index(row.date);day=d.day(i)
        offset=int(row.minute-day.starts[0])
        seen=np.flatnonzero(day.valid[offset+1:,j])
        entry=offset+1+seen[0] if len(seen) else None
        label=dict(minute=row.minute,ticker=row.ticker,first_physical_open=None,first_open=None)
        if entry is not None:
            base=day.opens[entry,j]; label.update(first_physical_open=int(day.starts[entry]),first_open=base)
            for horizon in [240,1,5,10]:
                target=d.offsets[i]+entry+239 if horizon==240 else d.offsets[i+horizon]+entry-1 if i+horizon<len(d.dates) and entry<d.ends[i+horizon]-d.opens[i+horizon] else len(d.raw)
                if target<len(d.raw):
                    session=int(np.searchsorted(d.offsets,target,side="right")-1)
                    there=d.day(session);off=target-d.offsets[session]
                    if there.valid[off,j]:
                        label[f"return_{horizon}"]=there.closes[off,j]*d.factors[session,j]/(base*d.factors[i,j])-1
        labels.append(label)
    pd.DataFrame(labels).to_parquet(OUT/f"labels_{tag}.parquet",index=False,compression="zstd")
    save(receipt,dict(design=design,treatment=arm,accounts=5,account_days=len(ledger),qa=qa,store_sha256=sha(OUT/"FEATURE_STORE_MANIFEST.json"),
        seconds=time.monotonic()-start,peak_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))


if __name__=="__main__":
    assert read(OUT/"FEATURE_STORE_MANIFEST.json")["status"]=="VALIDATED"
    data=later_data()
    for arm in sys.argv[1:] or ARMS:
        assert arm in ARMS
        view=adapted(data,arm)
        for design in ("CONTINUOUS","FRESH"):
            evaluate(view,arm,design)
