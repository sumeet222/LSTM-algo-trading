"""Account-independent source, gap, amplification and approximation diagnostics."""
from collections import Counter
import numpy as np
import pandas as pd
from runs.hf20_final_p2_frozen_five_v1_0.forecasts import RAW
from .contract import OUT
from .store import partition


def panel(kind):
    return pd.concat([partition(kind,year) for year in range(2021,2027)],ignore_index=True)


def run():
    c=panel("coverage");d=panel("daily");h=panel("hourly");s=panel("selection")
    slots=s[(s.native=="BN-D04")&s.scheduled]
    weekly=d[d.date.isin(slots.date)].groupby("date")[["score_r0","score_r2"]].count().reset_index()
    weekly.columns=["date","rankable_r0_r1","rankable_r2_r3"]
    assert weekly.rankable_r0_r1.tolist()==slots.rankable.tolist()
    weekly.to_csv(OUT/"WEEKLY_QUORUM.csv",index=False)
    # Reason at each missing minute. An ambiguous duplicate remains unusable even if a proxy index also exists.
    codes={}
    for f in sorted(RAW.parent.joinpath("minute_quality_issues").glob("*.parquet")):
        if not "2021-01"<=f.stem<="2026-03":
            continue
        q=pd.read_parquet(f,columns=["ticker","timestamp_utc","issue_type"],filters=[("issue_type","in",["CONFLICTING_DUPLICATE","INVALID_RAW_BAR","ABSENT_MINUTE"])])
        q=q.drop_duplicates().copy()
        q["minute"]=q.timestamp_utc.to_numpy(dtype="datetime64[ns]").astype(np.int64)//60000000000
        for r in q.itertuples():
            key=r.ticker,r.minute
            if r.issue_type=="CONFLICTING_DUPLICATE" or key not in codes:
                codes[key]=r.issue_type
    reasons=[]
    for ticker,opening,offsets in zip(c.ticker.to_numpy(),c.open_minute.to_numpy(int),c.missing_offsets.to_numpy(str),strict=True):
        counts=Counter(codes.get((ticker,opening+int(k)),"NO_VALID_CANONICAL_ROW") for k in offsets.split(",") if k)
        reasons.append({k:counts[k] for k in ["CONFLICTING_DUPLICATE","INVALID_RAW_BAR","ABSENT_MINUTE","NO_VALID_CANONICAL_ROW"]})
    c=pd.concat([c,pd.DataFrame(reasons)],axis=1)
    c["missing"]=c.scheduled-c.valid
    run_lengths=[];affected=[]
    for ticker,g in c.groupby("ticker",sort=False):
        g=g.reset_index(drop=True);flags=g.missing.gt(0).to_numpy()
        changes=np.r_[0,np.flatnonzero(np.diff(flags))+1,len(flags)]
        for a,b in zip(changes[:-1],changes[1:]):
            if flags[a]:
                run_lengths.append(dict(ticker=ticker,start=g.date.iloc[a],end=g.date.iloc[b-1],sessions=b-a))
        for i in np.flatnonzero(flags):
            row=g.iloc[i]; future=g.iloc[i+1:i+21]
            ordinary=g[g.scheduled==390]
            # 14 ordinary sampling sessions then until the following ordinary day becomes historical.
            used=ordinary[ordinary.date>=row.date]
            last=used.date.iloc[14] if len(used)>14 else g.date.iloc[-1]
            exposed=g[(g.date>row.date)&(g.date<=last)] if row.scheduled==390 else g.iloc[:0]
            affected.append(dict(ticker=ticker,source_date=row.date,absent_minutes=row.missing,small=row.partial,
                channel_review_links=len(future),weekly_links=future.date.isin(weekly.date).sum(),atr_review_links=len(exposed)))
    pd.DataFrame(run_lengths).to_csv(OUT/"MISSING_SESSION_RUNS.csv",index=False)
    pd.DataFrame(affected).to_parquet(OUT/"WINDOW_AMPLIFICATION.parquet",index=False,compression="zstd")
    c.to_parquet(OUT/"SOURCE_GAP_FORENSICS.parquet",compression="zstd",index=False)
    c["year"]=c.date.str[:4];d["year"]=d.date.str[:4];h["year"]=h.date.str[:4]
    annual=c.groupby("year").agg(scheduled=("scheduled","sum"),valid=("valid","sum"),stock_sessions=("date","size"),
        incomplete=("missing",lambda x:(x>0).sum()),whole_session=("valid",lambda x:(x==0).sum()),proxy_days=("partial","sum"),
        near_observed_extreme=("near_observed_extreme","sum"),absent=("ABSENT_MINUTE","sum"),conflict=("CONFLICTING_DUPLICATE","sum"),
        invalid=("INVALID_RAW_BAR","sum"),unclassified=("NO_VALID_CANONICAL_ROW","sum"))
    counts=d.groupby("year")[["atr_r0","atr_r2","atr_r3","score_r0","score_r2"]].count()
    summary=annual.join(counts).join(weekly.groupby(weekly.date.str[:4]).agg(weeks=("date","size"),strict_quorums=("rankable_r0_r1",lambda x:(x>=10).sum()),
        proxy_quorums=("rankable_r2_r3",lambda x:(x>=10).sum())))
    summary.to_csv(OUT/"YEARLY_SOURCE_SUMMARY.csv")
    root=[]
    for year in summary.index:
        a=c[c.year==year];b=d[d.year==year];hh=h[h.year==year]
        for name,grain,num in [
            ("SOURCE_MISSING","missing minute, explicit absent or no admitted canonical row",a.ABSENT_MINUTE.sum()+a.NO_VALID_CANONICAL_ROW.sum()),
            ("PRICE_INVALID","minute rejected on invalid or ambiguous values",a.INVALID_RAW_BAR.sum()+a.CONFLICTING_DUPLICATE.sum()),
            ("SESSION_INCOMPLETE","stock-session",(a.missing>0).sum()),
            ("PREVIOUS_CLOSE_MISSING","stock-review with missing previous close in ATR14",(b.missing_prior14>0).sum()),
            ("HOUR6_MISSING","hourly stock review, current or lagged hour missing",hh.r6.isna().sum()),
            ("HOUR24_MISSING","hourly stock review, current or lagged hour missing",hh.r24.isna().sum()),
            ("NEED_10_PEERS","scheduled BN-D04 weekly review",summary.loc[year,"weeks"]-summary.loc[year,"strict_quorums"]),
            ("SPLIT_BASIS_INCONSISTENT","observed discrepancy in split-adjusted canonical parity",0)]:
            root.append(dict(year=year,reason=name,grain=grain,count=num))
    pd.DataFrame(root).to_csv(OUT/"ROOT_CAUSE_COUNTS.csv",index=False)
    errors=pd.read_parquet(OUT/"MASKED_REFERENCE.parquet");errors["year"]=errors.date.str[:4]
    out=[]
    for (year,ticker,pattern),g in errors.groupby(["year","ticker","pattern"]):
        for metric in ["high_rel","low_rel","atr_rel","channel_delta","z_delta","admission_flip"]:
            x=g[metric].dropna()
            out.append(dict(year=year,ticker=ticker,pattern=pattern,metric=metric,n=len(x),mean=x.mean(),median=x.median(),p05=x.quantile(.05),p95=x.quantile(.95),minimum=x.min(),maximum=x.max(),below_minus_10pct=(x<-.1).mean() if metric=="atr_rel" else None))
    for (year,ticker),g in d.groupby(["year","ticker"]):
        for regime,grp in g.groupby(np.where(g.ewma>=.015,"EWMA >= 1.5%","EWMA < 1.5%")):
            x=(grp.stat_estimate/grp.atr_r0-1).dropna()
            out.append(dict(year=year,ticker=ticker,pattern=regime,metric="asof_stat_atr_rel",n=len(x),mean=x.mean(),median=x.median(),p05=x.quantile(.05),p95=x.quantile(.95),minimum=x.min(),maximum=x.max(),below_minus_10pct=(x<-.1).mean()))
    pd.DataFrame(out).to_csv(OUT/"FEATURE_APPROXIMATION_ERROR.csv",index=False)


if __name__=="__main__":
    run()
