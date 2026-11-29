"""One shared raw stream, eight net books; vectorized received marks and sparse orders."""
from __future__ import annotations

import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from ..final_directional_slate.risk_inputs import RiskInputs
from ..rapid_v1.sources import RawMarket
from ..stage012.model_registry import SYMBOLS
from ..stage35.completion_v3.tapes import load_actions, midnight
from ..stage35.final_backtest_v4.market import minute
from ..stage35.final_backtest_v4.special import OGNQuote
from .book import D, ZERO, YEAR_MICRO_MINUTES, Book, Ticket, dec
from .io import ARMS, STRATEGIES, load, parquet, publish
from .policy import basket, common_ready, discretionary, momentum, residual60, waterfill


def utc(t: int) -> datetime:
    return datetime.fromtimestamp(t*60,timezone.utc)


class Engine:
    def __init__(self, run: Path, selected_dates: set[str] | None = None):
        self.run = run
        self.market = RawMarket()
        self.risk = RiskInputs()
        self.books = [Book(s,a) for s in STRATEGIES for a in ARMS]
        self.selected_dates = selected_dates
        self.marks = np.full(20,np.nan)
        self.mark_at = np.full(20,-1,dtype=np.int64)
        self.volumes = np.zeros(20)
        self.pending_borrow = np.zeros((8,20),dtype=np.int64)
        self.bin_index = np.full((2,20),2,dtype=np.int64)
        self.bin_pnl = np.zeros((8,3))
        self.members: list[dict[int,tuple[int,int]]] = [{},{}]
        self.pending_initial: dict[int,tuple[int,int]] = {}
        self.history: list[np.ndarray] = []
        self.factor = np.ones(20)
        facts = load(Path("configs/hf1m_p019_verified_event_facts_v1.json"))
        self.signal_splits: dict[str,list[tuple[int,float]]] = {}
        for r in facts["events"]:
            if r["kind"]=="SPLIT":
                self.signal_splits.setdefault(r["date"],[]).append((SYMBOLS.index(r["ticker"]),float(r["factor_denominator"])))
        self.actions = []
        for a in load_actions():
            if a.action_type in ("CASH_DIVIDEND","SPLIT"):
                date = a.ex_date or a.effective_date
                if date:
                    self.actions.append((minute(midnight(date)),0 if a.action_type=="SPLIT" else 1,"EX",a))
                if a.action_type=="CASH_DIVIDEND" and a.payable_date:
                    self.actions.append((minute(midnight(a.payable_date)),2,"PAY",a))
        self.actions.sort(key=lambda r:(r[0],r[1],r[3].event_id))
        self.action_cursor = 0
        self.last_time: int | None = None
        self.orders: list[dict] = []
        self.allocations: list[dict] = []
        self.opportunities: list[dict] = []
        self.days: list[dict] = []
        self.attribution: list[dict] = []
        self.samples: list[dict] = []
        self.failures: Counter = Counter()
        self.special_pending: dict[int,tuple[int,OGNQuote,D]] = {}
        self.special_cursor: dict[int,int] = {}
        self.minimum_tenure_violations = 0
        self.previous_attribution = np.zeros((8,20,6))
        self.week_seen: str | None = None
        self.weekly_dates: set[str] = set()
        weeks = set()
        for stamp,row in self.market.clock.calendar.loc["2021-01-01":"2024-12-31"].iterrows():
            day = str(stamp)[:10]
            week = str(utc(minute(row["open"])).date().isocalendar()[:2])
            if int((row["close"]-row["open"]).total_seconds()/60)==390 and week not in weeks:
                self.weekly_dates.add(day); weeks.add(week)
        self.day_missing_minutes = 0
        self.matched_origins: Counter = Counter()
        self.day_stats = np.zeros((8,13))
        self.last_macro_session = -1

    def qmatrix(self) -> np.ndarray:
        return np.asarray([b.quantity for b in self.books])

    def advance(self, t: int) -> None:
        if self.last_time is not None and t>self.last_time:
            prices = np.rint(np.nan_to_num(self.marks)*1e6).astype(np.int64)
            self.pending_borrow += np.maximum(-self.qmatrix(),0)*prices*(t-self.last_time)
        self.last_time = t

    def flush(self, n: int) -> None:
        cost = self.pending_borrow[n].astype(float)*.02/float(YEAR_MICRO_MINUTES)
        for j, amount in enumerate(cost):
            self.bin_pnl[n,self.bin_index[n//4,j]] -= amount
        self.books[n].accrue(self.pending_borrow[n])
        self.pending_borrow[n] = 0

    def value(self, n: int, t: int) -> tuple[float,float,float,float,float]:
        b = self.books[n]
        v = b.quantity*np.nan_to_num(self.marks)
        special = b.special_value(utc(t))
        if special is None:
            return np.nan,0.,0.,0.,0.
        cash = float(b.cash)-float(self.pending_borrow[n].sum())*.02/float(YEAR_MICRO_MINUTES)
        nav = cash+float(b.claim_value())+v.sum()+float(special)
        long,short = np.maximum(v,0).sum(),np.maximum(-v,0).sum()
        return nav,long,short,cash,float(special)

    def mark(self, close: np.ndarray, valid: np.ndarray, t: int, volume: np.ndarray) -> None:
        good = valid & np.isfinite(close)
        delta = np.where(good & np.isfinite(self.marks),close-self.marks,0.)
        for n,b in enumerate(self.books):
            for k in range(3):
                self.bin_pnl[n,k] += (b.quantity*delta*(self.bin_index[n//4]==k)).sum()
        self.marks[good] = close[good]
        self.mark_at[good] = t
        self.volumes[good] = volume[good]

    def ticket(self, n: int, j: int, delta: int, t: int, origin: int, kind: str) -> None:
        b = self.books[n]
        if j in b.pending:
            self.finish_order(n,j,"SUPERSEDED")
        if not delta:
            return
        b.serial += 1
        b.pending[j] = Ticket(f"{b.account_id}:{b.serial}",j,t,t+10,delta,kind,origin,t+1,
                              int(self.mark_at[j]),int(self.volumes[j]*.01))

    def finish_order(self, n: int, j: int, status: str) -> None:
        b = self.books[n]
        o = b.pending.pop(j)
        self.orders.append({"account_id":b.account_id,"strategy":b.strategy,"arm":b.arm,
            "order_id":o.key,"ticker":j,"decision":o.decision,"earliest":o.decision+1,
            "origin":o.origin,"first_fill":o.first_fill,"last_fill":o.last_fill,"expiry":o.expiry,
            "kind":o.kind,"status":status,"unfilled_shares":o.remaining,"filled_shares":o.cumulative,
            "requested_shares":o.requested,"signed_filled_shares":int(np.sign(o.requested))*o.cumulative,
            "commission":str(o.paid),"spread":str(o.spread),"impact":str(o.impact),
            "executed_notional":str(o.notional),"raw_notional":str(o.raw_notional),
            "attempts":o.attempts,"portions":o.portions})
        self.failures[(b.account_id,"ORDER_"+status)] += 1

    def fits(self, n: int, j: int, amount: int, raw: float, fee: float) -> bool:
        b = self.books[n]
        nav,long,short,cash,special = self.value(n,self.last_time or 0)
        old = int(b.quantity[j])
        if old*amount<0 and abs(amount)<=abs(old):
            # Risk/ordinary reductions remain possible in an already breached book.
            return cash-amount*raw-fee >= -1e-7 if amount>0 else True
        if not np.isfinite(nav) or nav<=0:
            return False
        rate = .001 if b.retail else .0006
        external = raw*(1+rate*np.sign(amount))
        if b.retail:
            external = float((dec(raw)*(1+D(".001")*(1 if amount>0 else -1))).quantize(D(".01"),rounding="ROUND_UP" if amount>0 else "ROUND_DOWN"))
        cost = abs(amount)*abs(external-raw)+fee
        post_nav = nav+old*(raw-self.marks[j])-cost
        v = b.quantity*np.nan_to_num(self.marks)
        v[j] = (old+amount)*raw
        gross = abs(v).sum()+abs(special)
        cash_after = cash-amount*external-fee
        reserved = 1.5*(np.maximum(-v,0).sum()+max(0.,-special))
        liabilities = sum(-float(v) for v,_,_ in b.claims.values() if v<0)
        changed_side = np.maximum(v,0).sum() if old+amount>0 else np.maximum(-v,0).sum()
        return bool(post_nav>0 and gross<=post_nav+1e-7 and abs(v[j])<=.15*post_nav+1e-7
                    and changed_side<=.5*post_nav+1e-7 and cash_after>=reserved+liabilities-1e-7)

    def execute(self, day, t: int, session: int) -> None:
        offset = t-int(day.starts[0])
        for n,b in enumerate(self.books):
            jobs = sorted(list(b.pending), key=lambda j:(0 if b.quantity[j]*b.pending[j].remaining<0 else 1 if b.pending[j].remaining<0 else 2,j))
            for j in jobs:
                o = b.pending[j]
                if t>o.expiry:
                    self.finish_order(n,j,"EXPIRED")
                    continue
                if t<o.earliest or not 0<=offset<len(day.starts):
                    continue
                o.attempts += 1
                if not day.valid[offset,j] or o.volume_cap<=0:
                    self.failures[(b.account_id,"NO_VALID_BAR_OR_PRIOR_VOLUME")] += 1
                    o.earliest = t+1
                    continue
                if o.volume_available>=t:
                    raise AssertionError("FUTURE_VOLUME")
                amount = min(abs(o.remaining),o.volume_cap)*(1 if o.remaining>0 else -1)
                if b.retail and o.kind=="MEMBERSHIP" and b.quantity[j]*amount<0 and session-b.first_held.get(j,session)<10:
                    self.failures[(b.account_id,"MIN_TENURE_ACTUAL_FILL_HOLD")] += 1
                    o.earliest = t+1
                    continue
                if b.quantity[j]*amount<0:
                    amount = min(abs(amount),abs(int(b.quantity[j])))*(1 if amount>0 else -1)
                raw = float(day.opens[offset,j])
                def fee_for(q: int) -> float:
                    paid=max(D(1) if b.retail else ZERO,dec(o.cumulative+abs(q))*(D(".005") if b.retail else D(".002")))
                    if b.retail:paid=paid.quantize(D(".01"))
                    return float(paid-o.paid)
                if not self.fits(n,j,amount,raw,fee_for(amount)):
                    # Largest feasible integer portion, never phantom headroom or leveraged fill.
                    lo,hi = 0,abs(amount)
                    while lo<hi:
                        mid = (lo+hi+1)//2
                        if self.fits(n,j,mid*(1 if amount>0 else -1),raw,fee_for(mid)):
                            lo = mid
                        else:
                            hi = mid-1
                    amount = lo*(1 if amount>0 else -1)
                if not amount:
                    self.failures[(b.account_id,"CAPITAL_OR_BORROW_HOLD")] += 1
                    o.earliest = t+1
                    continue
                self.flush(n)
                before_fee = o.paid
                row = b.trade(o,amount,dec(raw),t,session)
                self.bin_pnl[n,self.bin_index[n//4,j]] += amount*(self.marks[j]-raw)-float(o.paid-before_fee)-float(row["spread"])-float(row["impact"])
                if len(self.samples)<250:
                    self.samples.append({"account_id":b.account_id,"order":o.key,"origin":o.origin,"parent_decision":o.decision,"decision":o.attempt_decision,"effective":t,"posted":t+3,"volume_available":o.volume_available,"volume_cap":o.volume_cap,**row})
                if not o.remaining:
                    self.finish_order(n,j,"FILLED")
                else:
                    o.earliest = t+4  # previous fill is known at t+3, new order strictly later
                    o.volume_available = t  # replaced by actual received prior volume before next attempt
                    o.volume_cap = 0

    def refresh_retry_capacity(self, t: int) -> None:
        for b in self.books:
            for j,o in b.pending.items():
                if o.volume_cap==0 and t>=o.earliest-1:
                    o.volume_cap = int(self.volumes[j]*.01)
                    o.volume_available = int(self.mark_at[j])
                    o.attempt_decision = t

    def refresh(self, strategy: int, day, origin: int, t: int, session: int, weekly: bool) -> None:
        old = self.members[strategy]
        if strategy==0:
            scores = residual60(day.opens,day.closes,day.valid,origin-int(day.starts[0]))
            proposed = basket(scores,old,session)
        elif not old and self.pending_initial:
            # Retry the original weekly direction at daily sizing opportunities;
            # unavailable forecasts cannot cause a different initial stock selection.
            scores = np.full(20,np.nan)
            proposed = {j:(side,session) for j,(side,_) in self.pending_initial.items()}
        elif weekly:
            scores = momentum(self.history)
            proposed = basket(scores,old,session,10)
            if not old:
                self.pending_initial = proposed.copy()
        else:
            scores = np.full(20,np.nan)
            proposed = old.copy()
        g = self.risk.values(origin,t)
        ready = common_ready(g,proposed)
        reasons = []
        if not proposed:
            reasons.append("DIRECTION_OR_CAPACITY_FAILURE")
        for j in proposed:
            if not np.isfinite(g[j]).all():
                reasons.append("MISSING_OR_UNAVAILABLE_Q:"+SYMBOLS[j])
            if not np.isfinite(self.marks[j]) or t-self.mark_at[j]>5:
                reasons.append("STALE_PRICE:"+SYMBOLS[j])
        if any(self.books[n].pending or t<self.books[n].locked_until for n in range(strategy*4,strategy*4+4)):
            reasons.append("COMMON_IN_FLIGHT_ORDER_HOLD")
        ready = ready and not reasons
        self.opportunities.append({"strategy":STRATEGIES[strategy],"date":day.date,"origin":origin,
            "decision":t,"earliest_fill":t+1,"nominal_slot":"10:30" if origin-int(day.starts[0])==60 else "13:30",
            "membership_review":strategy==0 or weekly,"signal_latest_complete":origin,
            "signal_available":origin+2,"forecast_available_max":int(max((self.risk.data["available"][self.risk.index[origin],j] for j in proposed),default=-1)) if origin in self.risk.index else -1,
            "selected":"|".join(f"{SYMBOLS[j]}:{s}" for j,(s,_) in sorted(proposed.items())),
            "status":"READY" if ready else "COMMON_KEEP_OR_DEFER","reasons":"|".join(reasons)})
        if not ready:
            for reason in reasons:
                self.matched_origins[(STRATEGIES[strategy],day.date[:4],reason)] += 1
            return
        for n in range(strategy*4,strategy*4+4):
            self.flush(n)
        self.members[strategy] = proposed
        if strategy==1:
            self.pending_initial = {}
        ix = self.risk.index[origin]
        for j in proposed:
            self.bin_index[strategy,j] = int(not (self.risk.data["magnitude"][ix,j]<self.risk.data["b"][ix,j]))
        for n in range(strategy*4,strategy*4+4):
            b = self.books[n]
            nav,*_ = self.value(n,t)
            if not np.isfinite(nav) or nav<=0:
                self.failures[(b.account_id,"UNPRICED_OR_INSOLVENT_UPDATE_HOLD")] += 1
                continue
            targets = np.zeros(20)
            unbounded = np.zeros(20)
            for side in (1,-1):
                js = [j for j,(s,_) in sorted(proposed.items()) if s==side]
                targets[js] = side*waterfill(g[js,n%4])*nav
                unbounded[js] = side*.5*nav*g[js,n%4]/g[js,n%4].sum()
            for j in range(20):
                current = float(b.quantity[j]*self.marks[j]) if b.quantity[j] else 0.
                target = float(targets[j])
                replacement = (j not in proposed and b.quantity[j]!=0) or (j in proposed and (not b.quantity[j] or np.sign(b.quantity[j])!=proposed[j][0]))
                allowed = discretionary(current,target,b.retail,replacement)
                requested = int(np.trunc(target/self.marks[j])) if target else 0
                if allowed:
                    kind = "MEMBERSHIP" if replacement else "WEIGHT"
                    self.ticket(n,j,requested-int(b.quantity[j]),t,origin,kind)
                if j in proposed:
                    self.allocations.append({"account_id":b.account_id,"strategy":b.strategy,"arm":b.arm,
                        "origin":origin,"decision":t,"ticker":j,"side":proposed[j][0],
                        "score":float(scores[j]) if np.isfinite(scores[j]) else None,
                        "q":float(g[j,n%4]),"mhat":float(self.risk.data["magnitude"][ix,j]),"b":float(self.risk.data["b"][ix,j]),
                        "floor":float(self.risk.data["floor"][ix,j]),"forecast_available":int(self.risk.data["available"][ix,j]),
                        "control_latest":int(self.risk.data["control_latest"][ix]),
                        "target_USD":target,"current_USD":current,"deviation_USD":target-current,
                        "pre_waterfill_target_USD":float(unbounded[j]),"executed_shares_at_decision":int(b.quantity[j]),
                        "nav":nav,"requested_shares":requested,"order_created":allowed,
                        "membership_since":proposed[j][1]})

    def risk_and_carry(self, t: int, opening: bool = False) -> None:
        values = self.qmatrix()*np.nan_to_num(self.marks)
        for n,b in enumerate(self.books):
            if t<b.locked_until or b.pending:
                continue
            nav,long,short,cash,special = self.value(n,t)
            if not np.isfinite(nav):
                continue
            gross = abs(values[n]).sum()+abs(special)
            liabilities = sum(-float(v) for v,_,_ in b.claims.values() if v<0)
            cash_deficit = cash < 1.5*(short+max(0.,-special))+liabilities-1e-7
            breach = nav<=0 or gross>nav+1e-7 or (abs(values[n])>.15*nav+1e-7).any() or cash_deficit
            carry = opening and n<4 and bool(b.quantity.any())
            if not breach and not carry:
                continue
            self.flush(n)
            scale = max(0.,min(1.,(nav-abs(special))/gross)) if gross>0 else 0.
            if cash_deficit and long+.5*short>0:
                scale = max(0.,min(scale,(cash+long-short-liabilities-1.5*max(0.,-special))/(long+.5*short)))
            for j,q in enumerate(b.quantity):
                if not q:
                    continue
                target = 0 if carry or nav<=0 else int(np.sign(q)*np.floor(min(abs(values[n,j])*scale,.15*nav)/self.marks[j]))
                if target!=q:
                    self.ticket(n,j,target-int(q),t,t,"CARRY_LIQUIDATION" if carry else "HARD_RISK")

    def action_days(self, day, opened: int) -> None:
        while self.action_cursor<len(self.actions) and self.actions[self.action_cursor][0]<=opened:
            at,_,kind,a = self.actions[self.action_cursor]
            self.action_cursor += 1
            if at<minute("2021-01-01T00:00:00Z"):
                continue
            self.advance(at)
            j = SYMBOLS.index(a.symbol)
            for n,b in enumerate(self.books):
                self.flush(n)
                if kind=="PAY":
                    b.pay(a.event_id)
                elif a.action_type=="SPLIT":
                    if a.split_ratio_new_old is None:
                        raise ValueError("SPLIT_TERMS_HOLD")
                    b.split(j,a.split_ratio_new_old)
                else:
                    if a.amount is None or a.payable_date is None:
                        raise ValueError("ACTION_ACCOUNTING_SOURCE_HOLD")
                    value = int(b.quantity[j])*float(a.amount)
                    b.dividend(a.event_id,j,a.amount,minute(midnight(a.payable_date)))
                    self.bin_pnl[n,self.bin_index[n//4,j]] += value
            if kind=="EX" and a.action_type=="SPLIT":
                self.marks[j] /= float(a.split_ratio_new_old or 1)
        self.advance(opened)
        for n,b in enumerate(self.books):
            self.flush(n)
            before_special = float(b.cash)+float(b.special_value(utc(opened)) or 0)
            b.special_payment(utc(opened))
            after_special = float(b.cash)+float(b.special_value(utc(opened)) or 0)
            self.bin_pnl[n,self.bin_index[n//4,6]] += after_special-before_special
            if day.date=="2021-06-03":
                b.distribute(self.market.clock)
                if b.special is not None:
                    self.special_cursor[n] = opened

    def special_events(self, t: int, day) -> None:
        start = t-3
        bar = day.ogn.get(start)
        if bar is None:
            return
        for n,b in enumerate(self.books):
            if b.special is None:
                continue
            before_value = b.special_value(utc(t))
            before = float(b.cash)+(float(before_value) if before_value is not None else 0.)
            pending = self.special_pending.get(n)
            execute = pending is not None and start>pending[0] and not b.special.whole_settled
            if execute and b.special.physical_whole<0:
                outstanding = b.special.physical_whole+sum((q for _,q in b.special.whole_fills),ZERO)
                integral = sum((dec(row["o"])*60 for ts,row in day.ogn.items() if self.special_cursor[n]<=ts<start),ZERO)
                cost = max(ZERO,-outstanding)*integral*D(".02")/D(365*86400)
                b.cash -= cost; b.borrows[6] += cost; b.side_costs["SHORT"] += cost
                self.special_cursor[n] = start
            reference = pending[1] if execute and pending is not None else None
            cap = pending[2] if execute and pending is not None else None
            decision = utc(pending[0]) if execute and pending is not None else utc(t)
            known,capacity,fill = b.special_tick(bar,start,utc(t),reference,cap,decision)
            if fill is not None:
                self.samples.append({"account_id":b.account_id,"special":True,"decision":pending[0] if pending else -1,**fill})
            after_value = b.special_value(utc(t))
            after = float(b.cash)+(float(after_value) if after_value is not None else 0.)
            self.bin_pnl[n,self.bin_index[n//4,6]] += after-before
            if execute:
                self.special_pending.pop(n,None)
            if not b.special.whole_settled and n not in self.special_pending:
                self.special_pending[n] = (t,known,capacity)

    def save_day(self, day, t: int, session: int) -> None:
        for n,b in enumerate(self.books):
            self.flush(n)
            s = b.snapshot(self.marks,utc(t))
            self.days.append({"account_id":b.account_id,"strategy":b.strategy,"arm":b.arm,"date":day.date,
                **{k:str(v) if isinstance(v,D) else v for k,v in s.items()},
                "rth_minutes":len(day.starts),"gross_fraction_minutes":self.day_stats[n,0],
                "net_fraction_minutes":self.day_stats[n,1],"long_fraction_minutes":self.day_stats[n,2],
                "short_fraction_minutes":self.day_stats[n,3],"gross_dollar_minutes":self.day_stats[n,4],
                "invested_minutes":int(self.day_stats[n,5]),"measurable_minutes":int(self.day_stats[n,6]),
                "gross_above_100_minutes":int(self.day_stats[n,7]),"name_above_15_minutes":int(self.day_stats[n,8]),
                "cash_free_fraction_minutes":self.day_stats[n,9],"long_count_minutes":self.day_stats[n,10],
                "short_count_minutes":self.day_stats[n,11],"stale_inventory_minutes":int(self.day_stats[n,12]),
                "physical_names":int(np.count_nonzero(b.quantity)),"pending_orders":len(b.pending),
                "source_missing_minutes":self.day_missing_minutes})
            for side in ("LONG","SHORT"):
                realized = b.long_realized if side=="LONG" else b.short_realized
                price_side = sum(realized,ZERO)+sum((dec(int(q))*(dec(self.marks[j])-b.basis[j]) for j,q in enumerate(b.quantity) if (q>0 if side=="LONG" else q<0)),ZERO)
                action_side = b.side_actions[side]+(b.special_cash_gross+(b.special_value(utc(t)) or ZERO) if b.special_side==side else ZERO)
                self.days[-1][side+"_price_PnL"] = str(price_side)
                self.days[-1][side+"_action_PnL"] = str(action_side)
                self.days[-1][side+"_cost"] = str(b.side_costs[side])
            if s["status"]!="OBSERVED":
                raise ValueError("DAILY_FINANCIAL_HOLD "+b.account_id)
            matrix = np.zeros((20,6))
            special = float(b.special_value(utc(t)) or 0)+float(b.special_cash_gross)
            for j,q in enumerate(b.quantity):
                price = b.realized[j]+(dec(int(q))*(dec(self.marks[j])-b.basis[j]) if q else ZERO)
                matrix[j] = [float(price),float(b.actions[j])+(special if j==6 else 0),float(b.commissions[j]),float(b.spreads[j]),float(b.impacts[j]),float(b.borrows[j])]
            delta = matrix-self.previous_attribution[n]
            for j,row in enumerate(delta):
                if abs(row).max()>1e-12:
                    self.attribution.append({"account_id":b.account_id,"strategy":b.strategy,"arm":b.arm,"date":day.date,"ticker":j,
                        **dict(zip(["price","actions","commission","spread","impact","borrow"],map(float,row)))})
            self.previous_attribution[n] = matrix

    def run_all(self) -> dict:
        started = time.perf_counter()
        session = -1
        processed = 0
        for day in self.market.days():
            if self.selected_dates is not None and day.date>max(self.selected_dates):
                break
            for j,ratio in self.signal_splits.get(day.date,[]):
                self.factor[j] *= ratio
            if day.date<"2021-01-01":
                self.history.append(np.where(day.valid[-1],day.closes[-1]*self.factor,np.nan))
                self.marks = np.where(day.valid[-1],day.closes[-1],self.marks)
                self.mark_at[:] = int(day.starts[-1])+3
                continue
            session += 1
            if self.selected_dates is not None and day.date not in self.selected_dates:
                self.history.append(np.where(day.valid[-1],day.closes[-1]*self.factor,np.nan))
                continue
            self.last_macro_session = session
            opened,end = int(day.starts[0]),int(day.starts[-1])+1
            self.day_stats[:] = 0
            self.day_missing_minutes = int((~day.valid).sum())
            self.action_days(day,opened)
            full = len(day.starts)==390
            week = str(utc(opened).date().isocalendar()[:2])
            weekly = day.date in self.weekly_dates
            if full:
                self.week_seen = week
            # New intraday membership is a fresh directional basket; unresolved physical
            # carry stays in actual books and is processed before admitting new exposure.
            self.members[0] = {}
            for t in range(opened,end+3):
                self.advance(t)
                observed = t-opened-3
                if 0<=observed<len(day.starts):
                    self.mark(day.closes[observed],day.valid[observed],t,day.volumes[observed])
                if day.date in ("2021-06-03","2021-06-04"):
                    self.special_events(t,day)
                self.refresh_retry_capacity(t)
                self.execute(day,t,session)
                if t<end:
                    self.risk_and_carry(t,opening=t==opened+2)
                for offset in (60,240):
                    if t==opened+offset+2 and opened+offset<end:
                        self.refresh(0,day,opened+offset,t,session,False)
                        if offset==60 and full:
                            self.refresh(1,day,opened+offset,t,session,weekly)
                if t==end-15:
                    for n,b in enumerate(self.books[:4]):
                        self.flush(n)
                        for j,q in enumerate(b.quantity):
                            if q:
                                self.ticket(n,j,-int(q),t,t,"SCHEDULED_FLAT")
                if opened<=t<end:
                    for n,b in enumerate(self.books):
                        nav,long,short,cash,special = self.value(n,t)
                        if not np.isfinite(nav) or nav<=0:
                            self.failures[(b.account_id,"UNMEASURABLE_EXPOSURE_MINUTE")] += 1
                            continue
                        gross = long+short+abs(special)
                        v = abs(b.quantity*np.nan_to_num(self.marks))
                        stale = bool(((t-self.mark_at>5) & (b.quantity!=0)).any())
                        self.day_stats[n] += [gross/nav,(long-short+special)/nav,long/nav,short/nav,gross,int(gross>0),1,int(gross>nav+1e-7),int((v>.15*nav+1e-7).any()),(cash-1.5*short)/nav,int((b.quantity>0).sum()),int((b.quantity<0).sum()),int(stale)]
            for n,b in enumerate(self.books):
                for j in list(b.pending):
                    self.finish_order(n,j,"SESSION_END_EXPIRED")
            self.save_day(day,end+2,session)
            # Only now is this session's completed close eligible for future rankings.
            self.history.append(np.where(day.valid[-1],day.closes[-1]*self.factor,np.nan))
            processed += 1
            if processed%100==0:
                print(f"{processed} sessions through {day.date}; orders={len(self.orders)}; elapsed={time.perf_counter()-started:.1f}s",flush=True)
                publish(self.run/f"PROGRESS_{processed:04d}.json",{
                    "status":"INCOMPLETE_PROGRESS_ONLY","sessions":processed,"through":day.date,
                    "orders":len(self.orders),"last_account_rows":self.days[-8:]})
        if not processed:
            raise ValueError("NO_EXECUTED_SESSIONS")
        parquet(self.run/"DAILY_NAV_EXPOSURE.parquet",self.days)
        parquet(self.run/"OPPORTUNITY_AND_ALLOCATION.parquet",self.allocations)
        parquet(self.run/"COMMON_OPPORTUNITIES.parquet",self.opportunities)
        parquet(self.run/"PHYSICAL_ORDER_SUMMARIES.parquet",self.orders)
        parquet(self.run/"DAILY_STOCK_ATTRIBUTION.parquet",self.attribution)
        publish(self.run/"SAMPLED_EXECUTIONS.json",self.samples)
        publish(self.run/"FAILURE_COUNTS.json",[{"account_id":k[0],"reason":k[1],"count":v} for k,v in self.failures.items()])
        publish(self.run/"COMMON_SKIP_COUNTS.json",[{"strategy":k[0],"year":k[1],"reason":k[2],"count":v} for k,v in self.matched_origins.items()])
        publish(self.run/"ENDING_INVENTORY.json",[{"account_id":b.account_id,"quantity":list(map(int,b.quantity)),"claims":b.claims,"pending_orders":len(b.pending),"special":str(b.special),"maximum_residual":str(b.max_residual)} for b in self.books])
        publish(self.run/"HOLDING_DURATIONS.json",[{"account_id":b.account_id,**r} for b in self.books for r in b.durations]+[{"account_id":b.account_id,"ticker":j,"entry_session":s,"exit_session":None,"censored_at_session":session,"reason":"OPEN_AT_2024_BOUNDARY"} for b in self.books for j,s in b.first_held.items()])
        publish(self.run/"FORECAST_BIN_PNL.json",[{"account_id":b.account_id,"bin":["BELOW_PREFIX_MEDIAN","AT_OR_ABOVE_PREFIX_MEDIAN","NO_ACCEPTED_FORECAST"][k],"net_PnL_USD":float(self.bin_pnl[n,k])} for n,b in enumerate(self.books) for k in range(3)])
        result = {"status":"COMPLETE","sessions":processed,"cases":8,"elapsed_seconds":time.perf_counter()-started,"orders":len(self.orders),"allocation_rows":len(self.allocations),"source_reads":self.market.reads}
        publish(self.run/"RUN_RECEIPT.json",result)
        return result
