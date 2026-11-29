"""Enumerate static lawful candidate checks independently of portfolio state."""
import numpy as np
import pandas as pd
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from lstm_data.trading.track2.hybrid_screen_v02.rules import continuous_candidates
from .forensics import panel
from .contract import OUT,ARMS,POLICIES


def run():
    d=panel("daily").merge(panel("hourly").query("slot==1"),on=["date","ticker"])
    d=d.merge(panel("risk").query("slot==1"),on=["date","ticker"])
    selection=panel("selection");selection=selection[selection.scheduled]
    native=panel("native")
    groups={k:g for k,g in native.groupby(["date","native"])}
    sels={k:g for k,g in selection.groupby("date")}
    rows=[];summary=[]
    for date,g in d.groupby("date",sort=False):
        if date not in sels:continue
        for review in sels[date].itertuples():
            p=next(p for p in POLICIES if p["id"]==review.native)
            orig=groups.get((date,p["id"]))
            for arm in ARMS:
                repaired=arm in ["R2","R3"];k=arm[-1] if repaired else "0"
                if repaired and p["id"]=="BN-D04":
                    intents,rankable,base=continuous_candidates(g.score_r2.to_numpy(),SYMBOLS)
                else:
                    rankable,base=review.rankable,review.native_candidates
                    intents=[] if orig is None else [(SYMBOLS.index(r.ticker),r.side,r.strength) for r in orig.itertuples()]
                summary.append(dict(date=date,policy=p["account_id"],treatment=arm,rankable=rankable,native_counter=base,signed_candidates=len(intents),
                    atr=g["atr_r"+k].count(),hour6=g.r6.count(),hour24=g.r24.count(),q=g.q.count(),rank=g["rank"].count(),reviewed=20))
                for j,side,strength in intents:
                    r=g.iloc[j];atr=r["atr_r"+k];m=r["m"+k]
                    conf=p["long_rel6"] if side==1 else p["short_rel6"]
                    passed=not conf or np.isfinite(r.rel6) and side*r.rel6>0
                    rows.append(dict(date=date,minute=r.review,ticker=r.ticker,side=side,policy=p["account_id"],treatment=arm,
                        strength=strength,q=r.q,rel6=r.rel6,required_rel6=conf,confirm_pass=passed,
                        atr=atr,m=m,hour6=np.isfinite(r.r6),hour24=np.isfinite(r.r24),protection=np.isfinite(atr) and atr>0 and np.isfinite(m),
                        atr_quality=r["atr"+k+"_quality"] if repaired else "EXACT_ORIGINAL" if np.isfinite(atr) else "MISSING_UNSAFE",
                        channel_quality="OBSERVED_DAY_PROXY" if repaired and p["id"]=="BN-D04" and not np.isfinite(r.score_r0) else "NATIVE",
                        neutral=arm=="R3" and bool(r.neutral_missing),legal_features=bool(np.isfinite([r.q,atr,m]).all() and passed)))
    pd.DataFrame(rows).to_parquet(OUT/"CANDIDATE_SOURCE_GATES.parquet",index=False,compression="zstd")
    pd.DataFrame(summary).to_parquet(OUT/"SCHEDULED_REVIEWS.parquet",index=False,compression="zstd")


if __name__=="__main__":
    run()
