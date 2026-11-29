"""Assign each genuine first fill its sealed decision-time ATR provenance."""
from collections import Counter
import gzip
import pickle
import pandas as pd
from .shared import OUT,read,sha
from runs.hf20_pit_feature_repair_2021_2026_v2_0.store import partition
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS

def enrich(stage,cov):
    dev=stage in ("SCREEN","VARIANT")
    years=range(2021,2025) if dev else (2025,2026)
    feature=pd.concat([partition("daily",y)[["date","ticker","atr3_quality"]] for y in years],ignore_index=True)
    dates=sorted(feature.date.unique());feature=feature.set_index(["date","ticker"])
    cp=OUT/"checkpoints"/(stage+".pkl.gz")
    y=2024 if dev else 2026
    assert sha(cp)==read(OUT/f"{stage}_{y}_YEAR.json")["checkpoint_sha256"]
    with gzip.GzipFile(filename=cp,mode="rb") as f:archive=pickle.load(f)
    state=pickle.loads(archive["state"])
    counts=Counter()
    for b in state["books"]:
        entries=[(r["entry_session"],r["ticker"],1 if r["side"]=="LONG" else -1) for r in b.durations]
        entries.extend((d,j,1 if b.quantity[j]>0 else -1) for j,d in b.first_held.items())
        for ix,j,side in entries:
            day=dates[ix]
            counts[b.account_id,int(day[:4]),side,feature.at[(day,SYMBOLS[j]),"atr3_quality"]]+=1
    cols=[]
    for kind in ("EXACT_ORIGINAL","EXACT_RECOVERED_ASOF","OBSERVED_DAY_PROXY","STAT_ATR_PROXY","MISSING_UNSAFE"):
        col="fills_"+kind
        cov[col]=[counts[r.account_id,r.year,r.side,kind] for r in cov.itertuples()]
        cov[col+"_per_opened_episode"]=cov[col]/cov.opened.replace(0,float("nan"))
        cols.append(col)
    assert (cov[cols].sum(axis=1)==cov.opened).all()
    assert not cov.fills_MISSING_UNSAFE.any()
    return cov
