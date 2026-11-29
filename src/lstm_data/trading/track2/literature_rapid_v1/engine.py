"""Thin mechanism adapter over unchanged native physical fills/cash/actions."""
from __future__ import annotations
from collections import Counter,defaultdict
from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
import time
import numpy as np
import pandas as pd

from ..incremental_s2c_screen_v1.engine import Engine as Native,Book
from ..incremental_s2c_screen_v1.common import POLICIES,MICRO,COMPONENTS
from ..high_exposure_v1.engine import Engine as Financial,utc
from ..high_exposure_v1.book import D,ZERO
from ..high_exposure_v1.policy import waterfill
from ..stage_b_60pct_source_repair_v1.engine import choose
from ..stage012.model_registry import SYMBOLS
from ..rapid_v1.sources import RawMarket
from .common import ANCHORS,PRIOR,size
from .risk import Risk


@dataclass(frozen=True)
class Arm:
    anchor: str
    name: str
    kind: str
    state: str=''
    qarm: int=3


class MemoryMarket(RawMarket):
    """Same original read-only day arrays; no second raw-month decompression."""
    def __init__(self,clock,days):self.clock=clock;self._days=days
    def days(self,include_signals: bool=False):
        if include_signals:raise ValueError('NO_NEW_SIGNALS_FROM_MEMORY_MARKET')
        return iter(self._days)


def is_low(value: float) -> bool:
    return bool(np.isfinite(value) and value<1.)


class Engine(Native):
    def __init__(self,run: Path,risk: Risk,arms: list[Arm],marks: np.ndarray,mark_at: np.ndarray,
                 model_scores: dict | None=None,start: str='2021-01-04'):
        super().__init__(run,PRIOR,ANCHORS,diagnostics=False)
        self.arms=arms;self.N=len(arms);self.books=[Book(a.anchor,a.name) for a in arms];self.Q=np.zeros((self.N,20),np.int64)
        for n,b in enumerate(self.books):b.quantity=self.Q[n]
        self.inputs=risk.inputs;self.risk_context=risk;self.marks=marks.copy();self.mark_at=mark_at.copy();self.start=start
        self.pending_borrow=np.zeros((self.N,20),np.int64);self.pending_bin=np.zeros((self.N,20,4),np.int64)
        self.active_bin=np.full((self.N,20),2,np.int8);self.binding_end=np.full((self.N,20),-1,np.int64);self.bin_components=np.zeros((self.N,4,6));self.bin_pnl=np.zeros((self.N,3))
        self.cash_cache=np.full(self.N,100000.);self.claim_cache=np.zeros(self.N);self.special_cache=np.zeros(self.N)
        self.day_stats=np.zeros((self.N,13));self.extra_stats=np.zeros((self.N,12));self.daymax=np.zeros((self.N,7));self.previous_attribution=np.zeros((self.N,20,6))
        self.audit_quantity=np.zeros_like(self.Q);self.normal_costs=[[ZERO,ZERO,ZERO] for _ in arms];self.special_costs=[[ZERO,ZERO,ZERO] for _ in arms]
        self.actual_fill_mask=np.zeros((self.N,len(self.inputs.index)),np.int32);self.existing_evaluation=np.zeros((self.N,len(self.inputs.index)),bool)
        self.cover=np.full((self.N,20),-1,np.int64);self.review_target=np.full(self.N,.6)
        self.ledger=[];self.review_counts=Counter();self.age_hist=np.zeros((self.N,390691),np.int64);self.held_since=np.full((self.N,20),-1,np.int64)
        self.age_sum=np.zeros(self.N);self.age_count=np.zeros(self.N,np.int64);self.current_sched=0;self.current_year='';self.model_scores=model_scores
        self.days=[];self.attribution=[];self.opportunities=[];self.samples=[];self.context={};self.per_stock_year=defaultdict(lambda:np.zeros(6));self.day_year_age={}
        self.intent={}
        events=pd.read_parquet(PRIOR/'COMMON_SOURCE_OPPORTUNITIES.parquet',filters=[('strategy','in',list(ANCHORS))])
        assert not events.duplicated(['strategy','origin']).any(),'AMBIGUOUS_CAUSAL_SHADOW_ID'
        for r in events.to_dict('records'):self.intent[str(r['strategy']),int(r['origin'])]=r
        self.arm_members=[{} for _ in arms];self.result={}
        # Empty2022 model books have no earlier shares/claims/actions to process.
        self.action_cursor=next((i for i,x in enumerate(self.actions) if utc(x[0]).strftime('%Y-%m-%d')>=start),len(self.actions))

    def execute(self,day,t: int,session: int) -> None:
        before=self.Q.copy();super().execute(day,t,session)
        opened=(self.Q!=0)&((before==0)|(np.sign(self.Q)!=np.sign(before)));closed=self.Q==0
        self.held_since[opened]=self.current_sched;self.held_since[closed]=-1

    def finish_order(self,n: int,j: int,status: str) -> None:
        super().finish_order(n,j,status)
        if len(self.samples)>1000:self.samples=self.samples[-1000:]  # bounded diagnostic samples, never order/account data

    def exposure(self,t: int,opened: int,end: int) -> None:
        nav,long,short,cash,v=self.batch_values();special=self.special_cache;ok=np.isfinite(nav)&(nav>0);safe=np.where(ok,nav,1.);gross=long+short+abs(special);ratio=gross/safe
        reserve=1.5*(short+np.maximum(0.,-special));liabilities=np.asarray([sum(-float(x) for x,_,_ in b.claims.values() if x<0) for b in self.books])
        stale=((t-self.mark_at>5)&(self.Q!=0)).any(axis=1);ln=(self.Q>0).sum(axis=1);sn=(self.Q<0).sum(axis=1)
        values=np.column_stack([ratio,(long-short+special)/safe,long/safe,short/safe,gross,gross>0,np.ones(self.N),gross>.6*safe+1e-7,(abs(v)>.09*safe[:,None]+1e-7).any(axis=1),(cash-reserve-liabilities)/safe,ln,sn,stale]);self.day_stats+=np.where(ok[:,None],values,0.)
        covered=t<self.cover;covgross=(abs(v)*covered).sum(axis=1)/safe
        active=np.asarray([b.retail or opened+66<=t<end-14 for b in self.books]);extra=np.column_stack([covgross,(covered&(self.Q!=0)).any(axis=1),ratio*active,active,(long/safe>=.285)&(long/safe<=.315),(short/safe>=.285)&(short/safe<=.315),(ratio>=.57)&(ratio<=.63),np.maximum(0.,self.review_target-ratio)*active,ln<5,sn<5,cash,((self.Q==0)|covered).all(axis=1)&(gross>0)&(abs(special)<1e-12)])
        self.extra_stats+=np.where(ok[:,None],extra,0.)
        peak=np.column_stack([ratio,abs(v).max(axis=1)/safe,long/safe,short/safe,abs((long-short+special)/safe),cash/safe,reserve/safe]);self.daymax=np.maximum(self.daymax,np.where(ok[:,None],peak,0.))
        nn,jj=np.where((self.Q!=0)&(self.held_since>=0)&ok[:,None]);ages=np.maximum(0,self.current_sched-self.held_since[nn,jj]);np.add.at(self.age_hist,(nn,ages),1)
        np.add.at(self.age_sum,nn,ages);np.add.at(self.age_count,nn,1)
        for n in np.flatnonzero(~ok):self.failures[self.books[int(n)].account_id,'UNMEASURABLE_EXPOSURE_MINUTE']+=1

    def record(self,n: int,origin: int,status: str,js: list[int],sides: np.ndarray,state: float=np.nan,shadow=None) -> None:
        self.review_counts[n,self.current_year,status]+=1
        self.ledger.append({'account':n,'origin':origin,'status':status,'state_Q':state,'long_mask':sum(1<<j for j,s in zip(js,sides) if s>0),'short_mask':sum(1<<j for j,s in zip(js,sides) if s<0),'shadow_intent_NONEXECUTED':shadow})

    def refresh(self,strategy: int,day,origin: int,t: int,session: int,weekly: bool) -> None:
        anchor=self.policies[strategy];event=self.intent.get((anchor,origin));i=self.inputs.index[origin]
        for n,a in enumerate(self.arms):
            if a.anchor!=anchor:continue
            if a.kind=='MODEL':
                if origin!=int(day.starts[0])+60:continue
                self.model_refresh(n,day,origin,t,session);continue
            if event is None or event['status']!='READY':
                self.record(n,origin,'SOURCE_'+(event['primary_failure'] if event else 'MISSING_ORIGIN'),[],np.array([]));continue
            assert int(event['decision'])==t and int(event['signal_available'])<=t,'SHADOW_CAUSAL_CLOCK_HOLD'
            selected=[x.split(':') for x in str(event['selected']).split('|')];js=[SYMBOLS.index(x[0]) for x in selected];sides=np.asarray([int(x[1]) for x in selected])
            g=self.inputs.values(origin,t)
            assert len(js)==10 and np.isfinite(g[js]).all() and self.inputs.data['available'][i,js].max()<=t
            # Received-horizon context is distinct from a bin/lot or unchanged old allocation.
            available=np.isfinite(g[:,3]);self.cover[n,available]=self.endpoints[origin]
            if self.books[n].pending or t<self.books[n].locked_until:self.record(n,origin,'OWN_IN_FLIGHT_OR_LOCK',js,sides);continue
            if not np.isfinite(self.value(n,t)[0]) or self.value(n,t)[0]<=0:raise AssertionError('OWN_FINANCIAL_HOLD')
            q=g[js,a.qarm];gross=.6;state=np.nan
            if a.kind=='T1':
                state=self.risk_context.state(origin,js,a.state)
                if not np.isfinite(state):self.record(n,origin,'HOLD_STATE_REFERENCE',js,sides);continue
            if a.kind=='T5':
                q=self.risk_context.downside_q(origin,js,sides)
                if not np.isfinite(q).all():self.record(n,origin,'HOLD_SIGNED_HISTORY',js,sides);continue
            if a.kind=='T4':
                if origin not in self.risk_context.T4:self.risk_context.T4[origin]=self.risk_context.basket_risk(origin,js,sides)
                vh,vp,_=self.risk_context.T4[origin];v=vh if a.state=='CLASSICAL' else vp
                if not np.isfinite(v):self.record(n,origin,'HOLD_CURRENT_COVARIANCE',js,sides);continue
                gross=float(np.clip(.6*float(self.risk_context.prefix['T4']['V_ref'])/max(v,1e-12),.3,.6))
                q=g[js,3] if a.qarm==3 else np.ones(10)
            self.review_target[n]=gross
            self.flush(n)
            targets=self.targets(n,js,sides,q,gross,t)
            if a.kind=='T1' and is_low(state):
                shadow=[[j,int(s),int(np.trunc(targets[j]/self.marks[j]))] for j,s in zip(js,sides)]
                self.record(n,origin,'DEFERRED_DISCRETIONARY',js,sides,state,shadow);continue
            self.place(n,targets,js,sides,t,origin);self.record(n,origin,'REVIEW_PERMITTED',js,sides,state)

    def targets(self,n: int,js: list[int],sides: np.ndarray,q: np.ndarray,gross: float,t: int) -> np.ndarray:
        nav=self.value(n,t)[0];targets=np.zeros(20)
        for side in [1,-1]:
            mask=sides==side;j=np.asarray(js)[mask];targets[j]=side*waterfill(q[mask],gross/2,.09)*nav
        assert abs(targets).max()<=.09*nav+1e-7 and abs(targets).sum()<=gross*nav+1e-7
        return targets

    def place(self,n: int,targets: np.ndarray,js: list[int],sides: np.ndarray,t: int,origin: int) -> None:
        self.flush(n);b=self.books[n];signs=dict(zip(js,sides))
        for j in range(20):
            current=float(b.quantity[j]*self.marks[j]) if b.quantity[j] else 0.;target=targets[j]
            replacement=(j not in signs and bool(b.quantity[j])) or (j in signs and (not b.quantity[j] or np.sign(b.quantity[j])!=signs[j]))
            allowed=replacement or (abs(target-current)>.2*abs(current) and abs(target-current)>1000)
            if b.retail and not b.quantity[j] and 0<abs(target)<2000:allowed=False
            requested=int(np.trunc(target/self.marks[j])) if target else 0
            if allowed:self.ticket(n,j,requested-int(b.quantity[j]),t,origin,'MEMBERSHIP' if replacement else 'WEIGHT')

    def model_refresh(self,n: int,day,origin: int,t: int,session: int) -> None:
        if len(day.starts)!=390:self.record(n,origin,'KNOWN_CALENDAR_NO_SAME_SESSION_ENDPOINT',[],np.array([]));return
        score=np.full(20,np.nan) if self.model_scores is None else self.model_scores.get((self.arms[n].name,origin),np.full(20,np.nan))
        g=self.inputs.values(origin,t);eligible=np.isfinite(score)&np.isfinite(g).all(axis=1)&np.isfinite(self.marks)&(t-self.mark_at<=5)
        selected=choose(score,eligible,{},session)
        if not selected:self.record(n,origin,'HOLD_MODEL_OR_CAUSAL_FEATURES',[],np.array([]));return
        js=sorted(selected);side=np.asarray([selected[j][0] for j in js])
        self.cover[n,np.isfinite(g[:,3])]=self.endpoints[origin]
        if self.books[n].pending or t<self.books[n].locked_until:self.record(n,origin,'OWN_IN_FLIGHT_OR_LOCK',js,side);return
        self.place(n,self.targets(n,js,side,np.ones(10),.6,t),js,side,t,origin);self.record(n,origin,'REVIEW_PERMITTED',js,side)

    def save_day(self,day,t: int,session: int) -> None:
        Financial.save_day(self,day,t,session)
        fields=['forecast_covered_gross_fraction_minutes','forecast_covered_any_minutes','active_gross_fraction_minutes','active_measured_minutes','near30_long_minutes','near30_short_minutes','near60_gross_minutes','gross_target_gap_minutes','long_names_below5_minutes','short_names_below5_minutes','cash_dollar_minutes','fully_forecast_covered_minutes']
        for n in range(self.N):
            r=self.days[-self.N+n];r['gross_above_60_minutes']=r.pop('gross_above_100_minutes');r['name_above_9_minutes']=r.pop('name_above_15_minutes');r.update(dict(zip(fields,map(float,self.extra_stats[n]))))
            r.update(dict(zip(['max_gross','max_name','max_long','max_short','max_abs_net','max_cash_fraction','max_reserved_fraction'],map(float,self.daymax[n]))))
            r['age_sum_scheduled_minutes']=float(self.age_sum[n]);r['age_inventory_minute_count']=int(self.age_count[n]);r['mean_target_gross_at_last_review']=self.review_target[n]
            self.books[n].durations.clear()
        for x in self.attribution:self.per_stock_year[x['account_id'],str(x['date'])[:4],int(x['ticker'])]+=np.asarray([x[c] for c in COMPONENTS])
        self.attribution.clear()

    def run_days(self,days,collector=None,retain: list | None=None) -> dict:
        started=time.perf_counter();session=-1;processed=0
        calendar=self.market.clock.calendar.loc['2021-01-01':'2024-12-31'];session_by_date={str(t)[:10]:i for i,t in enumerate(calendar.index)};scheduled_by_date={};count=0
        for date,r in calendar.iterrows():scheduled_by_date[str(date)[:10]]=count;count+=int((r['close']-r['open']).total_seconds()/60)
        for day in days:
            if day.date<self.start:continue
            session=session_by_date[day.date];opened,end=int(day.starts[0]),int(day.starts[-1])+1;self.current_year=day.date[:4]
            self.day_stats[:]=0;self.extra_stats[:]=0;self.daymax[:]=0;self.day_missing_minutes=int((~day.valid).sum());self.action_days(day,opened)
            if collector is not None:collector.begin(day)
            for t in range(opened,end+3):
                self.current_sched=scheduled_by_date[day.date]+min(t-opened,len(day.starts));self.advance(t);observed=t-opened-3
                if 0<=observed<len(day.starts):self.mark(day.closes[observed],day.valid[observed],t,day.volumes[observed])
                if day.date in ('2021-06-03','2021-06-04'):self.special_events(t,day)
                self.refresh_retry_capacity(t);self.execute(day,t,session)
                if t<end:self.risk_and_carry(t,opening=t==opened+2)
                for offset in [60,240]:
                    if t==opened+offset+5 and t<end:
                        for group,policy in enumerate(self.policies):
                            if policy in MICRO or offset==60 and len(day.starts)==390:self.refresh(group,day,opened+offset,t,session,day.date in self.weekly_dates)
                if t==opened+299:
                    for n,a in enumerate(self.arms):
                        if a.kind=='MODEL':
                            self.flush(n)
                            for j,q in enumerate(self.books[n].quantity):
                                if q:self.ticket(n,j,-int(q),t,opened+60,'NOMINAL_ENDPOINT_EXIT')
                if t==end-15:
                    for n,b in enumerate(self.books):
                        if b.strategy in MICRO:
                            self.flush(n)
                            for j,q in enumerate(b.quantity):
                                if q:self.ticket(n,j,-int(q),t,t,'SCHEDULED_FLAT')
                if opened<=t<end:self.exposure(t,opened,end)
            for n,b in enumerate(self.books):
                for j in list(b.pending):self.finish_order(n,j,'SESSION_END_EXPIRED')
            self.save_day(day,end+2,session);processed+=1
            if collector is not None:collector.finish(day)
            if retain is not None and day.date>='2022-01-01':retain.append(day)
            if processed%100==0:print(f'{processed} sessions {day.date}; {self.N} books; orders={self.order_count}; seconds={time.perf_counter()-started:.1f}',flush=True)
        if not np.array_equal(self.audit_quantity,self.Q):raise AssertionError('ALL_EXECUTION_SPLIT_INVENTORY_HOLD')
        for n,b in enumerate(self.books):
            for k,f in enumerate(['commissions','spreads','impacts']):assert abs(self.normal_costs[n][k]+self.special_costs[n][k]-sum(getattr(b,f),ZERO))<D('1e-7')
        self.result={'status':'COMPLETE','accounts':self.N,'sessions':processed,'orders':self.order_count,'order_SHA256':self.order_hash.hexdigest(),'seconds':time.perf_counter()-started,'all_fill_split_and_cost_audit':'PASS','BIN_NET':'HOLD_NOT_PUBLISHED'}
        return self.result

    def age_summary(self,n: int) -> dict:
        hist=self.age_hist[n];total=int(hist.sum());cumulative=np.cumsum(hist)
        return {'mean_position_age_scheduled_minutes':float(self.age_sum[n]/total) if total else None,'P5_position_age_scheduled_minutes':int(np.searchsorted(cumulative,.05*total)) if total else None,'P95_position_age_scheduled_minutes':int(np.searchsorted(cumulative,.95*total)) if total else None,'age_basis':'physical inventory-spell observation-minutes, not paired virtual lots'}
