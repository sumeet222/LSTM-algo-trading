"""Bounded BASE replay. Compare at archived grain before admitting new trace fields."""
from pathlib import Path
from tempfile import TemporaryDirectory
import time
import pandas as pd
import numpy as np
from lstm_data.trading.track2.hybrid_screen_v02.data import Data
from lstm_data.trading.track2.hybrid_screen_v02.engine import Engine, Lane
from lstm_data.trading.track2.hybrid_screen_v02.fixtures import verify
from lstm_data.trading.track2.hybrid_screen_v02.report import MONEY
from .verify_archive import OUT, REF, ROSTER, save
import json


def replay() -> None:
    if (OUT/'FINAL_FIVE_FREEZE_BLOCKED.json').exists():
        raise PermissionError('Closed run: source boundary failed')
    started=time.perf_counter()
    archive=json.loads((REF/'RESOURCE_AND_INTEGRITY.json').read_text())
    with TemporaryDirectory(prefix='hf20p1-') as scratch:
        data=Data(Path(scratch))
        prep=data.prepare()
        fixtures=verify(data)
        engine=Engine(data,[Lane(s,c,'B') for s,c in ROSTER.items()])
        receipt=engine.run_days(list(range(1005)))
        actual=pd.DataFrame(engine.days).set_index(['date','account_id']).sort_index()
        stored=pd.read_parquet(REF/'DAILY_NAV.parquet',filters=[('account_id','in',[b.account_id for b in engine.books])]).set_index(['date','account_id']).sort_index()
        assert actual.index.equals(stored.index)
        differences={k:int(np.count_nonzero(actual[k].to_numpy()!=stored[k].to_numpy())) for k in MONEY}
        save('EPISODE_TRACE_PARITY.json',dict(source_preparation=prep,fixtures=fixtures,elapsed_seconds=time.perf_counter()-started,
             replay=receipt,archive_digests={k:v['order_digest'] for k,v in archive.items() if isinstance(v,dict) and 'order_digest' in v},
             rows=len(actual),exact_money_discrepancies=differences,
             status='SHORT_TRACE_HOLD',reason='No archived full-period order digest for the ten B accounts or complete order stream for its reconstruction.'))
        print(receipt,differences,flush=True)


if __name__=='__main__':
    raise SystemExit('G0 HOLD: archived invocation disabled after mixed-year source access.')
