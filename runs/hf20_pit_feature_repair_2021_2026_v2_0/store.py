"""Read the sealed indicator partitions at a legal review clock."""
import pandas as pd
from .contract import STORE, OUT, sha, read, ARMS


def partition(kind: str, year: int, verify: bool=True) -> pd.DataFrame:
    path=STORE/f"{kind}_{year}.parquet"
    if verify:
        manifest=read(OUT/"FEATURE_STORE_MANIFEST.json")
        if sha(path)!=manifest["files"][path.name]["sha256"]:
            raise ValueError(f"Changed store partition {path.name}")
    return pd.read_parquet(path)


def snapshot(year: int, minute: int, treatment: str) -> pd.DataFrame:
    """Return the scheduled decision cross-section. UTC minutes since Unix epoch."""
    if treatment not in ARMS:
        raise ValueError(treatment)
    h=partition("hourly",year)
    h=h[h.decision==minute]
    if h.empty:
        raise ValueError("No scheduled review")
    daily=partition("daily",year)
    risk=partition("risk",year)
    out=h.merge(daily,on=["date","ticker"],validate="many_to_one").merge(risk,on=["date","ticker","slot"],validate="one_to_one")
    assert (out.prior_available<=minute).all() and (out.latest_hour_received<=minute).all() and (out.calibration_at<minute).all()
    key={"R0":"0","R1":"0","R2":"2","R3":"3"}[treatment]
    out["atr"]=out["atr_r"+key] if key!="0" else out.original_atr
    out["exit_m"]=out["m"+key] if key!="0" else out.original_m
    out["channel"]=out.score_r0 if key=="0" else out.score_r2
    return out[["date","ticker","decision","slot","atr","exit_m","channel","q","rank","rel6","endpoint","calibration_at"]]
