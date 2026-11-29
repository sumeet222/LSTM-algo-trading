"""Compare original admission logic on full, truncated and future-poisoned source views."""
import copy
import numpy as np
import pandas as pd
from .native import later_data
from .funded import adapted
from .trace import Trace
from .contract import OUT,save


def pending(d,ix,mode):
    at=int(d.opens[ix])+65
    k=int(np.searchsorted(d.times,at-3,side="right"))
    view=copy.copy(d)
    if mode=="prefix":
        view.raw=d.raw[:k]
        view.candidates=d.candidates[:ix+1]
        view.context={t:v for t,v in d.context.items() if v[0]<=at}
    elif mode=="poison":
        view.raw=d.raw.copy()
        view.raw[k:]=1e12
        view.factors=d.factors.copy();view.factors[ix+1:]*=1000
        view.context={t:(v if v[0]<=at else (v[0],np.full(20,1e8),np.full(20,1e8),v[3])) for t,v in d.context.items()}
        view.candidates=d.candidates[:ix+1]+[{} for _ in d.dates[ix+1:]]
    for name in ("atr","q","relative","momentum","rank"):
        arr=getattr(d,name)
        alt=arr[:ix+1].copy() if mode=="prefix" else arr.copy()
        if mode=="poison":alt[ix+1:]=1e12
        if arr.ndim==3 and mode!="full":alt[ix,2:]=np.nan if mode=="prefix" else 1e12
        setattr(view,name,alt)
    e=Trace(view,"QA","EMPTY_BOOK_FIXTURE")
    e.current_ix=ix
    day=d.day(ix)
    for minute in range(int(d.opens[ix]),at-2):
        local=minute-int(d.opens[ix])
        flat=d.offsets[ix]+local
        e.mark(view.raw[flat,:,1],day.valid[local],minute+3,view.raw[flat,:,2])
    e.review(ix,at)
    return [(b.account_id,j,o.kind,o.remaining,o.origin,o.decision,o.earliest,o.volume_available,o.volume_cap,repr(e.order_seed[o.key]))
        for b in e.books for j,o in b.pending.items()]


def run():
    d=later_data();checks=[]
    for arm in ("R2","R3"):
        v=adapted(d,arm)
        fills=pd.read_parquet(OUT/f"fills_{arm}_CONTINUOUS.parquet")
        for year in ("2025","2026"):
            date=fills[(fills.kind=="ENTRY")&fills.date.str.startswith(year)].date.min()
            ix=d.dates.index(date)
            expected=pending(v,ix,"full")
            assert expected and expected==pending(v,ix,"prefix")==pending(v,ix,"poison")
            checks.append(dict(treatment=arm,date=date,matching_submitted_orders=len(expected)))
    save(OUT/"FIRST_ADMISSION_PREFIX_QA.json",dict(fixtures=checks,actual_fills_in_fixture=0,scope="first admissible orders, whole shares, seeds and volume capacity; separately from full funded paths"))


if __name__=="__main__":
    run()
