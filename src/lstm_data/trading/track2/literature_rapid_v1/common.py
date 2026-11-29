"""Versioned research lock, original-source paths and compact publications."""
from __future__ import annotations
import hashlib
import importlib.metadata
import json
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import datetime
from decimal import Decimal
import numpy as np

from ..incremental_s2c_screen_v1.common import ROOT,STAGE_B
from ..rapid_v1.paths import digest

AUDIT=Path('HF20_Absolute_Magnitude_Trading_Literature_Strategy_Audit_2026-11-12.md')
PRIOR=Path('trading/track2/incremental_s2c_screen_v1/runs/is2c-20261112-r2')
CACHE=Path('trading/track2/stage35/completion_v2/audits/cache')
CODE=Path('src/lstm_data/trading/track2/literature_rapid_v1')
ANCHORS=('BN-M02','LULL-M01','BN-D03')
ALLOWED={'RUN_REPORT.md','SOURCE_AND_REUSE.md','LOCKED_CONFIG.json','ARM_STATUS.csv','ACCOUNT_SUMMARY.csv','PAIRED_DELTAS.csv','PER_YEAR.csv','DAILY_NAV.parquet','MODEL_SCORES.csv','SMALL_MODEL_CARDS.json','QA_AND_RESOURCE.json','T6_OPTIONS_DATA_STATUS.md'}
CONFIG={
 'version':'HF20_LITERATURE_RAPID_1','anchors':ANCHORS,'source_run':'is2c-20261112-r2','StageB':'sb60-20261111-r1',
 'period':'2021-2024 only; 2020 warmup; no2025price/labels or2026market access',
 'T1':{'arms':['T1-S2C-HOLD','T1-ROLL-HOLD','T1-EWMA-HOLD'],'state':'median risk/reference over exact common candidate5+5; LOW strictly<1; equal1reviews','within_side':'original S2C q in ALL three HOLD arms; state is the only change','references':'S2C original b/floor; classical own median of genuine2020 prefix rolling/EWMA estimates; min20 estimates; floor=max1e-6,0.25reference','action':'LOW defers only new discretionary intents; mandatory risk/action/age/close unchanged','placebo':'NOT_RUN; no exante genuinely activity-matched schedule supplied'},
 'T5':{'arms':['T5-SIDE-ADVERSE-EWMA'],'anchors':ANCHORS,'lambda':.94,'window':60,'minimum':40,'reference':'2020-09-01..2020-12-31 only, strictly matured; min20 valid historical estimator snapshots; median per stock/slot/side, floor=max1e-6,.25bD; same prefix for allfolds','q_clip':[.5,1.5],'long':'negative adverse signed endpoints','short':'positive adverse signed endpoints','time':'original elapsed eligible slots and first observed squared seed, observed mass normalization; no PIT_HOLD supplement'},
 'T4':{'anchor':'BN-M02','arms':['T4-CLASSICAL-GROSS','T4-S2C-PROXY-GROSS','T4-S2C-PROXY-EQUAL'],'C':'complete-case>=40 of latest60 same-clock matured genuine signed vectors for selected10; sample correlation; .75C+.25I; PSD eigenvalue check','diagonal_hist':'original finite40 elapsed RMS','diagonal_proxy':'sqrt(pi/2)*original calibrated mhat; explicit zero-mean Gaussian ASSUMPTION','reference':'median valid2020 causal opening-score base basket historical variances; min30 genuine prior baskets; no future membership','sanity':'min20 pre2021 archived F21 calibration-basket comparisons; mean realized squared portfolio endpoint / mean proxy variance between0.1and10; in-sample C3 calibration sanity ONLY, not independent validation','gross':'clip(.6 Vref/max(V,1e-12),.3,.6); cap9%; equal within CLASSICAL and PROXY-EQUAL; original S2C within PROXY-GROSS','mapping_fail':'HOLD_RISK_MAPPING; reference fail HOLD_RISK_REFERENCE; no parameter rescue'},
 'T2_T3':{'features':['r60','prior20_same_clock_sd_min15_floor1e-4','volume60_over_prior20_median_min15','original_BN_M02_opening_score'],'extra':'mhat/original b only sign+mag andfourclass; constant clock omitted','fit_years':[2022,2023,2024],'train':'all genuine F21..F(year-1)10:30 pairs; train label availability strictly before Jan1 evalyear; no later-checkpoint reconstruction','solver':'SciPy deterministic L-BFGS binary and multinomial; sum crossentropy+0.5 L2 slopes; unpenalized intercept; C=1; maxiter500; gtol1e-7; noCV/balancing','fits_max':9,'minimum_fit_rows':500,'minimum_class_rows':40,'scaler':'training-only mean/population sd; zero scale->1','classes':'strong+>=a;weak+0<R<a;weak- -a<R<=0;strong-<=-a; a=train |R|75thpercentile','scores':'binary2p-1; approximate mu_ind=(2p-1)mhat forecast-only; four Pstrong+-Pstrong-+.25(Pweak+-Pweak-)','label':'ENTRY_TO_NOMINAL_4H_ENDPOINT: raw unit-executable next eligible open>=10:36 within10minute entry expiry to genuine raw14:30open; original C3 close14:29 target differs. Missing endpoint affects training/scoring only, never trading entry. Costs charged only by funded books, not underlying raw label.','trading':'three independent100k continuous2022-24 books, EQUAL30/30, only10:35, exit instruction14:29->nextopen14:30; exceptions actually carried andclose intention honored; no reentry; halfdays excluded by known calendar not future prices','proper_scores':'binary/multiclass logloss,Brier,AUC/calibration, daily cross-sectional IC and topbottom5 retrieval; common scorable keys; no per-row logits saved'},
 'T6':'local prior options receipts ONLY; no quote download or option PnL',
 'opportunities':'ARCHIVED_CAUSAL_SHADOW_OPPORTUNITIES_V1; exact r2 per-anchor decision/intent masks and source failures fixed for all new mechanisms; never subsequent fills or target completeness; own in-flight/financial constraints separately honored',
 'economic':{'initial':100000,'gross_cap':.6,'side':.3,'name_cap':.09,'decision':'10:35/13:35; original approximate2minute issuance; nextvalid rawopen','expiry':10,'participation':.01,'micro':'.002/share no minimum;3+3bps per side','daily':'.005/share minimum1;5+5bps native cent rounding;BN-D03 weekly/daily10session tenure','borrow':'.02 ACT365,150% restricted short collateral; no recycling','mandatory':'native hard risk,actions,carry andclose alwaysoverrideHOLD','bands':'>20% AND >1000USD; retail newticket>=2000'},
 'gates':['G_SOURCE','G_CAUSAL','G_ECON','G_POLICY','G_RESOURCE'],'BIN_NET':'HOLD; no bin net claims or ranking',
 'resources':{'new_target':30000000,'new_hard':100000000,'scratch_target':150000000,'scratch_hard':350000000,'RSS_preferred':3000000000,'projected_phase_minutes_hard':30,'parallel_fanout':False},
 'safety':'HIGH_LOSS_OR_FRICTION if any relevant arm DD>=50% or modeled friction>=50000; no automatic followup',
 'uncertainty':'annual plus cheap paired calendar-month deltas; no IID tests/selected significance',
 'selection':'no threshold/parameter/outcome-based rescue; original papers vs HF20 adaptation always distinguished'}


def clean(value):
    if isinstance(value,Decimal):return str(value)
    if isinstance(value,dict):return {str(k):clean(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [clean(v) for v in value]
    if isinstance(value,np.ndarray):return clean(value.tolist())
    if isinstance(value,np.generic):return clean(value.item())
    if isinstance(value,float) and not np.isfinite(value):return None
    if isinstance(value,Path):return str(value)
    return value


def write_json(path: Path,value) -> None:
    path.write_text(json.dumps(clean(value),indent=2,allow_nan=False)+'\n')


def core_sources() -> list[Path]:
    from ..rapid_v1.sources import RawMarket
    from ..final_directional_slate.common import ROOT as RISKROOT,RISK,BUNDLES,COVERAGE
    market=RawMarket()
    files=[AUDIT,Path('AGENTS.md'),PRIOR/'RUN_CONTRACT.json',PRIOR/'QA_AND_GATES.json',PRIOR/'COMPLETED_SIGNAL_SCORES.npz',PRIOR/'COMMON_SOURCE_OPPORTUNITIES.parquet',PRIOR/'DAILY_80_BOOK_NAV.parquet',PRIOR/'ALL_80_ACCOUNTS.csv',PRIOR/'YEARLY_METRICS.csv',PRIOR/'COMPACT_ORDER_FUNNEL.csv',PRIOR/'SOURCE_MANIFEST.json',STAGE_B/'CONTROL_DERIVATIVE.npz',STAGE_B/'REPAIRED_INPUT_PROVENANCE.parquet',RISKROOT/'SIGN_INDEPENDENT_RISK_INPUTS.npz',RISKROOT/'RISK_INPUT_READINESS.json',RISK,BUNDLES,COVERAGE,CACHE/'movement_geometry.parquet',CACHE/'matured_source_moves.npy',CACHE/'CACHE_READY.json',Path('configs/hf1m_p019_verified_event_facts_v1.json')]
    files += [Path(r['path']) for r in market.parts.values()]+[Path(r['path']) for r in market.gaps.values()]
    files += [Path('trading/track2/stage35/final_backtest_v4/ECONOMIC_GAP_SUPPLEMENT_MANIFEST_V4.json'),Path('trading/track2/stage35/final_backtest_v4/sources/ogn_sip.json')]
    for folder in ['incremental_s2c_screen_v1','stage_b_60pct_source_repair_v1','high_exposure_v1']:
        files += list(Path('src/lstm_data/trading/track2',folder).glob('*.py'))
    cal=Path('reports/experiments/hf20_s9_mag_stage2_s2c_ca_2026-10-28/F21')
    files += [cal/n for n in ['calibration_scores.parquet','calibration_coefficients.csv','phases.json']]
    files += [Path('src/lstm_data/trading/track2/rapid_v1/sources.py'),Path('src/lstm_data/trading/track2/final_directional_slate/risk_inputs.py'),Path('src/lstm_data/trading/track2/stage35/final_backtest_v4/special.py')]
    files += [Path(n) for n in ['HF20_Track2_Twenty_LongShort_Strategy_Design_60pct_Lull_Focused_v3_2026-11-11.md','HF20_Track2_20_Strategies_Gated_Framework_Bin_Accounting_Incremental_S2C_Screen_Codex_Prompt_2026-11-12.md']]
    return sorted(set(files))


def freeze() -> Path:
    files={str(p):{'sha256':digest(p),'bytes':p.stat().st_size,'mtime_ns':p.stat().st_mtime_ns} for p in core_sources()}
    raw=json.dumps(clean({'config':CONFIG,'source_hashes':{k:v['sha256'] for k,v in files.items()}}),sort_keys=True).encode();key=hashlib.sha256(raw).hexdigest()[:12]
    run=Path('reports/experiments')/('hf20_literature_rapid_20261112_'+key)
    if run.exists():raise FileExistsError('NEW_LITERATURE_RUN_ALREADY_EXISTS '+str(run))
    run.mkdir();write_json(run/'LOCKED_CONFIG.json',{'locked_at':datetime.now().astimezone().isoformat(),'contract':CONFIG,'sources':files,'new_outcomes_read':False,'audit_SHA256':digest(AUDIT),'branch':subprocess.check_output(['git','branch','--show-current'],text=True).strip(),'git_SHA':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'starting_status':subprocess.check_output(['git','status','--short','--branch'],text=True),'environment':{'python':sys.version,'versions':{n:importlib.metadata.version(n) for n in ['numpy','pandas','pyarrow','scipy','pytest','exchange_calendars']}},'initial_free_disk_bytes':shutil.disk_usage(ROOT).free,'preexisting_r2_bytes':sum(p.stat().st_size for p in PRIOR.rglob('*') if p.is_file())})
    return run


def source_audit(run: Path) -> dict:
    files=json.loads((run/'LOCKED_CONFIG.json').read_text())['sources']
    for name,r in files.items():
        p=Path(name)
        if digest(p)!=r['sha256'] or p.stat().st_mtime_ns!=r['mtime_ns']:raise AssertionError('IMMUTABLE_SOURCE_HOLD '+name)
    return {'status':'PASS','exact_files':len(files),'hashes_and_mtimes':'UNCHANGED','protected2026_and2025price_access':False}


def size(run: Path) -> int:
    n=sum(p.stat().st_size for p in run.rglob('*') if p.is_file())
    if n>100000000:raise RuntimeError('RESOURCE_HOLD_NEW_DISK '+str(n))
    if any(p.name not in ALLOWED for p in run.iterdir()):raise AssertionError('UNDECLARED_OUTPUT_FILE')
    return n
