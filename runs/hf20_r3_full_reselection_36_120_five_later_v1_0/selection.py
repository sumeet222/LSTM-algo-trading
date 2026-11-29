"""Fixed development-only ranking, paired ablation and family-limited freeze."""
import sys
from collections import Counter
import numpy as np
import pandas as pd
from .design import CAD,ARMS,FAMILY,TREND,ORDER
from .shared import OUT,PIT,read,save,sha,now

def development(frame):
    if not ((frame.start_date>="2021-01-04") & (frame.last_date<="2024-12-31") & (frame.start_date<=frame.last_date)).all():
        raise ValueError("Development frontier violation")
    return frame

def ranking(frame,tie):
    f=development(frame).copy()
    f["adequate"]=f.entries>=40;f["positive"]=f.net_USD>0
    f["cadence_order"]=f.cadence.map(dict(zip(CAD,range(3))))
    return f.sort_values(["finance_pass","adequate","both_sides","positive","Sharpe","max_drawdown","positive_years","concentration","turnover_cost_ratio","net_USD",tie],
        ascending=[False,False,False,False,False,True,False,True,True,False,True],na_position="last",kind="stable")

def choose_exit(g,original=False):
    b=g[g.method=="B"].iloc[0];c=g[g.method=="C"].iloc[0]
    if not c.finance_pass:return b
    if not b.finance_pass:return c
    dd=c.max_drawdown-b.max_drawdown
    higher=pd.notna(c.Sharpe) and (c.Sharpe>b.Sharpe or (pd.isna(b.Sharpe) and c.net_USD>b.net_USD))
    return c if higher and c.net_USD>=0 and (abs(dd) if original else dd)<=.0075 and c.entries>1 else b

def ten():
    f=development(pd.read_csv(OUT/"SCREEN_216_ACCOUNT_SCORES.csv"))
    assert len(f)==216 and (f.sessions==1005).all()
    cad=pd.DataFrame([choose_exit(g) for _,g in f.groupby(["native","cadence"])])
    ids=pd.DataFrame([ranking(g,"cadence_order").iloc[0] for _,g in cad.groupby("native")])
    rank=ranking(ids,"native")
    rank["rank"]=range(1,37);rank["selected"]=rank["rank"]<=10
    rank["support"]=np.select([~rank.both_sides,~rank.adequate],["ONE_SIDED","LOW_SUPPORT"],default="ADEQUATE")
    rank.to_csv(OUT/"SCREEN_36_ID_RANKING.csv",index=False)
    rank.to_csv(OUT/"TEN_SELECTION_AUDIT.csv",index=False)
    f["paired_exit_chosen"]=f.account_id.isin(cad.account_id)
    f["cadence_chosen"]=f.account_id.isin(rank.account_id)
    f.to_csv(OUT/"CADENCE_AND_EXIT_ALTERNATIVES.csv",index=False)
    rows=[]
    for r in rank.head(10).itertuples():
        refs=f[(f.native==r.native)&(f.cadence==r.cadence)]
        rows.append(dict(native=r.native,cadence=r.cadence,exit=r.method,family=FAMILY[r.native],L1=r.native in TREND,status="COMPLETE",base_accounts=sorted(refs.account_id),support=r.support))
    save("SELECTED_TEN_LOCK.json",dict(utc=now(),selected=rows,development_score_hash=sha(OUT/"SCREEN_216_ACCOUNT_SCORES.csv"),daily=sha(OUT/"SCREEN_DAILY_NAV.parquet"),ranking=sha(OUT/"SCREEN_36_ID_RANKING.csv"),schema=f.columns.tolist()))
    z=pd.read_parquet(OUT/"SCREEN_H2_EVIDENCE.parquet")
    assert z.exit_date.max()<="2024-12-31" and z.horizon_date.dropna().max()<="2024-12-31"
    keys=[key for r in rows for key in r["base_accounts"] if key.endswith("-B")]
    assert len(keys)==10
    losses=z[z.account_id.isin(keys)];eligible=losses.entry_h10.dropna()
    n=len(eligible);pos=int((eligible>0).sum())
    k=2.2 if n>=50 and 2*pos>=n else 1.55
    save("SHORT_H2_DIRECTION_LOCK.json",dict(utc=now(),accounts=keys,n=n,positive=pos,p=pos/n if n else None,pre_horizon=len(losses),unavailable=len(losses)-n,short_k=k,source=sha(OUT/"SCREEN_H2_EVIDENCE.parquet"),last_exit=losses.exit_date.max(),last_horizon=losses.horizon_date.dropna().max(),support="LOW_EVIDENCE" if n<50 else "ADEQUATE"))
    matrix=[dict(native=r["native"],cadence=r["cadence"],method=m,arm=a) for r in rows for m in "BC" for a in ARMS]
    save("VARIANT_LOCK.json",dict(utc=now(),ten=sha(OUT/"SELECTED_TEN_LOCK.json"),h2=sha(OUT/"SHORT_H2_DIRECTION_LOCK.json"),matrix=matrix,short_k=k))

def five():
    lock=read(OUT/"SELECTED_TEN_LOCK.json")
    keys=[v for r in lock["selected"] for v in r["base_accounts"]]
    base=pd.read_csv(OUT/"SCREEN_216_ACCOUNT_SCORES.csv");base=base[base.account_id.isin(keys)]
    f=development(pd.concat([base,pd.read_csv(OUT/"VARIANT_120_ACCOUNT_SCORES.csv")],ignore_index=True))
    a=pd.read_csv(OUT/"SCREEN_216_ANNUAL.csv")
    annual=development(pd.concat([a[a.account_id.isin(keys)],pd.read_csv(OUT/"VARIANT_120_ANNUAL.csv")]))
    ys=annual.pivot(index="account_id",columns="year",values="net_USD")
    assert f.account_id.nunique()==140 and ys.shape==(140,4) and list(ys)==[2021,2022,2023,2024]
    audit=[];representatives=[]
    for s,g in f.groupby("native"):
        preferred=choose_exit(g[g.arm=="BASE"],True)
        opts=[]
        for r in g.itertuples():
            ref=g[(g.method==r.method)&(g.arm=="BASE")].iloc[0]
            joint=g[(g.method==r.method)&(g.arm=="J1")].iloc[0]
            delta=ys.loc[r.account_id]-ys.loc[ref.account_id]
            dn=r.net_USD-ref.net_USD;ds=r.Sharpe-ref.Sharpe;dd=r.max_drawdown-ref.max_drawdown
            net,sh,draw,yr=dn>=750,ds>=.05,dd<=.0075,int((delta>=0).sum())>=2
            c=(4+int(s in TREND) if r.arm=="J1" else int(r.arm!="BASE" and (r.arm!="L1" or s in TREND)))
            simple=r.arm not in ("BASE","J1") and r.Sharpe>joint.Sharpe and c<4+int(s in TREND)
            ok=all([net,sh,draw,yr,r.finance_pass,r.both_sides]) and (r.arm=="J1" or simple) and r.method==preferred.method
            audit.append(dict(account_id=r.account_id,native=s,method=r.method,arm=r.arm,status=r.status,paired_base=ref.account_id,net_delta=dn,sharpe_delta=ds,dd_delta=dd,net_gate=net,sharpe_gate=sh,dd_gate=draw,years_gate=yr,finance=r.finance_pass,both_sides=r.both_sides,simpler_and_beats_J1=simple,selected_exit=r.method==preferred.method,eligible=ok,complexity=c,**{"delta_"+str(k):v for k,v in delta.items()}))
            if ok:opts.append((c,r.max_drawdown,-float(str(r.Sharpe)),-float(str(r.net_USD)),r.arm,r.account_id))
        representatives.append(min(opts)[-1] if opts else preferred.account_id)
    audit=pd.DataFrame(audit);audit["representative"]=audit.account_id.isin(representatives)
    audit.to_csv(OUT/"VARIANT_PROMOTION_AUDIT.csv",index=False)
    reps=ranking(f[f.account_id.isin(representatives)],"native")
    selected=[];counts=Counter();explain=[]
    for r in reps.itertuples():
        family=FAMILY[r.native]
        reason="SELECTED" if len(selected)<5 and r.finance_pass and r.both_sides and counts[family]<2 else "FAMILY_LIMIT" if counts[family]>=2 else "INSUFFICIENT_PARTICIPATION" if not r.both_sides else "BELOW_FIFTH"
        explain.append(dict(account=r.account_id,family=family,decision=reason,Sharpe=r.Sharpe,net=r.net_USD))
        if reason=="SELECTED":
            counts[family]+=1;selected.append(dict(native=r.native,method=r.method,arm=r.arm,cadence=r.cadence,account_id=r.account_id,family=family,L1_applicable=r.native in TREND,status="COMPLETE"))
    assert len(selected)==5
    (OUT/"NEW_FIVE_SELECTION_AUDIT.md").write_text("# Development selection\n\n"+pd.DataFrame(explain).to_string(index=False)+"\n\nAll 140 paired alternatives and four annual changes are in VARIANT_PROMOTION_AUDIT.csv. Ranking follows MASTER_SEARCH_CONTRACT.json.\n")
    reg=pd.read_csv(OUT/"MECHANISM_AND_L1_APPLICABILITY_LOCK.csv").set_index("algorithm_id")
    for r in selected:
        r.update(source=reg.loc[r["native"],"source_code"],source_sha256=reg.loc[r["native"],"source_code_sha256"],native_formula=reg.loc[r["native"],"native_formula_or_kernel"])
    spec="# Five frozen policies\n\n"+pd.DataFrame(selected)[["account_id","native_formula","source"]].to_string(index=False)+"\n\n"+read(OUT/"MASTER_SEARCH_CONTRACT.json")["rules"].split("## 3. Economic engine")[1].split("## 4.")[0]+"\n\nExact master, feature store, taxonomy, engine code, native kernels, fold sources and intervention locks are bound by the accompanying freeze. Physical action processing, including predetermined dividends and claims, follows the archived engine. BASE references use the original long 2.50 and short 1.80 ATR intercepts. See each row below for effective intercepts and sizing.\n"
    k=read(OUT/"VARIANT_LOCK.json")["short_k"]
    for r in selected:
        arm=r["arm"];r.update(long_k=2.85 if arm in ("L2","J1") else 2.50,short_k=k if arm in ("H2","J1") else 1.80,long_size=.075 if arm in ("S1","J1") else .06,short_size=.06)
        spec+="\n"+str(r)+"\n"
    (OUT/"NEW_FIVE_REPLICATION_SPEC.md").write_text(spec)
    files=["MASTER_SEARCH_CONTRACT.json","INPUT_AND_CODE_MANIFEST.json","SELECTED_TEN_LOCK.json","SHORT_H2_DIRECTION_LOCK.json","VARIANT_LOCK.json","VARIANT_PROMOTION_AUDIT.csv","VARIANT_120_ACCOUNT_SCORES.csv","VARIANT_DAILY_NAV.parquet","NEW_FIVE_REPLICATION_SPEC.md","FEATURE_PLACEHOLDER"]
    save("NEW_FIVE_FREEZE.json",dict(utc=now(),five=selected,bindings={name:sha(OUT/name) for name in files[:-1]},store=sha(PIT/"FEATURE_STORE_MANIFEST.json"),code={p.name:sha(p) for p in OUT.glob("*.py")},short_k=k,development_end="2024-12-31",later_access="only after verifying this freeze"))
    (OUT/"NEW_FIVE_FREEZE_SHA256.txt").write_text(sha(OUT/"NEW_FIVE_FREEZE.json")+"  NEW_FIVE_FREEZE.json\n")
if __name__=="__main__":(ten if sys.argv[1]=="ten" else five)()
