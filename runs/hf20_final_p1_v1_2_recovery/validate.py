"""Validate finalized economic results without initiating any account simulation."""
from pathlib import Path
from decimal import Decimal
import json
import pandas as pd
from lstm_data.trading.track2.hybrid_screen_v02.report import MONEY
from .common import REF, CTRL, OLD, OUT, ROSTER, ARMS, sha, save


def validate() -> None:
    freeze=json.loads((OUT/'FINAL_FIVE_FREEZE.json').read_text())
    picks=[r['id'] for r in freeze['five']]
    assert len(set(picks))==len(picks)==5
    accounts=pd.read_csv(OUT/'NEW_VARIANT_ACCOUNT_SCORES.csv')
    audited=pd.read_csv(OUT/'VARIANT_PROMOTION_AUDIT.csv')
    assert len(audited)==140 and len(audited[audited.selected_finalist])==5
    assert set(audited[audited.selected_finalist].algorithm_id)==set(picks)
    assert not accounts.duplicated(['algorithm_id','method','arm']).any()
    assert all(len(g)==20 for _,g in accounts.groupby('arm'))
    rows=0
    for sid in ('BN-D05','LULL-M04'):
        for m in ('B','C'):
            aid=f'{sid}_{ROSTER[sid]}-{m}'
            a=pd.read_parquet(REF/'DAILY_NAV.parquet',filters=[('account_id','==',aid)]).sort_values('date')
            b=pd.read_parquet(OUT/'DAILY_NAV.parquet',filters=[('account_id','==',aid+'_L1')]).sort_values('date')
            assert a.date.tolist()==b.date.tolist() and len(a)==1005
            for k in MONEY:
                assert list(map(Decimal,a[k]))==list(map(Decimal,b[k])),(aid,k)
            rows+=len(a)
    sealed=json.loads((OUT/'PRE_DEVELOPMENT_CONTRACT.json').read_text())['code_sha256']
    funded_engine=OUT/'engine.py' if sha(OUT/'engine.py')==sealed['engine.py'] else OUT/'engine.py.funded'
    for name,expected in sealed.items():
        p=funded_engine if name=='engine.py' else OUT/name
        assert sha(p)==expected,p
    assert funded_engine.read_bytes().replace(b'self.history',b'self.historical_inputs')==(OUT/'engine.py').read_bytes() or funded_engine==OUT/'engine.py'
    for run in (REF,CTRL):
        receipt=json.loads((run/'HANDOFF_QA.json').read_text())
        for name,expected in receipt['current_artifact_SHA256'].items():
            assert sha(run/name)==expected,(run,name)
    prior=json.loads((OLD/'HANDOFF_QA.json').read_text())
    for name,meta in prior['new_files'].items():
        assert sha(OLD/name)==meta['sha256'],name
    # No need to reopen historical or mixed-year data to establish source stat parity.
    sources=json.loads((CTRL/'FROZEN_BASELINE_CONTRACT.json').read_text())['sources']
    for name,meta in sources.items():
        st=Path(name).stat()
        assert st.st_mtime_ns==meta['mtime_ns'] and st.st_size==meta['bytes'],name
    save('POST_RUN_CHECKS.json',dict(status='PASS',exact_same_rule_L1_account_days=rows,same_rule_fields=list(MONEY),
         complete_accounts=len(accounts),source_size_mtime_count=len(sources),verified_final_artifact_sets=[str(REF),str(CTRL),str(OLD)],
         variant_lock_code_sha256=sealed,funded_engine_sha256=sha(funded_engine),public_engine_sha256=sha(OUT/'engine.py'),
         post_lock_source_change='Only the two references to the adapter data attribute were renamed to avoid an inherited unrelated type annotation; funded file preserved exactly and byte substitution checked.'))


if __name__=='__main__':
    validate()
