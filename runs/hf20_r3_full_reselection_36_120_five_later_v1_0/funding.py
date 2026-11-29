"""Run the authentic funding engine with a sealed R3 interface and bounded telemetry."""
from collections import Counter
from pathlib import Path
import hashlib
import gzip
import pickle
import sys
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from lstm_data.trading.track2.hybrid_screen_v02.engine import Lane
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from runs.hf20_final_p1_v1_2_recovery.engine import PolicyEngine
from runs.hf20_final_p2_frozen_five_v1_0.fund import dividends
from runs.hf20_pit_feature_repair_2021_2026_v2_0.funded import fresh_marks
from .design import VALID,CAD,TREND
from .shared import OUT,read,save,sha,now,reopen
from .view import adapt

class Funded(PolicyEngine):
    def __init__(self,d,rows,k,stage):
        super().__init__(d,[Lane(r["native"],r["cadence"],r["method"]) for r in rows],[r["arm"] for r in rows],k)
        self.timeline=d
        self.stage=stage
        self.coverage=Counter()
        self.open_shorts={}
        self.short_stops=[]
        self.active_reason=None
        self.recording=False
        self.ledger_writer=None
        self.ledger_path=Path()
    def applies(self,n,side):
        return super().applies(n,side) if side<0 else self.arms[n] in ("L1","J1") and self.lanes[n].strategy in TREND
    def bump(self,n,reason,number=1):
        super().bump(n,reason,number)
        if self.recording and self.active_reason is None:self.active_reason=reason
    def review(self,ix,t):
        # A missing 6h/24h blend may update a protective stop only. Restore it
        # after admission/sizing; separate genuine rel6 remains untouched.
        values=self.data.momentum[ix,1]
        mask=self.timeline.neutral[ix,1]
        original=values[mask].copy()
        values[mask]=np.nan
        try:super().review(ix,t)
        finally:values[mask]=original
    def entry_proposal(self,n,j,side,ix,t,pair,strength):
        flat=not self.books[n].quantity[j]
        key=(self.current_year,n,side)
        if flat:
            self.coverage[key+("attempts",)]+=1
            self.coverage[key+(str(self.timeline.quality[ix,j]),)]+=1
        self.active_reason=None;self.recording=flat
        try:ok=super().entry_proposal(n,j,side,ix,t,pair,strength)
        finally:self.recording=False
        if flat:
            reason="SUBMITTED" if ok else self.active_reason or "ZERO_DELTA"
            if reason=="ATR_OR_MOMENTUM_MISSING":
                reason="MISSING_ATR" if not np.isfinite(self.data.atr[ix,j]) else "MISSING_GENUINE_M"
            self.coverage[key+("first_"+reason,)]+=1
        return ok
    def check_stops(self,ix,slot,t):
        for n,episodes in enumerate(self.episodes):
            if t<self.books[n].locked_until:continue
            for j,ep in episodes.items():
                if ep.pending or t-self.mark_at[j]>5 or not np.isfinite(self.data.atr[ix,j]):continue
                key=(self.current_year,n,ep.side)
                self.coverage[key+("source_eligible_stop_reviews",)]+=1
                if self.timeline.neutral[ix,slot,j]:
                    self.coverage[key+("neutral_stop_reviews",)]+=1
        super().check_stops(ix,slot,t)
    def sample(self,n,kind,**fields):
        super().sample(n,kind,**fields)
        if kind!="FILL":return
        j=fields["ticker"];b=self.books[n];ix=self.current_ix
        qty=fields["quantity"];after=int(b.quantity[j])
        assert fields["volume_available"]<=fields["decision"]<fields["effective"] and abs(qty)<=fields["volume_cap"]
        if after==qty:
            self.coverage[(self.current_year,n,1 if qty>0 else -1,"opened")]+=1
        if self.stage!="SCREEN" or self.lanes[n].method!="B":return
        if after==qty and qty<0:
            self.open_shorts[n,j]=(ix,float(fields["external"])*self.data.factors[ix,j],int(fields["effective"]))
        if after==0 and (n,j) in self.open_shorts:
            d,entry,at=self.open_shorts.pop((n,j))
            end=float(fields["external"])*self.data.factors[ix,j]
            if b.pending[j].kind=="STOP" and ix-d<10 and end>entry:
                self.short_stops.append(dict(account_id=b.account_id,j=j,entry_index=d,entry_adj=entry,entry_minute=at,exit_date=self.data.dates[ix],exit_minute=int(fields["effective"]),exit_adj=end))
    def save_day(self,ix,t):
        super().save_day(ix,t)
        if ix+1==len(self.data.dates) or self.data.dates[ix+1][:7]!=self.data.dates[ix][:7]:
            self.days.sort(key=lambda row:(row["account_id"],row["date"]))
            table=pa.Table.from_pylist(self.days)
            if self.ledger_writer is None:
                self.ledger_writer=pq.ParquetWriter(self.ledger_path,table.schema,compression="zstd",compression_level=12)
            self.ledger_writer.write_table(table)
            self.days.clear()

def run(d,rows,k,stage):
    dev=stage in ("SCREEN","VARIANT")
    assert d.dates[-1]==("2024-12-31" if dev else "2026-03-31")
    e=Funded(d,rows,k,stage)
    assert len(set(b.account_id for b in e.books))==len(rows)
    years=sorted({s[:4] for s in d.dates if stage!="FRESH" or s[:4]=="2026"})
    checkpoints=OUT/"checkpoints";checkpoints.mkdir(exist_ok=True)
    checkpoint=checkpoints/(stage+".pkl.gz")
    after=""
    if checkpoint.exists():
        with gzip.open(checkpoint,"rb") as f:state=pickle.load(f)
        after=state["year"]
        seal=read(OUT/f"{stage}_{after}_YEAR.json")
        assert sha(checkpoint)==seal["checkpoint_sha256"]
        e.restore(state["state"],seal["state_sha256"])
        for name,val in state["extra"].items():
            if name in ("stock_year","order_sums","durations"):getattr(e,name).update(val)
            else:setattr(e,name,val)
    elif stage=="FRESH":
        fresh_marks(e,d,next(i for i,s in enumerate(d.dates) if s.startswith("2026")))
    for year in years:
        if year<=after:continue
        indices=[i for i,s in enumerate(d.dates) if s.startswith(year)]
        if not dev:
            e.actions=dividends(int(year))
            e.action_cursor=sum(at<=e.last_time for at,_,_,_ in e.actions)
        e.order_digest=hashlib.sha256()
        e.ledger_path=OUT/f"{stage}_{year}_daily.parquet"
        qa=e.run_days(indices)
        assert e.ledger_writer is not None
        e.ledger_writer.close();e.ledger_writer=None
        evidence=[];stocks=[];cov=[];inv=[]
        for n,(r,b) in enumerate(zip(rows,e.books,strict=True)):
            key=dict(**r,account_id=b.account_id,year=int(year),design=stage)
            counts={reason:v for (idx,y,reason),v in e.year_counts.items() if idx==n and y==year}
            evidence.append(dict(**key,**counts,turnover=e.order_sums[n,year][4],pending=len(b.pending),open_positions=len(e.episodes[n])))
            for j,symbol in enumerate(SYMBOLS):
                v=e.stock_year[n,year,j]
                stocks.append(dict(**key,ticker=symbol,net=v[0]+v[1]-v[2:].sum()))
                if b.quantity[j]:
                    inv.append(dict(**key,ticker=symbol,quantity=int(b.quantity[j]),mark=e.marks[j],basis=str(b.basis[j]),stop=e.episodes[n][j].stop))
            for side in (-1,1):
                cov.append(dict(**key,side=side,**{reason:v for (y,idx,s,reason),v in e.coverage.items() if (y,idx,s)==(year,n,side)}))
        for suffix,df in [("counts",evidence),("stock",stocks),("coverage",cov),("inventory",inv)]:
            pd.DataFrame(df).to_parquet(OUT/f"{stage}_{year}_{suffix}.parquet",index=False,compression="zstd")
        fields=("counts","year_counts","stock_year","order_sums","durations","episode_exits","coverage","samples","sample_counts","max_residual","open_shorts","short_stops")
        extra={a:(dict(getattr(e,a)) if a in ("stock_year","order_sums","durations") else getattr(e,a)) for a in fields}
        payload=e.state_bytes()
        temp=checkpoint.with_suffix(".new")
        with gzip.open(temp,"wb",compresslevel=3) as f:pickle.dump(dict(year=year,state=payload,extra=extra),f,protocol=5)
        temp.replace(checkpoint)
        save(f"{stage}_{year}_YEAR.json",dict(utc=now(),qa=qa,year=year,ledger=sha(e.ledger_path),checkpoint_sha256=sha(checkpoint),state_sha256=hashlib.sha256(payload).hexdigest()))
    if stage=="SCREEN" and not (OUT/"SCREEN_H2_EVIDENCE.parquet").exists():
        labels=[]
        for r in e.short_stops:
            ix=r["entry_index"]+10;j=r["j"];v=np.nan
            if ix<len(d.dates):
                day=d.day(ix)
                if day.valid[-1,j]:v=-np.log(day.closes[-1,j]*d.factors[ix,j]/r["entry_adj"])
            labels.append(dict(**r,horizon_date=d.dates[ix] if ix<len(d.dates) else None,entry_h10=v))
        pd.DataFrame(labels).to_parquet(OUT/"SCREEN_H2_EVIDENCE.parquet",compression="zstd",index=False)
    print(stage,"funded",len(rows),flush=True)

def dev_run(stage):
    contract=read(OUT/"MASTER_SEARCH_CONTRACT.json")
    assert sha(OUT/"MECHANISM_AND_L1_APPLICABILITY_LOCK.csv")==contract["taxonomy"]
    from .identity import verify_precommit
    verify_precommit(contract)
    if stage=="SCREEN":
        rows=[dict(native=s,cadence=c,method=m,arm="BASE") for s,c,m in contract["matrix"]];k=1.80
    else:
        lock=read(OUT/"VARIANT_LOCK.json");rows=lock["matrix"];k=lock["short_k"]
        assert sha(OUT/"SELECTED_TEN_LOCK.json")==lock["ten"] and sha(OUT/"SHORT_H2_DIRECTION_LOCK.json")==lock["h2"]
    run(adapt(reopen()),rows,k,stage)
if __name__=="__main__":dev_run(sys.argv[1])
