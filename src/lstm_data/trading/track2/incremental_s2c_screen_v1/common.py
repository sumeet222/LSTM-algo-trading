"""Portable paths, fixed policy enumeration and append-only gated-run helpers."""
from pathlib import Path
import json

from ..high_exposure_v1.io import digest,load,publish,verify_sources
from ..stage_b_60pct_source_repair_v1.common import epoch,ROOT

HOME=Path('trading/track2/incremental_s2c_screen_v1')
DEFAULT=HOME/'runs/is2c-20261112-r2'
STAGE_B=Path('trading/track2/stage_b_60pct_source_repair_v1/sb60-20261111-r1')
MICRO=('MICRO-CROSS-60',)+tuple(f'BN-M{i:02d}' for i in range(1,6))+tuple(f'LULL-M{i:02d}' for i in range(1,5))
DAILY=('LONG-HORIZON-CROSS-60',)+tuple(f'BN-D{i:02d}' for i in range(1,6))+tuple(f'LULL-D{i:02d}' for i in range(1,5))
POLICIES=MICRO+DAILY
ARMS=('EQUAL','ROLLING_RISK','EWMA_RISK','S2C_RISK')
TENURE={p:(5 if p in ('BN-D01','BN-D02','BN-D05','LULL-D02') else 10 if p in DAILY else 0) for p in POLICIES}
BINS=('BELOW_ORIGINAL_PREFIX_MEDIAN','AT_OR_ABOVE_ORIGINAL_PREFIX_MEDIAN','UNKNOWN_NO_BINDING_FORECAST','OUTSIDE_ORIGINAL_240MIN_HORIZON')
COMPONENTS=('price','actions','commission','spread','impact','borrow')


def contract(run: Path) -> dict:
    value=json.loads((run/'RUN_CONTRACT.json').read_text())
    if tuple(value['policy_ids'])!=POLICIES:raise ValueError('FROZEN_POLICY_ENUMERATION_MISMATCH')
    return value


def bytes_used(run: Path) -> int:
    return sum(p.stat().st_size for p in run.rglob('*') if p.is_file())


def budget(run: Path) -> int:
    # Includes preserved technical attempts; never hide a failed run's disk use.
    n=sum(p.stat().st_size for p in HOME.rglob('*') if p.is_file())
    n+=sum(p.stat().st_size for folder in [Path(__file__).parent,Path('tests/incremental_s2c_screen_v1')] for p in folder.rglob('*') if p.is_file())
    if n>75000000:raise RuntimeError('RESOURCE_HOLD_75MB '+str(n))
    return n
