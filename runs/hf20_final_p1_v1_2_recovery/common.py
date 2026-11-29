from pathlib import Path
import hashlib
import json
from datetime import datetime, timezone

OUT = Path(__file__).resolve().parent
REF = Path('reports/experiments/hf20_hybrid_40x3x2_v02_g0amend_20261113_r3')
CTRL = Path('reports/experiments/hf20_hybrid_36x6_3classical_weight_controls_20261113_r4')
OLD = Path('reports/experiments/hf20_final_p1_v11_20261119_r1')
ROSTER = {'BN-D04':'W1','MICRO-CROSS-60':'W2','BN-D05':'F4','BN-M05':'F4','M06':'F4','M04':'F4','M05':'F4','R07':'W1','R03':'W2','LULL-M04':'F4'}
ARMS = ('H1','H2','L1','L2','S1','J1')


def sha(path: Path) -> str:
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def save(name: str, record: dict) -> None:
    with (OUT/name).open('x') as f:
        json.dump(record,f,indent=2,default=str,allow_nan=False)
        f.write('\n')


def now() -> str:
    return datetime.now(timezone.utc).isoformat()
