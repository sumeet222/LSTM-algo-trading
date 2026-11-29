"""Append-only source lock for HYBRID-SIZE-36-v1.0."""
from __future__ import annotations
from pathlib import Path
import json
import subprocess
from ..hybrid_screen_v02.common import (ROOT, IDS, VALID, LANES, HELD, stamp, now,
                                      write_json, csv_rows, peak_rss)
from ..hybrid_screen_v02.common import verify_sources as verify_original

PRIOR = Path('reports/experiments/hf20_hybrid_40x3x2_v02_g0amend_20261113_r3')
CONTROL = Path('trading/track2/stage_b_60pct_source_repair_v1/sb60-20261111-r1')
CODE = Path('src/lstm_data/trading/track2/hybrid_sizing_v01')
PROMPT = Path('HF20_Hybrid_36_Algorithms_Three_Sizing_Baselines_BC_Codex_Prompt_v1.0_2026-11-13.md')
ARMS = ('EQUAL', 'ROLLING_RISK', 'EWMA_RISK')
ALL_ARMS = ('S2C_RISK',)+ARMS


def statuses(run: Path, default: str = 'NOT_RUN') -> None:
    csv_rows(run/'SIZING_LANE_STATUS.csv', [dict(algorithm_id=s, lane=l, sizing=a,
        status=HELD.get(s, 'REFERENCE_ARCHIVED' if a=='S2C_RISK' else default),
        period='2022-2024' if s.startswith('T') else '2021-2024', net_USD=None,
        source_reference=str(PRIOR) if a=='S2C_RISK' else '')
        for s in IDS for l in LANES for a in ALL_ARMS])


def freeze(run: Path) -> dict:
    if run.exists():
        raise FileExistsError('NEW_EXCLUSIVE_BASELINE_RUN_REQUIRED')
    original_qa = verify_original(PRIOR)
    prior = json.loads((PRIOR/'FROZEN_RUN_CONTRACT.json').read_text())
    handoff = json.loads((PRIOR/'HANDOFF_QA.json').read_text())
    assert handoff['accounts']['funded_complete']==216
    for name,sha in handoff['current_artifact_SHA256'].items():
        assert stamp(PRIOR/name)['sha256']==sha,('ARCHIVED_RESULT_HASH_HOLD',name)
    assert stamp(CONTROL/'CONTROL_DERIVATIVE.npz')['sha256']==json.loads((CONTROL/'B0_RECEIPT.json').read_text())['control_sha256']
    import pandas as pd
    from ..hybrid_screen_v02.report import financial_verify
    archived_finance=financial_verify(pd.read_parquet(PRIOR/'DAILY_NAV.parquet'))
    files = dict(prior['sources'])
    for row in prior['six_actual_roots']:
        assert stamp(Path(row['basename']))['sha256']==row['sha256']
    required = [PROMPT, Path('AGENTS.md'), CONTROL/'CONTROL_DERIVATIVE.npz',
        CONTROL/'B0_RECEIPT.json', CONTROL/'SEALED_CONFIG.json',
        CONTROL/'CONTROL_AND_FORECAST_COVERAGE.parquet', CONTROL/'REPAIRED_INPUT_PROVENANCE.parquet',
        Path('trading/track2/stage35/completion_v2/audits/cache/matured_source_moves.npy'),
        Path('trading/track2/stage35/completion_v2/audits/cache/movement_geometry.parquet')]
    for folder in ('stage_b_60pct_source_repair_v1','incremental_s2c_screen_v1','hybrid_screen_v02'):
        required += list(Path('src/lstm_data/trading/track2',folder).glob('*.py'))
    required += [p for p in PRIOR.iterdir() if p.is_file()]
    required += list(CODE.glob('*.py'))+list(Path('tests/hybrid_sizing_v01').glob('*.py'))
    for p in required:
        files[str(p)] = stamp(p)
    contract = {'schema':'HYBRID_SIZE_36_V1', 'locked_UTC':now(), 'prompt':str(PROMPT),
        'prior_run':str(PRIOR), 'prior_contract_SHA256':stamp(PRIOR/'FROZEN_RUN_CONTRACT.json')['sha256'],
        'prior_source_verification':original_qa, 'sources':files,
        'archived_216_saved_financial_verification':archived_finance,
        'prior_result_artifact_hashes_verified':True,'authentic_control_derivative_hash_verified':True,
        'six_root_documents':prior['six_actual_roots'], 'historical_G0_exception':prior['waived_historical_seventh'],
        'amendment_actual':prior['amendment'],
        'amendment_requested_basename':'HF20_Hybrid_G0_HOLD_Fix_and_Continue_Codex_Prompt_v1.1_2026-11-12.md',
        'amendment_resolution':'requested alias not present; authentic successful prior contract binds the actual owner continuation transcription; no replacement invented',
        'prior_parameters_unchanged':prior['parameters'], 'algorithms':VALID, 'lanes':LANES,
        'new_sizing_arms':ARMS, 'initial_USD':100000, 'sessions':1005, 'period':'2021-2024',
        'q_provider':'only data.q at lawful entry/resize; original Data.forecasts/rank/ATR/native candidates untouched',
        'control_version':'FINITE40_OF_LAST60_ELAPSED_RMS_V1; original finite movement tape only; no PIT_HOLD supplement',
        'shared_source_mask':'original input-only received S2C q mask remains mandatory in every baseline',
        'missing_controls':'hold only that ticker/review; retain inventory/stops; NOT_FULLY_MATCHED_INPUTS where potentially relevant; no imputation',
        'additional_common_support_economic_replays':'NOT_RUN; primary 648 attainable paths plus archived references; source mismatches explicitly withhold causal sizing claim',
        'pilot':'first20sessions BN-M02 and M04 all18each; source-only fallback earliest20session window with a genuine M04 candidate, no PnL selection',
        'S2C_parity':'old stored BN-M02/R07 first20pilot digest and daily rows; new adapter vs authenticated original kernel state',
        'year_boundary_fixture':'BN-M02, EQUAL/EWMA B/C, 2021-12-20 through2022-01-18; not a research result',
        'storage':'shared Parquet ZSTD; exact reversible money residuals at precision100, canonical strings with DeltaByteArray; every original value recovered and checked; no precision loss',
        'resources':{'result_target':30000000,'result_hard':100000000,'scratch_hard':350000000,'RSS_pause_bytes':2*2**30},
        'no_model_fit_or_inference':True,'no2025_market_or_protected2026_access':True,
        'git':{k:subprocess.check_output(v,text=True).strip() for k,v in {
            'branch':['git','branch','--show-current'],'HEAD':['git','rev-parse','HEAD'],
            'status':['git','status','--short','--branch']}.items()}}
    run.mkdir(parents=True, exist_ok=False)
    write_json(run/'FROZEN_BASELINE_CONTRACT.json',contract)
    statuses(run)
    return contract


def verify_sources(run: Path) -> dict:
    sources=json.loads((run/'FROZEN_BASELINE_CONTRACT.json').read_text())['sources']
    for name, row in sources.items():
        if stamp(Path(name)) != row:
            raise ValueError('IMMUTABLE_BASELINE_SOURCE_DRIFT: '+name)
    return {'status':'PASS','files':len(sources),'hash_and_mtime_unchanged':True,'archived_216_unchanged':True}


def budget(run: Path) -> int:
    n=sum(p.stat().st_size for p in run.rglob('*') if p.is_file())
    cumulative=sum(p.stat().st_size for folder in run.parent.glob('hf20_hybrid_36x6_3classical_weight_controls_*') for p in folder.rglob('*') if p.is_file())
    if cumulative>100000000:
        raise RuntimeError('HOLD_RESOURCE_100MB')
    if peak_rss()>=2*2**30:
        raise RuntimeError('HOLD_RESOURCE_2GiB')
    return n
