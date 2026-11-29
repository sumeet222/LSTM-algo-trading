"""Only substitute the q provider; never rewrite the physical account kernel."""
from __future__ import annotations
from contextlib import contextmanager
from pathlib import Path
import hashlib
import time
from ..hybrid_screen_v02.engine import Engine as Original, Lane
from ..hybrid_screen_v02.data import Data
from .risk import Provider
from .storage import Sink
from .state import digest as state_digest


class Engine(Original):
    def __init__(self,data: Data,lanes: list[Lane],provider: Provider,arm: str,sink: Sink | None=None):
        super().__init__(data,lanes,Path('SHARED_SINK') if sink is not None else None)
        self.provider=provider;self.arm=arm
        if arm!='S2C_RISK':
            for book in self.books:book.arm+='_'+arm
        if sink is not None:
            sink.arm=arm
            self.writer=sink

    @contextmanager
    def q_context(self):
        old=self.data.q
        self.data.q=self.provider.values[self.arm]
        try:yield
        finally:self.data.q=old

    def run_days(self,indices: list[int],restart_check: bool=False) -> dict:
        start=time.perf_counter()
        with self.q_context():
            if restart_check and len(indices)>10:
                super().run_days(indices[:10],False)
                payload=self.state_bytes()
                before=state_digest(payload)
                self.restore(payload,hashlib.sha256(payload).hexdigest())
                assert state_digest(self.state_bytes())==before,'RESTORE_TYPED_VALUE_STATE_HOLD'
                result=super().run_days(indices[10:],False)
            else:
                result=super().run_days(indices,False)
        result.update(sessions=len(indices),seconds=time.perf_counter()-start)
        return {**result,'sizing':self.arm,'unchanged_physical_kernel':True}

    def review(self,ix: int,t: int) -> None:
        import numpy as np
        missing=np.isfinite(self.provider.original[ix]) & ~np.isfinite(self.data.q[ix])
        if missing.any():
            for n,lane in enumerate(self.lanes):
                self.bump(n,'CONTROL_ONLY_HELD_REVIEW_HOLD',int((missing & (self.Q[n]!=0)).sum()))
                if self.data.cadence[ix,('F4','W1','W2').index(lane.cadence)]:
                    self.bump(n,'CONTROL_ONLY_CANDIDATE_SOURCE_HOLD',sum(bool(missing[c.ticker]) for c in self.data.candidates[ix][lane.strategy]))
        super().review(ix,t)
