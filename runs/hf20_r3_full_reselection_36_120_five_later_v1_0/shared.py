"""Prepare and reuse one development-only native/source timeline."""
from pathlib import Path
from datetime import datetime, timezone
import gzip
import hashlib
import json
import pickle
import tempfile
import numpy as np
from runs.hf20_final_p1_v1_2_recovery.data import HistoricalData
from lstm_data.trading.track2.rapid_v1.sources import RawMarket
from lstm_data.trading.track2.final_directional_slate.risk_inputs import RiskInputs

OUT = Path(__file__).resolve().parent
PIT = OUT.parent / "hf20_pit_feature_repair_2021_2026_v2_0"
SCRATCH = Path(tempfile.gettempdir()) / "hf20_r3_36_120_v1_0"
def now():
    return datetime.now(timezone.utc).isoformat()
def sha(p):
    with Path(p).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()
def read(p):
    return json.loads(Path(p).read_text())
def save(name, obj):
    path=OUT/name
    with path.open("x") as f:
        json.dump(obj,f,indent=2,allow_nan=False,default=str)
        f.write("\n")
def cache():
    SCRATCH.mkdir(exist_ok=False)
    data=HistoricalData(SCRATCH)
    report=data.prepare()
    assert len(data.dates)==1005 and data.dates[-1]=="2024-12-31"
    path=SCRATCH/"shared.pkl.gz"
    with gzip.open(path,"wb",compresslevel=1) as f:
        pickle.dump({k:v for k,v in vars(data).items() if k not in ("raw","file","market","risk","cache")},f)
    size=sum(p.stat().st_size for p in SCRATCH.iterdir())
    assert size<=350000000
    save("DEV_CACHE_RECEIPT.json",dict(preparation=report,cache=sha(path),raw=sha(data.file),bytes=size))
def reopen():
    check=read(OUT/"DEV_CACHE_RECEIPT.json")
    path=SCRATCH/"shared.pkl.gz"
    raw=SCRATCH/"shared_raw_float64.bin"
    assert sha(path)==check["cache"] and sha(raw)==check["raw"]
    data=HistoricalData.__new__(HistoricalData)
    with gzip.open(path,"rb") as f:
        data.__dict__.update(pickle.load(f))
    data.risk=RiskInputs()
    data.market=RawMarket()
    data.raw=np.memmap(raw,mode="r",dtype=np.float64,shape=(len(data.times),20,5))
    return data
if __name__=="__main__":
    cache()
