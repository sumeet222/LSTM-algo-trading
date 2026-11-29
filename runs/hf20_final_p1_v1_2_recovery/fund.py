"""Freeze the bounded design, then execute the 120 independent books on one event stream."""
from pathlib import Path
import json
import sys
import time
from lstm_data.trading.track2.hybrid_screen_v02.cli import save_ending
from lstm_data.trading.track2.hybrid_screen_v02.engine import Lane
from .common import OUT, REF, CTRL, OLD, ROSTER, ARMS, save, sha, now
from .prepare import reopen
from .engine import PolicyEngine

FAMILIES={'BN-D04':'channel','R03':'channel','R07':'channel','MICRO-CROSS-60':'residual continuation','M06':'residual continuation','BN-D05':'overnight divergence','BN-M05':'volume relative trend','M04':'confirmed gap','M05':'opening range','LULL-M04':'gap reversal'}
RANK=['positive net','non-LOW_EVIDENCE','smaller max(top ticker share of positive ticker P&L,top year share of positive year P&L)','smaller sum of those shares','higher Sharpe','smaller drawdown','smaller ES95','more profitable years','more episodes on weaker side','less turnover per gross dollar-year','less cost per gross dollar-year','fewer changed mechanisms','native ID ascending']


def fund(scratch: Path) -> None:
    started=time.perf_counter()
    pilot=json.loads((OUT/'SOURCE_AND_RECOVERY_QA.json').read_text())
    assert pilot['matched_account_days']==240 and pilot['orders']==69
    h2=json.loads((OUT/'SHORT_H2_DIRECTION_LOCK.json').read_text())
    k=h2['coefficient']
    assert k==(2.20 if h2['n']>=50 and h2['p']>=.5 else 1.55)
    data=reopen(scratch)
    assert sha(scratch/'shared_raw_float64.bin')==json.loads((OUT/'CACHE_RECEIPT.json').read_text())['raw_sha256']
    rows=[dict(native=s,cadence=c,method=m,arm=a) for s,c in ROSTER.items() for m in ('B','C') for a in ARMS]
    original=json.loads((REF/'FROZEN_RUN_CONTRACT.json').read_text())
    prompt=next(Path('.').glob('HF20_Final_Phase_Prompt1*md'))
    text=prompt.read_text()
    lock=dict(protocol='HF20-FINAL-P1-v1.2-RECOVERY',locked_UTC=now(),source_window='2021-01-04..2024-12-31; prior historical feature warmup only',
         original_model=original['model'],parameters=original['parameters'],model_and_source_manifest=str(REF/'FROZEN_RUN_CONTRACT.json'),
         manifest_sha256=sha(REF/'FROZEN_RUN_CONTRACT.json'),classical_manifest_sha256=sha(CTRL/'FROZEN_BASELINE_CONTRACT.json'),prior_failed_receipt_sha256=sha(OLD/'FINAL_FIVE_FREEZE_BLOCKED.json'),
         g0=pilot['status'],episode_lock_sha256=sha(OUT/'SHORT_H2_DIRECTION_LOCK.json'),short_k=k,roster=rows,mechanism_families=FAMILIES,
         peer_eligibility='finite received original q at 10:35 and genuine positive latest and sixth-prior full-hour slot closes; exclude self; min ten eligible other names',
         selection=dict(base_exit='C only if higher Sharpe, its net >= 0, and absolute DD difference <=0.0075; otherwise B',materiality=[750,.05,.0075,2],participation='at least one actual flat-to-long and flat-to-short episode with positive full-calendar mean exposure on each side',
             joint='same BASE exit; J1 primary; single eligible only if passes all thresholds and Sharpe strictly greater than same-exit J1',priority=['fewest changed mechanisms','smaller DD','higher Sharpe','higher net','arm name'],rank=RANK,max_per_family=2),
         resource_limits=dict(output=100000000,scratch=350000000,preferred_output=30000000),
         v11_controlling_sections=text[text.index('## 3. Fixed'):text.index('## 8. Required')],prompt_sha256=sha(prompt),
         code_sha256={x.name:sha(x) for x in OUT.glob('*.py')},original_test_receipt=str(OLD/'G3_TEST_AND_RESTART_PARITY.json'))
    save('PRE_DEVELOPMENT_CONTRACT.json',lock)
    save('VARIANT_LOCK.json',dict(timestamp=now(),pre_development_sha256=sha(OUT/'PRE_DEVELOPMENT_CONTRACT.json'),lanes=rows,arm_rules=dict(H1='new native shorts only: rel6 < 0',H2=f'short ATR intercept {k}',L1='new native longs rel6 > 0 except BN-D05 and LULL-M04',L2='long ATR intercept 2.85',S1='long .075*q NAV with original .10 cap; short .06*q',J1='all five with same applicability'),formula_source='PRE_DEVELOPMENT_CONTRACT.json',h2=h2))
    e=PolicyEngine(data,[Lane(r['native'],r['cadence'],r['method']) for r in rows],[r['arm'] for r in rows],k,OUT/'DAILY_NAV.parquet')
    assert len(set(b.account_id for b in e.books))==len(rows)==120
    receipt=e.run_days(list(range(1005)))
    save_ending(OUT,e)
    save('FUNDED_RUN_RECEIPT.json',dict(finished_UTC=now(),run=receipt,seconds=time.perf_counter()-started,
         lock_sha256=sha(OUT/'VARIANT_LOCK.json'),daily_sha256=sha(OUT/'DAILY_NAV.parquet'),ending_sha256=sha(OUT/'ENDING_AGGREGATE_STATE.pkl.gz')))
    print(receipt,flush=True)


if __name__=='__main__':
    fund(Path(sys.argv[1]))
