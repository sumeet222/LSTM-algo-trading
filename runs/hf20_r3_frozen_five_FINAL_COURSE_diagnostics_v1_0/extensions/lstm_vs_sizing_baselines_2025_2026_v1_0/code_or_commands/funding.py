"""Independent funded sizing arms using the frozen engine and ordinary event observer."""
import copy,hashlib,json,time
from decimal import Decimal
from authority import *
from runs.hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0.code.events import Trace,LaterData,prepare,adapt,fresh_marks,dividends,Funded
from runs.hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0.code.standard import SECTOR
def native_digest(data):
    h=hashlib.sha256()
    for i,day in enumerate(data.dates):
        for config in five:
            native=config["native"]
            h.update(str((day,native,data.cadence[i].tolist(),[(c.ticker,c.side,c.strength,c.pair) for c in data.candidates[i][native]])).encode())
    for arr in [data.atr,data.relative,data.neutral,data.momentum,data.rank]:h.update(arr.tobytes())
    return h.hexdigest()

class Observer(Trace):
    def check_stops(self,ix,slot,t):
        Funded.check_stops(self,ix,slot,t)

def run_arm(data,risk,design,arm):
    d=copy.copy(data)
    d.q=risk[arm].to_numpy(float).reshape(-1,20).copy()
    assert (np.isfinite(d.q)<=np.isfinite(data.q)).all()
    active=Observer(d,design)
    for i,b in enumerate(active.books):
        assert b.account_id==IDS[i] and b.cash==Decimal(100000) and not b.quantity.any()
        assert active.coefficient(i,1)==five[i]["long_size"] and active.coefficient(i,-1)==five[i]["short_size"]
        b.arm+="_"+arm
    if design=="FRESH":fresh_marks(active,d,next(i for i,s in enumerate(d.dates) if s.startswith("2026")))
    stats=[];counts=[];coverage=[];stocks=[]
    for year in ([2025,2026] if design=="CONTINUOUS" else [2026]):
        ix=[i for i,day in enumerate(d.dates) if day.startswith(str(year))]
        active.actions=dividends(year);active.action_cursor=sum(t<=active.last_time for t,_,_,_ in active.actions)
        active.order_digest=hashlib.sha256()
        evidence=active.run_days(ix);stats.append(dict(year=year,**evidence))
        for n,b in enumerate(active.books):
            key=dict(account_id=b.account_id,year=year)
            counts.append(dict(**key,**{k:v for (i,y,k),v in active.year_counts.items() if i==n and str(y)==str(year)},pending=len(b.pending)))
            for side in (-1,1):
                coverage.append(dict(**key,side=side,**{k:v for (y,i,s,k),v in active.coverage.items() if i==n and str(y)==str(year) and s==side}))
            for j,s in enumerate(SYMBOLS):
                arr=active.stock_year[n,str(year),j]
                stocks.append(dict(**key,ticker=s,sector=SECTOR[s],net=arr[0]+arr[1]-arr[2:].sum(),end_shares=int(b.quantity[j]),end_mark=active.marks[j]))
    for n,j in list(active.active):active.end(n,j,int(d.ends[-1])+2,len(d.dates)-1,active.marks[j],"OPEN")
    ep=pd.DataFrame(active.records);ep["net"]=ep.price+ep.actions-ep[["commission","spread","impact","borrow"]].sum(axis=1)
    sources=dict(daily=pd.DataFrame(active.days),episodes=ep,fills=pd.DataFrame(active.portions),proposals=pd.DataFrame(active.proposals),counts=pd.DataFrame(counts),coverage=pd.DataFrame(coverage),stock=pd.DataFrame(stocks))
    for name,df in sources.items():
        df["sizing"]=arm;df["design"]=design
        df["policy"]=df.account_id.str.removesuffix("_"+arm)
        assert set(df.policy)<=set(IDS)
        df["book_id"]=df.account_id+"__"+design
        tab(E/f"{arm}_{design}_{name}.parquet",df)
    dump(E/f"{arm}_{design}_receipt.json",dict(design=design,sizing=arm,years=stats,artifacts={name:sha(E/f"{arm}_{design}_{name}.parquet") for name in sources}))

def run():
    start=time.monotonic();risk=pd.read_parquet(E/"risk_tape.parquet")
    d=LaterData("2024-02-01","2026-03-31")
    for y in (2025,2026):d.add_forecast(y)
    prepare(d,[r["native"] for r in five]);adapt(d)
    assert len(d.dates)==311 and risk.ticker.tolist()==list(SYMBOLS)*311
    assert risk.date.drop_duplicates().tolist()==d.dates
    np.testing.assert_array_equal(data_q:=risk.S2C_RISK.to_numpy(float).reshape(-1,20),d.q)
    native=native_digest(d)
    ready=[]
    common=np.isfinite(data_q);four=risk.FOUR_WAY_COMMON_SUPPORT.to_numpy(bool).reshape(-1,20)
    for i,date in enumerate(d.dates):
        for p in five:
            scheduled=bool(d.cadence[i,("F4","W1","W2").index(p["cadence"])])
            for c in d.candidates[i][p["native"]]:
                if scheduled:ready.append(dict(date=date,policy=p["account_id"],ticker=SYMBOLS[c.ticker],side=c.side,strength=c.strength,common=common[i,c.ticker],four_way=four[i,c.ticker]))
    tab(E/"native_candidate_cohort.parquet",pd.DataFrame(ready))
    for arm in ARMS:
        for design in ("CONTINUOUS","FRESH"):
            receipt=E/f"{arm}_{design}_receipt.json"
            if receipt.exists():
                for name,digest in read(receipt)["artifacts"].items():assert sha(E/f"{arm}_{design}_{name}.parquet")==digest
                continue
            run_arm(d,risk,design,arm)
            assert native_digest(d)==native
            np.testing.assert_array_equal(d.q,data_q)
            print("Completed",arm,design,flush=True)
    dump(E/"G1.json",dict(new_books=30,saved_comparators=10,native_and_non_sizing_inputs_sha256=native,elapsed_seconds=time.monotonic()-start,candidate_rows=len(ready)))
if __name__=="__main__":run()
