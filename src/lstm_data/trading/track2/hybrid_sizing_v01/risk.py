"""Authentic original finite-support q; shared neural admission stays intact."""
from __future__ import annotations
import json
import numpy as np
import pandas as pd
from pathlib import Path
from ..final_directional_slate.risk_inputs import factor
from ..stage_b_60pct_source_repair_v1.inputs import Inputs, estimate, history_window
from ..stage_b_60pct_source_repair_v1.common import CACHE
from ..stage012.model_registry import SYMBOLS
from ..hybrid_screen_v02.data import Data
from .common import CONTROL, ARMS, write_json, csv_rows


class Provider:
    def __init__(self, data: Data):
        self.inputs=Inputs(CONTROL)
        self.origin=data.opens+60
        self.ix=np.asarray([self.inputs.index[int(t)] for t in self.origin],dtype=np.int64)
        self.values: dict[str,np.ndarray]={}
        for field in ('magnitude','b','floor','available'):
            assert np.array_equal(self.inputs.data[field],data.risk.data[field],equal_nan=True)
        self.original=data.q.copy()
        mask=np.isfinite(self.original)
        self.values['S2C_RISK']=self.original
        self.values['EQUAL']=np.where(mask,1.,np.nan)
        for arm,k in (('ROLLING_RISK',1),('EWMA_RISK',2)):
            values=self.inputs.data['g'][self.ix,:,k].copy()
            assert np.all(self.inputs.data['control_latest'][self.ix]<self.origin+5)
            self.values[arm]=np.where(mask,values,np.nan)
        self.support=pd.read_parquet(CONTROL/'CONTROL_AND_FORECAST_COVERAGE.parquet')
        self.support=self.support[self.support.origin.isin(self.origin)].copy()
        self.support_rows={(int(r['origin']),int(r['ticker'])):r for r in self.support.to_dict('records')}
        assert len(self.support_rows)==len(self.support)
        self.proof: dict={}

    def verify_original_math(self) -> dict:
        """Same source/window/function, all1005morning rows; no new source repair."""
        geo=pd.read_parquet(CACHE/'movement_geometry.parquet')
        origins=pd.DatetimeIndex(pd.to_datetime(geo.origin_id,utc=True)).to_numpy(dtype='datetime64[ns]').astype(np.int64)//60000000000
        targets=pd.DatetimeIndex(geo.exit_end_utc).to_numpy(dtype='datetime64[ns]').astype(np.int64)//60000000000
        slots=geo.slot.to_numpy(str)
        moves=np.load(CACHE/'matured_source_moves.npy',mmap_mode='r',allow_pickle=False)
        maximum=0.
        for t,ix in zip(self.origin,self.ix):
            window=history_window(origins,targets+2,slots,'10:30',int(t)+5)
            state=estimate(np.asarray(moves[window]))
            assert np.array_equal(state['count'],self.inputs.data['control_count'][ix])
            for name,arm in (('rolling','ROLLING_RISK'),('ewma','EWMA_RISK')):
                assert np.array_equal(state[name],self.inputs.data[name][ix],equal_nan=True)
                q=factor(self.inputs.data['b'][ix],self.inputs.data['floor'][ix],state[name])
                k=1 if arm=='ROLLING_RISK' else 2
                assert np.array_equal(q,self.inputs.data['g'][ix,:,k],equal_nan=True)
                if np.isfinite(q).any(): maximum=max(maximum,float(np.nanmax(abs(q-self.inputs.data['g'][ix,:,k]))))
        self.proof={'status':'PASS','morning_origins':len(self.origin),'ticker_windows':len(self.origin)*20,
            'q_exact_array_equality':True,'max_q_difference':maximum,'minimum':40,'last_window':60,
            'EWMA_lambda':.94,'normalization':'first finite squared value seeded at original slot; elapsed-slot decay; observed mass normalized',
            'references':'original frozen fold/stock/slot b and floor; factor clip .5–1.5',
            'supplement_promotions':0,'source':'original finite movement tape; corrected StageB derivative unchanged'}
        return self.proof

    def readiness(self, data: Data, run: Path) -> dict:
        rows=[]; panel=[]; mismatch={}
        for ix,date in enumerate(data.dates):
            for j in range(20):
                source=self.support_rows[int(self.origin[ix]),j]
                panel.append({'date':date,'origin':int(self.origin[ix]),'decision':int(self.origin[ix])+5,
                    'ticker':SYMBOLS[j],'fold':'F'+date[2:4],'slot':'10:30',
                    'S2C_ready':bool(np.isfinite(self.original[ix,j])),
                    'EQUAL_ready':bool(np.isfinite(self.values['EQUAL'][ix,j])),
                    'ROLLING_ready':bool(np.isfinite(self.values['ROLLING_RISK'][ix,j])),
                    'EWMA_ready':bool(np.isfinite(self.values['EWMA_RISK'][ix,j])),
                    **{k:source[k] for k in ('valid_count','window','last_support_available','first_support_origin','last_support_origin','support_wall_age_minutes','ESS','weight_mass','S2C_available')},
                    'primary_source':'ORIGINAL_FINITE_SUPPORT_ONLY'})
            for sid in data.candidates[ix]:
                candidates=data.candidates[ix][sid]
                unique={c.ticker for c in candidates}
                for ci,cad in enumerate(('F4','W1','W2')):
                    qready=np.isfinite(self.original[ix])
                    common=qready & np.isfinite(self.values['ROLLING_RISK'][ix]) & np.isfinite(self.values['EWMA_RISK'][ix])
                    missing=qready&~common
                    key=sid+'_'+cad
                    mismatch[key]=mismatch.get(key,0)+int(missing.sum())
                    rows.append({'algorithm_id':sid,'cadence':cad,'date':date,'year':date[:4],
                        'origin':int(self.origin[ix]),'decision':int(self.origin[ix])+5,'daily_sizing_review':True,
                        'selection_scheduled':bool(data.cadence[ix,ci]),'native_candidates':len(candidates),
                        'S2C_ready_names':int(qready.sum()),'four_way_ready_names':int(common.sum()),
                        'control_only_holes':int(missing.sum()),
                        'candidate_model_ready':sum(qready[j] for j in unique) if data.cadence[ix,ci] else 0,
                        'candidate_control_holes':sum(missing[j] for j in unique) if data.cadence[ix,ci] else 0,
                        'status':'NOT_FULLY_MATCHED_INPUTS' if missing.any() else 'MATCHED_SOURCE_INPUTS'})
        pd.DataFrame(panel).to_parquet(run/'CONTROL_SOURCE_READINESS.parquet',index=False,compression='zstd')
        # One shared table covers every daily sizing review; no per-arm duplication.
        pd.DataFrame(rows).to_parquet(run/'SOURCE_REVIEW_READINESS.parquet',index=False,compression='zstd')
        table=pd.DataFrame(rows)
        out=table.groupby(['algorithm_id','cadence','year'],sort=True).agg(
            daily_reviews=('date','size'),selection_events=('selection_scheduled','sum'),
            original_ready_ticker_reviews=('S2C_ready_names','sum'),common_ready_ticker_reviews=('four_way_ready_names','sum'),
            control_only_holes=('control_only_holes','sum'),selected_candidate_control_holes=('candidate_control_holes','sum')).reset_index()
        out.to_csv(run/'SOURCE_AND_CONTROL_READINESS.csv',index=False)
        self.mismatch=mismatch
        result={'status':'PASS_AUTHENTIC_CONTROLS_WITH_EXPLICIT_SPARSE_SOURCE_HOLES','proof':self.proof,
            'original_ready_ticker_reviews':int(np.isfinite(self.original).sum()),
            'control_missing_on_original':{a:int((np.isfinite(self.original)&~np.isfinite(self.values[a])).sum()) for a in ARMS},
            'unmatched_inputs':pd.DataFrame(panel).query('S2C_ready and not ROLLING_ready').to_dict('records'),
            'comparability':'EQUAL exact original source; classical attainable-source results have3ticker-review holes; withhold causal sizing interpretation where affected',
            'common_support_replays':'not funded; no retrospective masking of old NAV'}
        write_json(run/'CONTROL_SOURCE_QA.json',result)
        return result
