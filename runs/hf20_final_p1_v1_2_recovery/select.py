"""Apply only the sealed exit, promotion, concentration and diversity ordering."""
from decimal import Decimal
import gzip
import hashlib
import json
import pickle
import numpy as np
import pandas as pd
from .common import OUT, REF, ROSTER, ARMS, save, sha, now
from .fund import FAMILIES, RANK
from .engine import EXEMPT


def select() -> None:
    assert json.loads((OUT/'FINANCIAL_RECONCILIATION.json').read_text())['status']=='PASS'
    original=pd.read_csv(REF/'ALL_ACCOUNT_SCORES.csv')
    base=original[original.apply(lambda r:ROSTER.get(r.algorithm_id)==r.cadence,axis=1)&original.net_USD.notna()].copy()
    base['arm']='BASE'
    assert len(base)==20
    with gzip.GzipFile(filename=REF/'ENDING_AGGREGATE_STATE.pkl.gz',mode='rb') as stream:
        state=pickle.load(stream)
    for ix,r in base.iterrows():
        n=next(n for n,b in enumerate(state['books']) if b.account_id==r.account_id)
        b=state['books'][n]
        for name,side in [('long',1),('short',-1)]:
            base.loc[ix,name+'_entries']=sum(e['side']==name.upper() for e in b.durations)+sum(ep.side==side for ep in state['episodes'][n].values())
        contrib=sum((np.array([state['stock_year'][n,str(y),j] for j in range(20)]) for y in range(2021,2025)),start=np.zeros((20,6)))
        net=contrib[:,0]+contrib[:,1]-contrib[:,2:].sum(axis=1)
        base.loc[ix,'top_stock_share']=net.max()/np.maximum(net,0.).sum() if (net>0).any() else 1.
    del state
    new=pd.read_csv(OUT/'NEW_VARIANT_ACCOUNT_SCORES.csv')
    full=pd.concat([base,new],ignore_index=True)
    a=pd.read_csv(REF/'ANNUAL_RESULTS.csv')
    years=pd.concat([a[a.account_id.isin(base.account_id)],pd.read_csv(OUT/'NEW_VARIANT_ANNUAL.csv')],ignore_index=True)
    ys=years.pivot(index='account_id',columns='year',values='net_USD')
    assert len(full)==140 and len(ys)==140 and ys.shape[1]==4
    full['both_sides']=(full.long_entries>0)&(full.short_entries>0)&(full.mean_RTH_short>0)&(full.mean_RTH_long>0)
    full['source_finance_valid']=full.sessions.eq(1005)&full.status.eq('COMPLETE_EXPLORATORY')
    full['base_exit_selected']=False
    full['materiality_pass']=False
    full['simpler_than_joint_and_higher_sharpe']=False
    full['representative']=False
    full['selected_finalist']=False
    for ix,r in full.iterrows():
        annual=ys.loc[r.account_id]
        full.loc[ix,'top_year_share']=max(annual.max(),0)/annual.clip(lower=0).sum() if annual.max()>0 else 1.
        full.loc[ix,'positive_years']=int((annual>0).sum())
        full.loc[ix,'net_2021_2022']=annual[2021]+annual[2022]
        full.loc[ix,'net_2023_2024']=annual[2023]+annual[2024]
        full.loc[ix,'complexity']=0 if r.arm=='BASE' or (r.arm=='L1' and r.algorithm_id in EXEMPT) else (5-int(r.algorithm_id in EXEMPT)) if r.arm=='J1' else 1
        full.loc[ix,'applicability']='SAME_RULE' if r.arm=='L1' and r.algorithm_id in EXEMPT else 'APPLICABLE'
    for sid in ROSTER:
        g=full[full.algorithm_id==sid]
        b,c=[g[(g.arm=='BASE')&(g.method==m)].iloc[0] for m in ('B','C')]
        method='C' if c.Sharpe>b.Sharpe and c.net_USD>=0 and abs(c.max_drawdown-b.max_drawdown)<=.0075 else 'B'
        for ix,r in g.iterrows():
            ref=b if r.method=='B' else c
            delta=ys.loc[r.account_id]-ys.loc[ref.account_id]
            joint=g[(g.method==r.method)&(g.arm=='J1')].iloc[0]
            net=r.net_USD-ref.net_USD
            sharpe=r.Sharpe-ref.Sharpe
            dd=r.max_drawdown-ref.max_drawdown
            checks=[net>=750,sharpe>=.05,dd<=.0075,int((delta>=0).sum())>=2]
            full.loc[ix,['base_exit_selected','net_delta','sharpe_delta','dd_delta','nonnegative_year_deltas']]=[r.method==method,net,sharpe,dd,int((delta>=0).sum())]
            full.loc[ix,['net_gate','sharpe_gate','drawdown_gate','years_gate']]=checks
            for year,v in delta.items():
                full.loc[ix,'net_delta_'+str(year)]=v
            full.loc[ix,'materiality_pass']=all(checks) and r.both_sides and r.source_finance_valid
            full.loc[ix,'simpler_than_joint_and_higher_sharpe']=r.arm not in ('BASE','J1') and r.Sharpe>joint.Sharpe and r.complexity<joint.complexity
        g=full[(full.algorithm_id==sid)&full.base_exit_selected]
        eligible=g[g.materiality_pass & (g.arm.eq('J1')|g.simpler_than_joint_and_higher_sharpe)]
        winner=g[g.arm=='BASE'].iloc[0] if eligible.empty else eligible.sort_values(['complexity','max_drawdown','Sharpe','net_USD','arm'],ascending=[True,True,False,False,True]).iloc[0]
        full.loc[winner.name,'representative']=True
    reps=full[full.representative & full.both_sides & full.source_finance_valid].copy()
    reps['positive']=reps.net_USD>0
    reps['adequate']=reps.evidence!='LOW_EVIDENCE'
    reps['largest_share']=reps[['top_stock_share','top_year_share']].max(axis=1)
    reps['sum_shares']=reps.top_stock_share+reps.top_year_share
    reps['weaker_side']=reps[['long_entries','short_entries']].min(axis=1)
    reps['turn_rate']=reps.turnover_raw_USD/reps.gross_dollar_years
    reps['cost_rate']=reps.total_cost/reps.gross_dollar_years
    reps=reps.sort_values(['positive','adequate','largest_share','sum_shares','Sharpe','max_drawdown','ES95','positive_years','weaker_side','turn_rate','cost_rate','complexity','algorithm_id'],
                          ascending=[False,False,True,True,False,True,True,False,False,True,True,True,True])
    families=[]
    picks=[]
    for rank,(ix,r) in enumerate(reps.iterrows(),1):
        family=FAMILIES[r.algorithm_id]
        chosen=len(picks)<5 and families.count(family)<2
        full.loc[ix,['representative_rank','family','selected_finalist']]=[rank,family,chosen]
        if chosen:
            picks.append(r)
            families.append(family)
    full.to_csv(OUT/'VARIANT_PROMOTION_AUDIT.csv',index=False)
    if len(picks)!=5:
        save('FINAL_FIVE_FREEZE_BLOCKED.json',dict(reason='Insufficient eligible representatives',count=len(picks)))
        return
    registry=pd.read_csv(REF/'SIGNAL_SOURCE_AUDIT.csv').fillna('').set_index('algorithm_id')
    contract=json.loads((OUT/'PRE_DEVELOPMENT_CONTRACT.json').read_text())
    src=json.loads((REF/'FROZEN_RUN_CONTRACT.json').read_text())['sources']
    configs=[]
    for r in picks:
        sid,arm=r.algorithm_id,r.arm
        signal=registry.loc[sid].to_dict()
        configs.append(dict(id=sid,account_id=r.account_id,cadence=ROSTER[sid],exit_method=r.method,arm=arm,native_source=signal,
              short_rel6=arm in ('H1','J1'),long_rel6=arm in ('L1','J1') and sid not in EXEMPT,
              short_atr_intercept=contract['short_k'] if arm in ('H2','J1') else 1.8,long_atr_intercept=2.85 if arm in ('L2','J1') else 2.50,
              long_notional_coefficient=.075 if arm in ('S1','J1') else .06,short_notional_coefficient=.06,
              net_USD=r.net_USD,Sharpe=r.Sharpe,max_drawdown=r.max_drawdown,short_entries=int(r.short_entries),long_entries=int(r.long_entries),evidence=r.evidence))
    for policy in configs:
        policy['policy_sha256']=hashlib.sha256(json.dumps(policy, sort_keys=True, separators=(',',':'),allow_nan=False).encode()).hexdigest()
    save('FINAL_FIVE_FREEZE.json',dict(protocol=contract['protocol'],status='FROZEN_RETROSPECTIVE_2021_2024',timestamp=now(),five=configs,
        variant_lock_sha256=sha(OUT/'VARIANT_LOCK.json'),contract_sha256=sha(OUT/'PRE_DEVELOPMENT_CONTRACT.json'),audit_sha256=sha(OUT/'VARIANT_PROMOTION_AUDIT.csv'),
        original_model=contract['original_model'],original_source_manifest=contract['model_and_source_manifest'],original_source_manifest_sha256=contract['manifest_sha256'],
        original_parameters=contract['parameters'],overrides='per-policy explicit fields above supersede corresponding v0.2 coefficients',funded_code=contract['code_sha256'],funded_engine_file='engine.py.funded',replication_engine_sha256=sha(OUT/'engine.py'),
        model_bindings={k:v['sha256'] for k,v in src.items() if k.endswith(('original_bundles.json','SIGN_INDEPENDENT_RISK_INPUTS.npz','RISK_INPUT_READINESS.json'))},
        forecast_q='clip(b/max(magnitude,floor),0.5,1.5) on original valid input-only stock/slot/fold/receipt; no inference',selection_order=RANK))


if __name__=='__main__':
    select()
