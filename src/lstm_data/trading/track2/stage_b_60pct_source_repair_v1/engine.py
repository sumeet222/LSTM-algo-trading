"""New 60% policy layer over the unchanged r4 physical accounting/action kernel."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import time

import numpy as np
import pandas as pd

from ..high_exposure_v1.book import Book as ArchivedBook, D, ZERO, dec
from ..high_exposure_v1.engine import Engine as ArchivedEngine, utc
from ..high_exposure_v1.policy import waterfill
from ..stage012.model_registry import SYMBOLS
from .common import ARMS, STRATEGIES, R4, epoch, parquet, publish
from .inputs import Inputs


class Book(ArchivedBook):
    @property
    def retail(self) -> bool:
        return self.strategy=='LONG-HORIZON-CROSS-60'


def rank_order(score: np.ndarray, eligible: np.ndarray) -> list[int]:
    return sorted(map(int,np.flatnonzero(np.isfinite(score)&eligible)),key=lambda j:(-score[j],SYMBOLS[j]))


def choose(score: np.ndarray, eligible: np.ndarray, old: dict[int,tuple[int,int]],
           session: int, minimum: int=0) -> dict[int,tuple[int,int]]:
    order=rank_order(score,eligible)
    if len(order)<10:return {}
    ranks={j:k+1 for k,j in enumerate(order)};result={}
    # Missing current risk input cannot override the minimum normal commitment.
    if any(session-since<minimum and j not in ranks for j,(_,since) in old.items()):return {}
    for j,(side,since) in old.items():
        if j in ranks and (session-since<minimum or (ranks[j]<=8 if side>0 else ranks[j]>len(order)-7)):
            result[j]=(side,since)
    for side,candidates in [(1,order),(-1,list(reversed(order)))]:
        for j in candidates:
            if sum(s==side for s,_ in result.values())==5:break
            if j not in result:result[j]=(side,session)
    return result if all(sum(s==side for s,_ in result.values())==5 for side in [1,-1]) else {}


class Engine(ArchivedEngine):
    def __init__(self, run: Path, inputs_run: Path, selected_dates: set[str] | None=None):
        super().__init__(run,selected_dates)
        self.books=[Book(s,a) for s in STRATEGIES for a in ARMS]
        self.inputs=Inputs(inputs_run);self.risk=self.inputs
        self.weekly_scores=np.full(20,np.nan);self.weekly_origin=-1
        self.cover_end=np.full((2,20),-1,np.int64)
        geo=pd.read_parquet('trading/track2/stage35/completion_v2/audits/cache/movement_geometry.parquet')
        self.endpoints={epoch(t):epoch(end) for t,end in zip(geo.origin_id,geo.exit_end_utc)}
        self.context: dict[str,dict]={};self.last_source_reason=['BEFORE_FIRST_REVIEW']*2
        self.orderlast: dict[tuple[int,int],str]={};self.exposure_context: dict[tuple[str,str,str],float]=defaultdict(float)
        self.extra_stats=np.zeros((8,12));self.daymax=np.zeros((8,2))
        old=pd.read_parquet(R4/'COMMON_OPPORTUNITIES.parquet')
        self.old_accept={(str(r['strategy']),int(r['origin'])):r['status']=='READY' for r in old.to_dict('records')}

    def fit_flags(self, n: int, j: int, amount: int, raw: float, fee: float) -> list[str]:
        b=self.books[n];nav,long,short,cash,special=self.value(n,self.last_time or 0);old=int(b.quantity[j])
        if not np.isfinite(nav):return ['UNPRICED_ACCOUNT']
        external=raw*(1+(.001 if b.retail else .0006)*np.sign(amount))
        if b.retail:
            external=float((dec(raw)*(1+D('.001')*(1 if amount>0 else -1))).quantize(D('.01'),rounding='ROUND_UP' if amount>0 else 'ROUND_DOWN'))
        if old*amount<0 and abs(amount)<=abs(old):
            return ['COVER_CASH_DEFICIT'] if amount>0 and cash-amount*external-fee < -1e-7 else []
        cost=abs(amount)*abs(external-raw)+fee;post=nav+old*(raw-self.marks[j])-cost
        v=b.quantity*np.nan_to_num(self.marks);v[j]=(old+amount)*raw
        after=cash-amount*external-fee;reserve=1.5*(np.maximum(-v,0).sum()+max(0.,-special))
        liabilities=sum(-float(x) for x,_,_ in b.claims.values() if x<0)
        side=np.maximum(v,0).sum() if old+amount>0 else np.maximum(-v,0).sum()
        flags=[]
        for bad,name in [(post<=0,'SOLVENCY'),(abs(v).sum()+abs(special)>.6*post+1e-7,'GROSS_CAP'),
            (abs(v[j])>.09*post+1e-7,'NAME_CAP'),(side>.3*post+1e-7,'SIDE_BUDGET'),
            (after < -1e-7,'CASH'),(after<reserve+liabilities-1e-7,'SHORT_COLLATERAL_OR_SIGNED_CLAIMS')]:
            if bad:flags.append(name)
        return flags

    def fits(self, n: int, j: int, amount: int, raw: float, fee: float) -> bool:
        return not self.fit_flags(n,j,amount,raw,fee)

    def ticket(self, n: int, j: int, delta: int, t: int, origin: int, kind: str) -> None:
        super().ticket(n,j,delta,t,origin,kind)
        if j in self.books[n].pending:
            o=self.books[n].pending[j];nav,long,short,cash,special=self.value(n,t)
            self.context[o.key]={'decision_NAV':nav,'decision_cash':cash,'decision_short_reserved':1.5*(short+max(0.,-special)),
                'decision_gross_USD':long+short+abs(special),'decision_shares':int(self.books[n].quantity[j]),
                'decision_mark':float(self.marks[j]),'prior_volume_receipt':o.volume_available,'initial_volume_cap':o.volume_cap,
                'liquidity_failed_attempts':0,'capital_failed_attempts':0,'tenure_failed_attempts':0,'size_reduced_attempts':0,'last_constraint':'NONE'}

    def finish_order(self, n: int, j: int, status: str) -> None:
        key=self.books[n].pending[j].key;ctx=self.context.pop(key,{})
        super().finish_order(n,j,status);self.orders[-1].update(ctx)

    def refresh_retry_capacity(self, t: int) -> None:
        for b in self.books:
            for j,o in b.pending.items():
                if o.volume_cap==0 and t>=o.earliest-1:
                    o.volume_cap=int(self.volumes[j]*.01);o.volume_available=int(self.mark_at[j]);o.attempt_decision=t
                    # A zero-volume retry is a newly planned child, never a same-bar fill.
                    o.earliest=max(o.earliest,t+1)

    def execute(self, day, t: int, session: int) -> None:
        offset=t-int(day.starts[0])
        for n,b in enumerate(self.books):
            jobs=sorted(list(b.pending),key=lambda j:(0 if b.quantity[j]*b.pending[j].remaining<0 else 1 if b.pending[j].remaining<0 else 2,j))
            for j in jobs:
                o=b.pending[j];ctx=self.context[o.key]
                if t>o.expiry:self.finish_order(n,j,'EXPIRED');continue
                if t<o.earliest or not 0<=offset<len(day.starts):continue
                o.attempts+=1
                if not day.valid[offset,j] or o.volume_cap<=0:
                    self.failures[(b.account_id,'NO_VALID_BAR_OR_PRIOR_VOLUME')]+=1;ctx['liquidity_failed_attempts']+=1
                    ctx['last_constraint']='RAW_BAR_OR_VOLUME';self.orderlast[n,j]='RAW_BAR_OR_VOLUME';o.earliest=t+1;continue
                assert o.volume_available<=o.attempt_decision<t
                amount=min(abs(o.remaining),o.volume_cap)*(1 if o.remaining>0 else -1)
                if b.retail and o.kind=='MEMBERSHIP' and b.quantity[j]*amount<0 and session-b.first_held.get(j,session)<10:
                    self.failures[(b.account_id,'MIN_TENURE_ACTUAL_FILL_HOLD')]+=1;ctx['tenure_failed_attempts']+=1;ctx['last_constraint']='MIN_TENURE';o.earliest=t+1;continue
                if b.quantity[j]*amount<0:amount=min(abs(amount),abs(int(b.quantity[j])))*(1 if amount>0 else -1)
                raw=float(day.opens[offset,j])
                def fee_for(q: int) -> float:
                    paid=max(D(1) if b.retail else ZERO,dec(o.cumulative+abs(q))*(D('.005') if b.retail else D('.002')))
                    if b.retail:paid=paid.quantize(D('.01'))
                    return float(paid-o.paid)
                flags=self.fit_flags(n,j,amount,raw,fee_for(amount))
                if flags:
                    ctx['size_reduced_attempts']+=1;ctx['last_constraint']='|'.join(flags)
                    lo,hi=0,abs(amount)
                    while lo<hi:
                        mid=(lo+hi+1)//2
                        if self.fits(n,j,mid*(1 if amount>0 else -1),raw,fee_for(mid)):lo=mid
                        else:hi=mid-1
                    amount=lo*(1 if amount>0 else -1)
                if not amount:
                    self.failures[(b.account_id,'CAPITAL_OR_BORROW_HOLD')]+=1;ctx['capital_failed_attempts']+=1
                    for flag in flags:self.failures[(b.account_id,'BINDING_'+flag)]+=1
                    self.orderlast[n,j]='|'.join(flags);o.earliest=t+1;continue
                self.flush(n);before=o.paid;row=b.trade(o,amount,dec(raw),t,session)
                self.bin_pnl[n,self.bin_index[n//4,j]]+=amount*(self.marks[j]-raw)-float(o.paid-before)-float(row['spread'])-float(row['impact'])
                if len(self.samples)<400:
                    self.samples.append({'account_id':b.account_id,'order':o.key,'origin':o.origin,'parent_decision':o.decision,'decision':o.attempt_decision,
                        'effective':t,'posted':t+3,'volume_available':o.volume_available,'volume_cap':o.volume_cap,**row})
                if not o.remaining:self.finish_order(n,j,'FILLED')
                else:o.earliest=t+4;o.volume_available=t;o.volume_cap=0

    def refresh(self, strategy: int, day, origin: int, t: int, session: int, weekly: bool) -> None:
        ix=self.inputs.index[origin];old=self.members[strategy];funded=any(b.quantity.any() for b in self.books[strategy*4:strategy*4+4])
        if strategy==0:score=self.inputs.extra['micro_score'][ix];sig_origin=origin
        else:
            if weekly or self.weekly_origin<0:
                self.weekly_scores=self.inputs.extra['long_score'][ix].copy();self.weekly_origin=int(self.inputs.extra['weekly_origin'][ix])
            score=self.weekly_scores;sig_origin=self.weekly_origin
        g=self.inputs.values(origin,t)
        market=np.isfinite(self.marks)&(t-self.mark_at<=5)
        signal=np.isfinite(score);joint=np.isfinite(g).all(axis=1)&(g>0).all(axis=1)
        eligible=signal&joint&market;reasons=[]
        if signal.sum()<10:reasons.append('SIGNAL_CAPACITY_LT10')
        if eligible.sum()<10:reasons.append('COMMON_POOL_LT10')
        if strategy==0 or weekly or not funded:
            prior=old if (strategy==0 or funded) else {}
            proposed=choose(score,eligible,prior,session,10 if strategy else 0)
            if not proposed and old and eligible.sum()>=10:reasons.append('MIN_TENURE_OR_MEMBERSHIP_INPUT_HOLD')
        else:proposed=old.copy()
        if not proposed:reasons.append('NO_SHARED_5X5_BASKET')
        for j in proposed:
            if not eligible[j]:reasons.append('RETAINED_MEMBER_INPUT_MISSING:'+SYMBOLS[j])
        if any(b.pending or t<b.locked_until for b in self.books[strategy*4:strategy*4+4]):reasons.append('COMMON_IN_FLIGHT_ORDER_HOLD')
        if any(not np.isfinite(self.value(n,t)[0]) or self.value(n,t)[0]<=0 for n in range(strategy*4,strategy*4+4)):
            reasons.append('COMMON_FINANCIAL_STATE_HOLD')
        ready=not reasons;bare=rank_order(score,signal&market);raw_names=set(bare[:5]+bare[-5:]) if len(bare)>=10 else set()
        def bits(mask: np.ndarray) -> int:return sum((1<<int(j)) for j in np.flatnonzero(mask))
        self.opportunities.append({'strategy':STRATEGIES[strategy],'date':day.date,'year':day.date[:4],'origin':origin,'decision':t,'earliest_fill':t+1,
            'nominal_slot':'10:30' if origin-int(day.starts[0])==60 else '13:30','membership_review':strategy==0 or weekly,
            'weekly_startup_retry':bool(strategy==1 and not funded and not weekly),'signal_origin':sig_origin,
            'signal_latest_complete':origin if strategy==0 else int(self.inputs.extra['long_cutoff'][ix]),
            'signal_available':origin+2 if strategy==0 else int(self.inputs.extra['long_cutoff'][ix])+2,'rankable':int(signal.sum()),'common_eligible':int(eligible.sum()),
            'signal_mask':bits(signal),'model_mask':bits(np.isfinite(g[:,3])),'rolling_mask':bits(np.isfinite(g[:,1])),'ewma_mask':bits(np.isfinite(g[:,2])),
            'market_mask':bits(market),'common_mask':bits(eligible),'selected':'|'.join(f'{SYMBOLS[j]}:{s}' for j,(s,_) in sorted(proposed.items())),
            'selection_displaced_names':len(set(proposed)-raw_names),'old_r4_accepted':self.old_accept[(STRATEGIES[strategy].removesuffix('-60'),origin)],
            'status':'READY' if ready else 'COMMON_KEEP_OR_DEFER','primary_failure':reasons[0] if reasons else 'ACCEPTED','reasons':'|'.join(reasons)})
        self.last_source_reason[strategy]=reasons[0] if reasons else 'SOURCE_READY'
        if not ready:
            for reason in reasons:self.matched_origins[STRATEGIES[strategy],day.date[:4],reason]+=1
            return
        self.members[strategy]=proposed
        for j in proposed:
            self.bin_index[strategy,j]=int(not self.inputs.data['magnitude'][ix,j]<self.inputs.data['b'][ix,j])
            self.cover_end[strategy,j]=self.endpoints[origin]
        for n in range(strategy*4,strategy*4+4):
            self.flush(n);b=self.books[n];nav,*_=self.value(n,t);targets=np.zeros(20);unbounded=np.zeros(20)
            for side in [1,-1]:
                js=[j for j,(s,_) in sorted(proposed.items()) if s==side]
                targets[js]=side*waterfill(g[js,n%4],.3,.09)*nav
                unbounded[js]=side*.3*nav*g[js,n%4]/g[js,n%4].sum()
            for j in range(20):
                current=float(b.quantity[j]*self.marks[j]) if b.quantity[j] else 0.;target=float(targets[j])
                replacement=(j not in proposed and bool(b.quantity[j])) or (j in proposed and (not b.quantity[j] or np.sign(b.quantity[j])!=proposed[j][0]))
                allowed=replacement or (abs(target-current)>.2*abs(current) and abs(target-current)>1000)
                band='ALLOWED' if allowed else 'WEIGHT_BAND'
                if b.retail and not b.quantity[j] and 0<abs(target)<2000:allowed=False;band='RETAIL_NEW_TICKET_LT2000'
                requested=int(np.trunc(target/self.marks[j])) if target else 0
                if allowed:self.ticket(n,j,requested-int(b.quantity[j]),t,origin,'MEMBERSHIP' if replacement else 'WEIGHT')
                if j in proposed:
                    self.allocations.append({'account_id':b.account_id,'strategy':b.strategy,'arm':b.arm,'origin':origin,'decision':t,'ticker':j,'side':proposed[j][0],
                        'score':float(score[j]),'signal_origin':sig_origin,'q':float(g[j,n%4]),'mhat':float(self.inputs.data['magnitude'][ix,j]),
                        'b':float(self.inputs.data['b'][ix,j]),'floor':float(self.inputs.data['floor'][ix,j]),'forecast_available':int(self.inputs.data['available'][ix,j]),
                        'forecast_end':self.endpoints[origin],'control_latest':int(self.inputs.data['control_latest'][ix]),
                        'target_USD':target,'pre_waterfill_target_USD':float(unbounded[j]),'current_USD':current,'deviation_USD':target-current,
                        'nav':nav,'requested_shares':requested,'executed_shares_at_decision':int(b.quantity[j]),'order_created':bool(allowed and requested!=b.quantity[j]),
                        'band_status':band,'membership_since':proposed[j][1]})

    def risk_and_carry(self, t: int, opening: bool=False) -> None:
        values=self.qmatrix()*np.nan_to_num(self.marks)
        for n,b in enumerate(self.books):
            if t<b.locked_until or b.pending:continue
            nav,long,short,cash,special=self.value(n,t)
            if not np.isfinite(nav):continue
            gross=abs(values[n]).sum()+abs(special);liabilities=sum(-float(v) for v,_,_ in b.claims.values() if v<0)
            deficit=cash<1.5*(short+max(0.,-special))+liabilities-1e-7
            carry=opening and n<4 and bool(b.quantity.any())
            if not (carry or nav<=0 or gross>.6*nav+1e-7 or (abs(values[n])>.09*nav+1e-7).any() or deficit):continue
            self.flush(n);scale=max(0.,min(1.,(.6*nav-abs(special))/gross)) if gross>0 else 0.
            if deficit and long+.5*short>0:scale=max(0.,min(scale,(cash+long-short-liabilities-1.5*max(0.,-special))/(long+.5*short)))
            for j,q in enumerate(b.quantity):
                if not q:continue
                maxq=int(np.floor(.09*nav/self.marks[j]+1e-12))
                size=min(abs(int(q)),maxq,int(np.floor(abs(int(q))*scale+1e-12)))
                target=0 if carry or nav<=0 else int(np.sign(q))*max(0,size)
                if target!=q:self.ticket(n,j,target-int(q),t,t,'CARRY_LIQUIDATION' if carry else 'HARD_RISK')

    def save_day(self, day, t: int, session: int) -> None:
        super().save_day(day,t,session)
        for n in range(8):
            r=self.days[-8+n];extra=self.extra_stats[n]
            r['gross_above_60_minutes']=r.pop('gross_above_100_minutes');r['name_above_9_minutes']=r.pop('name_above_15_minutes')
            r.update(dict(zip(['forecast_covered_gross_fraction_minutes','forecast_covered_any_minutes','active_gross_fraction_minutes','active_measured_minutes',
                'near_30_long_minutes','near_30_short_minutes','near_60_gross_minutes','gross_target_gap_minutes','long_names_below5_minutes','short_names_below5_minutes','full_marked_cash_minutes','fully_forecast_covered_minutes'],map(float,extra))))
            r['max_gross_fraction']=float(self.daymax[n,0]);r['max_name_fraction']=float(self.daymax[n,1])

    def run_all(self) -> dict:
        started=time.perf_counter();session=-1;processed=0
        for day in self.market.days():
            if self.selected_dates is not None and day.date>max(self.selected_dates):break
            for j,ratio in self.signal_splits.get(day.date,[]):self.factor[j]*=ratio
            if day.date<'2021-01-01':
                self.history.append(np.where(day.valid[-1],day.closes[-1]*self.factor,np.nan));self.marks=np.where(day.valid[-1],day.closes[-1],self.marks);self.mark_at[:]=int(day.starts[-1])+3;continue
            session+=1
            if self.selected_dates is not None and day.date not in self.selected_dates:
                self.history.append(np.where(day.valid[-1],day.closes[-1]*self.factor,np.nan));continue
            opened,end=int(day.starts[0]),int(day.starts[-1])+1
            self.day_stats[:]=0;self.extra_stats[:]=0;self.daymax[:]=0
            self.day_missing_minutes=int((~day.valid).sum());self.action_days(day,opened);weekly=day.date in self.weekly_dates;self.members[0]={}
            for t in range(opened,end+3):
                self.advance(t);observed=t-opened-3
                if 0<=observed<len(day.starts):self.mark(day.closes[observed],day.valid[observed],t,day.volumes[observed])
                if day.date in ('2021-06-03','2021-06-04'):self.special_events(t,day)
                self.refresh_retry_capacity(t);self.execute(day,t,session)
                if t<end:self.risk_and_carry(t,opening=t==opened+2)
                for offset in [60,240]:
                    if t==opened+offset+5 and t<end:
                        self.refresh(0,day,opened+offset,t,session,False)
                        if offset==60 and len(day.starts)==390:self.refresh(1,day,opened+offset,t,session,weekly)
                if t==end-15:
                    for n,b in enumerate(self.books[:4]):
                        self.flush(n)
                        for j,q in enumerate(b.quantity):
                            if q:self.ticket(n,j,-int(q),t,t,'SCHEDULED_FLAT')
                if not opened<=t<end:continue
                for n,b in enumerate(self.books):
                    nav,long,short,cash,special=self.value(n,t)
                    if not np.isfinite(nav) or nav<=0:self.failures[b.account_id,'UNMEASURABLE_EXPOSURE_MINUTE']+=1;continue
                    gross=long+short+abs(special);v=abs(b.quantity*np.nan_to_num(self.marks));ratio=gross/nav
                    stale=bool(((t-self.mark_at>5)&(b.quantity!=0)).any());reserve=1.5*(short+max(0.,-special))
                    liabilities=sum(-float(x) for x,_,_ in b.claims.values() if x<0)
                    self.day_stats[n]+=[ratio,(long-short+special)/nav,long/nav,short/nav,gross,int(gross>0),1,int(gross>.6*nav+1e-7),int((v>.09*nav+1e-7).any()),
                        (cash-reserve-liabilities)/nav,int((b.quantity>0).sum()),int((b.quantity<0).sum()),int(stale)]
                    covered=(t<self.cover_end[n//4])&(b.quantity!=0)
                    active=n>=4 or opened+66<=t<end-14
                    self.extra_stats[n]+=[float(v[covered].sum()/nav),int(covered.any()),ratio if active else 0,int(active),int(.285<=long/nav<=.315),int(.285<=short/nav<=.315),
                        int(.57<=ratio<=.63),max(0.,.6-ratio) if active else 0,int((b.quantity>0).sum()<5),int((b.quantity<0).sum()<5),cash,
                        int(gross>0 and ((b.quantity==0)|covered).all() and abs(special)<1e-12)]
                    self.daymax[n]=np.maximum(self.daymax[n],[ratio,float(v.max()/nav)])
                    reason='OUTSIDE_MICRO_INTENDED_WINDOW' if not active else self.last_source_reason[n//4] if self.last_source_reason[n//4]!='SOURCE_READY' else 'PENDING_ORDER' if b.pending else 'BAND_OR_INTEGER_OR_MARK_DRIFT_RESIDUAL'
                    self.exposure_context[b.account_id,day.date[:4],reason]+=max(0.,.6-ratio) if active else .6
            for n,b in enumerate(self.books):
                for j in list(b.pending):self.finish_order(n,j,'SESSION_END_EXPIRED')
            self.save_day(day,end+2,session);self.history.append(np.where(day.valid[-1],day.closes[-1]*self.factor,np.nan));processed+=1
            if processed%100==0:
                print(f'{processed} sessions {day.date}; orders={len(self.orders)}; seconds={time.perf_counter()-started:.1f}',flush=True)
                publish(self.run/f'PROGRESS_{processed:04d}.json',{'status':'INCOMPLETE','sessions':processed,'last_rows':self.days[-8:]})
        for name,rows in [('DAILY_NAV_EXPOSURE',self.days),('OPPORTUNITY_AND_ALLOCATION',self.allocations),('COMMON_OPPORTUNITIES',self.opportunities),('PHYSICAL_ORDER_SUMMARIES',self.orders),('DAILY_STOCK_ATTRIBUTION',self.attribution)]:parquet(self.run/(name+'.parquet'),rows)
        publish(self.run/'SAMPLED_EXECUTIONS.json',self.samples)
        publish(self.run/'FAILURE_COUNTS.json',[{'account_id':k[0],'reason':k[1],'count':v} for k,v in self.failures.items()])
        publish(self.run/'COMMON_SKIP_COUNTS.json',[{'strategy':k[0],'year':k[1],'reason':k[2],'count':v} for k,v in self.matched_origins.items()])
        publish(self.run/'EXPOSURE_SHORTFALL_CONTEXT.json',[{'account_id':k[0],'year':k[1],'observed_context':k[2],'gross_fraction_minute_gap':v,'causal_attribution':'NOT_IDENTIFIABLE; OBSERVED_CONTEXT_ONLY'} for k,v in self.exposure_context.items()])
        publish(self.run/'ENDING_INVENTORY.json',[{'account_id':b.account_id,'quantity':list(map(int,b.quantity)),'claims':b.claims,'special':str(b.special),'maximum_residual':str(b.max_residual)} for b in self.books])
        publish(self.run/'HOLDING_DURATIONS.json',[{'account_id':b.account_id,**r} for b in self.books for r in b.durations]+[{'account_id':b.account_id,'ticker':j,'entry_session':s,'exit_session':None,'censored_at_session':session,'reason':'OPEN_AT_2024_BOUNDARY'} for b in self.books for j,s in b.first_held.items()])
        publish(self.run/'FORECAST_BIN_PNL.json',[{'account_id':b.account_id,'bin':['BELOW_PREFIX_MEDIAN','AT_OR_ABOVE_PREFIX_MEDIAN','NO_ACCEPTED_FORECAST'][k],'net_PnL_USD':float(self.bin_pnl[n,k])} for n,b in enumerate(self.books) for k in range(3)])
        result={'status':'COMPLETE','cases':8,'sessions':processed,'seconds':time.perf_counter()-started,'orders':len(self.orders),'allocation_rows':len(self.allocations)}
        publish(self.run/'RUN_RECEIPT.json',result);return result
