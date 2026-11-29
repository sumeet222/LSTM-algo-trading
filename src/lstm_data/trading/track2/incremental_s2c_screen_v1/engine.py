"""Shared chronological physical accounting for twenty independent four-arm policies.

Only diagnostic bin state is new; native raw-fill, Decimal cash/action kernels remain.
No simulated return shortcut, future endpoint pricing or model computation is used.
"""
from __future__ import annotations

from collections import Counter,defaultdict
from pathlib import Path
import hashlib
import json
import time

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from ..high_exposure_v1.book import Book as OriginalBook,D,ZERO,dec,YEAR_MICRO_MINUTES
from ..high_exposure_v1.engine import Engine as OriginalEngine,utc,minute,midnight
from ..high_exposure_v1.policy import waterfill
from ..stage_b_60pct_source_repair_v1.engine import Engine as StageBEngine,choose,rank_order
from ..stage_b_60pct_source_repair_v1.inputs import Inputs
from ..stage012.model_registry import SYMBOLS
from .common import POLICIES,MICRO,DAILY,ARMS,TENURE,STAGE_B,BINS,COMPONENTS,epoch,publish,budget,digest


class Book(OriginalBook):
    @property
    def retail(self) -> bool:
        return self.strategy in DAILY


class Engine(StageBEngine):
    def __init__(self, run: Path, source_run: Path, policies: tuple[str,...]=POLICIES,
                 selected_dates: set[str] | None=None, diagnostics: bool=True, keep_rows: bool=False):
        super().__init__(run,STAGE_B,selected_dates)
        self.source_run=source_run;self.policies=policies;self.N=4*len(policies);self.keep_rows=keep_rows;self.diagnostics=diagnostics
        self.Q=np.zeros((self.N,20),np.int64);self.books=[Book(p,a) for p in policies for a in ARMS]
        for n,b in enumerate(self.books):b.quantity=self.Q[n]
        self.inputs=Inputs(STAGE_B);self.risk=self.inputs
        self.scores=np.load(source_run/'COMPLETED_SIGNAL_SCORES.npz',allow_pickle=False)['scores']
        self.members=[{} for _ in policies];self.weekly_score=np.full((len(policies),20),np.nan);self.weekly_at=np.full(len(policies),-1,np.int64)
        self.pending_borrow=np.zeros((self.N,20),np.int64);self.pending_bin=np.zeros((self.N,20,4),np.int64)
        self.active_bin=np.full((self.N,20),2,np.int8);self.binding_end=np.full((self.N,20),-1,np.int64)
        self.bin_components=np.zeros((self.N,4,6));self.bin_index=np.full((len(policies),20),2,np.int64);self.bin_pnl=np.zeros((self.N,3))
        self.cover_end=np.full((len(policies),20),-1,np.int64)
        self.day_stats=np.zeros((self.N,13));self.extra_stats=np.zeros((self.N,12));self.daymax=np.zeros((self.N,7))
        self.previous_attribution=np.zeros((self.N,20,6));self.cash_cache=np.full(self.N,100000.);self.claim_cache=np.zeros(self.N);self.special_cache=np.zeros(self.N)
        self.audit_quantity=np.zeros_like(self.Q);self.normal_costs=[[ZERO,ZERO,ZERO] for _ in self.books];self.special_costs=[[ZERO,ZERO,ZERO] for _ in self.books]
        self.order_agg={};self.order_hash=hashlib.sha256();self.order_count=0;self.full_order_rows=[]
        self.qstats={};self.allocation_samples=[];self.sample_origins={};self.trace_seen=set()
        self.actual_fill_mask=np.zeros((self.N,len(self.inputs.data['origin'])),np.int32);self.selected_long=np.zeros((len(policies),len(self.inputs.data['origin'])),np.int32);self.selected_short=np.zeros_like(self.selected_long)
        self.existing_evaluation=np.zeros((self.N,len(self.inputs.data['origin'])),bool)
        self.last_source_reason=['BEFORE_FIRST_REVIEW']*len(policies);self.case_stock_year=defaultdict(lambda:np.zeros(6));self.year_bins={}
        self.orderlast={};self.days=[];self.attribution=[];self.opportunities=[];self.allocations=[];self.samples=[];self.durations_summary=Counter()
        self.writer=None;self.processed=0;self.month_counter=Counter()

    def qmatrix(self) -> np.ndarray:
        return self.Q

    def bins_at(self, t: int) -> np.ndarray:
        return np.where((self.active_bin<2)&(t>=self.binding_end),3,self.active_bin)

    def advance(self, t: int) -> None:
        if self.last_time is not None and t>self.last_time:
            dt=t-self.last_time;prices=np.rint(np.nan_to_num(self.marks)*1e6).astype(np.int64)
            amount=np.maximum(-self.Q,0)*prices
            self.pending_borrow+=amount*dt
            if self.diagnostics:
                # Split an elapsed interval at the genuine original forecast endpoint.
                known=self.active_bin<2
                covered=np.where(known,np.clip(self.binding_end-self.last_time,0,dt),dt)
                first=amount*covered;last=amount*(dt-covered)
                ni,ji=np.indices(self.Q.shape)
                self.pending_bin[ni,ji,self.active_bin]+=first
                self.pending_bin[:,:,3]+=last
        self.last_time=t

    def flush(self, n: int) -> None:
        if self.diagnostics:
            assert np.array_equal(self.pending_bin[n].sum(axis=1),self.pending_borrow[n]),'BIN_INTERVAL_SUPPORT_HOLD'
            self.bin_components[n,:,5]+=self.pending_bin[n].sum(axis=0).astype(float)*.02/float(YEAR_MICRO_MINUTES)
        OriginalEngine.flush(self,n)
        self.pending_bin[n]=0;self.cash_cache[n]=float(self.books[n].cash)

    def mark(self, close: np.ndarray, valid: np.ndarray, t: int, volume: np.ndarray) -> None:
        good=valid&np.isfinite(close);delta=np.where(good&np.isfinite(self.marks),close-self.marks,0.)
        if self.diagnostics:
            labels=(np.arange(self.N)[:,None]*4+self.bins_at(t)).ravel()
            self.bin_components[:,:,0]+=np.bincount(labels,weights=(self.Q*delta).ravel(),minlength=self.N*4).reshape(self.N,4)
        self.marks[good]=close[good];self.mark_at[good]=t;self.volumes[good]=volume[good]

    def batch_values(self) -> tuple[np.ndarray,np.ndarray,np.ndarray,np.ndarray,np.ndarray]:
        values=self.Q*np.nan_to_num(self.marks);long=np.maximum(values,0).sum(axis=1);short=np.maximum(-values,0).sum(axis=1)
        cash=self.cash_cache-self.pending_borrow.sum(axis=1).astype(float)*.02/float(YEAR_MICRO_MINUTES)
        nav=cash+self.claim_cache+values.sum(axis=1)+self.special_cache
        return nav,long,short,cash,values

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
        OriginalEngine.ticket(self,n,j,delta,t,origin,kind)
        if j in self.books[n].pending:
            o=self.books[n].pending[j];nav,long,short,cash,special=self.value(n,t)
            self.context[o.key]={'decision_NAV':nav,'decision_cash':cash,'decision_short_reserved':1.5*(short+max(0.,-special)),
                'decision_gross_USD':long+short+abs(special),'decision_shares':int(self.books[n].quantity[j]),
                'decision_mark':float(self.marks[j]),'prior_volume_receipt':o.volume_available,'initial_volume_cap':o.volume_cap,
                'liquidity_failed_attempts':0,'capital_failed_attempts':0,'tenure_failed_attempts':0,'size_reduced_attempts':0,'last_constraint':'NONE'}

    def finish_order(self, n: int, j: int, status: str) -> None:
        key=self.books[n].pending[j].key;ctx=self.context.pop(key,{})
        OriginalEngine.finish_order(self,n,j,status);row=self.orders.pop();row.update(ctx)
        self.order_hash.update(json.dumps(row,sort_keys=True,default=str,separators=(',',':')).encode()+b'\n');self.order_count+=1
        year=utc(int(row['decision'])).strftime('%Y');group=(n,year,str(row['kind']),str(row['status']))
        if group not in self.order_agg:self.order_agg[group]=dict(orders=0,zero=0,partial=0,full=0,portions=0,attempts=0,commission=0.,spread=0.,impact=0.,turnover=0.,raw_notional=0.,liquidity_failed_attempts=0,capital_failed_attempts=0,tenure_failed_attempts=0,size_reduced_attempts=0)
        agg=self.order_agg[group];filled=int(row['filled_shares']);remain=int(row['unfilled_shares'])
        for field,val in [('orders',1),('zero',filled==0),('partial',filled>0 and remain!=0),('full',remain==0),('portions',row['portions']),('attempts',row['attempts']),('commission',float(row['commission'])),('spread',float(row['spread'])),('impact',float(row['impact'])),('turnover',float(row['executed_notional'])),('raw_notional',float(row['raw_notional']))]:agg[field]+=val
        for field in ['liquidity_failed_attempts','capital_failed_attempts','tenure_failed_attempts','size_reduced_attempts']:agg[field]+=row.get(field,0)
        for k,name in enumerate(['commission','spread','impact']):self.normal_costs[n][k]+=D(str(row[name]))
        if filled and row['kind'] in ['MEMBERSHIP','WEIGHT']:
            i=self.inputs.index[int(row['origin'])];self.actual_fill_mask[n,i]|=1<<j
        if self.keep_rows:self.full_order_rows.append(row)
        category='ZERO' if not filled else 'PARTIAL' if remain else 'FULL'
        sample=(n//4,year,str(row['kind']),category,str(row.get('last_constraint','NONE')))
        if sample not in self.trace_seen:
            self.trace_seen.add(sample);self.samples.append({'trace':'ORDER_SUMMARY',**row})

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
                if b.retail and o.kind=='MEMBERSHIP' and b.quantity[j]*amount<0 and session-b.first_held.get(j,session)<TENURE[b.strategy]:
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
                self.audit_quantity[n,j]+=amount;assert np.array_equal(self.audit_quantity[n],b.quantity)
                self.cash_cache[n]=float(b.cash)
                if self.diagnostics:
                    state=int(self.bins_at(t)[n,j]);self.bin_components[n,state,0]+=amount*(self.marks[j]-raw)
                    self.bin_components[n,state,2:5]+=[float(row['commission']),float(row['spread']),float(row['impact'])]
                self.bin_pnl[n,self.bin_index[n//4,j]]+=amount*(self.marks[j]-raw)-float(o.paid-before)-float(row['spread'])-float(row['impact'])
                if (n//4,utc(t).year,'FILL') not in self.trace_seen:
                    self.trace_seen.add((n//4,utc(t).year,'FILL'))
                    self.samples.append({'trace':'FILL','account_id':b.account_id,'ticker':j,'order':o.key,'origin':o.origin,'parent_decision':o.decision,'decision':o.attempt_decision,
                        'effective':t,'posted':t+3,'volume_available':o.volume_available,'volume_cap':o.volume_cap,**row})
                if not o.remaining:self.finish_order(n,j,'FILLED')
                else:o.earliest=t+4;o.volume_available=t;o.volume_cap=0

    def refresh(self, strategy: int, day, origin: int, t: int, session: int, weekly: bool) -> None:
        policy=self.policies[strategy];p=POLICIES.index(policy);ix=self.inputs.index[origin];old=self.members[strategy]
        micro=policy in MICRO;funded=any(b.quantity.any() for b in self.books[4*strategy:4*strategy+4])
        if micro:score=self.scores[ix,p];signal_origin=origin;latest=origin+(3 if policy in ('BN-M01','BN-M03','BN-M05') else 0)
        else:
            if weekly or self.weekly_at[strategy]<0:
                self.weekly_score[strategy]=self.scores[ix,p];self.weekly_at[strategy]=int(self.inputs.extra['weekly_origin'][ix])
            score=self.weekly_score[strategy];signal_origin=int(self.weekly_at[strategy]);latest=int(self.inputs.extra['long_cutoff'][ix])
        g=self.inputs.values(origin,t);signal=np.isfinite(score);market=np.isfinite(self.marks)&(t-self.mark_at<=5)
        eligible=signal&np.isfinite(g).all(axis=1)&(g>0).all(axis=1)&market;reasons=[]
        if signal.sum()<10:reasons.append('SIGNAL_CAPACITY_LT10')
        if eligible.sum()<10:reasons.append('COMMON_POOL_LT10')
        if micro or weekly or not funded:
            prior=old if micro or funded else {};proposed=choose(score,eligible,prior,session,TENURE[policy])
            if not proposed and old and eligible.sum()>=10:reasons.append('MIN_TENURE_OR_MEMBERSHIP_INPUT_HOLD')
        else:proposed=old.copy()
        if not proposed:reasons.append('NO_SHARED_5X5_BASKET')
        for j in proposed:
            if not eligible[j]:reasons.append('RETAINED_MEMBER_INPUT_MISSING:'+SYMBOLS[j])
        if any(b.pending or t<b.locked_until for b in self.books[4*strategy:4*strategy+4]):reasons.append('COMMON_IN_FLIGHT_ORDER_HOLD')
        if any(not np.isfinite(self.value(n,t)[0]) or self.value(n,t)[0]<=0 for n in range(4*strategy,4*strategy+4)):reasons.append('COMMON_FINANCIAL_STATE_HOLD')
        ready=not reasons;bare=rank_order(score,signal&market);raw=set(bare[:5]+bare[-5:]) if len(bare)>=10 else set()
        def bits(mask):return sum(1<<int(j) for j in np.flatnonzero(mask))
        self.opportunities.append({'strategy':policy,'date':day.date,'year':day.date[:4],'origin':origin,'decision':t,'signal_origin':signal_origin,'signal_available':latest+2,
            'membership_review':micro or weekly,'rankable':int(signal.sum()),'common_eligible':int(eligible.sum()),'signal_mask':bits(signal),'model_mask':bits(np.isfinite(g[:,3])),
            'rolling_mask':bits(np.isfinite(g[:,1])),'EWMA_mask':bits(np.isfinite(g[:,2])),'market_mask':bits(market),'common_mask':bits(eligible),
            'selected':'|'.join(f'{SYMBOLS[j]}:{s}' for j,(s,_) in sorted(proposed.items())),'displaced':len(set(proposed)-raw),'status':'READY' if ready else 'KEEP_OR_DEFER',
            'primary_failure':reasons[0] if reasons else 'ACCEPTED','reasons':'|'.join(reasons)})
        assert latest+2<=t and signal_origin<=origin
        self.last_source_reason[strategy]=reasons[0] if reasons else 'SOURCE_READY'
        if not ready:
            for reason in reasons:self.matched_origins[policy,day.date[:4],reason]+=1
            return
        self.members[strategy]=proposed
        self.selected_long[strategy,ix]=sum(1<<j for j,(s,_) in proposed.items() if s==1)
        self.selected_short[strategy,ix]=sum(1<<j for j,(s,_) in proposed.items() if s==-1)
        for j in proposed:
            self.bin_index[strategy,j]=int(not self.inputs.data['magnitude'][ix,j]<self.inputs.data['b'][ix,j]);self.cover_end[strategy,j]=self.endpoints[origin]
        # Financial flush stays at precisely its Stage B position. Attribution has
        # already captured every elapsed interval in pending_bin under its old state.
        for n in range(4*strategy,4*strategy+4):
            self.flush(n);b=self.books[n];nav,*_=self.value(n,t);targets=np.zeros(20)
            for side in [1,-1]:
                js=[j for j,(s,_) in sorted(proposed.items()) if s==side];targets[js]=side*waterfill(g[js,n%4],.3,.09)*nav
            for j in range(20):
                current=float(b.quantity[j]*self.marks[j]) if b.quantity[j] else 0.;target=float(targets[j])
                if j in proposed and current!=0:self.existing_evaluation[n,ix]=True
                replacement=(j not in proposed and bool(b.quantity[j])) or (j in proposed and (not b.quantity[j] or np.sign(b.quantity[j])!=proposed[j][0]))
                allowed=replacement or (abs(target-current)>.2*abs(current) and abs(target-current)>1000);band='ALLOWED' if allowed else 'WEIGHT_BAND'
                if b.retail and not b.quantity[j] and 0<abs(target)<2000:allowed=False;band='RETAIL_NEW_TICKET_LT2000'
                requested=int(np.trunc(target/self.marks[j])) if target else 0;created=bool(allowed and requested!=b.quantity[j])
                if allowed:self.ticket(n,j,requested-int(b.quantity[j]),t,origin,'MEMBERSHIP' if replacement else 'WEIGHT')
                if j not in proposed:continue
                if created:
                    self.active_bin[n,j]=self.bin_index[strategy,j];self.binding_end[n,j]=self.endpoints[origin]
                state=int(self.bin_index[strategy,j]);key=(n,day.date[:4],j,state)
                if key not in self.qstats:self.qstats[key]=dict(count=0,q_sum=0.,q_square_sum=0.,q_min=2.,q_max=0.,q_clip_low=0,q_clip_high=0,target_weight_sum=0.,magnitude_sum=0.,reference_sum=0.,orders_created=0,band_suppressed=0,existing_inventory_evaluations=0)
                z=self.qstats[key];q=float(g[j,n%4]);z['count']+=1;z['q_sum']+=q;z['q_square_sum']+=q*q;z['q_min']=min(z['q_min'],q);z['q_max']=max(z['q_max'],q)
                z['q_clip_low']+=q==.5;z['q_clip_high']+=q==1.5;z['target_weight_sum']+=abs(target)/nav;z['magnitude_sum']+=float(self.inputs.data['magnitude'][ix,j]);z['reference_sum']+=float(self.inputs.data['b'][ix,j])
                z['orders_created']+=created;z['band_suppressed']+=not allowed;z['existing_inventory_evaluations']+=current!=0
                samplekey=(strategy,day.date[:4],origin-int(day.starts[0]))
                if samplekey not in self.sample_origins or self.sample_origins[samplekey]==origin:
                    self.sample_origins[samplekey]=origin
                    self.allocation_samples.append({'account_id':b.account_id,'strategy':policy,'arm':b.arm,'date':day.date,'origin':origin,'decision':t,'ticker':j,'side':proposed[j][0],
                        'q':q,'mhat':float(self.inputs.data['magnitude'][ix,j]),'b':float(self.inputs.data['b'][ix,j]),'floor':float(self.inputs.data['floor'][ix,j]),'target_USD':target,'current_USD':current,'NAV':nav,
                        'band':band,'order_created':created,'forecast_available':int(self.inputs.data['available'][ix,j]),'control_latest':int(self.inputs.data['control_latest'][ix]),'binding_bin':int(self.active_bin[n,j])})

    def risk_and_carry(self, t: int, opening: bool=False) -> None:
        nav,long,short,cash,values=self.batch_values();special=self.special_cache
        gross=abs(values).sum(axis=1)+abs(special)
        liabilities=np.asarray([sum(-float(v) for v,_,_ in b.claims.values() if v<0) for b in self.books])
        deficit=cash<1.5*(short+np.maximum(0.,-special))+liabilities-1e-7
        carry=opening&np.asarray([b.strategy in MICRO for b in self.books],dtype=bool)&(self.Q!=0).any(axis=1)
        breach=(nav<=0)|(gross>.6*nav+1e-7)|(abs(values)>.09*nav[:,None]+1e-7).any(axis=1)|deficit|carry
        for n in np.flatnonzero(breach&np.isfinite(nav)):
            n=int(n);b=self.books[n]
            if t<b.locked_until or b.pending:continue
            self.flush(n);scale=max(0.,min(1.,(.6*nav[n]-abs(special[n]))/gross[n])) if gross[n]>0 else 0.
            if deficit[n] and long[n]+.5*short[n]>0:scale=max(0.,min(scale,(cash[n]+long[n]-short[n]-liabilities[n]-1.5*max(0.,-special[n]))/(long[n]+.5*short[n])))
            for j,q in enumerate(b.quantity):
                if not q:continue
                maxq=int(np.floor(.09*nav[n]/self.marks[j]+1e-12));size=min(abs(int(q)),maxq,int(np.floor(abs(int(q))*scale+1e-12)))
                target=0 if carry[n] or nav[n]<=0 else int(np.sign(q))*max(0,size)
                if target!=q:self.ticket(n,j,target-int(q),t,t,'CARRY_LIQUIDATION' if carry[n] else 'HARD_RISK')

    def action_days(self, day, opened: int) -> None:
        while self.action_cursor<len(self.actions) and self.actions[self.action_cursor][0]<=opened:
            at,_,kind,a=self.actions[self.action_cursor];self.action_cursor+=1
            if at<minute('2021-01-01T00:00:00Z'):continue
            self.advance(at);j=SYMBOLS.index(a.symbol)
            for n,b in enumerate(self.books):
                self.flush(n)
                if kind=='PAY':b.pay(a.event_id)
                elif a.action_type=='SPLIT':
                    if a.split_ratio_new_old is None:raise ValueError('SPLIT_TERMS_HOLD')
                    b.split(j,a.split_ratio_new_old);value=D(int(self.audit_quantity[n,j]))*a.split_ratio_new_old
                    assert value==value.to_integral_value();self.audit_quantity[n,j]=int(value)
                else:
                    if a.amount is None or a.payable_date is None:raise ValueError('ACTION_ACCOUNTING_SOURCE_HOLD')
                    value=int(b.quantity[j])*float(a.amount);b.dividend(a.event_id,j,a.amount,minute(midnight(a.payable_date)))
                    if self.diagnostics:self.bin_components[n,int(self.bins_at(at)[n,j]),1]+=value
                self.cash_cache[n]=float(b.cash);self.claim_cache[n]=float(b.claim_value())
            if kind=='EX' and a.action_type=='SPLIT':self.marks[j]/=float(a.split_ratio_new_old or 1)
        self.advance(opened)
        for n,b in enumerate(self.books):
            self.flush(n);before=float(b.special_cash_gross)+float(b.special_value(utc(opened)) or 0)
            b.special_payment(utc(opened));after=float(b.special_cash_gross)+float(b.special_value(utc(opened)) or 0)
            if self.diagnostics:self.bin_components[n,2,1]+=after-before
            if day.date=='2021-06-03':
                b.distribute(self.market.clock)
                if b.special is not None:self.special_cursor[n]=opened
            self.cash_cache[n]=float(b.cash);self.claim_cache[n]=float(b.claim_value())
            value=b.special_value(utc(opened));self.special_cache[n]=float(value) if value is not None else np.nan
        assert np.array_equal(self.audit_quantity,self.Q),'SPLIT_INVENTORY_RECONCILIATION_HOLD'

    def special_events(self, t: int, day) -> None:
        if t-3 not in day.ogn:return
        before={n:(float(b.special_cash_gross)+float(b.special_value(utc(t)) or 0),float(b.commissions[6]),float(b.spreads[6]),float(b.impacts[6]),float(b.borrows[6])) for n,b in enumerate(self.books) if b.special is not None}
        OriginalEngine.special_events(self,t,day)
        for n,values in before.items():
            b=self.books[n];after=[float(b.special_cash_gross)+float(b.special_value(utc(t)) or 0),float(b.commissions[6]),float(b.spreads[6]),float(b.impacts[6]),float(b.borrows[6])]
            delta=np.asarray(after)-np.asarray(values)
            if self.diagnostics:self.bin_components[n,2,1:]+=delta
            for k in range(3):self.special_costs[n][k]+=D(str(delta[k+1]))
            self.cash_cache[n]=float(b.cash);value=b.special_value(utc(t));self.special_cache[n]=float(value) if value is not None else np.nan

    def exposure(self, t: int, opened: int, end: int) -> None:
        nav,long,short,cash,v=self.batch_values();special=self.special_cache;ok=np.isfinite(nav)&(nav>0);safe=np.where(ok,nav,1.)
        gross=long+short+abs(special);ratio=np.where(ok,gross/safe,0.);absolute=abs(v)
        reserve=1.5*(short+np.maximum(0.,-special));liabilities=np.asarray([sum(-float(x) for x,_,_ in b.claims.values() if x<0) for b in self.books])
        stale=((t-self.mark_at>5)&(self.Q!=0)).any(axis=1);longnames=(self.Q>0).sum(axis=1);shortnames=(self.Q<0).sum(axis=1)
        inc=np.column_stack([ratio,(long-short+special)/safe,long/safe,short/safe,gross,gross>0,np.ones(self.N),gross>.6*safe+1e-7,(absolute>.09*safe[:,None]+1e-7).any(axis=1),(cash-reserve-liabilities)/safe,longnames,shortnames,stale])
        self.day_stats+=np.where(ok[:,None],inc,0.)
        covered=t<np.repeat(self.cover_end,4,axis=0);covgross=(absolute*covered).sum(axis=1)/safe;anycovered=(covered&(self.Q!=0)).any(axis=1)
        active=np.asarray([b.retail or opened+66<=t<end-14 for b in self.books])
        extra=np.column_stack([covgross,anycovered,ratio*active,active,(long/safe>=.285)&(long/safe<=.315),(short/safe>=.285)&(short/safe<=.315),(ratio>=.57)&(ratio<=.63),np.maximum(0.,.6-ratio)*active,longnames<5,shortnames<5,cash,((self.Q==0)|covered).all(axis=1)&(gross>0)&(abs(special)<1e-12)])
        self.extra_stats+=np.where(ok[:,None],extra,0.)
        peaks=np.column_stack([ratio,absolute.max(axis=1)/safe,long/safe,short/safe,abs((long-short+special)/safe),cash/safe,reserve/safe]);self.daymax=np.maximum(self.daymax,np.where(ok[:,None],peaks,0.))
        for n in np.flatnonzero(~ok):self.failures[self.books[int(n)].account_id,'UNMEASURABLE_EXPOSURE_MINUTE']+=1

    def save_day(self, day, t: int, session: int) -> None:
        OriginalEngine.save_day(self,day,t,session)
        for n in range(self.N):
            r=self.days[-self.N+n];r['gross_above_60_minutes']=r.pop('gross_above_100_minutes');r['name_above_9_minutes']=r.pop('name_above_15_minutes')
            r.update(dict(zip(['forecast_covered_gross_fraction_minutes','forecast_covered_any_minutes','active_gross_fraction_minutes','active_measured_minutes','near30_long_minutes','near30_short_minutes','near60_gross_minutes','gross_target_gap_minutes','long_names_below5_minutes','short_names_below5_minutes','cash_dollar_minutes','fully_forecast_covered_minutes'],map(float,self.extra_stats[n]))))
            r.update(dict(zip(['max_gross','max_name','max_long','max_short','max_abs_net','max_cash_fraction','max_reserved_fraction'],map(float,self.daymax[n]))))
            for spell in self.books[n].durations:self.durations_summary[n,day.date[:4],spell['side'],spell['reason'],min(300,int(spell['exit_session'])-int(spell['entry_session']))]+=1
            self.books[n].durations.clear()
            self.year_bins[n,day.date[:4]]=self.bin_components[n].copy()
        for x in self.attribution:self.case_stock_year[x['account_id'],str(x['date'])[:4],int(x['ticker'])]+=np.asarray([x[c] for c in COMPONENTS])
        self.attribution.clear()
        if not self.keep_rows and len(self.days)>=20*self.N:self.write_days()

    def write_days(self) -> None:
        if not self.days:return
        table=pa.Table.from_pandas(pd.DataFrame(self.days),preserve_index=False)
        if self.writer is None:self.writer=pq.ParquetWriter(self.run/'DAILY_80_BOOK_NAV.parquet',table.schema,compression='zstd')
        self.writer.write_table(table);self.days.clear()

    def run_all(self) -> dict:
        started=time.perf_counter();session=-1;processed=0
        for day in self.market.days():
            if self.selected_dates is not None and day.date>max(self.selected_dates):break
            for j,ratio in self.signal_splits.get(day.date,[]):self.factor[j]*=ratio
            if day.date<'2021-01-01':
                self.marks=np.where(day.valid[-1],day.closes[-1],self.marks);self.mark_at[:]=int(day.starts[-1])+3;continue
            session+=1
            if self.selected_dates is not None and day.date not in self.selected_dates:continue
            opened,end=int(day.starts[0]),int(day.starts[-1])+1;self.day_stats[:]=0;self.extra_stats[:]=0;self.daymax[:]=0
            self.day_missing_minutes=int((~day.valid).sum());self.action_days(day,opened);weekly=day.date in self.weekly_dates
            for g,policy in enumerate(self.policies):
                if policy in MICRO:self.members[g]={}
            for t in range(opened,end+3):
                self.advance(t);observed=t-opened-3
                if 0<=observed<len(day.starts):self.mark(day.closes[observed],day.valid[observed],t,day.volumes[observed])
                if day.date in ('2021-06-03','2021-06-04'):self.special_events(t,day)
                self.refresh_retry_capacity(t);self.execute(day,t,session)
                if t<end:self.risk_and_carry(t,opening=t==opened+2)
                for offset in [60,240]:
                    if t==opened+offset+5 and t<end:
                        for g,policy in enumerate(self.policies):
                            if policy in MICRO or offset==60 and len(day.starts)==390:self.refresh(g,day,opened+offset,t,session,weekly if policy in DAILY else False)
                if t==end-15:
                    for n,b in enumerate(self.books):
                        if b.strategy not in MICRO:continue
                        self.flush(n)
                        for j,q in enumerate(b.quantity):
                            if q:self.ticket(n,j,-int(q),t,t,'SCHEDULED_FLAT')
                if opened<=t<end:self.exposure(t,opened,end)
            for n,b in enumerate(self.books):
                for j in list(b.pending):self.finish_order(n,j,'SESSION_END_EXPIRED')
            self.save_day(day,end+2,session);processed+=1;self.processed=processed
            if processed%100==0:
                print(f'{processed} sessions {day.date}; orders={self.order_count}; seconds={time.perf_counter()-started:.1f}; bytes={budget(self.source_run)}',flush=True)
        if not self.keep_rows:
            self.write_days()
            if self.writer is not None:self.writer.close()
        self.save_compact()
        result={'status':'COMPLETE','accounts':self.N,'policies':list(self.policies),'sessions':processed,'orders':self.order_count,'order_SHA256':self.order_hash.hexdigest(),'seconds':time.perf_counter()-started,'diagnostics':self.diagnostics,
            'all_fill_split_quantities_and_order_cost_components':'PASS_ONLINE_INDEPENDENT_AUDIT'}
        publish(self.run/'EXECUTION_RECEIPT.json',result);return result

    def save_compact(self) -> None:
        if not np.array_equal(self.audit_quantity,self.Q):raise AssertionError('ALL_FILL_SPLIT_QUANTITY_HOLD')
        for n,b in enumerate(self.books):
            for k,field in enumerate(['commissions','spreads','impacts']):
                if abs(self.normal_costs[n][k]+self.special_costs[n][k]-sum(getattr(b,field),ZERO))>D('1e-7'):raise AssertionError('ALL_ORDER_COMPONENT_HOLD')
        pd.DataFrame(self.opportunities).to_parquet(self.run/'COMMON_SOURCE_OPPORTUNITIES.parquet',index=False,compression='zstd')
        pd.DataFrame(self.allocation_samples).to_parquet(self.run/'BOUNDED_MATCHED_ALLOCATIONS.parquet',index=False,compression='zstd')
        pd.DataFrame([{'account_id':self.books[n].account_id,'strategy':self.books[n].strategy,'arm':self.books[n].arm,'year':year,'ticker':j,'bin':BINS[state],**z} for (n,year,j,state),z in self.qstats.items()]).to_parquet(self.run/'PAIRED_ALLOCATION_SUMMARY.parquet',index=False,compression='zstd')
        pd.DataFrame([{'account_id':self.books[n].account_id,'strategy':self.books[n].strategy,'arm':self.books[n].arm,'year':year,'kind':kind,'status':status,**z} for (n,year,kind,status),z in self.order_agg.items()]).to_csv(self.run/'COMPACT_ORDER_FUNNEL.csv',index=False,float_format='%.14g')
        pd.DataFrame([{'account_id':account,'year':year,'ticker':j,**dict(zip(COMPONENTS,map(float,v)))} for (account,year,j),v in self.case_stock_year.items()]).to_parquet(self.run/'YEAR_STOCK_COMPONENTS.parquet',index=False,compression='zstd')
        pd.DataFrame([{'account_id':self.books[n].account_id,'year':year,'side':side,'reason':reason,'sessions':duration,'count':count} for (n,year,side,reason,duration),count in self.durations_summary.items()]).to_csv(self.run/'HOLDING_DURATION_COUNTS.csv',index=False)
        np.savez_compressed(self.run/'PHYSICAL_COVERAGE_KEYS.npz',filled=self.actual_fill_mask,selected_long=self.selected_long,selected_short=self.selected_short,existing_evaluation=self.existing_evaluation)
        publish(self.run/'ENDING_INVENTORY.json',[{'account_id':b.account_id,'quantity':list(map(int,b.quantity)),'independent_fill_split_quantity':list(map(int,self.audit_quantity[n])),
            'claims':b.claims,'special':str(b.special),'maximum_residual':str(b.max_residual),'normal_costs':list(map(str,self.normal_costs[n])),'special_costs':list(map(str,self.special_costs[n]))} for n,b in enumerate(self.books)])
        publish(self.run/'BOUNDED_CAUSAL_TRACES.json',self.samples)
        publish(self.run/'FAILURE_COUNTS.json',[{'account_id':a,'reason':reason,'attempts':count} for (a,reason),count in self.failures.items()])
        data=[];borrow_bins=[]
        for (n,year),cumulative in self.year_bins.items():
            prior=self.year_bins.get((n,str(int(year)-1)),np.zeros((4,6)))
            change=cumulative-prior
            data.append({'account_id':self.books[n].account_id,'year':year,**dict(zip(COMPONENTS,map(float,change.sum(axis=0)))),
                'association':'TOTAL_BRIDGE_ONLY; BIN_NET_DIAGNOSTIC_HOLD; NO_PER_BIN_PNL_PUBLICATION'})
            for state in range(4):borrow_bins.append({'account_id':self.books[n].account_id,'year':year,'bin':BINS[state],'borrow_USD':float(change[state,5]),
                'scope':'VALIDATED_OLD_INTERVAL_BORROW_ONLY; NO_PRICE_ACTION_OR_NET_BIN_CLAIM'})
        pd.DataFrame(data).to_csv(self.run/'BIN_COMPONENT_TOTALS.csv',index=False,float_format='%.14g')
        pd.DataFrame(borrow_bins).to_csv(self.run/'VALIDATED_BIN_BORROW_ONLY.csv',index=False,float_format='%.14g')
