"""Verify the archive's next-open availability against its complete-bar QA predicate."""
import numpy as np
from .shared import OUT,save,reopen
def verify(d,scope):
    count=valid=0;examples=[]
    for i,date in enumerate(d.dates):
        day=d.day(i)
        printed=np.isfinite(day.opens)&(day.opens>0)
        mismatch=printed!=day.valid
        if mismatch.any():
            examples.append((date,int(mismatch.sum())))
        count+=printed.size;valid+=int(day.valid.sum())
    save(scope+"_PHYSICAL_SOURCE_QA.json",dict(slots=count,valid=valid,missing=count-valid,positive_open_but_invalid_days=examples,assumption="authentic price presence at a future eligible execution minute, never exposed to signal/size or volume cap"))
    assert not examples,"Positive open and whole-day raw validation disagree: inspect physical execution witnesses"
if __name__=="__main__":verify(reopen(),"SCREEN")
