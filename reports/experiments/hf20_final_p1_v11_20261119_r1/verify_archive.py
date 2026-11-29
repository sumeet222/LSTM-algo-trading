"""Read the completed development runs and emit independent financial and source checks."""
from pathlib import Path
import hashlib
import json
from datetime import datetime, timezone
import pandas as pd
from lstm_data.trading.track2.hybrid_screen_v02.report import financial_verify
from lstm_data.trading.track2.hybrid_sizing_v01.storage import verify_file
from lstm_data.p2_closure import load_deferred_work

MIXED_EVENT_FACTS = Path('configs/hf1m_p019_verified_event_facts_v1.json')
OUT = Path(__file__).parent
REF = Path('reports/experiments/hf20_hybrid_40x3x2_v02_g0amend_20261113_r3')
CTRL = Path('reports/experiments/hf20_hybrid_36x6_3classical_weight_controls_20261113_r4')
ROSTER = dict(zip(('BN-D04','MICRO-CROSS-60','BN-D05','BN-M05','M06','M04','M05','R07','R03','LULL-M04'),
                  ('W1','W2','F4','F4','F4','F4','F4','W1','W2','F4'),strict=True))


def sha(path: Path) -> str:
    if path.resolve() == MIXED_EVENT_FACTS.resolve():
        raise PermissionError('G0 hold: mixed-year event source')
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def save(name: str, data: dict) -> None:
    with (OUT/name).open('x') as stream:
        json.dump(data,stream,indent=2,allow_nan=False,default=str)


def verify() -> None:
    register = load_deferred_work(Path('configs/track_a_p2_engineering_handoff_v1.json'))
    original = json.loads((REF/'FROZEN_RUN_CONTRACT.json').read_text())
    control = json.loads((CTRL/'FROZEN_BASELINE_CONTRACT.json').read_text())
    prompt = next(Path('.').glob('HF20_Final_Phase_Prompt1*md'))
    rules = prompt.read_text()
    docs = [Path(x['basename']) for x in original['six_actual_roots']]
    docs.extend((Path(original['amendment']['path']),next(Path('.').glob('HF20_Track2_Three_Final*md')),next(Path('.').glob('HF20_Hybrid_36*md')),prompt))
    if str(MIXED_EVENT_FACTS) in control['sources']:
        raise PermissionError('G0 hold before scanning mixed-year dependencies')
    sources = {p:sha(Path(p)) for p in control['sources']}
    for contract in (original,control):
        for p,record in contract['sources'].items():
            assert sources[p]==record['sha256'] and Path(p).stat().st_mtime_ns==record['mtime_ns'],p
    artifacts = {}
    for run in (REF,CTRL):
        handoff = json.loads((run/'HANDOFF_QA.json').read_text())
        for name,expected in handoff['current_artifact_SHA256'].items():
            path = run/name
            assert sha(path)==expected,path
            artifacts[str(path)] = expected
    save('PRE_DEVELOPMENT_CONTRACT.json',dict(protocol='HF20-FINAL-P1-v1.1',timestamp=datetime.now(timezone.utc),roster=ROSTER,
         document_SHA256={str(p):hashlib.sha256(p.read_text().encode()).hexdigest() for p in docs},sources=sources,
         prior_outputs=artifacts,p2_entries=len(register),original_parameters=original['parameters'],
         controlling_sections=rules[rules.index('## 2. Gate G0'):rules.index('## 8. Required output')],new_economics=0))
    a=financial_verify(pd.read_parquet(REF/'DAILY_NAV.parquet'))
    b=verify_file(CTRL/'DAILY_BASELINE_ACCOUNTS.parquet')
    save('ARCHIVED_FINANCIAL_RECONCILIATION.json',dict(original=a,control=b))
    print(a,b,flush=True)


if __name__=='__main__':
    verify()
