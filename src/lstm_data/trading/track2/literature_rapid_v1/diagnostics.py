"""Read-only post-run annual/driver and signed-source diagnostics; no fits/orders."""
from __future__ import annotations
from collections import Counter,defaultdict
from collections.abc import Mapping
from pathlib import Path
import json
import numpy as np
import pandas as pd

from .common import PRIOR,ANCHORS,digest,write_json
from .risk import Risk,CUTOFF
from ..stage012.model_registry import SYMBOLS


def augment(run: Path) -> None:
    q=json.loads((run/'QA_AND_RESOURCE.json').read_text());accounts=pd.read_csv(run/'ACCOUNT_SUMMARY.csv');pairs=pd.read_csv(run/'PAIRED_DELTAS.csv');years=pd.read_csv(run/'PER_YEAR.csv');years=years.loc[years.row_type.isin(['ACCOUNT_YEAR','SIDE_YEAR','STOCK_YEAR','PAIRED_MONTH_BLOCK_DESCRIPTIVE'])].copy();rows: list[Mapping[str,object]]=[{str(k):v for k,v in row.items()} for row in years.to_dict('records')]
    # All new physical stock/year attribution is saved; controls remain references.
    source=PRIOR/'YEAR_STOCK_COMPONENTS.parquet';before=digest(source);old=pd.read_parquet(source,filters=[('strategy','in',list(ANCHORS))]) if 'strategy' in __import__('pyarrow.parquet',fromlist=['read_schema']).read_schema(source).names else pd.read_parquet(source)
    old=old.loc[old.account_id.isin(accounts.account_id)]
    components=['price','actions','commission','spread','impact','borrow'];new=years.loc[years.row_type.eq('STOCK_YEAR')].copy()
    book_stock={}
    for frame in [old,new]:
        for account,g in frame.groupby('account_id'):
            agg=g.groupby('ticker')[components].sum();book_stock[str(account)]={(SYMBOLS[int(str(ticker))] if str(ticker).isdigit() else str(ticker)):float(r.price+r.actions-r.commission-r.spread-r.impact-r.borrow) for ticker,r in agg.iterrows()}
    assert before==digest(source)
    q['additional_posthoc_sources']=[{'path':str(source),'sha256_before_after':before,'purpose':'all-anchor physical stock driver diagnostics only; not trading input; read after execution'}]
    q['stock_component_account_bridge']={}
    lookup={r['account_id']:r for r in accounts.to_dict('records')}
    for account,values in book_stock.items():
        if account not in lookup:continue
        residual=sum(values.values())-float(lookup[account]['net_PnL_USD']);assert abs(residual)<1e-6,(account,residual)
        q['stock_component_account_bridge'][account]=residual
    qstates=[]
    for phase,ledger in q['decision_ledgers'].items():
        for idx,name in enumerate(q['book_indices'][phase]):
            if 'T1-' not in name:continue
            z=[r for r in ledger if r['account']==idx];v=np.asarray([r['state_Q'] for r in z if r['state_Q'] is not None],float)
            qstates.append({'account_id':name,'scheduled':len(z),'deferred':sum(r['status']=='DEFERRED_DISCRETIONARY' for r in z),'state_eligible':len(v),'Q_p05':float(np.quantile(v,.05)),'Q_median':float(np.median(v)),'Q_p95':float(np.quantile(v,.95)),'reference_epoch_note':'original S2C2019median vs separately versioned classical2020 own-estimator median; activity is not matched'})
    q['T1_state_prevalence']=qstates
    # Prospective endpoint diagnostics are explicitly NOT filled-position P&L.
    risk=Risk();end2024=int(pd.Timestamp('2025-01-01',tz='UTC').timestamp()//60);stat=defaultdict(Counter)
    for r in q['decision_ledgers']['T1_T5_T4']:
        account=q['book_indices']['T1_T5_T4'][r['account']]
        if 'T5-' not in account or r['status']!='REVIEW_PERMITTED':continue
        origin=int(r['origin']);history=risk.sample(origin);gi=risk.geo_index[origin];year=pd.Timestamp(origin*60,unit='s',tz='UTC').year
        for side,mask in [('LONG',int(r['long_mask'])),('SHORT',int(r['short_mask']))]:
            z=stat[account,year,side]
            for j in range(20):
                if not mask&(1<<j):continue
                x=history[np.isfinite(history[:,j]),j];z['historical_finite']+=len(x);z['historical_negative']+=int((x<0).sum());z['historical_positive']+=int((x>0).sum());z['selected_source_keys']+=1
                if risk.available[gi]>=end2024:z['unavailable_censored']+=1;continue
                value=float(risk.moves[gi,j])
                if not np.isfinite(value):z['unavailable_missing']+=1;continue
                z['genuine_endpoint_keys']+=1;z['adverse_keys']+=int(value<0 if side=='LONG' else value>0)
    for (account,year,side),z in stat.items():rows.append({'row_type':'T5_PROSPECTIVE_SOURCE_SIGN_DIAGNOSTIC','account_id':account,'year':year,'side':side,**dict(z),'historical_negative_rate':z['historical_negative']/z['historical_finite'] if z['historical_finite'] else None,'historical_positive_rate':z['historical_positive']/z['historical_finite'] if z['historical_finite'] else None,'posthoc_prospective_endpoint_adverse_rate':z['adverse_keys']/z['genuine_endpoint_keys'] if z['genuine_endpoint_keys'] else None,'physical_endpoint_rate':'UNOBSERVABLE_FROM_REDUCED_ORDER_GRAIN','scope':'selected common intent keys, not asserted actual funded lot outcomes; no entry filter'})
    # Recover only the declared causal target formula, not a funded counterfactual.
    reference=json.loads((run/'SMALL_MODEL_CARDS.json').read_text())['risk_references']['T4']['V_ref'];vref=float(reference) if reference is not None else np.nan;target_cache={};target_rows=[];target_values=defaultdict(list)
    for r in q['decision_ledgers']['T1_T5_T4']:
        account=q['book_indices']['T1_T5_T4'][r['account']]
        if 'T4-' not in account or r['status']!='REVIEW_PERMITTED':continue
        origin=int(r['origin']);js=[j for j in range(20) if (int(r['long_mask'])|int(r['short_mask']))&(1<<j)];side=np.array([1 if int(r['long_mask'])&(1<<j) else -1 for j in js])
        if origin not in target_cache:target_cache[origin]=risk.basket_risk(origin,js,side)
        vh,vp,count=target_cache[origin];value=vh if 'CLASSICAL' in account else vp;gross=float(np.clip(.6*vref/max(value,1e-12),.3,.6));assert .3<=gross<=.6
        target_values[account].append(gross);target_rows.append([r['account'],origin,gross,count])
    q['T4_actual_review_target_schema']=['account_index','origin','requested_gross','complete_historical_vectors'];q['T4_actual_review_targets']=target_rows
    for account,v in target_values.items():
        mask=accounts.account_id.eq(account)
        for field,val in [('mean_permitted_review_target_gross',np.mean(v)),('p05_permitted_review_target_gross',np.quantile(v,.05)),('p95_permitted_review_target_gross',np.quantile(v,.95)),('permitted_target_reviews',len(v))]:accounts.loc[mask,field]=val
    accounts['exact_peak_single_short_name_fraction']='UNOBSERVABLE_REDUCED_GRAIN; overallname peaks/shortgross/mean short names supplied'
    accounts['nominal_exit_actual_deadline_miss_count']='UNOBSERVABLE_REDUCED_GRAIN; native nextvalid/expiry rule preserved; five missing nominal UNIT labels are not asserted physical exit counts'
    accounts['conditional_shorts']=True;accounts['source_action_vintage']='RETROSPECTIVE_FROZEN_ORIGINAL';accounts['receipt_basis']='ORIGINAL_APPROX2MIN_ISSUANCE_NATIVE_NEXT_RAW_OPEN'
    accounts.to_csv(run/'ACCOUNT_SUMMARY.csv',index=False,float_format='%.14g')
    month=years.loc[years.row_type.eq('PAIRED_MONTH_BLOCK_DESCRIPTIVE')]
    yr=years.loc[years.row_type.eq('ACCOUNT_YEAR')];year_dict={}
    for r in yr.to_dict('records'):
        if pd.isna(r.get('year')):continue
        year_dict[str(r['account_id']),int(float(r['year']))]=r
    for index,r in pairs.iterrows():
        a=str(r['treatment']);b=str(r['control']);flags=set(str(r['flags']).split('|'))-{'TOP_NAMES_CONCENTRATED','YEAR_CONCENTRATED','NET_DIFFERENCE_WITHIN_PUBLISHED_CENT_PRECISION','COST_INCREASED','ACTION_DRIVEN'}
        aa=book_stock.get(a,{});bb=book_stock.get(b,{});delta={t:aa.get(t,0.)-bb.get(t,0.) for t in set(aa)|set(bb)};positive=sorted(((t,v) for t,v in delta.items() if v>0),key=lambda x:-x[1]);total=sum(v for _,v in positive)
        pairs.loc[index,'top_two_positive_stock_delta_USD']=sum(v for _,v in positive[:2]);pairs.loc[index,'top_two_positive_stock_delta_names']='|'.join(t for t,_ in positive[:2]);pairs.loc[index,'sum_positive_stock_delta_USD']=total
        if total and sum(v for _,v in positive[:2])>=.5*total:flags.add('TOP_NAMES_CONCENTRATED')
        m=month.loc[month.treatment.eq(a)&month.control.eq(b)];v=pd.to_numeric(m.delta_net_USD).to_numpy(float)
        assert abs(v.sum()-float(r['delta_net_USD']))<1e-6
        for label,val in [('n',len(v)),('p05',np.quantile(v,.05)),('median',np.median(v)),('p95',np.quantile(v,.95)),('positive_fraction',np.mean(v>0))]:pairs.loc[index,'month_block_delta_'+label]=val
        positives=[];ys=range(2022,2025) if r['period']=='2022-2024' else range(2021,2025)
        for year in ys:
            av=year_dict[a,year];bv=year_dict[b,year];out={'row_type':'PAIR_YEAR','treatment':a,'control':b,'year':year,'delta_net_USD':float(av['net_PnL_USD'])-float(bv['net_PnL_USD'])}
            positives.append(max(0.,float(out['delta_net_USD'])))
            for metric in ['Sharpe','Sortino','mean_RTH_gross','ES95_loss','drawdown_severity']:
                left=av.get(metric);right=bv.get(metric);out['delta_'+metric]=float(left)-float(right) if left is not None and right is not None and not pd.isna(left) and not pd.isna(right) else None
            rows.append(out)
        if sum(positives)>0 and max(positives)>.5*sum(positives):flags.add('YEAR_CONCENTRATED')
        tg=float(r['treatment_gross']);cg=float(r['control_gross'])
        if tg>=.0001 and cg>=.0001:
            scaled=float(r['treatment_net_USD'])*cg/tg;pairs.loc[index,'treatment_net_at_control_mean_gross_NONEXECUTED']=scaled;pairs.loc[index,'delta_net_at_control_mean_gross_NONEXECUTED']=scaled-float(r['control_net_USD'])
            pairs.loc[index,'normalization_status']='ARITHMETIC_ONLY; no refunding, changed fills, costs, compounding or another funded account'
        else:pairs.loc[index,'normalization_status']='UNSTABLE_DENOMINATOR'
        if abs(float(r['delta_net_USD']))<.005:flags.add('NET_DIFFERENCE_WITHIN_PUBLISHED_CENT_PRECISION')
        if float(r['delta_total_cost_USD'])>.005:flags.add('COST_INCREASED')
        if float(r['delta_net_USD'])>.005 and float(r['delta_action_pnl_USD'])>.5*float(r['delta_net_USD']):flags.add('ACTION_DRIVEN')
        pairs.loc[index,'flags']='|'.join(sorted(flags))
    # No-op T1 test: exact money paths, not rounded CSV terminal comparisons.
    fields=['nav','cash','claims','physical_value','special_value','price_pnl','action_pnl','commission','spread','impact','borrow','funding','restricted']
    current=pd.read_parquet(run/'DAILY_NAV.parquet',filters=[('account_id','==','BN-M02_T1-S2C-HOLD')]).sort_values('date');prior=pd.read_parquet(PRIOR/'DAILY_80_BOOK_NAV.parquet',filters=[('account_id','==','BN-M02_S2C_RISK')]).sort_values('date')
    q['BN_M02_S2C_HOLD_noop_exact_financial_path']={'sessions':len(current),'all13_money_fields_equal':all(current[k].tolist()==prior[k].tolist() for k in fields)}
    assert q['BN_M02_S2C_HOLD_noop_exact_financial_path']['all13_money_fields_equal']
    pd.DataFrame(rows).to_csv(run/'PER_YEAR.csv',index=False,float_format='%.14g');pairs.to_csv(run/'PAIRED_DELTAS.csv',index=False,float_format='%.14g')
    t6=Path('trading/track3/options_s2c_free_pilot_v1/ACQUISITION_AND_RUN_CENSUS.json');q['T6_receipt']={'path':str(t6),'sha256':digest(t6),'quotes':0,'options_PnL':'NOT_COMPUTED'}
    q['posthoc_qualification']='Added all-pair year/month/physical-stock drivers and prospective-source signed diagnostics, not new strategies/fits or re-selected variants; exact invested-stock endpoint rates unobservable at saved reduced grain.'
    write_json(run/'QA_AND_RESOURCE.json',q)
