"""Decimal-exact physical net inventory, original raw action and OGN contracts."""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from decimal import Decimal

import numpy as np

from ..stage35.accounting import inventory
from ..stage35.final_backtest_v4.special import Distribution, OGNQuote, distribution, observe, pay_cil, settle_whole
from ..rapid_v1.costs import CostReference

D = Decimal
ZERO = D(0)
YEAR_MICRO_MINUTES = D(1000000*365*1440)


def dec(value: object) -> D:
    return D(str(value))


@dataclass
class Ticket:
    key: str
    ticker: int
    decision: int
    expiry: int
    remaining: int
    kind: str
    origin: int
    earliest: int
    volume_available: int
    volume_cap: int
    cumulative: int = 0
    paid: D = ZERO
    notional: D = ZERO
    raw_notional: D = ZERO
    spread: D = ZERO
    impact: D = ZERO
    first_fill: int = -1
    last_fill: int = -1
    attempts: int = 0
    portions: int = 0
    requested: int = 0
    attempt_decision: int = -1

    def __post_init__(self) -> None:
        self.requested = self.remaining
        self.attempt_decision = self.decision


@dataclass
class Book:
    strategy: str
    arm: str
    quantity: np.ndarray = field(default_factory=lambda: np.zeros(20,dtype=np.int64))
    basis: list[D] = field(default_factory=lambda: [ZERO]*20)
    realized: list[D] = field(default_factory=lambda: [ZERO]*20)
    long_realized: list[D] = field(default_factory=lambda: [ZERO]*20)
    short_realized: list[D] = field(default_factory=lambda: [ZERO]*20)
    actions: list[D] = field(default_factory=lambda: [ZERO]*20)
    commissions: list[D] = field(default_factory=lambda: [ZERO]*20)
    spreads: list[D] = field(default_factory=lambda: [ZERO]*20)
    impacts: list[D] = field(default_factory=lambda: [ZERO]*20)
    borrows: list[D] = field(default_factory=lambda: [ZERO]*20)
    side_actions: dict[str,D] = field(default_factory=lambda: {"LONG":ZERO,"SHORT":ZERO})
    side_costs: dict[str,D] = field(default_factory=lambda: {"LONG":ZERO,"SHORT":ZERO})
    cash: D = D(100000)
    claims: dict[str,tuple[D,int,int]] = field(default_factory=dict)
    special: Distribution | None = None
    special_cash_gross: D = ZERO
    special_side: str = "LONG"
    pending: dict[int,Ticket] = field(default_factory=dict)
    serial: int = 0
    locked_until: int = -1
    first_held: dict[int,int] = field(default_factory=dict)
    durations: list[dict] = field(default_factory=list)
    max_residual: D = ZERO

    @property
    def retail(self) -> bool:
        return self.strategy == "LONG-HORIZON-CROSS"

    @property
    def account_id(self) -> str:
        return self.strategy+"_"+self.arm

    def claim_value(self) -> D:
        return sum((v for v, _, _ in self.claims.values()), ZERO)

    def special_value(self, now) -> D | None:
        if self.special is None:
            return ZERO
        values = self.special.values(now)
        return None if values is None else sum((v for _,v in values),ZERO)

    def snapshot(self, marks: np.ndarray, now) -> dict:
        if any(q and not np.isfinite(marks[j]) for j,q in enumerate(self.quantity)):
            raise ValueError("UNPRICED_ORDINARY_INVENTORY")
        special = self.special_value(now)
        if special is None:
            return {"status":"UNPRICED_SPECIAL"}
        values = [dec(int(q))*dec(marks[j]) if q else ZERO for j,q in enumerate(self.quantity)]
        price = [self.realized[j]+(dec(int(q))*(dec(marks[j])-self.basis[j]) if q else ZERO) for j,q in enumerate(self.quantity)]
        action = sum(self.actions,ZERO)+self.special_cash_gross+special
        commission, spread, impact, borrow = (sum(x,ZERO) for x in [self.commissions,self.spreads,self.impacts,self.borrows])
        nav = self.cash+self.claim_value()+sum(values,ZERO)+special
        residual = nav-D(100000)-sum(price,ZERO)-action+commission+spread+impact+borrow
        self.max_residual = max(self.max_residual,abs(residual))
        if abs(residual) > D("1e-7"):
            raise AssertionError("FINANCIAL_BRIDGE_HOLD "+str(residual))
        return {"status":"OBSERVED","nav":nav,"cash":self.cash,"claims":self.claim_value(),
            "physical_value":sum(values,ZERO),"special_value":special,"price_pnl":sum(price,ZERO),
            "action_pnl":action,"commission":commission,"spread":spread,"impact":impact,"borrow":borrow,
            "funding":ZERO,"restricted":D("1.5")*(sum((-v for v in values if v<0),ZERO)+max(ZERO,-special)),
            "long_value":sum((v for v in values if v>0),ZERO),"short_value":sum((-v for v in values if v<0),ZERO),
            "residual":residual}

    def accrue(self, micro_dollar_minutes: np.ndarray) -> None:
        for j, integral in enumerate(micro_dollar_minutes):
            amount = dec(int(integral))*D(".02")/YEAR_MICRO_MINUTES
            self.cash -= amount
            self.borrows[j] += amount
            self.side_costs["SHORT"] += amount

    def trade(self, ticket: Ticket, amount: int, raw: D, effective: int, session: int) -> dict:
        """One real raw-open portion; original min commission applies cumulatively per order."""
        old = int(self.quantity[ticket.ticker])
        j = ticket.ticker
        rate = D(".0005") if self.retail else D(".0003")
        commission_rate = D(".005") if self.retail else D(".002")
        total_fee = max(D(1) if self.retail else ZERO, dec(ticket.cumulative+abs(amount))*commission_rate)
        fee = total_fee-ticket.paid
        external = raw*(1+2*rate*(1 if amount>0 else -1))
        if self.retail:
            external,fee,total_fee,_,_ = CostReference("RETAIL_CONSERVATIVE",available_at=ticket.decision).quote(raw,dec(amount),dec(ticket.cumulative),ticket.paid,ticket.decision)
        concession = dec(abs(amount))*abs(external-raw)/2
        q,basis,real = inventory(dec(old),self.basis[j],dec(amount),raw)
        self.quantity[j],self.basis[j] = int(q),basis
        self.realized[j] += real
        if old>0:
            self.long_realized[j] += real
        elif old<0:
            self.short_realized[j] += real
        self.cash -= dec(amount)*external+fee
        self.commissions[j] += fee
        self.spreads[j] += concession
        self.impacts[j] += concession
        closing = min(abs(old),abs(amount)) if old*amount<0 else 0
        for side, shares in [("LONG", (closing if old>0 else 0)+(abs(amount)-closing if amount>0 else 0)),
                             ("SHORT", (closing if old<0 else 0)+(abs(amount)-closing if amount<0 else 0))]:
            self.side_costs[side] += (fee+2*concession)*dec(shares)/dec(abs(amount))
        if old and old*int(q)<=0:
            self.durations.append({"ticker":j,"side":"LONG" if old>0 else "SHORT","entry_session":self.first_held.pop(j,session),"exit_session":session,"reason":ticket.kind})
        if int(q) and old*int(q)<=0:
            self.first_held[j] = session
        ticket.paid = total_fee
        ticket.cumulative += abs(amount)
        ticket.notional += dec(abs(amount))*external
        ticket.raw_notional += dec(abs(amount))*raw
        ticket.spread += concession
        ticket.impact += concession
        ticket.remaining -= amount
        ticket.first_fill = effective if ticket.first_fill<0 else ticket.first_fill
        ticket.last_fill = effective
        ticket.portions += 1
        self.locked_until = max(self.locked_until,effective+3)
        return {"quantity":amount,"raw":str(raw),"external":str(external),"commission":str(fee),"spread":str(concession),"impact":str(concession)}

    def split(self, ticker: int, ratio: D) -> None:
        q = dec(int(self.quantity[ticker]))*ratio
        if q != q.to_integral_value():
            raise ValueError("UNRESOLVED_SPLIT_CIL_HOLD")
        self.quantity[ticker] = int(q)
        self.basis[ticker] /= ratio

    def dividend(self, event: str, ticker: int, amount: D, due: int) -> None:
        if event in self.claims:
            raise ValueError("DUPLICATE_ENTITLEMENT")
        value = dec(int(self.quantity[ticker]))*amount
        self.claims[event] = (value,due,ticker)
        self.actions[ticker] += value
        self.side_actions["LONG" if self.quantity[ticker]>=0 else "SHORT"] += value

    def pay(self, event: str) -> None:
        if event in self.claims:
            self.cash += self.claims.pop(event)[0]

    def distribute(self, clock) -> None:
        q = int(self.quantity[6])
        if q:
            self.special = distribution(((self.account_id,dec(q),max(ZERO,dec(q)*self.basis[6])),),clock,5)
            self.special_side = "LONG" if q>0 else "SHORT"

    def special_tick(self, bar: dict, start: int, now, known_reference: OGNQuote | None,
                     capacity: D | None, decision) -> tuple[OGNQuote,D,dict | None]:
        if self.special is None:
            raise ValueError("NO_DISTRIBUTION")
        from datetime import timedelta
        at = now-timedelta(minutes=3)
        quote = OGNQuote(at,at+timedelta(minutes=1),now,dec(bar["o"]),"FROZEN_OGN_RAW_ARCHIVE")
        state = self.special
        fill = None
        if known_reference is not None and not state.whole_settled:
            changed, amounts, fee = settle_whole(state,quote,decision,now,
                D(5),D(5),D(".005") if self.retail else D(".002"),D(1) if self.retail else ZERO,
                known_reference=known_reference,external_capacity=capacity,
                previous_external_shares=sum((abs(v) for _,v in state.whole_fills),ZERO),previous_fee=sum((v for _,v in state.fee_allocations),ZERO))
            delta = sum((v for _,v in changed.whole_fills),ZERO)-sum((v for _,v in state.whole_fills),ZERO)
            cash = sum((v for _,v in amounts),ZERO)
            if delta:
                exact_fee = fee if self.retail else abs(delta)*D(".002")
                cash += fee-exact_fee
                if exact_fee != fee:
                    fees = list(changed.fee_allocations); costs = list(changed.cost_allocations)
                    k,v = fees[-1]; fees[-1] = (k,v+exact_fee-fee)
                    k,v = costs[-1]; costs[-1] = (k,v+exact_fee-fee)
                    changed = replace(changed,fee_allocations=tuple(fees),cost_allocations=tuple(costs))
                friction = -delta*quote.value-cash-exact_fee
                self.cash += cash
                self.special_cash_gross += -delta*quote.value
                self.commissions[6] += exact_fee
                self.spreads[6] += friction/2
                self.impacts[6] += friction/2
                self.side_costs[self.special_side] += exact_fee+friction
                fill = {"ticker":20,"quantity":str(delta),"raw":str(quote.value),"commission":str(exact_fee),"spread":str(friction/2),"impact":str(friction/2),"effective":start}
            state = changed
        state = observe(state,quote,now)
        close = replace(quote,at=at+timedelta(minutes=1),value=dec(bar["c"]))
        self.special = observe(state,close,now)
        return close,(dec(bar["v"])*D(".01")).to_integral_value(rounding="ROUND_DOWN"),fill

    def special_payment(self, now) -> None:
        if self.special is not None and not self.special.cil_paid and self.special.cil_reference is not None and now>=self.special.pay_at:
            changed,_,total = pay_cil(self.special,now)
            self.cash += total
            self.special_cash_gross += total
            self.special = changed
