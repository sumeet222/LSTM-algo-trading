"""Non-mutating event observations on the five original accounts only."""
from decimal import Decimal as D
from tempfile import TemporaryDirectory
import hashlib,sys,resource
from common import *
from lstm_data.trading.track2.hybrid_screen_v02.engine import Engine
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from runs.hf20_final_p1_v1_2_recovery.data import HistoricalData
from runs.hf20_r3_full_reselection_36_120_five_later_v1_0.funding import Funded,dividends,fresh_marks
from runs.hf20_r3_full_reselection_36_120_five_later_v1_0.later import LaterData,prepare
from runs.hf20_r3_full_reselection_36_120_five_later_v1_0.view import adapt
E=T/"event_evidence";E.mkdir(exist_ok=True)
class Trace(Funded):
    def __init__(self,d,design):
        super().__init__(d,five,read(SRC/"NEW_FIVE_FREEZE.json")["short_k"],design)
        self.active={};self.records=[];self.stop_rows=[];self.proposals=[];self.portions=[];self.overnight=[]
        self.design=design;self.observed=d
    def save_day(self,ix,t):
        Engine.save_day(self,ix,t)
        for n,b in enumerate(self.books):
            r: dict[str,str|int|float]=dict(account_id=b.account_id,design=self.design,date=self.data.dates[ix],long_names=int((b.quantity>0).sum()),short_names=int((b.quantity<0).sum()))
            for s,k in [("LONG",1),("SHORT",-1)]:
                r[s+"_realized"]=float(sum(b.long_realized if k==1 else b.short_realized))
                r[s+"_unrealized"]=float(sum(D(int(q))*(D(str(self.marks[j]))-b.basis[j]) for j,q in enumerate(b.quantity) if q*k>0))
            self.overnight.append(r)
    def entry_proposal(self,n,j,side,ix,t,pair,strength):
        b=self.books[n];old=int(b.quantity[j]);q=self.data.q[ix,j];mark=float(self.marks[j])
        nav=self.value(n,t)[0];target=nav*min(.10,self.coefficient(n,side)*q) if np.isfinite(q) else np.nan
        accepted=super().entry_proposal(n,j,side,ix,t,pair,strength)
        o=b.pending.get(j)
        self.proposals.append(dict(design=self.design,account_id=b.account_id,ticker=SYMBOLS[j],date=self.data.dates[ix],minute=t,side="LONG" if side>0 else "SHORT",prior_shares=old,mark=mark,nav=nav,q=q,relative6=self.observed.relative[ix,j],atr=self.data.atr[ix,j],quality=self.observed.quality[ix,j],genuine_m=self.data.momentum[ix,1,j],strength=strength,target_USD=target,accepted=accepted,submitted_delta=o.remaining if accepted and o else 0,order=o.key if accepted and o else "",reason="SUBMITTED" if accepted else self.active_reason or ("ZERO_DELTA" if old==0 else "RESIZE_NO_ORDER")))
        return accepted
    def sample(self,n,kind,**kw):
        super().sample(n,kind,**kw)
        if kind!="FILL":return
        j=kw["ticker"];b=self.books[n];o=b.pending[j];ix=self.current_ix;t=kw["effective"];key=n,j
        qty=kw["quantity"];after=int(b.quantity[j]);price=float(kw["external"])
        if key not in self.active:
            assert after==qty and o.kind=="ENTRY"
            ep=self.episodes[n][j];sgn=ep.side
            self.active[key]=dict(design=self.design,account_id=b.account_id,ticker=SYMBOLS[j],side="LONG" if sgn>0 else "SHORT",entry_date=self.data.dates[ix],entry_minute=t,entry_decision=o.decision,origin=o.origin,entry_index=ix,entry_external=price,entry_factor=self.data.factors[ix,j],initial_stop=ep.stop,atr=self.data.atr[ix,j],quality=self.observed.quality[ix,j],q=self.data.q[ix,j],rel6=self.observed.relative[ix,j],strength=next((c.strength for c in self.data.candidates[ix][b.strategy] if c.ticker==j and c.side==sgn),np.nan),starting=(b.realized[j],b.actions[j],b.borrows[j]),commission=0.,spread=0.,impact=0.,turnover=0.,portions=0,entry_order=o.key,entry_notional=0.)
        r=self.active[key];r["portions"]+=1;r["turnover"]+=abs(qty)*float(kw["raw"])
        for k in ("commission","spread","impact"):r[k]+=float(kw[k])
        if o.key==r["entry_order"]:r["entry_notional"]+=abs(qty)*price
        self.portions.append(dict(design=self.design,account_id=b.account_id,ticker=r["ticker"],side=r["side"],entry_minute=r["entry_minute"],minute=t,date=self.data.dates[ix],decision=o.decision,attempt_decision=kw["decision"],volume_available=kw["volume_available"],volume_cap=kw["volume_cap"],kind=o.kind,order=o.key,shares=qty,raw=float(kw["raw"]),external=price,after=after,remaining=o.remaining,commission=float(kw["commission"]),spread=float(kw["spread"]),impact=float(kw["impact"])))
        if not after:self.end(n,j,t,ix,price,o.kind)
    def end(self,n,j,t,ix,price,reason):
        r=self.active.pop((n,j));b=self.books[n];a,act,borrow=r.pop("starting")
        q=int(b.quantity[j]);d=self.data
        r.update(closed=not q,exit_minute=t if not q else None,exit_index=ix if not q else None,exit_date=d.dates[ix] if not q else None,exit_external=price if not q else None,reason=reason,hold_sessions=ix-r["entry_index"],elapsed_hours=(t-r["entry_minute"])/60,price=float(b.realized[j]-a)+(float(D(q)*(D(str(self.marks[j]))-b.basis[j])) if q else 0.),actions=float(b.actions[j]-act),borrow=float(b.borrows[j]-borrow),signed_price_log=(1 if r["side"]=="LONG" else -1)*np.log(price*d.factors[ix,j]/(r["entry_external"]*r["entry_factor"])) if not q else np.nan)
        self.records.append(r)
    def check_stops(self,ix,slot,t):
        capture=self.design!="DEVELOPMENT"
        before=[(n,j,ep.stop,ep.last_check) for n,book in enumerate(self.episodes) for j,ep in book.items() if not ep.pending] if capture else []
        super().check_stops(ix,slot,t)
        for n,j,old,at in before:
            ep=self.episodes[n][j]
            if ep.last_check==at:continue
            assert ep.side*(ep.stop-old)>=0
            self.stop_rows.append(dict(design=self.design,account_id=self.books[n].account_id,ticker=SYMBOLS[j],entry_minute=ep.started,minute=t,slot=slot,prior_stop=old,stop=ep.stop,mark=self.marks[j],watermark=ep.watermark,atr=self.data.atr[ix,j],quality=self.observed.quality[ix,j],m=self.data.momentum[ix,slot,j],neutral=self.observed.neutral[ix,slot,j],trigger=ep.pending,mark_received=self.mark_at[j]))

def trace(d,design):
    assert (OUT/"G0.json").exists()
    e=Trace(d,design); proof={}
    if design=="FRESH":fresh_marks(e,d,next(i for i,s in enumerate(d.dates) if s.startswith("2026")))
    origin="VARIANT" if design=="DEVELOPMENT" else design
    for year in sorted({s[:4] for s in d.dates if design!="FRESH" or s.startswith("2026")}):
        ix=[i for i,s in enumerate(d.dates) if s.startswith(year)]
        if design!="DEVELOPMENT":
            e.actions=dividends(int(year));e.action_cursor=sum(t<=e.last_time for t,_,_,_ in e.actions)
        e.order_digest=hashlib.sha256()
        q=e.run_days(ix);arch=read(SRC/f"{origin}_{year}_YEAR.json")["qa"]
        if design!="DEVELOPMENT":assert q["order_digest"]==arch["order_digest"]
        counts=pd.read_parquet(SRC/f"{origin}_{year}_counts.parquet").set_index("account_id")
        for n,b in enumerate(e.books):
            for k in ("ORDERS","NEW_EPISODES","FILL_PORTIONS","STOP_CHECKS","STOP_LEVEL_UPDATES","CLOSED_EPISODES"):
                raw=float(str(counts.at[b.account_id,k])) if k in counts else 0.;assert e.year_counts[n,year,k]==(0 if pd.isna(raw) else raw),(b.account_id,k)
        proof[year]=q
    for n,j in list(e.active):
        e.end(n,j,int(d.ends[-1])+2,len(d.dates)-1,e.marks[j],"OPEN")
    base=canonical(design).drop(columns="design").set_index(["account_id","date"]).sort_index()
    got=pd.DataFrame(e.days).set_index(["account_id","date"]).sort_index()
    assert base.index.equals(got.index)
    float_differences={}
    for k in base:
        if base[k].equals(got[k]):continue
        assert pd.api.types.is_float_dtype(base[k]) and pd.api.types.is_float_dtype(got[k]),(design,k)
        np.testing.assert_allclose(base[k],got[k],rtol=0,atol=1e-12,equal_nan=True,err_msg=k)
        float_differences[k]=float((base[k]-got[k]).abs().max())
    # Only matching native inventory lifetimes may supply episode-level stats.
    import gzip,pickle
    cp=SRC/"checkpoints"/(origin+".pkl.gz")
    assert sha(cp)==read(SRC/f"{origin}_{d.dates[-1][:4]}_YEAR.json")["checkpoint_sha256"]
    with gzip.GzipFile(filename=cp,mode="rb") as stream:checkpoint=pickle.load(stream)
    other=pickle.loads(checkpoint["state"])
    matched_order_years=0
    for n,b in enumerate(e.books):
        orig_n=next(i for i,ref in enumerate(other["books"]) if ref.account_id==b.account_id)
        extra=checkpoint["extra"]
        for year in proof:
            refcounts={k:v for (i,y,k),v in extra["year_counts"].items() if i==orig_n and y==year}
            observed={k:v for (i,y,k),v in e.year_counts.items() if i==n and y==year}
            assert refcounts==observed,(design,b.account_id,year)
            np.testing.assert_array_equal(e.order_sums[n,year],extra["order_sums"].get((orig_n,year),np.zeros(9)))
            matched_order_years+=1
        saved=next(s for s in other["books"] if s.account_id==b.account_id)
        assert b.durations==saved.durations and b.first_held==saved.first_held and b.serial==saved.serial
        assert np.array_equal(b.quantity,saved.quantity) and b.cash==saved.cash

    records=pd.DataFrame(e.records)
    for b in e.books:
        if b.special:
            match=records[(records.account_id==b.account_id)&(records.ticker=="MRK")&(records.entry_date<"2021-06-03")&(records.exit_date.fillna("9999")>="2021-06-03")]
            assert len(match)==1
            i=match.index[0]
            records.loc[i,"actions"]+=float(b.special_cash_gross)
            for col in ("commission","spread","impact"):
                residual=float(sum(getattr(b,{"commission":"commissions","spread":"spreads","impact":"impacts"}[col])))-records.loc[records.account_id==b.account_id,col].sum()
                records.loc[i,col]+=residual
    records["net"]=records.price+records.actions-records[["commission","spread","impact","borrow"]].sum(axis=1)
    for p,g in records.groupby("account_id"):
        for side,group in g.groupby("side"):
            side=str(side);last=base.loc[p].iloc[-1];assert abs(group.net.sum()-float(D(last[side+"_price"])+D(last[side+"_actions"])-D(last[side+"_cost"])))<1e-6,(p,side)
    for name,df in [("episodes",records),("fills",pd.DataFrame(e.portions)),("proposals",pd.DataFrame(e.proposals)),("marks",pd.DataFrame(e.overnight))]:
        tab(E/f"{design}_{name}.parquet",df)
    if e.stop_rows:tab(E/f"{design}_stops.parquet",pd.DataFrame(e.stop_rows))
    dump(E/f"{design}_parity.json",dict(all_native_order_sums_and_all_event_counts_account_years=matched_order_years,float_roundoff=float_differences,proof=proof,account_days=len(base),all_fields=base.columns.tolist(),episodes=len(records),development_digest="five-book subset, annual per-policy counters and all saved daily fields match" if design=="DEVELOPMENT" else "exact archived yearly order digest"))

def run(design):
    start=time.monotonic()
    if design=="DEVELOPMENT":
        with TemporaryDirectory(prefix="hf20_course_") as tmp:
            d=HistoricalData(Path(tmp));d.prepare();assert sha(d.file)==read(SRC/"DEV_CACHE_RECEIPT.json")["raw"]
            trace(adapt(d),design)
    else:
        d=LaterData("2024-02-01","2026-03-31")
        for y in (2025,2026):d.add_forecast(y)
        prepare(d,[r["native"] for r in five]);adapt(d)
        for stage in ("CONTINUOUS","FRESH"):trace(d,stage)
        close=np.vstack([np.where(d.day(i).valid,d.day(i).closes*d.factors[i],np.nan) for i in range(len(d.dates))])
        np.savez_compressed(E/"later_market.npz",adjclose=close,times=d.times,offsets=d.offsets,dates=np.asarray(d.dates),factors=d.factors)
    dump(E/f"{design}_resource.json",dict(seconds=time.monotonic()-start,peak_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
if __name__=="__main__":run(sys.argv[1])
