"""Post-run account reconciliation and frozen incremental-benefit ranking only."""
from __future__ import annotations
from pathlib import Path
import json

import numpy as np
import pandas as pd

from ..high_exposure_v1.book import D
from ..high_exposure_v1.report import col,number,display
from ..final3_risk_attribution.metrics import performance
from ..stage_b_60pct_source_repair_v1.inputs import Inputs
from ..stage_b_60pct_source_repair_v1.common import CACHE
from ..stage012.model_registry import SYMBOLS
from ..rapid_v1.sources import RawMarket
from .common import POLICIES,MICRO,ARMS,STAGE_B,COMPONENTS,contract,publish,verify_sources,epoch,budget
from .handoff import traces,pack


def csv(run: Path,name: str,rows) -> None:
    path=run/name
    if path.exists():raise FileExistsError(path)
    pd.DataFrame(rows).to_csv(path,index=False,float_format='%.14g')


def verify(run: Path) -> dict:
    c=contract(run);receipt=json.loads((run/'EXECUTION_RECEIPT.json').read_text());assert receipt['status']=='COMPLETE' and receipt['accounts']==80 and receipt['sessions']==1005
    assert receipt['all_fill_split_quantities_and_order_cost_components']=='PASS_ONLINE_INDEPENDENT_AUDIT'
    d=pd.read_parquet(run/'DAILY_80_BOOK_NAV.parquet');assert len(d)==80400
    assert set(d.account_id)=={p+'_'+a for p in POLICIES for a in ARMS}
    checks=[];cal=None
    for account,g in d.groupby('account_id',sort=True):
        dates=list(g.date);assert len(dates)==1005 and dates==sorted(set(dates))
        if cal is None:cal=dates
        assert dates==cal;maximum=D(0)
        for r in g.to_dict('records'):
            nav=D(r['nav']);assert nav>0 and r['status']=='OBSERVED'
            costs=sum((D(r[k]) for k in ['commission','spread','impact','borrow','funding']),D(0))
            bridge=nav-100000-D(r['price_pnl'])-D(r['action_pnl'])+costs
            balance=nav-D(r['cash'])-D(r['claims'])-D(r['physical_value'])-D(r['special_value'])
            side=sum((D(r[k+'_price_PnL'])+D(r[k+'_action_PnL'])-D(r[k+'_cost']) for k in ['LONG','SHORT']),D(0))
            residual=max(abs(bridge),abs(balance),abs(side-(nav-100000)));maximum=max(maximum,residual)
            assert residual<D('1e-7'),('DAILY_FINANCIAL_HOLD',account,r['date'],residual)
            assert r['measurable_minutes']<=r['rth_minutes'] and r['forecast_covered_gross_fraction_minutes']<=r['gross_fraction_minutes']+1e-7
        checks.append({'account_id':str(account),'sessions':1005,'maximum_residual_USD':str(maximum),'status':'PASS'})
    endings=json.loads((run/'ENDING_INVENTORY.json').read_text());assert len(endings)==80
    for r in endings:
        assert r['quantity']==r['independent_fill_split_quantity']
        last=d.loc[d.account_id.eq(r['account_id'])].iloc[-1]
        for k,field in enumerate(['commission','spread','impact']):assert abs(D(r['normal_costs'][k])+D(r['special_costs'][k])-D(last[field]))<D('1e-7')
        assert abs(sum((D(v[0]) for v in r['claims'].values()),D(0))-D(last.claims))<D('1e-7')
    risk=Inputs(STAGE_B);events=pd.read_parquet(run/'COMMON_SOURCE_OPPORTUNITIES.parquet');assert len(events)==30010
    assert not events.duplicated(['strategy','origin']).any();assert (events.decision==events.origin+5).all() and (events.signal_available<=events.decision).all()
    for r in events.loc[events.status.eq('READY')].to_dict('records'):
        names=[s.split(':') for s in r['selected'].split('|')];js=[SYMBOLS.index(s[0]) for s in names];signs=[int(s[1]) for s in names]
        assert len(set(js))==10 and signs.count(1)==5 and signs.count(-1)==5
        g=risk.values(int(r['origin']),int(r['decision']));assert np.isfinite(g[js]).all() and (g[js]>0).all()
    sample=pd.read_parquet(run/'BOUNDED_MATCHED_ALLOCATIONS.parquet')
    for r in sample.to_dict('records'):
        i=risk.index[int(r['origin'])];j=int(r['ticker']);arm=ARMS.index(r['arm'])
        assert abs(float(r['q'])-risk.data['g'][i,j,arm])<1e-14 and r['forecast_available']<=r['decision'] and r['control_latest']<r['decision']
        assert abs(r['target_USD'])<=.09*r['NAV']+1e-7
    for _,g in sample.groupby(['strategy','origin']):
        identities=[set(zip(z.ticker,z.side)) for _,z in g.groupby('arm')];assert len(identities)==4 and all(x==identities[0] for x in identities)
    for t in traces(run):
        if t.get('trace')!='FILL':continue
        assert t['origin']<=t['parent_decision']<=t['decision']<t['effective'] and t['posted']==t['effective']+3
        assert t['volume_available']<=t['decision'] and abs(t['quantity'])<=t['volume_cap'] and D(t['raw'])>0
    # Same two economic recipes: complete new chronological paths must reproduce Stage B.
    archived=pd.read_parquet(STAGE_B/'DAILY_NAV_EXPOSURE.parquet');new=d.loc[d.account_id.isin(archived.account_id)]
    a=archived.set_index(['account_id','date']);b=new.set_index(['account_id','date']);assert len(b)==8040
    for field in ['nav','cash','claims','price_pnl','action_pnl','commission','spread','impact','borrow']:
        differences=[abs(D(x)-D(y)) for x,y in zip(a[field],b.reindex(a.index)[field])];assert max(differences)<D('1e-7'),('STAGE_B_FULL_PATH_PARITY_HOLD',field,max(differences))
    for p,n in [('MICRO-CROSS-60',1900),('LONG-HORIZON-CROSS-60',901)]:assert events.loc[events.strategy.eq(p),'status'].eq('READY').sum()==n
    return {'G1':'PASS','G2':'PASS_CORE_ACCOUNT_INVARIANCE_BORROW_FIX','BIN_NET_DIAGNOSTIC_HOLD':True,'G3':'PASS','completed_accounts':80,'completed_sessions':1005,'accounting':checks,
        'all_order_and_fill_inventory':'PASS_ONLINE_ALL_AND_OFFLINE_ENDING','all_order_components':'PASS','source_forecast_and_common_direction':'PASS','full_stage_b_eight_path_parity':'PASS',
        'stage6':'HOLD_UNCHANGED','source_audit':verify_sources(run),'new_bytes':budget(run),'contract_version':c['version']}


def analyze(run: Path) -> tuple[list[dict],list[dict],list[dict],list[dict]]:
    d=pd.read_parquet(run/'DAILY_80_BOOK_NAV.parquet');orders=pd.read_csv(run/'COMPACT_ORDER_FUNNEL.csv');events=pd.read_parquet(run/'COMMON_SOURCE_OPPORTUNITIES.parquet')
    allocation=pd.read_parquet(run/'PAIRED_ALLOCATION_SUMMARY.parquet');stock=pd.read_parquet(run/'YEAR_STOCK_COMPONENTS.parquet')
    masks=dict(np.load(run/'PHYSICAL_COVERAGE_KEYS.npz',allow_pickle=False));risk=Inputs(STAGE_B)
    origin_year=np.asarray([pd.Timestamp(int(t)*60,unit='s',tz='UTC').strftime('%Y') for t in risk.data['origin']])
    special=[s for s in traces(run) if s.get('special')]
    for k in ['nav','cash','claims','restricted','physical_value','special_value','price_pnl','action_pnl','commission','spread','impact','borrow','funding']:
        d[k]=pd.to_numeric(col(d,k))
    records=[];years=[];coverage=[];side=[];stress=[];allrows=[]
    for policy_index,policy in enumerate(POLICIES):
        ev=events.loc[events.strategy.eq(policy)]
        for arm_index,arm in enumerate(ARMS):
            n=policy_index*4+arm_index;account=policy+'_'+arm;g=d.loc[d.account_id.eq(account)].sort_values('date');last=g.iloc[-1]
            metrics,_=performance(col(g,'nav').to_numpy(float),list(g.date));den=number(g.measurable_minutes.sum());active=number(g.active_measured_minutes.sum())
            oo=orders.loc[orders.account_id.eq(account)];turnover=number(oo.turnover.sum())
            for s in special:
                if s['account_id']==account:turnover+=abs(number(s['quantity']))*number(s['raw'])+np.sign(number(s['quantity']))*(number(s['spread'])+number(s['impact']))
            totalcost=sum(number(last[k]) for k in ['commission','spread','impact','borrow','funding']);friction=sum(number(last[k]) for k in ['commission','spread','impact'])
            gross=number(g.gross_fraction_minutes.sum())/den;covered=number(g.forecast_covered_gross_fraction_minutes.sum())/den;nonzero=int(g.invested_minutes.gt(0).sum())
            ss=stock.loc[stock.account_id.eq(account)].groupby('ticker')[list(COMPONENTS)].sum();ss['net']=ss.price+ss.actions-ss.commission-ss.spread-ss.impact-ss.borrow
            top=ss.loc[ss.net.gt(0),'net'].sort_values(ascending=False).head(2)
            before=100000.;gross_goal=.45 if policy in MICRO else .54
            record={'run_id':run.name,'case_id':run.name+'/'+account,'account_id':account,'strategy':policy,'arm':arm,'status':'COMPLETED',**metrics,
                'mean_RTH_gross':gross,'mean_RTH_long':number(g.long_fraction_minutes.sum())/den,'mean_RTH_short':number(g.short_fraction_minutes.sum())/den,'mean_RTH_net':number(g.net_fraction_minutes.sum())/den,
                'forecast_horizon_covered_gross':covered,'forecast_covered_any_time':number(g.forecast_covered_any_minutes.sum())/den,'forecast_covered_full_time':number(g.fully_forecast_covered_minutes.sum())/den,
                'mean_active_window_gross':number(g.active_gross_fraction_minutes.sum())/active if active else None,'RTH_minutes':int(g.rth_minutes.sum()),'measured_minutes':int(den),
                'unmeasurable_minutes':int(g.rth_minutes.sum())-int(den),'stale_mark_minutes':int(g.stale_inventory_minutes.sum()),'nonzero_sessions':nonzero,'nonzero_session_fraction':nonzero/len(g),
                'invested_RTH_fraction':number(g.invested_minutes.sum())/den,'mean_long_names':number(g.long_count_minutes.sum())/den,'mean_short_names':number(g.short_count_minutes.sum())/den,
                'near30_long_fraction':number(g.near30_long_minutes.sum())/den,'near30_short_fraction':number(g.near30_short_minutes.sum())/den,'near60_fraction':number(g.near60_gross_minutes.sum())/den,
                'mean_cash_USD':number(g.cash_dollar_minutes.sum())/den,'mean_end_cash_USD':number(g.cash.mean()),'mean_end_restricted_short_USD':number(g.restricted.mean()),'mean_free_cash_fraction':number(g.cash_free_fraction_minutes.sum())/den,
                **{k:number(g[k].max()) for k in ['max_gross','max_name','max_long','max_short','max_abs_net','max_cash_fraction','max_reserved_fraction']},
                'gross_breach_minutes':int(g.gross_above_60_minutes.sum()),'name_breach_minutes':int(g.name_above_9_minutes.sum()),
                'source_accepted':int(ev.status.eq('READY').sum()),'scheduled_events':len(ev),'orders':int(oo.orders.sum()),'zero_filled_orders':int(oo.zero.sum()),'positive_partial_orders':int(oo.partial.sum()),'fully_filled_orders':int(oo.full.sum()),'fill_portions':int(oo.portions.sum()),
                'turnover_USD':turnover,'turnover_over_mean_NAV':turnover/number(g.nav.mean()),'total_cost_USD':totalcost,'friction_USD':friction,
                **{k+'_USD':number(last[k]) for k in ['price_pnl','action_pnl','commission','spread','impact','borrow','funding']},
                'first_funded_session':str(g.loc[g.invested_minutes.gt(0),'date'].min()) if nonzero else None,'gross_reference':gross_goal,
                'occupancy_status':'PASS_REFERENCE' if gross>=gross_goal and (policy in MICRO or nonzero/len(g)>=.9) else 'OCCUPANCY_BELOW_REFERENCE',
                'top_positive_names':'|'.join(SYMBOLS[int(j)] for j in top.index),'top_two_positive_PnL':number(top.sum()),'net_without_own_top_two_NONEXECUTED':metrics['net_PnL_USD']-number(top.sum()),
                'BIN_NET_DIAGNOSTIC_HOLD':True,'LULL_BIN20':'UNAVAILABLE_ORIGINAL_THRESHOLD','conditional_shorts':True,'action_vintage':'RETROSPECTIVE_ORIGINAL_CONTRACT'}
            ret=col(g,'nav').to_numpy(float)/np.r_[100000.,col(g,'nav').to_numpy(float)[:-1]]-1
            record['mean_RTH_reserved_fraction']=.75*(record['mean_RTH_gross']-record['mean_RTH_net'])
            record['beta']='UNAVAILABLE_NOT_ESTIMATED_IN_PRIMARY_SCREEN'
            record['worst_5_session_return']=float(pd.Series(1+ret).rolling(5).apply(np.prod,raw=True).min()-1)
            grossyears=number(g.gross_dollar_minutes.sum())/(252*390);record['net_per_1M_gross_dollar_years_NONEXECUTED']=metrics['net_PnL_USD']*1e6/grossyears if grossyears>0 else None
            records.append(record)
            stress.append({'account_id':account,'scenario':'1.5X_UNCHANGED_PATH_EXECUTION_FRICTION','net_USD':metrics['net_PnL_USD']-.5*friction,'status':'NONEXECUTABLE_ANALYTICAL_SENSITIVITY_NO_REFUNDING_OR_NEW_FILLS'})
            for year,y in g.groupby(g.date.str[:4]):
                year=str(year);mm,_=performance(col(y,'nav').to_numpy(float),list(y.date),before);before=number(y.nav.iloc[-1]);minutes=number(y.measurable_minutes.sum())
                yy=origin_year==year;selected=masks['selected_long'][policy_index]|masks['selected_short'][policy_index];actual=(masks['filled'][n]&selected)>0
                reviewed=masks['existing_evaluation'][n]|actual;ey=ev.loc[ev.year.eq(year)];accepted=int(ey.status.eq('READY').sum())
                cov={'account_id':account,'strategy':policy,'arm':arm,'year':year,'source_accepted':accepted,'funded_review_events':int(reviewed[yy].sum()),'actual_selected_stock_fill_events':int(actual[yy].sum()),
                    'filled_selected_stock_keys':sum(int(v).bit_count() for v in (masks['filled'][n]&selected)[yy]),'existing_inventory_evaluated_events':int(masks['existing_evaluation'][n,yy].sum())}
                coverage.append(cov)
                years.append({'account_id':account,'strategy':policy,'arm':arm,'year':year,**mm,'mean_RTH_gross':number(y.gross_fraction_minutes.sum())/minutes,
                    'forecast_horizon_covered_gross':number(y.forecast_covered_gross_fraction_minutes.sum())/minutes,'nonzero_sessions':int(y.invested_minutes.gt(0).sum()),'measured_minutes':int(minutes),
                    'stale_mark_minutes':int(y.stale_inventory_minutes.sum()),'scheduled':len(ey),**cov})
                for label in ['LONG','SHORT']:
                    # Side totals are cumulative native ledger fields, with exact signed actions.
                    previous=g.loc[g.date<str(y.date.iloc[0])];old=previous.iloc[-1] if len(previous) else None
                    z={k:number(y.iloc[-1][label+'_'+k])-(number(old[label+'_'+k]) if old is not None else 0.) for k in ['price_PnL','action_PnL','cost']}
                    side.append({'account_id':account,'year':year,'side':label,**z,'net_USD':z['price_PnL']+z['action_PnL']-z['cost']})
    csv(run,'ALL_80_ACCOUNTS.csv',records);csv(run,'YEARLY_METRICS.csv',years);csv(run,'FUNDED_MODEL_COVERAGE.csv',coverage);csv(run,'YEAR_SIDE_ATTRIBUTION.csv',side);csv(run,'FIXED_PATH_COST_SENSITIVITY.csv',stress)
    return records,years,coverage,stock.to_dict('records')


def pair_and_rank(run: Path,records: list[dict],years: list[dict],coverage: list[dict],stockrows: list[dict]) -> tuple[list[dict],list[dict],list[dict]]:
    comparisons=[];annual=[];rank=[];stock=pd.DataFrame(stockrows);stock['net']=stock.price+stock.actions-stock.commission-stock.spread-stock.impact-stock.borrow
    allstock=stock.groupby(['account_id','ticker']).net.sum()
    physical=dict(np.load(run/'PHYSICAL_COVERAGE_KEYS.npz')) if (run/'PHYSICAL_COVERAGE_KEYS.npz').exists() else None
    keys=['net_PnL_USD','Sharpe','Sortino','drawdown_severity','ES95_loss','annual_volatility','mean_RTH_gross','forecast_horizon_covered_gross','total_cost_USD','turnover_USD','price_pnl_USD','action_pnl_USD']
    for policy in POLICIES:
        s=next(r for r in records if r['strategy']==policy and r['arm']=='S2C_RISK');local=[]
        for arm in ARMS[:3]:
            c=next(r for r in records if r['strategy']==policy and r['arm']==arm);row: dict={'strategy':policy,'control':arm};flags=[]
            for k in keys:
                row['S2C_'+k]=s[k];row['control_'+k]=c[k];row['delta_'+k]=s[k]-c[k] if s[k] is not None and c[k] is not None else None
            row['delta_DD_improve']=-row['delta_drawdown_severity'];row['delta_ES95_improve']=-row['delta_ES95_loss'];row['delta_cost_saving']=-row['delta_total_cost_USD']
            nearzero=c['mean_RTH_gross']<.0001 or s['mean_RTH_gross']<.0001
            relative=abs(row['delta_mean_RTH_gross'])/c['mean_RTH_gross'] if not nearzero else None
            row['gross_relative_difference']=relative
            grossok=relative is not None and abs(row['delta_mean_RTH_gross'])<=.02 and relative<=.05
            if nearzero:flags.append('NONCOMPARABLE_SPARSE')
            elif not grossok:flags.append('GROSS_MISMATCH')
            ccover=[v for v in coverage if v['account_id'] in (s['account_id'],c['account_id'])];sparse=any(v['funded_review_events']<12 for v in ccover) or min(s['forecast_horizon_covered_gross'],c['forecast_horizon_covered_gross'])<=0
            if sparse:flags.append('NOT_ENOUGH_FORECAST_COVERAGE')
            if s['occupancy_status']!='PASS_REFERENCE' or c['occupancy_status']!='PASS_REFERENCE':flags.append('OCCUPANCY_BELOW_REFERENCE')
            benefit=row['delta_net_PnL_USD']
            if benefit>0 and row['delta_cost_saving']>=.5*benefit:flags.append('COST_DRIVEN')
            if benefit>0 and row['delta_action_pnl_USD']>=.5*benefit:flags.append('ACTION_DRIVEN')
            for bad,label in [(row['delta_DD_improve']<0,'DRAWDOWN_WORSENED'),(row['delta_ES95_improve']<0,'ES95_WORSENED'),
                (row['delta_cost_saving']<0,'COST_INCREASED'),(row['delta_Sharpe'] is not None and row['delta_Sharpe']<0,'SHARPE_WORSENED'),
                (row['delta_Sortino'] is not None and row['delta_Sortino']<0,'SORTINO_WORSENED')]:
                if bad:flags.append(label)
            accounts=allstock.index.get_level_values('account_id')
            sx=allstock.loc[s['account_id']] if s['account_id'] in accounts else pd.Series(dtype=float)
            cx=allstock.loc[c['account_id']] if c['account_id'] in accounts else pd.Series(dtype=float)
            dd=sx.subtract(cx,fill_value=0).sort_values(ascending=False);positive=dd.loc[dd>0]
            row['top_two_positive_stock_delta']=float(positive.head(2).sum());row['total_positive_stock_delta']=float(positive.sum())
            row['top_two_delta_names']='|'.join(SYMBOLS[int(j)] for j in positive.head(2).index)
            if len(positive) and positive.head(2).sum()/positive.sum()>=.5:flags.append('TOP_NAMES_CONCENTRATED')
            positive_years=[];equal_yearwins=0
            for year in ['2021','2022','2023','2024']:
                sy=next(y for y in years if y['account_id']==s['account_id'] and y['year']==year);cy=next(y for y in years if y['account_id']==c['account_id'] and y['year']==year)
                annualrow: dict={'strategy':policy,'control':arm,'year':year}
                for k in ['net_PnL_USD','Sharpe','Sortino','drawdown_severity','ES95_loss','mean_RTH_gross','forecast_horizon_covered_gross']:
                    annualrow['delta_'+k]=sy[k]-cy[k] if sy[k] is not None and cy[k] is not None else None
                annual.append(annualrow);value=annualrow['delta_net_PnL_USD'];positive_years.append(max(0.,value));equal_yearwins+=value>0
            if sum(positive_years)>0 and max(positive_years)/sum(positive_years)>.5:flags.append('YEAR_CONCENTRATED')
            row['positive_net_years']=int(equal_yearwins);row['source_opportunities_matched']=True;row['exposure_comparable']=grossok;row['forecast_coverage_sufficient']=not sparse
            row['coverage_table']='FUNDED_MODEL_COVERAGE.csv; all four years, actual fills and held evaluations separate'
            row['minimum_year_funded_reviews']=min(v['funded_review_events'] for v in ccover)
            row['physical_unsampled_cause_detail']='UNOBSERVABLE_FROM_REDUCED_GRAIN; aggregate bands/rounding/caps and bounded exact traces supplied'
            if physical is not None:
                group=POLICIES.index(policy);selected=physical['selected_long'][group]|physical['selected_short'][group]
                fs=physical['filled'][group*4+3]&selected;fc=physical['filled'][group*4+ARMS.index(arm)]&selected
                different=sum(int(v).bit_count() for v in fs^fc);union=sum(int(v).bit_count() for v in fs|fc)
                row['S2C_filled_selected_stock_keys']=sum(int(v).bit_count() for v in fs)
                row['control_filled_selected_stock_keys']=sum(int(v).bit_count() for v in fc)
                row['asymmetric_selected_fill_keys']=different;row['asymmetric_key_fraction']=different/union if union else None
                if different:flags.append('ASYMMETRIC_PHYSICAL_SIZE_AND_FILL_PATHS')
            row['risk_only']=benefit<=0 and any(row[k] is not None and row[k]>0 for k in ['delta_Sharpe','delta_Sortino','delta_DD_improve','delta_ES95_improve'])
            flags.append('LULL_BIN_NET_UNAVAILABLE');row['flags']='|'.join(flags);row['status']='PAIRED_DESCRIPTIVE_VALID' if grossok and not sparse else 'HOLD_COMPARABILITY'
            comparisons.append(row);local.append(row)
        beaten=[v for v in local if v['delta_net_PnL_USD']>0];good=all(v['status']=='PAIRED_DESCRIPTIVE_VALID' for v in local)
        riskA=any((v['delta_Sharpe'] is not None and v['delta_Sharpe']>0) or v['delta_DD_improve']>0 for v in beaten)
        riskB=any(any(v[k] is not None and v[k]>0 for k in ['delta_Sharpe','delta_Sortino','delta_DD_improve','delta_ES95_improve']) for v in beaten)
        tier='HOLD_COMPARABILITY' if not good else 'TIER_A_MULTI_CONTROL' if len(beaten)>=2 and riskA else 'TIER_B_SINGLE_CONTROL' if len(beaten)==1 and riskB else 'TIER_C_NO_ECONOMIC_NET_BENEFIT' if len(beaten)==0 else 'HOLD_RISK_EVIDENCE'
        allarms=[r for r in records if r['strategy']==policy];safety=any(v['drawdown_severity']>=.5 or v['friction_USD']>=50000 for v in allarms)
        rank.append({'strategy':policy,'tier':tier,'positive_net_controls':len(beaten),'positive_Sharpe_controls':sum(v['delta_Sharpe'] is not None and v['delta_Sharpe']>0 for v in local),
            'median_deltaNet_over_initial100k':float(np.median([v['delta_net_PnL_USD'] for v in local]))/100000,'positive_net_years_vs_EQUAL':local[0]['positive_net_years'],
            'deltaSharpe_vs_EQUAL':local[0]['delta_Sharpe'],'deltaDD_improve_vs_EQUAL':local[0]['delta_DD_improve'],
            'S2C_mean_gross':s['mean_RTH_gross'],'S2C_forecast_covered_gross':s['forecast_horizon_covered_gross'],'S2C_absolute_net_USD_CONTEXT_ONLY':s['net_PnL_USD'],
            **{'deltaNet_vs_'+v['control']:v['delta_net_PnL_USD'] for v in local},'max_deltaSharpe':max((v['delta_Sharpe'] for v in local if v['delta_Sharpe'] is not None),default=None),
            'max_DD_improvement':max(v['delta_DD_improve'] for v in local),'safety':'SAFETY_OR_EXECUTION_HOLD' if safety else 'NO_PREDECLARED_SAFETY_HOLD',
            'flags':'|'.join(sorted(set(flag for v in local for flag in v['flags'].split('|'))))})
    order={'TIER_A_MULTI_CONTROL':0,'TIER_B_SINGLE_CONTROL':1,'TIER_C_NO_ECONOMIC_NET_BENEFIT':2,'HOLD_RISK_EVIDENCE':3,'HOLD_COMPARABILITY':4}
    rank.sort(key=lambda r:(order[r['tier']],-r['positive_net_controls'],-r['positive_Sharpe_controls'],-r['median_deltaNet_over_initial100k'],-r['positive_net_years_vs_EQUAL'],r['strategy']))
    for n,r in enumerate(rank):r['rank']=n+1
    eligibleA=[r for r in rank if r['tier']=='TIER_A_MULTI_CONTROL' and r['safety']=='NO_PREDECLARED_SAFETY_HOLD'];shortlist=eligibleA[:5]
    if len(eligibleA)<3:shortlist+=(r for r in rank if r['tier']=='TIER_B_SINGLE_CONTROL' and r['safety']=='NO_PREDECLARED_SAFETY_HOLD')
    shortlist=list(shortlist)[:5]
    csv(run,'ALL_60_PAIRED_S2C_COMPARISONS.csv',comparisons);csv(run,'ANNUAL_PAIRED_DELTAS.csv',annual);csv(run,'STRATEGY_RANKING.csv',rank)
    return comparisons,rank,shortlist


def diagnostics(run: Path) -> None:
    daily=pd.read_parquet(run/'DAILY_80_BOOK_NAV.parquet');totals=pd.read_csv(run/'BIN_COMPONENT_TOTALS.csv');bridges=[]
    for account,g in daily.groupby('account_id'):
        x=totals.loc[totals.account_id.eq(account)];summed=x[list(COMPONENTS)].sum();last=g.iloc[-1];res=[]
        for name,field in zip(COMPONENTS,['price_pnl','action_pnl','commission','spread','impact','borrow']):res.append(number(last[field])-number(summed[name]))
        bridges.append({'account_id':account,'source_net':number(last.nav)-100000,'reconstructed_component_net':number(summed.price+summed.actions-summed.commission-summed.spread-summed.impact-summed.borrow),
            'maximum_component_residual':max(abs(v) for v in res),'net_bin_status':'BIN_NET_DIAGNOSTIC_HOLD','unknown_economic_bin_fraction':1.,'borrow_timing':'PASS_VALIDATED_SEPARATELY','no_per_bin_PnL':'SUPPRESSED'})
    csv(run,'FULL_BIN_ATTRIBUTION_BRIDGE.csv',bridges)
    events=pd.read_parquet(run/'COMMON_SOURCE_OPPORTUNITIES.parquet');funnel=[]
    for (policy,year),g in events.groupby(['strategy','year']):
        primary=g.primary_failure.value_counts();assert int(primary.sum())==len(g)
        for reason,count in primary.items():funnel.append({'strategy':policy,'year':year,'grain':'EXCLUSIVE_PRIMARY','reason':reason,'count':int(count),'scheduled':len(g)})
        for reason,count in g.loc[g.reasons.ne(''),'reasons'].str.split('|').explode().value_counts().items():funnel.append({'strategy':policy,'year':year,'grain':'OVERLAPPING_DO_NOT_SUM','reason':reason,'count':int(count),'scheduled':len(g)})
    csv(run,'COMPACT_SOURCE_FUNNEL.csv',funnel)
    # Actual signed-selection overlap, not a post-result diversity ranking rule.
    keys=dict(np.load(run/'PHYSICAL_COVERAGE_KEYS.npz'));overlap=[]
    for a,p in enumerate(POLICIES):
        for b,q in enumerate(POLICIES[a+1:],a+1):
            la=keys['selected_long'][a];sa=keys['selected_short'][a];lb=keys['selected_long'][b];sb=keys['selected_short'][b];common=(la!=0)&(lb!=0)
            n=int(common.sum());shared=sum(int(x).bit_count()+int(y).bit_count() for x,y in zip((la&lb)[common],(sa&sb)[common]))
            overlap.append({'policy_a':p,'policy_b':q,'common_admitted_origins':n,'mean_same_side_overlap_fraction':shared/(10*n) if n else None,'not_a_ranking_tiebreak':True})
    csv(run,'DIRECTIONAL_OVERLAP.csv',overlap)
    # Genuine matured endpoint outcomes are read only AFTER execution and never gate entries.
    geo=pd.read_parquet(CACHE/'movement_geometry.parquet');moves=np.load(CACHE/'matured_source_moves.npy',mmap_mode='r');risk=Inputs(STAGE_B)
    geometry={epoch(t):(i,epoch(end)) for i,(t,end) in enumerate(zip(geo.origin_id,geo.exit_end_utc))};out={}
    for r in events.loc[events.status.eq('READY')].to_dict('records'):
        origin=int(r['origin']);i=risk.index[origin];pair=geometry.get(origin)
        if pair is None or pair[1]>=epoch('2025-01-01T00:00:00+00:00'):continue
        for name in r['selected'].split('|'):
            j=SYMBOLS.index(name.split(':')[0]);actual=float(abs(moves[pair[0],j]));pred=float(risk.data['magnitude'][i,j]);ref=float(risk.data['b'][i,j]);state='BELOW_ORIGINAL_MEDIAN' if pred<ref else 'AT_OR_ABOVE_ORIGINAL_MEDIAN'
            if not np.isfinite(actual):continue
            key=(r['strategy'],r['year'],state)
            if key not in out:out[key]=dict(count=0,predicted_abs_log_sum=0.,realized_endpoint_abs_log_sum=0.,absolute_error_sum=0.)
            out[key]['count']+=1;out[key]['predicted_abs_log_sum']+=pred;out[key]['realized_endpoint_abs_log_sum']+=actual;out[key]['absolute_error_sum']+=abs(pred-actual)
    csv(run,'GENUINE_ENDPOINT_MAGNITUDE_DIAGNOSTICS.csv',[{'strategy':p,'year':y,'state':s,**v,'units':'ABSOLUTE_LOG_RETURN_FRACTION','scope':'POST_HOC_LABEL_DIAGNOSTIC_NO_DIRECTION_OR_ENTRY_USE','BIN20':'ORIGINAL_LULL_BIN20_UNAVAILABLE'} for (p,y,s),v in out.items()])
    gap_followthrough_examples(run)


def gap_followthrough_examples(run: Path) -> None:
    """Bounded, predetermined real-source h diagnostics; no scores are reselected."""
    dates=['2021-01-04','2022-01-03','2023-01-03','2024-01-02','2022-06-06','2022-08-25','2024-07-15','2021-06-03']
    calendar=RawMarket().clock.calendar;facts=json.loads(Path('configs/hf1m_p019_verified_event_facts_v1.json').read_text())['events'];rows=[]
    for date in dates:
        previous=str(calendar.loc[:date].index[-2])[:10];days=list(RawMarket(first=previous,last=date).days());assert len(days)==2
        before,day=days;ratio=np.ones(20)
        for f in facts:
            if f['kind']=='SPLIT' and f['date']==date:ratio[SYMBOLS.index(f['ticker'])]=float(f['factor_denominator'])
        for offset in [60,240]:
            if offset>=len(day.starts):continue
            for j,symbol in enumerate(SYMBOLS):
                good=bool(before.valid[-1,j] and day.valid[0,j] and day.valid[offset-1,j] and day.valid[59,j])
                rows.append({'date':date,'ticker':symbol,'origin':int(day.starts[0])+offset,'gap_split_consistent':float(np.log(day.opens[0,j]*ratio[j]/before.closes[-1,j])) if good else None,
                    'first_hour_log_return':float(np.log(day.closes[59,j]/day.opens[0,j])) if good else None,
                    'open_to_cutoff_h_log_return':float(np.log(day.closes[offset-1,j]/day.opens[0,j])) if good else None,
                    'split_factor_today':ratio[j],'source_SHA_lineage':day.source_hash,
                    'action_note':'MRK_OGN_NATIVE_DISTRIBUTION_NOT_ALPHA' if symbol=='MRK' and date=='2021-06-03' else 'VERIFIED_SPLIT' if ratio[j]!=1 else 'NONE',
                    'scope':'REAL_ARCHIVED_ENDPOINTS; h_DIAGNOSTIC_NOT_LULL_M04_SCORE_MULTIPLIER'})
    pd.DataFrame(rows).to_parquet(run/'BOUNDED_GAP_AND_FOLLOWTHROUGH.parquet',index=False,compression='zstd')


def report(run: Path) -> None:
    qa=verify(run);records,years,coverage,stock=analyze(run);comparisons,ranking,shortlist=pair_and_rank(run,records,years,coverage,stock);diagnostics(run)
    qa['paired_comparisons']=60;qa['registered_policies']=20;qa['shortlist_count']=len(shortlist);publish(run/'QA_AND_GATES.json',qa)
    csv(run,'ACCOUNTING_RECONCILIATION.csv',qa['accounting'])
    text='# Exploratory incremental S2-C ranking\n\nAll80 actual accounts completed. Ranking uses within-strategy deltas, never absolute profits. All full three-control patterns remain visible; lower losses qualify.\n\n'
    text+='| Rank | Strategy | Tier | ΔNet EQUAL / ROLLING / EWMA | S2C gross / fresh-model gross | Safety |\n|---:|---|---|---:|---:|---|\n'
    for r in ranking:text+=f"| {r['rank']} | {r['strategy']} | {r['tier']} | {r['deltaNet_vs_EQUAL']:+.2f} / {r['deltaNet_vs_ROLLING_RISK']:+.2f} / {r['deltaNet_vs_EWMA_RISK']:+.2f} | {r['S2C_mean_gross']:.2%} / {r['S2C_forecast_covered_gross']:.2%} | {r['safety']} |\n"
    text+='\n## Follow-up shortlist (not financed recommendations)\n\n'
    if not shortlist:text+='No candidates meet the frozen evidence and safety conditions.\n'
    for r in shortlist:
        text+=f"- **{r['strategy']}** — {r['tier']}; positive net against {r['positive_net_controls']}/3 controls; positive Sharpe against {r['positive_Sharpe_controls']}/3; EQUAL annual net wins {r['positive_net_years_vs_EQUAL']}/4. Flags: {r['flags']}.\n"
    text+='\nDD/ES/Sortino/cost changes, including worsened metrics, are in ALL_60_PAIRED_S2C_COMPARISONS. Tier retention is not a safety clearance. Policies with50% drawdown or >=$50k modeled execution friction in any arm retain their tier but are excluded from financed follow-up recommendations. Source/forecast exposure mismatch cannot be normalized away.\n'
    (run/'SHORTLIST_INCREMENTAL_S2C.md').write_text(text)
    interpretation='''# Scientific interpretation

G1 source/causal mechanics and G2 core economic invariance pass; full G3 accounting passes only when QA_AND_GATES exists with PASS. Eighty separate continuous100k books are not a funded ensemble. No strategy, clock, cost or weight was retuned after full results. Both original Stage B recipes reproduce their frozen full daily economic paths within1e-7USD; original artifacts remain unchanged.

The shortlist is selected solely from S2-C-minus-control net/risk differences with the frozen2pp/5% gross comparability screens. Absolute losses do not disqualify an incremental benefit. Positive net improvements may be COST_DRIVEN, ACTION_DRIVEN, TOP_NAMES_CONCENTRATED or YEAR_CONCENTRATED; these are weakness flags and must be read with all three comparator rows. RISK_ONLY is distinct from a dollar gain. A strong baseline does not earn a higher rank by being profitable. Similar gross does not prove equal risk or identical physical fills.

Source selection is availability-conditioned and shared across four arms. Different positive q, share rounding, band decisions and cap headroom cause different actual turnover and costs. Full source/opportunity masks, funded-review versus actual selected-stock-fill counts, online independent fill/split inventory and all-order component reconciliation, rolling all-order SHA and bounded late/partial/zero/cap/action traces establish these are funded physical simulations. Full minute journals and copied raw prices are intentionally absent. Every 1,005-session book retains its zero/inactive days; received/stale/unknown minute denominators are explicit. A reference exposure miss is OCCUPANCY_BELOW_REFERENCE, not a deleted policy.

The bin borrow defect is corrected in a diagnostic-only pending-interval ledger, retaining precisely the original economic flush and funding timing. Known ordinary borrow remains with the old state until a legitimate created source-order update. Band-suppressed reviews preserve binding bins, while fresh-current-review horizon exposure is reported separately. Price/action economic association is less definite than account totals: received-mark boundary state is not a unique physical lot attribution and OGN has no genuine S2-C key. Therefore BIN_NET_DIAGNOSTIC_HOLD remains: per-bin net/price P&L and bin-based shortlist inputs are suppressed. FULL_BIN_ATTRIBUTION_BRIDGE proves component totals only; VALIDATED_BIN_BORROW_ONLY is the narrow validated exception. Original Stage B bins are not relabeled corrected. Original median and continuous calibrated forecasts support q/weight/source-count diagnostics; genuine240minute endpoints are post-hoc labels only. No original20th/80th threshold is supplied, no new outcome quantiles or bin-based trading rules are invented.

Daily signals use prior completed split-consistent observations. VWAP is a bar typical-price/observed-volume proxy, not trade-level true VWAP. Raw and split-consistent signal prices are distinct from physical raw-share fills. Native signed dividends/dividend-in-lieu, split shares/basis, OGN distribution/conditional quote CIL and end2024 open claims/inventory are retained. Corporate-action discontinuities and retrospective source vintage remain limitations; signed action credits are never standalone predictive alpha. No historical quotes, locates or missing forecasts are fabricated; shorts and150% restricted collateral use the original conditional research assumption. No certified historical NBBO or actual provider delivery timestamps are available. Costs are modeled raw-print concessions. Stress results assume unchanged orders and are explicitly NONEXECUTABLE when funding would change.

The frozen S2-C forecasts240scheduled-XNYS-minute endpoint absolute log return, not direction, IV or full multiweek variance. High multiday gross and months-long inventory do not equal full-hold model-risk coverage. Every policy's annual source/funded and fresh-horizon exposure is supplied; late-year experience cannot masquerade as four-year validation. Eighty reconciled books alone do not validate predictor superiority.

F21–F24 is a repeatedly inspected20-survivor sample; twenty related families are strongly selected/correlated hypotheses. No iid trade significance, untouched OOS confirmation, independent Stage6 execution audit or live broker fills are claimed. Stage6 remains HOLD. Future confirmation proposal (NOT RUN): freeze the complete selected candidate recipes and allocation rules, seek independently lawful point-in-time data/short-action validation and an untouched later period or separately predefined universe, then test the same incremental comparator pattern with dependence-aware uncertainty. No further optimization on these2021–2024 results.
'''
    (run/'SCIENTIFIC_INTERPRETATION.md').write_text(interpretation)
    (run/'FORECAST_LULL_DIAGNOSTICS.md').write_text('''# Forecast and lull diagnostics

Original F21–F24 C-A FT16/CLOCK/C3 endpoint absolute log-return forecasts, b/floor and clipping are unchanged. PAiRED_ALLOCATION_SUMMARY contains per-policy/arm/year/stock original-median state counts, sum/square/min/max q, clip counts, summed target absolute weight, actual band/order and existing-inventory evaluation counts. No forecast sign enters direction. GENuINE_ENDPOINT_MAGNITUDE_DIAGNOSTICS joins only genuine original exact-origin matured observations after execution; missing or post2024 endpoints are omitted from diagnostic denominators, never from NAV or entry eligibility. Units are absolute natural-log-return fractions.

ORIGINAL_LULL_BIN20_UNAVAILABLE; original causal prefix median is the sole primary descriptive threshold. No hindsight20/80 bin is labeled original. BIN_NET_DIAGNOSTIC_HOLD: no per-bin net/price P&L benefit claim or shortlist input. Ordinary borrow timing is separately validated; special actions are unknown and long holds can be outside the240minute horizon. The total-component bridge is not a causal bin certificate.
''')
    pack(run)
