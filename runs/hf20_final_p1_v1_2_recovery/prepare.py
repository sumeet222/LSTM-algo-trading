"""One shared historical preparation and the archived-clock B/C parity pilot."""
from pathlib import Path
import gzip
import json
import pickle
import sys
from decimal import Decimal
import numpy as np
import pandas as pd
from lstm_data.trading.track2.hybrid_screen_v02.fixtures import verify
from lstm_data.trading.track2.hybrid_screen_v02.engine import Lane
from lstm_data.trading.track2.hybrid_screen_v02.report import MONEY
from lstm_data.trading.track2.rapid_v1.sources import RawMarket
from lstm_data.trading.track2.final_directional_slate.risk_inputs import RiskInputs
from lstm_data.trading.track2.hybrid_sizing_v01.state import digest
from lstm_data.p2_closure import load_deferred_work
from .common import OUT, REF, CTRL, OLD, save, sha
from .data import HistoricalData
from .engine import PolicyEngine


def reopen(scratch: Path) -> HistoricalData:
    receipt=json.loads((OUT/'CACHE_RECEIPT.json').read_text())
    cache=scratch/'shared.pkl.gz'
    assert sha(cache)==receipt['cache_sha256']
    obj=HistoricalData.__new__(HistoricalData)
    with gzip.GzipFile(filename=cache,mode='rb') as f:
        obj.__dict__.update(pickle.load(f))
    obj.risk=RiskInputs()
    obj.market=RawMarket()
    obj.raw=np.memmap(scratch/'shared_raw_float64.bin',mode='r',dtype=np.float64,shape=(len(obj.times),20,5))
    return obj


def prepare(scratch: Path) -> None:
    assert load_deferred_work(Path('configs/track_a_p2_engineering_handoff_v1.json'))
    for ref in (REF,CTRL):
        for name,expected in json.loads((ref/'HANDOFF_QA.json').read_text())['current_artifact_SHA256'].items():
            assert sha(ref/name)==expected,name
    for name,meta in json.loads((OLD/'HANDOFF_QA.json').read_text())['new_files'].items():
        assert sha(OLD/name)==meta['sha256'],name
    scratch.mkdir(exist_ok=False)
    data=HistoricalData(scratch)
    preparation=data.prepare()
    assert min(data.dates)=='2021-01-04' and max(data.dates)=='2024-12-31'
    cache=scratch/'shared.pkl.gz'
    with gzip.GzipFile(filename=cache,mode='wb',compresslevel=1) as f:
        pickle.dump({k:v for k,v in vars(data).items() if k not in ('raw','file','market','risk','cache')},f)
    size=sum(p.stat().st_size for p in scratch.iterdir())
    assert size<=350000000
    save('CACHE_RECEIPT.json',dict(cache_sha256=sha(cache),raw_sha256=sha(data.file),scratch_bytes=size,preparation=preparation))
    check_pilot(data)


def check_pilot(data: HistoricalData) -> None:
    fixtures=verify(data)
    lanes=[Lane(s,c,m) for s in ('BN-M02','R07') for c in ('F4','W1','W2') for m in ('B','C')]
    engine=PolicyEngine(data,lanes,['BASE']*len(lanes),1.80)
    engine.run_days(list(range(10)))
    payload=engine.state_bytes()
    import hashlib
    engine.restore(payload,hashlib.sha256(payload).hexdigest())
    assert digest(payload)==digest(engine.state_bytes())
    qa=engine.run_days(list(range(10,20)))
    original=json.loads((REF/'RESOURCE_AND_INTEGRITY.json').read_text())['pilot_uninterrupted']
    assert qa['order_digest']==original['order_digest'] and qa['orders']==original['orders']
    a=pd.DataFrame(engine.days).set_index(['account_id','date']).sort_index()
    b=pd.read_parquet(REF/'DAILY_NAV.parquet',filters=[('account_id','in',[x.account_id for x in engine.books]),('date','<=',data.dates[19])]).set_index(['account_id','date']).sort_index()
    assert a.index.equals(b.index)
    for key in MONEY:
        assert list(map(Decimal,a[key]))==list(map(Decimal,b[key])),key
    save('SOURCE_AND_RECOVERY_QA.json',dict(status='G0_SOURCE_AND_FINANCE_PASS_WITH_2025_INCIDENT_DISCLOSED',archived_order_digest=original['order_digest'],restored_order_digest=qa['order_digest'],orders=qa['orders'],matched_account_days=len(a),exact_financial_fields=list(MONEY),source_fixtures=fixtures,failed_receipt=str(OLD/'FINAL_FIVE_FREEZE_BLOCKED.json'),failed_receipt_hash=sha(OLD/'FINAL_FIVE_FREEZE_BLOCKED.json'),prior_source_and_finance=str(OLD/'ARCHIVED_FINANCIAL_RECONCILIATION.json')))


if __name__=='__main__':
    scratch=Path(sys.argv[1])
    if len(sys.argv)==3 and sys.argv[2]=='pilot':
        check_pilot(reopen(scratch))
    else:
        prepare(scratch)
