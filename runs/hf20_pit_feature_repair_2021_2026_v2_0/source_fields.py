"""Per-stock native feature provenance and counterfactual prefix checks at selection."""
from dataclasses import replace
import numpy as np
import pandas as pd
from lstm_data.trading.track2.high_exposure_v1.policy import residual60
from lstm_data.trading.track2.hybrid_screen_v02.common import CACHE
from lstm_data.trading.track2.rapid_v1.shared_features import FeatureCache,FeatureBuilder
from lstm_data.trading.track2.rapid_v1.strategies import evaluate
from lstm_data.trading.track2.rapid_v1.sources import RawMarket
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from runs.hf20_final_p2_frozen_five_v1_0.market import Market
from .contract import OUT,save
from .forensics import panel


def run():
    native=panel("native"); recorded={k:g for k,g in native.groupby(["date","native"])}
    rows=[]; prefixes=[]
    cache=FeatureCache(CACHE)
    for market in [RawMarket(), Market("2024-02-01","2026-03-31")]:
        later=isinstance(market,Market);builder=FeatureBuilder(market.clock)
        open_hist=[];close_hist=[]
        for day in market.days():
            date=day.date
            use=date>="2025" if later else date>="2021"
            if later:
                builder.begin(day);refs,pairs=builder.references()
                frames=[builder.frame(day,k,refs,pairs) for k in range(2)]
            elif use:
                frames=[v for v in cache.frames(date) if v.slot==1]
            if use:
                f=replace(frames[-1],decision=int(day.starts[0])+65,weekly_scan=True)
                v=f.values
                data: dict=dict(date=date,ticker=SYMBOLS,asof=f.decision,source_end=f.latest_observation_end,prior_available=f.prior_available,
                    price=np.isfinite(v["raw_price"]),v20=np.isfinite(v["v20"])&(v["v20"]>0),opening_range=np.isfinite(v["or_high"])&np.isfinite(v["or_low"]),
                    gap_z=np.isfinite(v["gap_z"]),first_hour_z=np.isfinite(v["first_hour_z"]),cumulative_volume_ratio=np.isfinite(v["cumulative_volume_ratio"]),
                    micro_source=np.isfinite(residual60(day.opens,day.closes,day.valid,60)),bn05_prior_open=np.all(open_hist[-10:],axis=0),
                    bn05_previous_close=np.all(close_hist[-11:],axis=0))
                for sid in ["M04","M05"]:
                    a=evaluate(sid,f)
                    data[sid+"_reason"]=a.reasons
                    old=recorded.get((date,sid))
                    orig=[] if old is None else list(zip(old.ticker,old.side))
                    assert [(SYMBOLS[j],s) for e in a.intents for j,s in zip(e.tickers,e.signs)]==orig
                rows.append(pd.DataFrame(data))
                if later and date in ["2025-01-02","2025-12-31","2026-01-02","2026-03-31"]:
                    cutoff=f.decision
                    unpublished=day.starts+3>cutoff
                    for replacement in (np.nan,1e12):
                        arrays={k:np.where(unpublished[:,None],replacement,getattr(day,k)) for k in ["opens","highs","lows","closes","volumes"]}
                        alt=replace(day,**arrays,valid=np.where(unpublished[:,None],np.isfinite(replacement),day.valid))
                        test=replace(builder.frame(alt,1,refs,pairs),decision=cutoff,weekly_scan=True)
                        for k in v:np.testing.assert_equal(v[k],test.values[k])
                        for sid in ["M04","M05"]:assert evaluate(sid,f)==evaluate(sid,test)
                        np.testing.assert_equal(residual60(day.opens,day.closes,day.valid,60),residual60(alt.opens,alt.closes,alt.valid,60))
                    prefixes.append(date)
            open_hist.append(day.valid[0].copy());close_hist.append(day.valid[-1].copy())
            if later:builder.finish(day,frames)
    df=pd.concat(rows,ignore_index=True)
    assert len(df)==26320
    df.to_parquet(OUT/"NATIVE_SOURCE_FIELDS.parquet",index=False,compression="zstd")
    save(OUT/"NATIVE_PREFIX_QA.json",dict(dates=prefixes,rows=len(df),native_decision_parity=True,completed_bar_end_plus_2=True))


if __name__=="__main__":
    run()
