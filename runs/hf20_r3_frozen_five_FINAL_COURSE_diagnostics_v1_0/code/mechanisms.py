"""Retrospective outcomes of physical later entries only. No strategy feedback."""
from common import *
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from standard import E,SECTOR
KEY=["design","account_id","ticker","entry_minute"]
H=(1,5,10,20)
def later_rows(kind):
    return pd.concat([pd.read_parquet(E/f"{d}_{kind}.parquet") for d in ("CONTINUOUS","FRESH")],ignore_index=True)
def require_later(e):
    if not (e.entry_date.between("2025-01-02","2026-03-31").all() and set(e.design)<= {"CONTINUOUS","FRESH"}):raise ValueError("Later events only")
def excursions(close,begin,end,j,sign,price):
    a=sign*np.log(close[begin:end,j]/price);a=a[np.isfinite(a)]
    if not len(a):return np.nan,np.nan,np.nan,0
    return min(0,a.min()),max(0,a.max()),float(np.max(np.maximum.accumulate(np.r_[0.,a])[1:]-a)),len(a)
def run():
    assert (OUT/"G2.json").exists()
    ep=later_rows("episodes");require_later(ep)
    src=np.load(E/"later_market.npz");c=src["adjclose"];times=src["times"];off=src["offsets"];dates=src["dates"];fac=src["factors"];ends=c[off[1:]-1]
    assert dates[-1]=="2026-03-31" and len(dates)==311
    st=later_rows("stops");fills=later_rows("fills");pr=later_rows("proposals")
    daily=pd.read_csv(T/"PANEL_DAILY_CONTEXT.csv").sort_values("date")
    daily["v"]=daily.mean_log_move.where(daily.valid_peers>=10);daily["pre20"]=daily.v.shift().rolling(20).sum()
    panel=daily.set_index("date").reindex(dates)
    f=pd.read_parquet(OLD/"data/LSTM_VALID_ORIGINS.parquet")
    f=f[f.year>=2025].copy();f["origin"]=pd.to_datetime(f.origin,utc=True).astype("datetime64[ns, UTC]").astype("int64")//60_000_000_000
    f["observed_A"]=f.A.where(f.label_status=="MATCHED")
    ep=ep.merge(f[["origin","ticker","magnitude","observed_A","label_status","b","floor","q"]].rename(columns={"q":"model_q"}),on=["origin","ticker"],how="left",validate="many_to_one")
    assert np.allclose(ep.q,ep.model_q)
    ev=[];entry=[];exitrows=[];ex=[];trace=[]
    trigger=st[st.trigger].set_index(KEY);byfill={k:g for k,g in fills.groupby(KEY)}
    for r in ep.to_dict("records"):
        j=SYMBOLS.index(r["ticker"]);d=r["entry_index"];sgn=1 if r["side"]=="LONG" else -1
        pos=int(np.searchsorted(times,r["entry_minute"]));b=r["entry_external"]*fac[d,j]
        x=int(r["exit_index"]) if r["closed"] else None
        stop=int(np.searchsorted(times,int(r["exit_minute"]))) if x is not None else len(times)
        key={k:r[k] for k in KEY};key.update(side=r["side"],entry_date=r["entry_date"],year=int(r["entry_date"][:4]),quarter=str(pd.Period(r["entry_date"],freq="Q")))
        a,v,dd,n=excursions(c,pos,stop,j,sgn,b)
        rr=dict(r);rr.update(quarter=key["quarter"],year=key["year"],sector=SECTOR[r["ticker"]],pre20_panel=panel.pre20.iloc[d],mae=a,mfe=v,peak_to_trough=dd,observed_minutes=n,mae_basis="actual holding" if x is not None else "open to frontier")
        px=panel.v.iloc[d+1:d+11];rr["future10_panel"]=px.sum() if len(px.dropna())==10 else np.nan
        rr["future10_vol"]=px.std() if len(px.dropna())==10 else np.nan
        rr["future10_efficiency"]=abs(px.sum())/px.abs().sum() if len(px.dropna())==10 and px.abs().sum() else np.nan
        for h in H:
            k=d+h
            status="FRONTIER_CENSORED" if k>=len(dates) else "MISSING_EXACT_CLOSE" if not np.isfinite(ends[k,j]) else "MATURED"
            val=sgn*np.log(ends[k,j]/b) if status=="MATURED" else np.nan
            rr["entry_h"+str(h)]=val;entry.append(dict(**key,h=h,target_date=dates[k] if k<len(dates) else None,status=status,signed_log=val))
            ma,mf,dr,nn=excursions(c,pos,off[k+1],j,sgn,b) if status=="MATURED" else (np.nan,np.nan,np.nan,0)
            ex.append(dict(**key,window=f"entry_plus_{h}",status=status,mae=ma,mfe=mf,peak_to_trough=dr,observed_minutes=nn))
            if h>1:
                xx=x+h if x is not None else len(dates)
                status="OPEN" if x is None else "FRONTIER_CENSORED" if xx>=len(dates) else "MISSING_EXACT_CLOSE" if not np.isfinite(ends[xx,j]) else "MATURED"
                v=sgn*np.log(ends[xx,j]/(r["exit_external"]*fac[x,j])) if x is not None and status=="MATURED" else np.nan
                ma,mf,dr,nn=excursions(c,stop,off[xx+1],j,sgn,r["exit_external"]*fac[x,j]) if x is not None and status=="MATURED" else (np.nan,np.nan,np.nan,0)
                ex.append(dict(**key,window=f"post_exit_plus_{h}",status=status,mae=ma,mfe=mf,peak_to_trough=dr,observed_minutes=nn))
                rr["exit_h"+str(h)]=v;exitrows.append(dict(**key,h=h,exit_date=r["exit_date"],target_date=dates[xx] if xx<len(dates) else None,status=status,signed_log=v))
        ex.append(dict(**key,window="actual_held",status="CLOSED" if x is not None else "OPEN_CENSORED",mae=a,mfe=rr["mfe"],peak_to_trough=dd,observed_minutes=n))
        z=tuple(r[k] for k in KEY);rr["trigger_minute"]=np.nan
        if z in trigger.index:
            tr=trigger.loc[z];ff=byfill[z];ff=ff[(ff.minute>=tr.minute)&(ff.kind=="STOP")]
            rr["trigger_minute"]=tr.minute
            row=dict(**key,trigger=tr.minute,trigger_mark=tr.mark,stop_level=tr.stop,prior_stop=tr.prior_stop,watermark=tr.watermark,atr=tr.atr,quality=tr.quality,m=tr.m,neutral=tr.neutral,q=r["q"],exit_kind=r["reason"],first_stop_fill=ff.minute.min(),last_stop_fill=ff.minute.max(),first_stop_submission=ff.decision.min(),fill_portions=len(ff),actual_first_stop_price=ff.external.iloc[0] if len(ff) else np.nan,delay_minutes=ff.minute.min()-tr.minute,adverse_gap_frac=sgn*(tr.stop-ff.external.iloc[0])/tr.stop if len(ff) else np.nan)
            trace.append(row)
        rr["possible_premature"]=(r["reason"]=="STOP" and r["signed_price_log"]<0 and r["hold_sessions"]<10 and rr["entry_h10"]>0)
        rr["possible_protective"]=r["reason"]=="STOP" and rr["exit_h10"]<0
        rr["large_adverse"]=a<=np.log(.95) if pd.notna(a) else False
        rr["friction_reversal"]=r["closed"] and r["price"]+r["actions"]>0 and r["net"]<0
        rr["pre_state"]="unknown" if pd.isna(rr["pre20_panel"]) else "positive" if rr["pre20_panel"]>0 else "nonpositive"
        rr["future_state"]="censored" if pd.isna(rr["future10_panel"]) else "up" if rr["future10_panel"]>0 else "down"
        ev.append(rr)
    e=pd.DataFrame(ev);en=pd.DataFrame(entry);po=pd.DataFrame(exitrows)
    e["signal_quintile"]=np.nan
    for _,g in e.groupby(["account_id","design","side"]):
        if len(g)>=25 and g.strength.nunique()>=5:e.loc[g.index,"signal_quintile"]=pd.qcut(g.strength,5,labels=False,duplicates="drop")+1
    matched=e[e.observed_A.notna() & e.entry_h10.notna()].copy()
    matched["native_signed_h10"]=np.where(matched.entry_h10>0,"positive","nonpositive")
    matched["error"]=matched.magnitude-matched.observed_A
    tab(L/"MATCHED_FORECAST_AND_NATIVE_SIGN.csv",matched.groupby(["design","account_id","side","native_signed_h10"],as_index=False).agg(N=("q","size"),mean_model=("magnitude","mean"),mean_observed=("observed_A","mean"),mean_error=("error","mean"),mean_q=("q","mean"),mean_signed10=("entry_h10","mean")))
    e["age_bin"]=pd.cut(e.hold_sessions,[-1,1,5,10,20,np.inf],labels=["0–1","2–5","6–10","11–20","21+"]).astype(str)
    tab(L/"LATER_EPISODE_EVENTS.parquet",e);tab(L/"ENTRY_RETURNS_1_5_10_20_SESSIONS.csv",en);tab(L/"POST_EXIT_RETURNS_5_10_20_SESSIONS.csv",po)
    tab(L/"MINUTE_CLOSE_MAE_MFE.csv",pd.DataFrame(ex));tab(L/"STOP_SUBMISSION_AND_FILL.csv",pd.DataFrame(trace))
    tab(L/"LATER_CAP_AND_SIZING_DECISION_TRACES.csv",pr)
    cv=pd.read_csv(T/"ENTRY_EXIT_COVERAGE.csv");tab(L/"LATER_MISSING_FIRST_REJECTIONS.csv",cv[cv.design!="DEVELOPMENT"])
    groups=[];exits=[];states=[];contributors=[]
    en=en.merge(e[KEY+["signal_quintile","age_bin","quality"]],on=KEY,validate="many_to_one")
    for d in ("CONTINUOUS","FRESH"):
        for p in IDS:
            for side in ("LONG","SHORT"):
                a=e[(e.design==d)&(e.account_id==p)&(e.side==side)]
                key=dict(design=d,account_id=p,side=side)
                for h in H:
                    events=en[(en.design==d)&(en.account_id==p)&(en.side==side)&(en.h==h)]
                    for dim in ("all","ticker","year","quarter","signal_quintile","age_bin"):
                        for name,g in ([("all",events)] if dim=="all" else events.groupby(dim)):
                            v=g.signed_log.dropna()
                            groups.append(dict(**key,h=h,dimension=dim,group=name,opened=len(g),mature=len(v),unavailable=len(g)-len(v),nonpositive=int((v<=0).sum()),wrong_sign=(v<=0).mean() if len(v) else np.nan,mean_signed=v.mean(),median_signed=v.median(),p10=v.quantile(.1),p90=v.quantile(.9)))
                s=a[a.reason=="STOP"];prem=s[(s.signed_price_log<0)&(s.hold_sessions<10)&s.entry_h10.notna()];prot=s[s.exit_h10.notna()]
                exits.append(dict(**key,opened=len(a),closed=int(a.closed.sum()),stops=len(s),early_losing_eligible=len(prem),possible_premature=int(prem.possible_premature.sum()),post10_eligible=len(prot),possible_protective=int(prot.possible_protective.sum()),large_adverse_observed=int(a.large_adverse.sum()),open_censored=int((~a.closed).sum()),uncertain_or_neither=int((~a.possible_premature & ~a.possible_protective).sum())))
                for dim in ("pre_state","future_state","quality","quarter","sector","signal_quintile","age_bin"):
                    for name,g in a.groupby(dim):
                        v=g.entry_h10.dropna();cl=g[g.closed]
                        states.append(dict(**key,dimension=dim,group=name,opened=len(g),closed=len(cl),mature10=len(v),mean_entry10=v.mean(),nonpositive10=(v<=0).mean() if len(v) else np.nan,closed_net=cl.net.sum(),mean_future10_vol=g.future10_vol.mean(),mean_future10_efficiency=g.future10_efficiency.mean(),mean_q=g.q.mean(),model_matched=g.observed_A.notna().sum(),mean_matched_mag_error=(g.magnitude-g.observed_A).mean()))
                for dim in ("ticker","entry_date"):
                    for name,g in a[a.closed].groupby(dim):
                        contributors.append(dict(**key,dimension=dim,group=name,closed=len(g),net=g.net.sum(),losers=(g.net<0).sum(),gross_loss=g.net.clip(upper=0).sum(),friction_reversals=g.friction_reversal.sum()))
    for n,rows in [("WRONG_SIGN_AND_CENSORING",groups),("PREMATURE_VS_PROTECTIVE_EXITS",exits),("LATER_CONDITIONAL_MARKET_STATES",states),("LATER_LOSS_CONTRIBUTOR_MATRIX",contributors)]:tab(L/(n+".csv"),pd.DataFrame(rows))
    # Representative ranks are fixed quantiles of closed episode net in each side.
    # Keep actual observed intraday closes, hourly on the display, plus event minutes.
    examples=[]
    for (p,s),a in e[(e.design=="CONTINUOUS")&e.closed].groupby(["account_id","side"]):
        g=a.sort_values(["net","entry_minute","ticker"]); picks=sorted(set(round((len(g)-1)*v) for v in (.1,.5,.9)))
        for ix in picks:
            r=g.iloc[ix];j=SYMBOLS.index(r.ticker);start=int(np.searchsorted(times,r.entry_minute));end=min(int(r.exit_index)+10,len(dates)-1);last=off[end+1]
            sel=np.unique(np.r_[np.arange(start,last,60),np.searchsorted(times,int(r.exit_minute)),last-1])
            levels=st[(st.design=="CONTINUOUS")&(st.account_id==p)&(st.ticker==r.ticker)&(st.entry_minute==r.entry_minute)].sort_values("minute")
            lv=np.r_[r.initial_stop,levels.stop.to_numpy()];li=np.searchsorted(levels.minute,times[sel],side="right");price=c[sel,j]/r.entry_factor
            for m,px,stopvalue in zip(times[sel],price,lv[li],strict=True):
                examples.append(dict(account_id=p,side=s,ticker=r.ticker,entry_date=r.entry_date,entry_minute=r.entry_minute,exit_minute=r.exit_minute,minute=m,physical_close=px,stop=stopvalue if m<=r.exit_minute else np.nan,entry_price=r.entry_external,exit_price=r.exit_external,net=r.net,reason=r.reason))
    tab(L/"REPRESENTATIVE_PATHS.parquet",pd.DataFrame(examples));dump(OUT/"G3.json",dict(later_episodes=len(e),later_only=True,entry_labels=len(en),post_exit_labels=len(po),trigger_rows=len(trace),examples=pd.DataFrame(examples)[["account_id","ticker","entry_minute"]].drop_duplicates().shape[0]))
if __name__=="__main__":run()
