"""Capture immutable native review snapshots and verify original feature parity."""
from pathlib import Path
from tempfile import TemporaryDirectory
from decimal import Decimal
import sys
import numpy as np
import pandas as pd
from runs.hf20_final_p1_v1_2_recovery.data import HistoricalData
from runs.hf20_final_p2_frozen_five_v1_0.market import LaterData, prepare
from runs.hf20_final_p2_frozen_five_v1_0.report import MONEY
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from lstm_data.trading.track2.hybrid_screen_v02.rules import continuous_candidates
from .contract import OUT, STORE, P1, save, POLICIES
from .trace import Trace, export_trace


def later_data():
    d=LaterData("2024-02-01","2026-03-31")
    d.add_forecast(2025)
    d.add_forecast(2026)
    prepare(d)
    return d


def archive(d):
    for year in sorted({s[:4] for s in d.dates}):
        daily=pd.read_parquet(STORE/f"daily_{year}.parquet")
        hourly=pd.read_parquet(STORE/f"hourly_{year}.parquet")
        ix=[i for i,s in enumerate(d.dates) if s.startswith(year)]
        assert daily.ticker.tolist()==list(SYMBOLS)*len(ix)
        assert np.allclose(d.atr[ix].ravel(),daily.atr_r0,equal_nan=True,rtol=1e-12,atol=1e-12)
        rows=[];snap=[];counts=[]
        for i in ix:
            date=d.dates[i]
            for p in POLICIES:
                sid=p["id"]
                proposals=d.candidates[i][sid]
                if sid=="BN-D04":
                    rank=daily.loc[daily.date==date,"score_r0"].to_numpy()
                    expected,rankable,native=continuous_candidates(rank,SYMBOLS)
                    assert [(a,b) for a,b,_ in expected]==[(c.ticker,c.side) for c in proposals],date
                for order,c in enumerate(proposals):
                    rows.append((date,sid,order,SYMBOLS[c.ticker],c.side,c.strength))
                counts.append((date,sid,bool(d.cadence[i,("F4","W1","W2").index(p["cadence"])]),*d.counts[i][sid]))
            for slot in range(1+(d.ends[i]-d.opens[i]-6)//60):
                source=hourly.loc[(hourly.date==date)&(hourly.slot==slot)]
                assert np.allclose(d.momentum[i,slot],source.m0,equal_nan=True,rtol=1e-11,atol=1e-11),date
                t=int(d.opens[i]+60*slot)
                q,rank=d.forecasts(t,t+5)
                snap.append(pd.DataFrame(dict(date=date,slot=slot,ticker=SYMBOLS,q=q,rank=rank,rel6=d.relative[i] if slot==1 else np.nan,
                    original_m=d.momentum[i,slot],original_atr=d.atr[i],endpoint=d.cover_end[i,slot])))
        for key,df in [("native",pd.DataFrame(rows,columns=["date","native","priority","ticker","side","strength"])),
                       ("selection",pd.DataFrame(counts,columns=["date","native","scheduled","rankable","native_candidates","passed"])),("risk",pd.concat(snap))]:
            df.to_parquet(STORE/f"{key}_{year}.parquet",index=False,compression="zstd")


def development():
    with TemporaryDirectory() as folder:
        d=HistoricalData(Path(folder))
        stats=d.prepare()
        archive(d)
        e=Trace(d,"R0","DEVELOPMENT")
        qa=e.run_days(list(range(len(d.dates))))
        replay=pd.DataFrame(e.days).set_index(["account_id","date"]).sort_index()
        for folder_path,ids in [(P1,[p["account_id"] for p in POLICIES if p["id"]!="M04"]),
                              (Path("reports/experiments/hf20_hybrid_40x3x2_v02_g0amend_20261113_r3"),["M04_F4-B"])]:
            orig=pd.read_parquet(folder_path/"DAILY_NAV.parquet",filters=[("account_id","in",ids)]).set_index(["account_id","date"]).sort_index()
            for k in ["nav",*MONEY]:
                assert replay.loc[orig.index,k].map(Decimal).equals(orig[k].map(Decimal)),k
        export_trace(e,OUT,"dev")
        save(OUT/"DEVELOPMENT_PARITY.json",dict(sessions=len(d.dates),days=len(replay),preparation=stats,trace=qa))


if __name__=="__main__":
    if sys.argv[1]=="dev":
        development()
    elif sys.argv[1]=="later":
        archive(later_data())
