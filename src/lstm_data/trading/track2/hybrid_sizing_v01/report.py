"""Account-level economic comparisons; never mask archived funded NAV."""
from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd
from ..hybrid_screen_v02.report import metrics
from ..stage012.model_registry import SYMBOLS
from .common import PRIOR, ARMS, ALL_ARMS, HELD, IDS, LANES, csv_rows, write_json
from .engine import Engine
from .storage import Sink

COUNTS=('ORDERS','FILL_PORTIONS','ZERO_FILL','PARTIAL_ORDER','MULTIPORTION_ORDER','LATE_FIRST_FILL',
    'SELECTION_EVENTS','SOURCE_RANKABLE_NAMES','NATIVE_CANDIDATES','Z_OR_NATIVE_PASS',
    'COST_AND_SIZE_PASS','SUBMITTED_ENTRY','SUBMITTED_RESIZE','STOP_CHECKS','NEW_EPISODES',
    'CLOSED_EPISODES','EOD_BREAKER','HARD_CAP_REDUCTION','MISSING_Q_OR_FRESH_PRICE',
    'CONTROL_ONLY_HELD_REVIEW_HOLD','CONTROL_ONLY_CANDIDATE_SOURCE_HOLD')
FIELDS=('price_pnl','action_pnl','commission','spread','impact','borrow','funding',
    'LONG_price','SHORT_price','LONG_actions','SHORT_actions','LONG_cost','SHORT_cost')


class Reports:
    def __init__(self,run: Path,sink: Sink):
        self.run=run;self.sink=sink
        self.scores=[];self.annual=[];self.diagnostics=[];self.ending=[];self.order_support=[]

    def arm(self,e: Engine) -> None:
        """Same locked metric formulas as original, from actual new funded rows."""
        for n,(b,lane) in enumerate(zip(e.books,e.lanes)):
            aid=b.account_id;last=self.sink.last[aid]
            nav=np.asarray(self.sink.nav[aid]); sums=self.sink.sums[aid,'2021-2024']
            base={'algorithm_id':b.strategy,'lane':lane.name,'cadence':lane.cadence,'method':lane.method,
                'sizing':e.arm,'account_id':aid,'period':'2021-2024','provenance':'NEW_FUNDED_Q_ONLY_ADAPTER'}
            row={**base,**metrics(nav),**{k:float(last[k]) for k in FIELDS},
                'net_USD_exact':str(__import__('decimal').Decimal(last['nav'])-100000)}
            row['total_cost']=sum(row[k] for k in ('commission','spread','impact','borrow','funding'))
            denom=sums['measurable_minutes']
            for field,col in [('mean_RTH_gross','gross_fraction_minutes'),('mean_RTH_net','net_fraction_minutes'),
                ('mean_RTH_long','long_fraction_minutes'),('mean_RTH_short','short_fraction_minutes'),
                ('mean_forecast_context_gross','forecast_context_gross_fraction_minutes')]: row[field]=sums[col]/denom
            row.update({k:sums[k] for k in ('invested_sessions','stale_minutes','gross_cap_breach_minutes','name_cap_breach_minutes','peak_name','peak_sector')})
            row['measured_RTH_minutes']=denom;row['scheduled_RTH_minutes']=sums['scheduled_minutes']
            row['unmeasurable_minutes']=row['scheduled_RTH_minutes']-denom
            row['zero_trade_sessions']=1005-sums['invested_sessions']
            row['mean_position_age_wall_minutes']=sums['age_wall_minutes_sum']/sums['held_name_minutes'] if sums['held_name_minutes'] else None
            row['mean_long_names']=sums['long_names_minutes']/denom;row['mean_short_names']=sums['short_names_minutes']/denom
            row['gross_dollar_years']=sums['gross_dollar_minutes']/(252*390)
            row['net_per_gross_dollar_year_NONEXECUTED_NORMALIZATION']=row['net_USD']/row['gross_dollar_years'] if row['gross_dollar_years']>1000 else None
            row['cost_per_gross_dollar_year']=row['total_cost']/row['gross_dollar_years'] if row['gross_dollar_years']>1000 else None
            row.update({k:e.counts[n,k] for k in COUNTS})
            row['open_positions_2024']=int(np.count_nonzero(b.quantity));row['pending_orders_2024']=len(b.pending)
            row['pending_physical_exits_2024']=sum(ep.pending for ep in e.episodes[n].values())
            row['unpaid_signed_claims_2024']=str(b.claim_value())
            from ..high_exposure_v1.book import dec,ZERO
            from ..high_exposure_v1.engine import utc
            row['unrealized_raw_price_PnL']=float(sum((dec(int(q))*(dec(e.marks[j])-b.basis[j]) for j,q in enumerate(b.quantity) if q),ZERO))
            row['realized_raw_price_PnL']=float(sum(b.realized,ZERO))
            row['turnover_raw_USD']=float(sum(v[4] for (account,_),v in e.order_sums.items() if account==n)+sum((float(o.raw_notional) for o in b.pending.values()),0.))
            row['executed_physical_orders']=sum(int(v[0]-v[8]) for (account,_),v in e.order_sums.items() if account==n)+sum(o.cumulative>0 for o in b.pending.values())
            duration=np.asarray(e.durations[n],float)
            row['closed_duration_P5_wall_minutes']=float(np.quantile(duration,.05)) if len(duration) else None
            row['closed_duration_P95_wall_minutes']=float(np.quantile(duration,.95)) if len(duration) else None
            contributions=np.zeros(20)
            for (account,year,j),v in e.stock_year.items():
                if account!=n:continue
                net=v[0]+v[1]-sum(v[2:]);contributions[j]+=net
                self.diagnostics.append({**base,'year':year,'diagnostic':'ACTUAL_STOCK_ATTRIBUTION','ticker':SYMBOLS[j],
                    'sector':e.sectors[SYMBOLS[j]],'price':v[0],'actions':v[1],'commission':v[2],'spread':v[3],'impact':v[4],'borrow':v[5],'net':net})
            top=int(np.argmax(contributions));row['top_contributor']=SYMBOLS[top];row['top_contributor_net_USD']=float(contributions[top])
            row['worst_contributor']=SYMBOLS[int(np.argmin(contributions))];row['worst_contributor_net_USD']=float(contributions.min())
            row['net_ex_top_contributor_NONEXECUTED']=row['net_USD']-float(contributions[top])
            row['evidence']='LOW_EVIDENCE' if row['mean_RTH_gross']<.05 or row['CLOSED_EPISODES']<20 or row['net_USD']>0 and contributions[top]>row['net_USD'] else 'RETROSPECTIVE_EXPLORATORY'
            row['safety']='HIGH_LOSS_OR_FRICTION' if row['max_drawdown']>=.5 or row['total_cost']>=50000 else 'NOT_A_FINANCING_APPROVAL'
            row['status']='COMPLETE_EXPLORATORY' if row['executed_physical_orders'] else 'VALID_NO_TRADE'
            row['potential_control_only_missing_ticker_reviews']=0 if e.arm=='EQUAL' else e.provider.mismatch[b.strategy+'_'+lane.cadence]
            row['comparison_status']='MATCHED_SOURCE_INPUTS' if not row['potential_control_only_missing_ticker_reviews'] else 'NOT_FULLY_MATCHED_INPUTS'
            self.scores.append(row)
            previous=100000.;prev={k:0. for k in FIELDS}
            for year in ('2021','2022','2023','2024'):
                indices=[ix for ix,date in enumerate(e.data.dates) if date.startswith(year)]
                end=self.sink.year_last[aid,year]; stats=self.sink.sums[aid,year]
                annual={**base,'year':int(year),'period':year,**metrics(nav[indices],previous)}
                for key in FIELDS:annual[key]=float(end[key])-prev[key];prev[key]=float(end[key])
                annual['total_cost']=sum(annual[k] for k in ('commission','spread','impact','borrow','funding'))
                annual['mean_RTH_gross']=stats['gross_fraction_minutes']/stats['measurable_minutes']
                annual['mean_forecast_context_gross']=stats['forecast_context_gross_fraction_minutes']/stats['measurable_minutes']
                annual['invested_sessions']=stats['invested_sessions'];self.annual.append(annual);previous=float(end['nav'])
            for (account,year,reason),count in e.year_counts.items():
                if account==n:self.diagnostics.append({**base,'year':year,'diagnostic':reason,'count':count})
            for j,q in enumerate(b.quantity):
                if not q:continue
                ep=e.episodes[n][j]
                self.ending.append({**base,'row_type':'OPEN_PHYSICAL_POSITION','ticker':SYMBOLS[j],'shares':int(q),
                    'raw_mark':float(e.marks[j]),'mark_received_UTC':utc(int(e.mark_at[j])).isoformat(),'basis_raw':str(b.basis[j]),
                    'stop':ep.stop,'episode_entry_external':ep.entry,'watermark':ep.watermark,
                    'entry_effective_UTC':utc(ep.started).isoformat(),'EXIT_PENDING':ep.pending,'censored':True})
            for key,(value,due,j) in b.claims.items():
                self.ending.append({**base,'row_type':'UNPAID_SIGNED_CLAIM','ticker':SYMBOLS[j],'claim_id':key,'signed_claim_USD':str(value),'due_UTC':utc(due).isoformat(),'censored':True})
        # Bounded own-state C diagnostics; the unverified hypothetical locked-level counter is suppressed.
        for n,lane in enumerate(e.lanes):
            for reason in ('C_LEGAL_RANK','C_B_FALLBACK','C_AFTER_CLIP_DISTANCE_CHANGED','STOP_LEVEL_UPDATES'):
                self.order_support.append({'account_id':e.books[n].account_id,'sizing':e.arm,'diagnostic':reason,'count':e.counts[n,reason],'scope':'OWN_ACCOUNT_NOT_FUNDED_CAUSAL_COUNTERFACTUAL'})
        csv_rows(self.run/'NEW_ACCOUNT_PROGRESS.csv',self.scores)

    def finish(self) -> dict:
        archived=pd.read_csv(PRIOR/'ALL_ACCOUNT_SCORES.csv');archived=archived[archived.net_USD.notna()].copy()
        archived['sizing']='S2C_RISK';archived['status']='REFERENCE_ARCHIVED';archived['provenance']=str(PRIOR)
        archived['comparison_status']='ARCHIVED_ORIGINAL_SOURCE_POPULATION'
        combined=pd.concat([archived,pd.DataFrame(self.scores)],ignore_index=True)
        assert len(combined)==864 and not combined.duplicated(['algorithm_id','lane','sizing']).any()
        combined.to_csv(self.run/'ALL_FOUR_ARM_ACCOUNT_SCORES.csv',index=False)
        annual=pd.read_csv(PRIOR/'ANNUAL_RESULTS.csv');annual['sizing']='S2C_RISK';annual['provenance']=str(PRIOR)
        annual=pd.concat([annual,pd.DataFrame(self.annual)],ignore_index=True)
        annual.to_csv(self.run/'ANNUAL_SIZING_COMPARISONS.csv',index=False)
        pair=[];lookup={(r['algorithm_id'],r['lane'],r['sizing']):r for r in combined.to_dict('records')}
        for sid in sorted(set(combined.algorithm_id)):
            for lane in LANES:
                original=lookup[sid,lane,'S2C_RISK']
                for arm in ARMS:
                    control=lookup[sid,lane,arm]
                    row={'algorithm_id':sid,'lane':lane,'method':lane[-1],'cadence':lane[:2],'baseline':arm,
                        'period':'2021-2024','S2C_net_USD':original['net_USD'],'control_net_USD':control['net_USD'],
                        'comparison_status':control['comparison_status'],'potential_control_source_holes':control['potential_control_only_missing_ticker_reviews'],
                        'S2C_positive_net':original['net_USD']>0}
                    for metric in ('net_USD','Sharpe','Sortino','max_drawdown','ES95','ES99','mean_RTH_gross','mean_RTH_net','total_cost','turnover_raw_USD'):
                        row['S2C_minus_control_'+metric]=original[metric]-control[metric]
                    row['S2C_sizing_claim']='DESCRIPTIVE_ONLY_SOURCE_MISMATCH' if row['comparison_status']!='MATCHED_SOURCE_INPUTS' else 'MATCHED_SOURCE_Q_COMPARISON_RETROSPECTIVE'
                    pair.append(row)
        csv_rows(self.run/'PAIRED_S2C_VS_3_CONTROLS.csv',pair)
        pd.DataFrame(self.diagnostics).to_csv(self.run/'EXPOSURE_COST_SIZING.csv.gz',index=False,compression={'method':'gzip','compresslevel':6,'mtime':0})
        csv_rows(self.run/'C_OWN_STATE_DIAGNOSTICS.csv',self.order_support)
        csv_rows(self.run/'END_2024_BASELINE_OPEN_BOOKS.csv',self.ending)
        statuses=[]
        for sid in IDS:
            for lane in LANES:
                for arm in ALL_ARMS:
                    item=lookup.get((sid,lane,arm),{})
                    statuses.append({'algorithm_id':sid,'lane':lane,'sizing':arm,'status':HELD.get(sid,item.get('status')),
                        'period':'2022-2024' if sid.startswith('T') else '2021-2024','net_USD':item.get('net_USD'),
                        'provenance':item.get('provenance'),'comparison_status':item.get('comparison_status')})
        assert len(statuses)==960
        csv_rows(self.run/'SIZING_LANE_STATUS.csv',statuses)
        pairs=pd.DataFrame(pair)
        win=[]
        for (method,arm),g in pairs.groupby(['method','baseline']):
            win.append({'exit':method,'baseline':arm,'contrasts':len(g),'S2C_net_wins':int((g.S2C_minus_control_net_USD>0).sum()),
                'losses':int((g.S2C_minus_control_net_USD<0).sum()),'ties':int((g.S2C_minus_control_net_USD==0).sum()),
                'previous_positive_S2C_net_wins':int((g.S2C_positive_net&(g.S2C_minus_control_net_USD>0)).sum()),
                'S2C_Sharpe_wins':int((g.S2C_minus_control_Sharpe>0).sum()),'S2C_DD_improved':int((g.S2C_minus_control_max_drawdown<0).sum()),
                'comparison_status':';'.join(sorted(set(g.comparison_status)))})
        csv_rows(self.run/'SIZING_WIN_COUNTS.csv',win)
        full={'status':'COMPLETE_EXPLORATORY_WITH_CONTROL_SOURCE_MISMATCH','new_accounts':len(self.scores),'archived_references':216,
            'status_rows':960,'funded_groups':216,'sizing_contrasts':len(pair),'wins_by_exit_and_baseline':win,
            'new_positive':int((pd.DataFrame(self.scores).net_USD>0).sum()),'new_negative':int((pd.DataFrame(self.scores).net_USD<0).sum()),
            'original_positive_reference_count':48,'fully_matched_four_arm_input_groups':0,
            'exact_source_matched_EQUAL_contrasts':216,'all_four_funded_accounts_present_groups':216,
            'core_financial_numeric_fields':'SUPPORTED','C_hypothetical_locked_level_counter':'WITHHELD_UNVERIFIED',
            'allocation_bound_fresh_240m_gross':'UNOBSERVABLE_AT_SAVED_GRAIN','BIN_NET':'HOLD',
            'source_mismatch':'three potential ticker-review holds for rolling/EWMA per daily sizing calendar; no causal claim for affected contrasts'}
        write_json(self.run/'RESULT_QA.json',full)
        self.summary(combined,pairs,win,full)
        return full

    def summary(self,scores: pd.DataFrame,pairs: pd.DataFrame,win: list[dict],result: dict) -> None:
        lines=['# HF20 hybrid v0.2 — three sizing baseline screen','',
            '648 new independent EQUAL/ROLLING_RISK/EWMA_RISK books completed over 2021–2024, 1,005 sessions each. The original216 S2-C accounts remain archived references, not rerun or copied daily tables. 960nominal statuses retain96 inherited held identities. BothB/C use original S2-C q only in the archived sizing arm; C retains original neural ranks in every arm.','',
            '## Source and comparison qualification','',
            'All new controls retain the original input-only S2-C admission mask. Authentic finite40-of-last60 corrected classical history, original b/floor and elapsed-slot RMS lambda.94 were reproduced exactly from the frozen movement tape. Three original-eligible ticker reviews have only39 finite observations (May20–22,2024); rolling/EWMA abstain at those inputs. They are not imputed. EQUAL versus archived S2-C is exactly source matched. Classical results are labeled NOT_FULLY_MATCHED_INPUTS conservatively, including possible daily held-name resizing; causal incremental-sizing claims are withheld for those contrasts. No retrospective NAV masking or extra funded common-support rerun.','',
            '## Net sizing win counts','', '|Exit|Control|S2-C wins|Losses|Ties|Previously positive S2-C also wins|','|---|---|---:|---:|---:|---:|']
        for r in win:lines.append(f"|{r['exit']}|{r['baseline']}|{r['S2C_net_wins']}/{r['contrasts']}|{r['losses']}|{r['ties']}|{r['previous_positive_S2C_net_wins']}|")
        lines+=['','## Previously highlighted lanes: all four funded results','',
            '|Algorithm|Lane|Sizing|Net USD|Sharpe|DD|Mean gross|Costs|','|---|---|---|---:|---:|---:|---:|---:|']
        chosen=(scores.algorithm_id.eq('BN-D04')&scores.lane.isin(['W1-B','W1-C','W2-B','W2-C'])) | (scores.algorithm_id.eq('MICRO-CROSS-60')&scores.lane.isin(['W2-B','W2-C']))
        for r in scores[chosen].sort_values(['algorithm_id','lane','sizing']).to_dict('records'):
            lines.append(f"|{r['algorithm_id']}|{r['lane']}|{r['sizing']}|{r['net_USD']:,.2f}|{r['Sharpe']:.3f}|{r['max_drawdown']:.2%}|{r['mean_RTH_gross']:.2%}|{r['total_cost']:,.2f}|")
        lines+=['','## Complete-population negative and positive evidence','',f"New baseline books positive: {result['new_positive']}; negative: {result['new_negative']}. OriginalS2-C has48positive/168negative books. Reducing a loss is a positive delta, not a profitable strategy.",'',
            '|Worst new account|Sizing|Net USD|DD|','|---|---|---:|---:|']
        for r in pd.DataFrame(self.scores).sort_values('net_USD').head(5).to_dict('records'):lines.append(f"|{r['algorithm_id']} {r['lane']}|{r['sizing']}|{r['net_USD']:,.2f}|{r['max_drawdown']:.2%}|")
        lines+=['','The full scorecard contains every supported account. Annual, actual stock/side/sector contributions, costs, exposure, source holds and open year-end inventory remain in the compact tables; no winner-only screening. Data source/funding/size differences are distinct. Dollar/gross-year normalizations are nonexecuted arithmetic, not leverage-scaled earned profits.','',
            'B comparisons isolate sizing without neural exits; C comparisons isolate sizing conditional on a shared neural exit formula. B-versus-C is not a pure sizing ablation. Actual account paths can differ through cash, sizing, stop episode entries and physical fills. Local C locked-level hypothetical counts are suppressed, per-lot/bin net is unavailable, and hourly forecast-context gross is not exact original allocation-binding240m coverage.','',
            'Repeatedly investigated2021–2024 fixed20survivors, hypothetical raw-print fees/concessions/borrow, conditional shorts/locates, approximate issuance and retrospective action handling limit every result. No2025prices/labels, protected2026data, model fitting/inference, long-only rerun, post-short lookahead study or Stage6 audit. No statistical superiority/untouchedOOS/live tradability claim; no new experiment auto-launched.','',
            'See GATES_AND_PARITY, CONTROL_SOURCE_QA, RESOURCE_AND_INTEGRITY and RUN_COMMANDS for measured timings, integrity/Decimal source proof, replay/restart and exact commands.']
        (self.run/'BASELINE_SCREEN_SUMMARY.md').write_text('\n'.join(lines)+'\n')
