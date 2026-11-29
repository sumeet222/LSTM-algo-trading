"""Append-only Stage B configuration, source seal and small file helpers."""
from __future__ import annotations

import importlib.metadata
from pathlib import Path
import shutil
import sys
import pandas as pd

from ..high_exposure_v1.io import digest, load, parquet, publish, verify_sources

ROOT=Path(__file__).resolve().parents[5]
HOME=Path('trading/track2/stage_b_60pct_source_repair_v1')
R4=Path('trading/track2/high_exposure_v1/runs/he-20261111-r4')
SA=Path('trading/track2/stage_a_exposure_diagnostics/sa-20261111-r3')
CACHE=Path('trading/track2/stage35/completion_v2/audits/cache')
STRATEGIES=('MICRO-CROSS-60','LONG-HORIZON-CROSS-60')
ARMS=('EQUAL','ROLLING_RISK','EWMA_RISK','S2C_RISK')


def epoch(value: object) -> int:
    stamp=pd.Timestamp(str(value))
    if not isinstance(stamp,pd.Timestamp) or stamp.tzinfo is None:raise ValueError('UTC_SOURCE_TIMESTAMP_REQUIRED')
    return int(stamp.timestamp()//60)


def preflight(run: Path) -> None:
    if run.exists():raise FileExistsError('NEW_RUN_ID_REQUIRED')
    original=load(R4/'SOURCE_MANIFEST.json')['files'].copy()
    paths=list(Path('trading/track2/high_exposure_v1').rglob('*'))+list(Path('trading/track2/stage_a_exposure_diagnostics').rglob('*'))
    paths+=list(Path('src/lstm_data/trading/track2/high_exposure_v1').glob('*.py'))
    paths+=list(Path('.').glob('HF20*2026-11-11.md'))
    paths+=[CACHE/'bounded_raw_anchor_tape.parquet',Path('trading/track2/stage35/completion_v2/FULL_SIGNAL_EXPANSION_PLAN_V2.json')]
    paths+=[Path(p) for p in ['src/lstm_data/trading/track2/final_directional_slate/risk_inputs.py','src/lstm_data/trading/track2/stage35/final_backtest_v4/special.py','src/lstm_data/trading/track2/rapid_v1/sources.py','src/lstm_data/hf1m_action_source.py','src/lstm_data/trading/track2/rapid_v1/costs.py']]
    for p in paths:
        if p.is_file() and not p.is_symlink():
            original[str(p)]={'sha256':digest(p),'mtime_ns':p.stat().st_mtime_ns,'bytes':p.stat().st_size,'role':'READ_ONLY_ARCHIVED_EVIDENCE'}
    run.mkdir(parents=True)
    publish(run/'SOURCE_MANIFEST.json',{'files':original,'authority':'v3 two60pct policies; original C-A FT16/CLOCK/C3; conditional r4 raw execution','original_forecasts':131111,
        'stage_a_prompt':'SOURCE_REPORT_MISSING_ROOT_PROMPT; generated Stage A reports present',
        'no_certified_provider_receipts_or_locates':True})
    verify_sources(run)
    cfg={'version':'STAGE_B_60_SOURCE_REPAIR_1','strategies':STRATEGIES,'arms':ARMS,'initial_USD':100000,
        'gross':.6,'side':.3,'name_cap':.09,'names_each_side':5,'minimum_eligible':10,
        'decision_offset_from_origin':5,'receipt_lag':2,'next_raw_open_after_decision':True,'order_expiry_minutes':10,
        'participation':.01,'borrow_ACT365':.02,'collateral_short_multiple':1.5,
        'micro_flat':'15minutes_before_close;next_valid_open;actual_carry_retained',
        'micro_cost':{'commission_per_share':.002,'minimum':0,'spread_bps':3,'impact_bps':3},
        'long_cost':{'commission_per_share':.005,'minimum':1,'spread_bps':5,'impact_bps':5,'cent_rounding':'ORIGINAL_RETAIL_KERNEL'},
        'existing_weight_band':'>20% AND >1000USD','retail_new_ticket_minimum':2000,
        'membership':'weekly LONG / 10completed-session normal tenure / three-rank buffer; MICRO twice daily',
        'startup':'latest weekly ranks refreshed before eligibility; daily unfunded retry filters latest weekly rank snapshot',
        'control_version':'FINITE40_OF_LAST60_ELAPSED_RMS_V1','control_window':60,'min_valid':40,'EWMA_lambda':.94,
        'EWMA':'seed first actually observed square at its real slot; elapsed-slot decay; normalize surviving observed weight mass',
        'primary_history':'ORIGINAL_FINITE_MOVEMENT_TAPE_ONLY; supplement candidates withheld absent independent historical availability proof',
        'optional_supplement_policy':'candidate endpoints separately reconstructed/hashed; NO_PIT_PROOF means primary_allowed=false',
        'tie':'descending score, alphabetical ticker; one common rank order','matching':'common eligible pool before rank; no arm-specific source selection',
        'missing':'retain actual funded book; no new daily LONG membership; common refresh hold if retained young member lacks current input',
        'shorts':'CONDITIONAL_ORIGINAL20; LOCATES_NOT_VERIFIED','boundaries':'2024lastreceivedmark plus original signed claims; no2025stockprices',
        'micro_goal':.45,'long_goal':.54,'long_nonzero_sessions_goal':.9,'pair_gross_materiality_pp':5,
        'optional_screen':'NOT_AUTHORIZED_NOT_RUN','new_bytes_target':30000000,'new_bytes_hard':75000000}
    publish(run/'SEALED_CONFIG.json',cfg)
    publish(run/'ENVIRONMENT.json',{'python':sys.version,'versions':{p:importlib.metadata.version(p) for p in ['numpy','pandas','pyarrow','pytest','exchange_calendars']},
        'disk_free':shutil.disk_usage(ROOT).free,'new_dependencies':[]})
