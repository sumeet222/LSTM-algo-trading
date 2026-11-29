"""All absolute accounts and mechanism deltas, with no winner-only selection."""
from __future__ import annotations
from collections import Counter,defaultdict
from pathlib import Path
import json
import numpy as np
import pandas as pd

from ..high_exposure_v1.book import D
from ..final3_risk_attribution.metrics import performance
from ..stage012.model_registry import SYMBOLS
from .common import PRIOR,ANCHORS,write_json
from .engine import Engine


def numeric(g: pd.DataFrame,k: str) -> np.ndarray:
    return pd.to_numeric(g[k]).to_numpy(float)


def summary(g: pd.DataFrame,initial: float=100000.) -> dict:
    g=g.sort_values('date');last=g.iloc[-1];metrics,_=performance(numeric(g,'nav'),g.date.tolist(),initial)
    den=float(g.measurable_minutes.sum());active=float(g.active_measured_minutes.sum())
    result={**metrics,'mean_RTH_gross':float(g.gross_fraction_minutes.sum()/den) if den else None,'mean_RTH_net':float(g.net_fraction_minutes.sum()/den) if den else None,'mean_RTH_long':float(g.long_fraction_minutes.sum()/den) if den else None,'mean_RTH_short':float(g.short_fraction_minutes.sum()/den) if den else None,'forecast_horizon_covered_gross':float(g.forecast_covered_gross_fraction_minutes.sum()/den) if den else None,'mean_active_window_gross':float(g.active_gross_fraction_minutes.sum()/active) if active else None,'RTH_minutes':int(g.rth_minutes.sum()),'measured_minutes':int(den),'stale_mark_minutes':int(g.stale_inventory_minutes.sum()),'unmeasurable_minutes':int(g.rth_minutes.sum())-int(den),'nonzero_sessions':int(g.invested_minutes.gt(0).sum()),'zero_inventory_sessions':int(g.invested_minutes.eq(0).sum()),'mean_long_names':float(g.long_count_minutes.sum()/den) if den else None,'mean_short_names':float(g.short_count_minutes.sum()/den) if den else None,'mean_cash_USD':float(g.cash_dollar_minutes.sum()/den) if den else None,'mean_end_reserved_short_USD':float(pd.to_numeric(g.restricted).mean()),'cash_end_USD':float(last.cash),'claims_end_USD':float(last.claims),'open_names_end':int(last.physical_names),'market_beta':'UNAVAILABLE_NO_CERTIFIED_BROAD_MARKET_BENCHMARK_IN_THIS_SCOPE','side_beta':'UNAVAILABLE_NO_CERTIFIED_BROAD_MARKET_BENCHMARK_IN_THIS_SCOPE'}
    for k in ['price_pnl','action_pnl','commission','spread','impact','borrow','funding']:result[k+'_USD']=float(last[k])
    result['total_cost_USD']=sum(result[k+'_USD'] for k in ['commission','spread','impact','borrow','funding']);result['friction_USD']=sum(result[k+'_USD'] for k in ['commission','spread','impact'])
    dollars=float(g.gross_dollar_minutes.sum())/(252*390);result['gross_dollar_years']=dollars;result['net_per_1M_gross_dollar_years']=metrics['net_PnL_USD']*1e6/dollars if dollars>=1000 else None;result['gross_efficiency_status']='NONEXECUTED_RATIO_NOT_ANOTHER_BOOK' if dollars>=1000 else 'UNSTABLE_DENOMINATOR'
    for k in ['max_gross','max_name','max_long','max_short','max_abs_net','max_cash_fraction','max_reserved_fraction']:result[k]=float(g[k].max())
    return result


def reconcile(engine: Engine) -> dict:
    maximum=D(0);daily=engine.days
    for row in daily:
        costs=sum((D(row[k]) for k in ['commission','spread','impact','borrow','funding']),D(0));nav=D(row['nav'])
        bridge=nav-100000-D(row['price_pnl'])-D(row['action_pnl'])+costs
        balance=nav-D(row['cash'])-D(row['claims'])-D(row['physical_value'])-D(row['special_value'])
        sides=sum((D(row[s+'_price_PnL'])+D(row[s+'_action_PnL'])-D(row[s+'_cost']) for s in ['LONG','SHORT']),D(0))
        residual=max(abs(bridge),abs(balance),abs(sides-nav+100000));maximum=max(maximum,residual)
        if residual>D('1e-7') or nav<=0:raise AssertionError('G_ECON_DAILY_HOLD '+row['account_id']+' '+row['date'])
    for n,b in enumerate(engine.books):assert np.array_equal(engine.audit_quantity[n],b.quantity)
    return {'status':'PASS','accounts':engine.N,'daily_rows':len(daily),'maximum_financial_residual_USD':str(maximum),'all_fill_split_quantity_and_order_components':'PASS_NATIVE_ONLINE_AND_ENDING','open_inventory':[{ 'account_id':b.account_id,'quantity':b.quantity,'claims':b.claims,'special_native':str(b.special)} for b in engine.books]}


def report(run: Path,core: Engine,model: Engine | None,data: dict,model_rows: list[dict],qa: dict) -> None:
    engines=[core]+([model] if model is not None else []);accounts=[];year_rows=[];statuses=[];all_daily=[];daily_by_id={};samples=defaultdict(list)
    qa['accounting']=[reconcile(e) for e in engines];qa['G_ECON']='PASS_ALL_NEW_ACCOUNTS';qa['decision_ledger_schema']='account index + exact origin + causal status + Q + signed candidate masks + NONEXECUTED shadow requested shares';qa['decision_ledgers']={};qa['book_indices']={}
    for phase,e in zip(['T1_T5_T4','T2_T3'],engines):
        d=pd.DataFrame(e.days);all_daily.append(d);qa['decision_ledgers'][phase]=e.ledger;qa['book_indices'][phase]=[b.account_id for b in e.books]
        for z in e.samples:
            reason=str(z.get('last_constraint',z.get('trace','NATIVE')))
            if len(samples[reason])<20:samples[reason].append(z)
        for n,b in enumerate(e.books):
            arm=e.arms[n];g=d.loc[d.account_id.eq(b.account_id)].sort_values('date');daily_by_id[b.account_id]=g;row=summary(g);orders=[(key,agg) for key,agg in e.order_agg.items() if key[0]==n]
            row.update({'account_id':b.account_id,'anchor':arm.anchor,'variant':arm.name,'family':arm.kind,'status':'COMPLETE_EXPLORATORY','period':'2022-2024' if arm.kind=='MODEL' else '2021-2024','origin':'NEW_FUNDED_SIMULATION','source_run':run.name,'source_opportunity':'r2 causal shadow intent; own execution constraints separate' if arm.kind!='MODEL' else 'causal features, no target completeness gate','forecast_coverage_basis':'fresh original forecasts received for held names at valid review; not a bin net or full-hold risk claim','horizon':'HORIZON_MISMATCH' if b.retail else '240MIN_TARGET_VS_ACTUAL_INTRADAY_HOLD','first_funded_date':g.loc[g.invested_minutes.gt(0),'date'].min() if g.invested_minutes.gt(0).any() else None,**e.age_summary(n)})
            row['orders']=int(sum(x['orders'] for _,x in orders));row['fill_portions']=int(sum(x['portions'] for _,x in orders));row['zero_filled_orders']=int(sum(x['zero'] for _,x in orders));row['partial_orders']=int(sum(x['partial'] for _,x in orders));row['turnover_USD']=float(sum(x['turnover'] for _,x in orders))
            special=[s for s in e.samples if s.get('account_id')==b.account_id and s.get('special')]
            row['special_turnover_provenance']='Native special disposal retained; full ordinary turnover plus bounded native special trace, special aggregate not separately certified'
            for reason in ['DEFERRED_DISCRETIONARY','REVIEW_PERMITTED','HOLD_STATE_REFERENCE','HOLD_SIGNED_HISTORY','HOLD_CURRENT_COVARIANCE','OWN_IN_FLIGHT_OR_LOCK']:
                row[reason+'_events']=sum(v for (idx,_,r),v in e.review_counts.items() if idx==n and r==reason)
            row['scheduled_review_events']=sum(v for (idx,_,_),v in e.review_counts.items() if idx==n);row['forced_exit_orders']=sum(x['orders'] for key,x in orders if key[2] in ['HARD_RISK','CARRY_LIQUIDATION','SCHEDULED_FLAT','NOMINAL_ENDPOINT_EXIT'])
            row['safety']='HIGH_LOSS_OR_FRICTION' if row['drawdown_severity']>=.5 or row['friction_USD']>=50000 or row['total_cost_USD']>50000 else 'NO_THRESHOLD_BREACH_NOT_FINANCING_CLEARANCE'
            accounts.append(row);statuses.append({'ID':arm.kind if arm.kind!='MODEL' else 'T3-lite' if arm.name=='FOUR-CLASS' else 'T2-lite','anchor':arm.anchor,'arm':arm.name,'status':'COMPLETE_EXPLORATORY','period':row['period'],'funded_sessions':row['nonzero_sessions'],'book':b.account_id,'reason':row['horizon']})
            previous=100000.
            for year,y in g.groupby(g.date.str[:4]):
                mm=summary(y,previous);previous=float(y.nav.iloc[-1]);yr={'row_type':'ACCOUNT_YEAR','account_id':b.account_id,'anchor':arm.anchor,'variant':arm.name,'family':arm.kind,'year':year,**mm}
                for (idx,yy,reason),count in e.review_counts.items():
                    if idx==n and yy==year:yr['events_'+reason]=count
                year_rows.append(yr)
                for side in ['LONG','SHORT']:
                    before=g.loc[g.date.lt(str(y.date.iloc[0]))].tail(1)
                    record: dict[str,str|float]={'row_type':'SIDE_YEAR','account_id':b.account_id,'year':year,'side':side}
                    for field in ['price_PnL','action_PnL','cost']:
                        col=side+'_'+field;start=float(before.iloc[0][col]) if len(before) else 0.;record[field]=float(y.iloc[-1][col])-start
                    year_rows.append(record)
            for (account,year,j),components in e.per_stock_year.items():
                if account==b.account_id:year_rows.append({'row_type':'STOCK_YEAR','account_id':account,'year':year,'ticker':SYMBOLS[j],**dict(zip(['price','actions','commission','spread','impact','borrow'],map(float,components)))})
    qa['bounded_native_examples_by_failure_class']=dict(samples)
    # Reuse exact frozen controls by path/hash; no duplicate controls in new daily table.
    old=pd.read_csv(PRIOR/'ALL_80_ACCOUNTS.csv');oldyears=pd.read_csv(PRIOR/'YEARLY_METRICS.csv');old_daily=pd.read_parquet(PRIOR/'DAILY_80_BOOK_NAV.parquet',filters=[('strategy','in',list(ANCHORS))])
    for anchor in ANCHORS:
        for arm in ['EQUAL','ROLLING_RISK','EWMA_RISK','S2C_RISK']:
            s=old.loc[old.strategy.eq(anchor)&old.arm.eq(arm)].iloc[0].to_dict();account=anchor+'_'+arm;s.update({'account_id':account,'anchor':anchor,'variant':'ALWAYS-'+('S2C' if arm=='S2C_RISK' else arm),'family':'REFERENCE','status':'REUSED_LOCKED','period':'2021-2024','origin':'IMMUTABLE_R2_CONTROL_POINTER','source_run':str(PRIOR),'forecast_coverage_basis':'original r2 accepted-basket review horizon; different coverage instrumentation noted','safety':'HIGH_LOSS_OR_FRICTION' if s['drawdown_severity']>=.5 or s['friction_USD']>=50000 or s['total_cost_USD']>50000 else 'NO_THRESHOLD_BREACH_NOT_FINANCING_CLEARANCE'})
            accounts.append(s);daily_by_id[account]=old_daily.loc[old_daily.account_id.eq(account)].copy()
            for yy in oldyears.loc[oldyears.account_id.eq(account)].to_dict('records'):year_rows.append({'row_type':'ACCOUNT_YEAR','anchor':anchor,'variant':s['variant'],'family':'REFERENCE','origin':'REUSED_POINTER',**yy})
            statuses.append({'ID':'T1/T5/T4_REFERENCE','anchor':anchor,'arm':s['variant'],'status':'REUSED_LOCKED','period':'2021-2024','book':account,'reason':'exact native control15-session order/money parity; same locked source/financial engine; no full rerun'})
    by_id={r['account_id']:r for r in accounts};pairs=[]
    def pair(treatment: str,control: str,estimand: str) -> None:
        a=by_id[treatment];b=by_id[control];r={'treatment':treatment,'control':control,'estimand':estimand,'period':a['period'],'treatment_net_USD':a['net_PnL_USD'],'control_net_USD':b['net_PnL_USD'],'delta_net_USD':a['net_PnL_USD']-b['net_PnL_USD'],'treatment_gross':a['mean_RTH_gross'],'control_gross':b['mean_RTH_gross']}
        for metric in ['Sharpe','Sortino','mean_RTH_gross','mean_RTH_net','turnover_USD','total_cost_USD','price_pnl_USD','action_pnl_USD','forecast_horizon_covered_gross']:
            av=a.get(metric);bv=b.get(metric);r['delta_'+metric]=av-bv if av is not None and bv is not None and np.isfinite(av) and np.isfinite(bv) else None
        for metric in ['drawdown_severity','ES95_loss','ES99_loss']:r['delta_'+metric+'_improve']=b[metric]-a[metric]
        flags=['EXPLORATORY_PRIOR_SELECTED_ANCHORS','BIN_NET_HOLD']
        if abs(r['treatment_gross']-r['control_gross'])>.02 or abs(r['treatment_gross']-r['control_gross'])/max(r['control_gross'],1e-12)>.05:flags.append('ACTIVITY_OR_GROSS_CHANGED')
        if r['delta_net_USD']>0 and r['delta_total_cost_USD'] is not None and -r['delta_total_cost_USD']>.5*r['delta_net_USD']:flags.append('COST_SAVING_DOMINATES_NET_DELTA')
        if a['safety']=='HIGH_LOSS_OR_FRICTION' or b['safety']=='HIGH_LOSS_OR_FRICTION':flags.append('HIGH_LOSS_OR_FRICTION')
        if any(r['delta_'+m+'_improve']<0 for m in ['drawdown_severity','ES95_loss','ES99_loss']):flags.append('AT_LEAST_ONE_DOWNSIDE_METRIC_WORSE')
        if a['forecast_coverage_basis']!=b['forecast_coverage_basis']:flags.append('FORECAST_COVERAGE_BASIS_DIFFERS_NOT_A_BINDING_LOT_ABLATION')
        r['flags']='|'.join(flags);pairs.append(r)
        ga=daily_by_id[treatment].sort_values('date');gb=daily_by_id[control].sort_values('date');da=numeric(ga,'nav')-np.r_[100000.,numeric(ga,'nav')[:-1]];db=numeric(gb,'nav')-np.r_[100000.,numeric(gb,'nav')[:-1]]
        assert ga.date.tolist()==gb.date.tolist()
        aa=pd.Series(da,index=ga.date.str[:7]);bb=pd.Series(db,index=gb.date.str[:7]);months=(aa-bb).groupby(level=0).sum()
        for month,delta in months.items():year_rows.append({'row_type':'PAIRED_MONTH_BLOCK_DESCRIPTIVE','treatment':treatment,'control':control,'month':month,'delta_net_USD':float(delta),'no_IID_significance':True})
    for anchor in ANCHORS[:2]:
        treatment=anchor+'_T1-S2C-HOLD'
        for control in [anchor+'_S2C_RISK',anchor+'_T1-ROLL-HOLD',anchor+'_T1-EWMA-HOLD']:pair(treatment,control,'T1_REVIEW_PERMISSION; CHANGED_ACTIVITY_NOT_FIXED_EXPOSURE')
    for anchor in ANCHORS:
        treatment=anchor+'_T5-SIDE-ADVERSE-EWMA'
        for arm in ['EQUAL','ROLLING_RISK','EWMA_RISK','S2C_RISK']:pair(treatment,anchor+'_'+arm,'T5_STRONG_CLASSICAL_SIDE_ADVERSE_COMPARATOR')
        pair(anchor+'_S2C_RISK',treatment,'INCREMENTAL_S2C_VS_SIDE_ADVERSE_CONTROL')
    if core.risk_context.prefix['T4']['status']=='PASS':
        pair('BN-M02_T4-CLASSICAL-GROSS','BN-M02_EQUAL','T4_VARIABLE_GROSS_VS_FIXED60')
        pair('BN-M02_T4-S2C-PROXY-GROSS','BN-M02_S2C_RISK','T4_VARIABLE_AND_WITHIN_S2C_VS_FIXED60')
        pair('BN-M02_T4-S2C-PROXY-EQUAL','BN-M02_T4-CLASSICAL-GROSS','T4_RISK_SOURCE_GROSS_TIMING_EQUAL_WITHIN_SIDES')
        pair('BN-M02_T4-S2C-PROXY-GROSS','BN-M02_T4-S2C-PROXY-EQUAL','T4_WITHIN_SIDE_TERM_SAME_PROXY_GROSS')
    else:
        for name in ['T4-CLASSICAL-GROSS','T4-S2C-PROXY-GROSS','T4-S2C-PROXY-EQUAL']:statuses.append({'ID':'T4','anchor':'BN-M02','arm':name,'status':core.risk_context.prefix['T4']['status'],'reason':'fixed pre2021 reference/mapping prerequisites failed; no economic metrics fabricated'})
    if model is not None:
        actual={b.arm for b in model.books}
        for name in ['SIGN+MAG','FOUR-CLASS']:
            if name in actual and 'SIGN-ONLY' in actual:pair('BN-M02_'+name,'BN-M02_SIGN-ONLY','T2_T3_EQUAL_SIZE_2022_24_COMMON_EXECUTION')
        if {'FOUR-CLASS','SIGN+MAG'}<=actual:pair('BN-M02_FOUR-CLASS','BN-M02_SIGN+MAG','T3_VS_T2_SIGN_MAG_2022_24')
    statuses.append({'ID':'T6','anchor':'NONE','arm':'OPTIONS_FEASIBILITY_ONLY','status':'DATA_HOLD_NO_OPTIONS_PNL','reason':'zero certified historical bid/ask pairs; no options returns calculated'})
    for name in ['SIGN-ONLY_MU_IND_APPROX','SIGN+MAG_MU_IND_APPROX']:statuses.append({'ID':'T2-lite','anchor':'BN-M02','arm':name,'status':'FORECAST_ONLY','period':'2022-2024','reason':'fixed conditional-independence approximation; no extra trading account'})
    pd.DataFrame(accounts).to_csv(run/'ACCOUNT_SUMMARY.csv',index=False,float_format='%.14g');pd.DataFrame(pairs).to_csv(run/'PAIRED_DELTAS.csv',index=False,float_format='%.14g');pd.DataFrame(year_rows).to_csv(run/'PER_YEAR.csv',index=False,float_format='%.14g');pd.concat(all_daily,ignore_index=True).to_parquet(run/'DAILY_NAV.parquet',index=False,compression='zstd');pd.DataFrame(model_rows).to_csv(run/'MODEL_SCORES.csv',index=False,float_format='%.14g');pd.DataFrame(statuses).to_csv(run/'ARM_STATUS.csv',index=False)
    t6=Path('trading/track3/options_s2c_free_pilot_v1/ACQUISITION_AND_RUN_CENSUS.json');receipt=json.loads(t6.read_text());assert receipt['quotes']==0
    (run/'T6_OPTIONS_DATA_STATUS.md').write_text(f'''# T6 — DATA_HOLD_NO_OPTIONS_PNL\n\nGoyal–Saretto sorts monthly historical-minus-implied volatility with observed option contracts/quotes. This is not a240-minute S2-C straddle rule. Existing local2024 pilot receipt `{t6}` has {receipt['quotes']} historical bid/ask quotes,353contract identities and price observations through2024-11-12. Price bars/trades do not supply matched entry/exit bid/ask. Exercise/assignment, short-option margin and contemporaneous complete action/contract/rights-vintage/horizon coverage are not certified. No OPRA/vendor downloads, theoretical option pricing, straddle marks or options P&L were computed. Existing model-priced pilot outcomes are not carried into this study.\n''')
    qa['supervised_coverage']={'feature_rows':len(data['features']),'scorable':int(np.isfinite(data['returns']).sum()),'label_status_counts':dict(Counter(data['label_status'])),'feature_keys_unique':len(set(zip(data['origins'],data['tickers'])))==len(data['origins']),'first_evaluation_year':2022,'2021_is_training_context_only':True,'unit_reference_not_full_size_fills':True,'no_future_endpoint_gate_in_trading':True}
    qa['new_completed_accounts']=sum(e.N for e in engines);qa['reused_control_accounts']=12
    source_text=f'''# Source and reuse contract\n\nAudit read in full: `{json.loads((run/'LOCKED_CONFIG.json').read_text())['audit_SHA256']}`. Root audit is paper evidence; this task supplies explicitly bounded HF20 adaptations, never claimed paper replications. T1 is unsigned-magnitude retention, not Nevasalmi index classes or Arain passive-long BTC. T2 uses two ridge-logistic sign models and a separately labeled independence approximation, not a copula. T3 is a fixed HF20 four-class/action score, not inaccessible Lohrmann Strategies1–4. T4's Gaussian magnitude-to-standard-deviation conversion is an unvalidated assumption checked only for pre2021 calibration scale; not Moreira–Muir replication. T5 is historical side-adverse risk, not LSTM downside prediction. T6 has no quotes or option returns.\n\nActual predecessor: `{PRIOR}`. Its80-account G1/G2core/G3 financial screen completed; independent Stage6 and bin-net holds remain. Earlier StageB8-book exposure HOLD is chronological predecessor, not an assertion the later r2 did not run. Reuse12 exact original anchor/control books by path/hash, no duplicate daily controls. Bounded first2 and15-session native-control replay preserves all cash/NAV/cost/action fields and order SHA. New mechanisms consume only exact archived causal decision intent/source masks, not subsequent fills or future label completeness; their own pending/cash/borrow constraints are honored. This is a frozen shadow-opportunity estimand, with actual fills/inventory independently simulated.\n\nOriginal C-A FT16/CLOCK/C3 F21–F24 is240 scheduled-XNYS-minute endpoint absolute log return,48x16 own-stock inputs plus10clock features, approximate nominal+2 issuance. No signed auxiliary head, Phase2 replica, inference, training or C3 refit. Existing b/floor/calibrated forecasts unchanged. Finite40-of-last60 same-clock controls use original signed movement tape, elapsed-slot RMS lambda.94, strictly mature/received support and no PIT_HOLD supplement. New T1 classical and T5 adverse references are distinctly versioned strictly pre2021 medians of own historical estimates, minimum20 snapshots, fixed quarter-reference/1e-6 floors; full support arrays are retained in SMALL_MODEL_CARDS.\n\nOne2020warmup source pass and one2021–24raw pass.2022–24original day arrays retained in RAM for the3model books, not recopied to disk/read again. No2025 price/label or protected2026 access, web/vendor/options requests, broker services, dashboards, PDFs or neural computation. Original raw-share fills/actions/conditional shorts/150%collateral, receipt,1%previousvolume,10-minute expiry and scheduled closes are native. BN-D03 retains ten-session weekly membership/daily sizing and overnight exposure, explicitly HORIZON_MISMATCH.\n\nT2 labels are standardized one-share executable-reference raw nextopen at/after10:36 within expiry to exact nominal14:30rawopen. This differs both from C3 nominal10:30-to14:29close target and from size-dependent partial-fill VWAP. They are source-backed unit-reference markouts, never asserted actual broker/full-size fills or after-cost signed labels. Actual funded model P&L uses all real portions/late/failed exits/costs. Halfdays excluded from same-session model entry by known calendar; missing future exit suppresses scoring only. Train2022 on genuineF21,2023onF21/F22,2024onF21/F22/F23, with strict label-availability purge. Maximum9CPU fits;0neural fits.\n\nSource paths/SHA/mtime and parameters locked before outcomes in LOCKED_CONFIG; code hashes/tests/remaining gate qualifications in QA_AND_RESOURCE. New files are reviewable but uncommitted; predecessor code/data are currently also untracked locally, so a clean clone needs owner-approved predecessor code commits plus the immutable local source bundle. No clean-machine rehearsal is claimed.\n'''
    (run/'SOURCE_AND_REUSE.md').write_text(source_text)
    text='# HF20 literature-inspired rapid mechanisms — actual exploratory results\n\n'
    text+=f"New completed books: {qa['new_completed_accounts']}; reused locked controls12; fits{qa['classifiers']['successful']}/{qa['classifiers']['attempted']} non-neural,0neural. Core2021–2024 and signed-model2022–2024 are separate populations. G_SOURCE/G_CAUSAL/G_POLICY pass; native daily/accounting G_ECON passes. BIN_NET_HOLD and Stage6 HOLD remain. All future paper claims are bounded by root audit verification status.\n\n"
    text+='| Anchor | New arm | Net USD | Sharpe | MaxDD | Costs USD | Mean gross | Fresh forecast gross |\n|---|---|---:|---:|---:|---:|---:|---:|\n'
    for r in accounts:
        if r['origin']!='NEW_FUNDED_SIMULATION':continue
        text+=f"|{r['anchor']}|{r['variant']}|{r['net_PnL_USD']:+.2f}|{r['Sharpe']:.3f}|{r['drawdown_severity']:.2%}|{r['total_cost_USD']:.2f}|{r['mean_RTH_gross']:.2%}|{r['forecast_horizon_covered_gross']:.2%}|\n"
    text+='\n## Main matched differences\n\n|Treatment|Control|ΔNet USD|ΔSharpe|DD improvement pp|Δcost USD|\n|---|---|---:|---:|---:|---:|\n'
    for r in pairs:text+=f"|{r['treatment']}|{r['control']}|{r['delta_net_USD']:+.2f}|{r['delta_Sharpe']:+.3f}|{100*r['delta_drawdown_severity_improve']:+.3f}|{r['delta_total_cost_USD']:+.2f}|\n"
    text+='''\n## Interpretation and limits\n\nEvery absolute loss and worse downside metric remains in ACCOUNT_SUMMARY/PAIRED_DELTAS. T1 and T4 deliberately change exposure and churn; a smaller loss caused by abstention/lower costs is not forecasting alpha. T1's3states all retain identical S2-C relative sizing; the state alone changes review permission. Each LOW origin records explicit DEFERRED_DISCRETIONARY and nonexecuted shadow intent; native forced risk/borrow/action/close overrides it. No fitted-turnover placebo was manufactured. T5 is a stronger classical comparator; S2-C-minus-T5 rows expose incremental neural benefit or deterioration, not a claimed downside prediction. T4 total-gross timing and its equal-within-side isolation remain separate from fixed60 allocation. T2/T3 test conditional sign information, not original LSTM signed alpha or calibrated expected returns. Approximate mu scores assume unproved conditional sign-magnitude independence and are forecast-only.\n\nFull daily independent NAV/cash/claims/action/borrow/external cost bridge is retained; no synthetic fill or paired virtual-lot/net-bin attribution. Shared source opportunities do not imply identical physical orders/turns. Fresh-received-forecast exposure on retained stock names differs from old r2 accepted-basket instrumentation; comparison rows flag that basis difference. Position age is scheduled-minute physical inventory-spell observation age, not a manufactured matched lot distribution. Current market/side beta is explicitly UNAVAILABLE without a certified broad-market benchmark in this scope. Signed side/ticker/year account attribution, actual physical order/zero/partial/cap counts, source rejections and small dependent month-block differences are supplied; no IID significance, bootstrap winner selection or parameter rescue.\n\nThe anchors and2021–24survivor panel were already selected after historical inspection.2019/2020references and F21 contextual training do not turn later recycled years into untouched confirmation. Conditional unverified short locates, assumed raw-print concessions, receipt/delivery timing, retrospective split/dividend/OGN actions, stale/missing marks and censored2024positions remain qualifications. HIGH_LOSS_OR_FRICTION bars automatic financed promotion. No2025price/label or protected2026access. Independent Stage6 is not performed. The only warranted next hypothesis is a separately registered untouched-data test of whether magnitude improves signed probability/retention beyond same-action classical controls, and only if the actual complete comparator pattern supports it; do not launch it automatically.\n'''
    (run/'RUN_REPORT.md').write_text(text)


def verify_saved(run: Path) -> dict:
    """Reconcile saved exact-money rows read-only; never replay strategies/fits."""
    import hashlib
    from .common import source_audit,size,digest
    from ..stage012.calendar_schedule import MarketClock
    q=json.loads((run/'QA_AND_RESOURCE.json').read_text());assert q['status'].startswith('COMPLETE')
    d=pd.read_parquet(run/'DAILY_NAV.parquet');assert not d.duplicated(['account_id','date']).any()
    accounts=pd.read_csv(run/'ACCOUNT_SUMMARY.csv');expected=set(accounts.loc[accounts.origin.eq('NEW_FUNDED_SIMULATION'),'account_id']);assert set(d.account_id)==expected
    calendar=MarketClock('2021-01-01','2024-12-31').calendar;all_dates=[str(x)[:10] for x in calendar.index];maximum=D(0)
    for account,g in d.groupby('account_id'):
        dates=g.date.tolist();start='2022-01-01' if account in {'BN-M02_SIGN-ONLY','BN-M02_SIGN+MAG','BN-M02_FOUR-CLASS'} else '2021-01-01'
        assert dates==[t for t in all_dates if t>=start]
        for r in g.to_dict('records'):
            nav=D(r['nav']);cost=sum((D(r[k]) for k in ['commission','spread','impact','borrow','funding']),D(0))
            residual=max(abs(nav-100000-D(r['price_pnl'])-D(r['action_pnl'])+cost),abs(nav-D(r['cash'])-D(r['claims'])-D(r['physical_value'])-D(r['special_value'])))
            assert residual<D('1e-7') and nav>0;maximum=max(maximum,residual)
    for failed in q['failed_technical_attempts']:
        if 'exact_daily_economic_SHA256' not in failed:continue
        ids=set(failed['sessions_per_account']);records=d.loc[d.account_id.isin(ids)].sort_values(['account_id','date'])[failed['financial_columns']].to_dict('records')
        assert hashlib.sha256(json.dumps(records,sort_keys=True,separators=(',',':')).encode()).hexdigest()==failed['exact_daily_economic_SHA256']
    assert digest(run/'LOCKED_CONFIG.json')==q['lock_SHA256']
    for record in q.get('additional_posthoc_sources',[]):assert digest(Path(record['path']))==record['sha256_before_after']
    return {'G_SOURCE':source_audit(run),'G_ECON':'PASS_SAVED_DECIMAL_ROWS','G_CAUSAL_AND_POLICY':'NATIVE_ONLINE_RECEIPTS_AND_LOCKED_TESTS_PASS; not an independent execution audit','new_accounts':len(expected),'daily_rows':len(d),'maximum_residual_USD':str(maximum),'technical_replay_financial_identity':'PASS','empirical_fits':q['classifiers']['successful'],'neural_fits':0,'new_output_bytes':size(run),'BIN_NET':'HOLD','Stage6':'HOLD'}
