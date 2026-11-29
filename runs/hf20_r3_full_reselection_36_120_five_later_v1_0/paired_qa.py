"""Confirm that every inapplicable long-only intervention reproduces its BASE ledger."""
import pandas as pd
from .shared import OUT,save,sha
def check():
    scores=pd.read_csv(OUT/"VARIANT_120_ACCOUNT_SCORES.csv")
    base=pd.read_csv(OUT/"SCREEN_216_ACCOUNT_SCORES.csv")
    same=scores[scores.status=="SAME_RULE"]
    checks=[]
    for r in same.itertuples():
        ref=base[(base.native==r.native)&(base.cadence==r.cadence)&(base.method==r.method)].iloc[0]
        a=pd.read_parquet(OUT/"SCREEN_DAILY_NAV.parquet",filters=[("account_id","==",ref.account_id)]).sort_values("date").reset_index(drop=True)
        b=pd.read_parquet(OUT/"VARIANT_DAILY_NAV.parquet",filters=[("account_id","==",r.account_id)]).sort_values("date").reset_index(drop=True)
        columns=[c for c in a if c not in ("account_id","design")]
        assert len(a)==len(b)==1005 and a[columns].equals(b[columns]),r.account_id
        checks.append(dict(base=ref.account_id,variant=r.account_id,days=len(a),fields=len(columns)))
    save("SAME_RULE_PARITY.json",dict(status="PASS",actual_pairs=len(checks),pairs=checks,variant_scores=sha(OUT/"VARIANT_120_ACCOUNT_SCORES.csv")))
if __name__=="__main__":check()
