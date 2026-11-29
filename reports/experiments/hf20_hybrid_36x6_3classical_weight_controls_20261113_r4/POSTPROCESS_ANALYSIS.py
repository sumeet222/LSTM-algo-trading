"""Report-only, all-population diagnostics; no new trading/forecast computation.

Execute after the gated runner completes: .venv/bin/python PATH_TO_THIS_FILE
"""
from pathlib import Path
from decimal import Decimal, localcontext
import csv
import hashlib
import json
import pandas as pd
import pyarrow.parquet as pq
from lstm_data.trading.track2.hybrid_sizing_v01.common import PRIOR
from lstm_data.trading.track2.hybrid_sizing_v01.storage import money_unpack

run=Path(__file__).resolve().parent
qa=json.loads((run/'RESOURCE_AND_INTEGRITY.json').read_text())
assert qa['G3']=='PASS_648_CONTINUOUS_RECONCILED'
scores=pd.read_csv(run/'ALL_FOUR_ARM_ACCOUNT_SCORES.csv',dtype={'net_USD_exact':str})
# Pandas' automatic inference must never round a column named "exact".
with (PRIOR/'ALL_ACCOUNT_SCORES.csv').open() as f:
    exact={r['account_id']:r['net_USD_exact'] for r in csv.DictReader(f) if r['net_USD_exact']}
for aid,value in exact.items():
    scores.loc[scores.account_id.eq(aid)&scores.sizing.eq('S2C_RISK'),'net_USD_exact']=value
scores.to_csv(run/'ALL_FOUR_ARM_ACCOUNT_SCORES.csv',index=False)
old_annual=pd.read_csv(run/'ANNUAL_SIZING_COMPARISONS.csv')
annual=old_annual.copy()
annual_pairs=[]
for key,g in annual.groupby(['algorithm_id','lane','year']):
    sid,lane,year=str(key[0]),str(key[1]),int(str(key[2]))
    original=g[g.sizing.eq('S2C_RISK')].iloc[0]
    for arm in ('EQUAL','ROLLING_RISK','EWMA_RISK'):
        base=g[g.sizing.eq(arm)].iloc[0]
        row={'algorithm_id':sid,'lane':lane,'method':lane[-1],'cadence':lane[:2],
             'year':year,'baseline':arm,'S2C_net_USD':original.net_USD,'control_net_USD':base.net_USD,
             'source_status':'NOT_FULLY_MATCHED_INPUTS' if arm!='EQUAL' and year==2024 else 'MATCHED_SOURCE_INPUTS'}
        for metric in ('net_USD','Sharpe','Sortino','max_drawdown','ES95','ES99','mean_RTH_gross','total_cost'):
            row['S2C_minus_control_'+metric]=original[metric]-base[metric]
        annual_pairs.append(row)
annual_pairs=pd.DataFrame(annual_pairs)
assert len(annual_pairs)==2592
annual_pairs.to_csv(run/'ANNUAL_PAIRED_SIZING.csv',index=False)
summary=[]
for (method,arm,year),g in annual_pairs.groupby(['method','baseline','year']):
    summary.append({'exit':method,'baseline':arm,'year':year,'contrasts':len(g),
        'net_wins':int((g.S2C_minus_control_net_USD>0).sum()),'Sharpe_wins':int((g.S2C_minus_control_Sharpe>0).sum()),
        'Sortino_wins':int((g.S2C_minus_control_Sortino>0).sum()),'lower_DD':int((g.S2C_minus_control_max_drawdown<0).sum()),
        'lower_ES95':int((g.S2C_minus_control_ES95<0).sum()),'source_status':g.source_status.iloc[0]})
pd.DataFrame(summary).to_csv(run/'ANNUAL_WIN_COUNTS.csv',index=False)
rank=[]
for (sid,lane),g in scores.groupby(['algorithm_id','lane']):
    sid,lane=str(sid),str(lane)
    original=g[g.sizing.eq('S2C_RISK')].iloc[0]
    row={'algorithm_id':sid,'lane':lane,'method':lane[-1],'cadence':lane[:2],
         'S2C_net_USD':original.net_USD,'S2C_Sharpe':original.Sharpe,'S2C_Sortino':original.Sortino,
         'S2C_DD':original.max_drawdown,'S2C_mean_gross':original.mean_RTH_gross,
         'absolute_status':'POSITIVE_NET' if original.net_USD>0 else 'ABSOLUTE_LOSS',
         'classical_source_status':'NOT_FULLY_MATCHED_INPUTS; three AVGO2024reviews; no causal claim'}
    for arm in ('EQUAL','ROLLING_RISK','EWMA_RISK'):
        b=g[g.sizing.eq(arm)].iloc[0]
        with localcontext() as ctx:
            ctx.prec=100
            delta=Decimal(original.net_USD_exact)-Decimal(b.net_USD_exact)
        row[arm+'_net_USD']=b.net_USD;row['delta_net_'+arm]=float(delta)
        for metric in ('Sharpe','Sortino','max_drawdown','ES95','ES99','mean_RTH_gross','total_cost'):
            row['delta_'+metric+'_'+arm]=original[metric]-b[metric]
    arms=('EQUAL','ROLLING_RISK','EWMA_RISK')
    row['beats_all_three_net']=all(row['delta_net_'+a]>0 for a in arms)
    row['beats_all_three_Sharpe']=all(row['delta_Sharpe_'+a]>0 for a in arms)
    row['beats_all_three_Sortino']=all(row['delta_Sortino_'+a]>0 for a in arms)
    row['lower_all_three_DD']=all(row['delta_max_drawdown_'+a]<0 for a in arms)
    row['lower_all_three_ES95']=all(row['delta_ES95_'+a]<0 for a in arms)
    row['minimum_net_delta']=min(row['delta_net_'+a] for a in arms)
    rank.append(row)
rank=pd.DataFrame(rank).sort_values(['beats_all_three_net','minimum_net_delta','algorithm_id','lane'],ascending=[False,False,True,True])
rank.to_csv(run/'RANKED_INCREMENTAL_FINDINGS.csv',index=False)
rank[rank.S2C_net_USD.gt(0)].to_csv(run/'PRIOR_48_POSITIVE_DIAGNOSTICS.csv',index=False)
assert len(rank)==216 and rank.S2C_net_USD.gt(0).sum()==48

# Side and stock aggregate bridges; no per-lot/bin invented allocation.
old=pd.read_csv(PRIOR/'EXPOSURE_COST_DIAGNOSTICS.csv');old=old[old.diagnostic.eq('ACTUAL_STOCK_ATTRIBUTION')].copy();old['sizing']='S2C_RISK'
new=pd.read_csv(run/'EXPOSURE_COST_SIZING.csv.gz');new=new[new.diagnostic.eq('ACTUAL_STOCK_ATTRIBUTION')].copy()
stocks=pd.concat([old,new],ignore_index=True)
stocks.to_parquet(run/'STOCK_YEAR_SIZING_ATTRIBUTION.parquet',index=False,compression='zstd')
contrib=stocks.groupby('account_id').net.sum()
residual=max(abs(contrib[r.account_id]-r.net_USD) for r in scores.itertuples())
assert residual<1e-7,('STOCK_ACCOUNT_ATTRIBUTION_HOLD',residual)
side_residual=float(abs(scores.LONG_price+scores.LONG_actions-scores.LONG_cost+scores.SHORT_price+scores.SHORT_actions-scores.SHORT_cost-scores.net_USD).max())
assert side_residual<1e-7

# Calendar and year chains independently read from the saved new ledger.
calendar=sorted(pd.read_parquet(PRIOR/'DAILY_NAV.parquet',columns=['date']).date.unique())
counts={};last={};year_end={};max_chain=Decimal(0)
for batch in pq.ParquetFile(run/'DAILY_BASELINE_ACCOUNTS.parquet').iter_batches(batch_size=4096):
    for stored in batch.to_pylist():
        r=money_unpack(stored);aid=r['account_id'];n=counts.get(aid,0)
        assert r['date']==calendar[n]
        counts[aid]=n+1;last[aid]=r;year_end[aid,r['date'][:4]]=r['nav']
assert len(counts)==648 and set(counts.values())=={1005}
with localcontext() as ctx:
    ctx.prec=100
    for aid in counts:
        previous=Decimal(100000);total=Decimal(0)
        for year in ('2021','2022','2023','2024'):
            value=year_end[aid,year];total+=value-previous;previous=value
        max_chain=max(max_chain,abs(total-(last[aid]['nav']-100000)))
assert max_chain==0
result={'new_exact_calendars':'PASS648x1005','exact_year_NAV_chain_residual_USD':str(max_chain),
    'stock_account_net_bridge_max_USD':float(residual),'side_account_net_bridge_max_USD':side_residual,
    'annual_contrasts':2592,'full_groups':216,'beats_all3_net':int(rank.beats_all_three_net.sum()),
    'beats_all3_net_and_positive':int((rank.beats_all_three_net&rank.S2C_net_USD.gt(0)).sum()),
    'beats_all3_net_and_absolute_loss':int((rank.beats_all_three_net&rank.S2C_net_USD.le(0)).sum()),
    'joint_net_Sharpe_Sortino_DD_ES95_better':int((rank.beats_all_three_net&rank.beats_all_three_Sharpe&rank.beats_all_three_Sortino&rank.lower_all_three_DD&rank.lower_all_three_ES95).sum()),
    'interpretation':'descriptive ranking only; classical full-period source mismatch prevents causal superiority claim; no funded common-support replay',
    'ranking_rule':'allthree net deltas positive first, then minimum net delta descending; all216rows retained; negative absolute PnL never hidden',
    'code_SHA256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
# The storage-repaired replay must reproduce every saved interrupted EQUAL row.
partial=run.parent/'hf20_hybrid_36x6_3classical_weight_controls_20261113_r3'/'DAILY_BASELINE_ACCOUNTS.parquet'
before=pq.ParquetFile(partial);after=pq.ParquetFile(run/'DAILY_BASELINE_ACCOUNTS.parquet')
prefix_count=0
for i in range(before.num_row_groups):
    a=[money_unpack(r) for r in before.read_row_group(i).to_pylist()]
    b=[money_unpack(r) for r in after.read_row_group(i).to_pylist()]
    assert a==b,('INTERRUPTED_RESOURCE_REPLAY_FINANCIAL_HOLD',i)
    prefix_count+=len(a)
assert prefix_count==108648
result['interrupted_EQUAL_replay']={'status':'ALL_KEYED_VALUES_IDENTICAL','rows':prefix_count,'accounts':216,'sessions_per_book':503,'financial_or_trading_parameter_change':False}
(run/'POSTPROCESS_QA.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
