"""Read-only instrumentation of the original account proposal, fill and stop methods."""
from __future__ import annotations
import numpy as np
import pandas as pd
from runs.hf20_final_p1_v1_2_recovery.engine import PolicyEngine, Lane
from runs.hf20_final_p1_v1_2_recovery.rules import distance
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from .contract import POLICIES


class Trace(PolicyEngine):
    def __init__(self,data,arm,design):
        super().__init__(data,[Lane(p["id"],p["cadence"],p["exit_method"]) for p in POLICIES],[p["arm"] for p in POLICIES],1.55)
        self.treatment,self.design=arm,design
        self.proposals: list[dict]=[]
        self.fills: list[dict]=[]
        self.stops: list[dict]=[]
        self.reason=None
        self.initializing=False

    def bump(self,n,reason,number=1):
        super().bump(n,reason,number)
        if self.initializing and self.reason is None:
            self.reason=reason

    def row(self,n,j,side,t):
        return dict(policy=POLICIES[n]["account_id"],treatment=self.treatment,design=self.design,date=self.data.dates[self.current_ix],
                    ticker=SYMBOLS[j],side=int(side),minute=int(t))

    def review(self,ix,t):
        for n,lane in enumerate(self.lanes):
            if not self.data.cadence[ix,("F4","W1","W2").index(lane.cadence)]:
                continue
            book=self.books[n]
            for c in self.data.candidates[ix][lane.strategy]:
                old=int(book.quantity[c.ticker])
                reason=("RECEIPT_WAIT" if t<book.locked_until else "BREAKER_PAUSED_SELECTION" if ix<=self.cooldown[n] or self.liquidating[n]
                        else "ALREADY_HELD" if old else "")
                if reason:
                    self.proposals.append(dict(**self.row(n,c.ticker,c.side,t),kind="NATIVE_HELD" if old else "ENTRY",old=old,reason=reason,
                        strength=c.strength,submitted=False,q=self.data.q[ix,c.ticker],atr=self.data.atr[ix,c.ticker],momentum=self.data.momentum[ix,1,c.ticker]))
        super().review(ix,t)

    def entry_proposal(self,n,j,side,ix,t,pair,strength):
        old=int(self.books[n].quantity[j])
        self.reason=None
        self.initializing=True
        try:
            accepted=super().entry_proposal(n,j,side,ix,t,pair,strength)
        finally:
            self.initializing=False
        atr=float(self.data.atr[ix,j]); m=float(self.data.momentum[ix,1,j]); rank=self.data.rank[ix,1,j]
        mark=self.marks[j]; q=self.data.q[ix,j]; rel=self.historical_inputs.relative[ix,j]
        dist=None
        if np.isfinite([atr,m,mark]).all() and atr>0 and mark>0:
            dist=distance(side,atr,float(np.clip(side*m,-3,3)),mark,mark,rank,self.lanes[n].method,self.long_k[n],self.short_k[n])[0]
        self.proposals.append(dict(**self.row(n,j,side,t),kind="RESIZE" if old else "ENTRY",old=old,
            reason="SUBMITTED" if accepted else self.reason or "ZERO_DELTA",submitted=accepted,atr=atr,momentum=m,q=q,rel6=rel,
            strength=strength,attempted_distance=dist,mark=mark,price_fresh=t-self.mark_at[j]<=5,
            confirm_pass=not self.applies(n,side) or bool(side*rel>0),order=self.books[n].pending[j].key if accepted and j in self.books[n].pending else None))
        return accepted

    def sample(self,n,kind,**fields):
        super().sample(n,kind,**fields)
        if kind=="FILL":
            j=fields["ticker"];b=self.books[n];o=b.pending[j]
            self.fills.append(dict(**self.row(n,j,np.sign(fields["quantity"]),fields["effective"]),order=o.key,kind=o.kind,
                quantity=fields["quantity"],execution_price=float(fields["external"]),decision=o.decision,origin=o.origin,
                remaining=o.remaining,position_after=int(b.quantity[j]),commission=float(fields["commission"]),spread=float(fields["spread"]),impact=float(fields["impact"])))

    def check_stops(self,ix,slot,t):
        before=[(n,j,ep.side,ep.started,ep.stop,ep.last_check,ep.pending) for n,episodes in enumerate(self.episodes) for j,ep in episodes.items()]
        super().check_stops(ix,slot,t)
        if self.design=="DEVELOPMENT":
            return
        for n,j,side,started,old,last,pending in before:
            ep=self.episodes[n].get(j)
            if ep and not pending and ep.last_check!=last:
                self.stops.append(dict(**self.row(n,j,side,t),entry=started,slot=slot,old_stop=old,new_stop=ep.stop,trigger=ep.pending,
                    fresh=t-self.mark_at[j]<=5,old_breach=(self.marks[j]<=old if side>0 else self.marks[j]>=old)))


def export_trace(engine,folder,tag):
    for kind,rows in [("proposals",engine.proposals),("fills",engine.fills),("stops",engine.stops)]:
        if rows:
            pd.DataFrame(rows).to_parquet(folder/f"{kind}_{tag}.parquet",compression="zstd",index=False)
