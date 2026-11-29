"""Descriptive statistics for separate funded populations; no forward trade labels."""
from decimal import Decimal as D
from common import *
from lstm_data.trading.track2.hybrid_screen_v02.common import SECTOR_PATH
E=T/"event_evidence"
SECTOR=read(SECTOR_PATH)["publisher_sector_etfs"]
def load_events(kind):return pd.concat([pd.read_parquet(E/f"{d}_{kind}.parquet") for d in DESIGNS],ignore_index=True)
def ratio(a,b):return a/b if b else np.nan
def stats(g):
    v=g.net.astype(float);wins=v[v>1e-8];loss=v[v< -1e-8]
    return dict(N=len(v),wins=len(wins),losses=len(loss),flat=len(v)-len(wins)-len(loss),win_rate=ratio(len(wins),len(v)),loss_rate=ratio(len(loss),len(v)),avg_win=wins.mean(),avg_loss=loss.mean(),expectancy=v.mean(),median=v.median(),max_win=wins.max(),max_loss=loss.min(),payoff=ratio(wins.mean(),-loss.mean()),profit_factor=ratio(wins.sum(),-loss.sum()),sum_closed_net=v.sum(),mean_hold=g.hold_sessions.mean(),elapsed_hours_mean=g.elapsed_hours.mean())
def scores():
    rows=[]
    for name in ("VARIANT_120_ACCOUNT_SCORES","VARIANT_120_ANNUAL","REPLAY_2025_Q1_2026_ACCOUNT_SCORES","REPLAY_ANNUAL_QUARTER"):
        g=pd.read_csv(SRC/(name+".csv"));g=g[g.account_id.isin(IDS)].copy()
        g["design"]=g.design.replace("VARIANT","DEVELOPMENT")
        g["period"]=[("Q1_FRESH" if d=="FRESH" else ("DEV" if d=="DEVELOPMENT" else "LATER") if str(v)=="FULL" else "Q1_CARRIED" if str(v)=="2026" else str(v)) for d,v in zip(g.design,g.period)]
        rows.append(g)
    return pd.concat(rows).drop_duplicates(["account_id","design","period"]).reset_index(drop=True)
def run():
    card=scores();assert len(card)==45
    ep=load_events("episodes");ep["sector"]=ep.ticker.map(SECTOR);closed=ep[ep.closed].copy()
    fills=load_events("fills");proposals=load_events("proposals");marks=load_events("marks")
    tab(T/"CLOSED_EPISODES.parquet",closed)
    annual=[];side=[];weekly=[];daily=[];under=[];ddrows=[];trades=[];holding=[];dist=[];tails=[];sz=[];bench=[]
    context=pd.concat([pd.read_csv(OLD/"tables"/f) for f in ("DEV_PANEL_CONTEXT.csv","PANEL_CONTEXT.csv")]).drop_duplicates("date")
    tab(T/"PANEL_DAILY_CONTEXT.csv",context)
    for d in DESIGNS:
        for p,g in canonical(d).groupby("account_id"):
            g=g.copy().sort_values("date");v=g.nav.astype(float)
            prev=v.shift().fillna(100000.);g["daily_pnl"]=v-prev;g["daily_ret"]=v/prev-1;g["index100"]=v/1000;g["highwater"]=v.cummax().clip(lower=100000)
            g["drawdown"]=v/g.highwater-1;daily.append(g)
            peak="Initial funding";active=[];sequence=[]
            for row in g.itertuples():
                if float(str(row.drawdown))< -1e-12:
                    active.append(row)
                else:
                    if active:sequence.append((peak,active,row.date));active=[]
                    peak=row.date
            if active:sequence.append((peak,active,None))
            for peak,episode,recovery in sequence:
                trough=min(episode,key=lambda a:a.drawdown)
                ddrows.append(dict(account_id=p,design=d,peak=peak,start=episode[0].date,trough=trough.date,depth=trough.drawdown,recovery=recovery,underwater_sessions=len(episode),right_censored=recovery is None))
            for freq,labels in [("month",g.date.str[:7]),("quarter",pd.to_datetime(g.date).dt.to_period("Q").astype(str)),("year",g.date.str[:4])]:
                for label,a in g.groupby(labels):
                    x=float(a.nav.iloc[0])-a.daily_pnl.iloc[0];end=float(a.nav.iloc[-1])
                    annual.append(dict(account_id=p,design=d,frequency=freq,bucket=label,start=a.date.iloc[0],end=a.date.iloc[-1],sessions=len(a),start_nav=x,end_nav=end,net=end-x,net_return=end/x-1))
            eg=ep[(ep.design==d)&(ep.account_id==p)]
            fg=fills[(fills.design==d)&(fills.account_id==p)]
            ag=proposals[(proposals.design==d)&(proposals.account_id==p)]
            mg=marks[(marks.design==d)&(marks.account_id==p)].set_index("date")
            for per in periods(d):
                a=selected(g,per);key=dict(account_id=p,design=d,period=per);i=card.index[(card.account_id==p)&(card.design==d)&(card.period==per)][0]
                r=card.loc[i];n=len(a);net=a.daily_pnl.sum();rets=a.daily_ret
                assert n==r.sessions and abs(net-r.net_USD)<1e-6
                vol=rets.std(ddof=1);sh=ratio(rets.mean()*np.sqrt(252),vol)
                assert np.isclose(sh,r.Sharpe,equal_nan=True,atol=1e-9)
                high=a.highwater;local=np.maximum.accumulate(np.r_[r.start_NAV,a.nav.astype(float)])[1:]
                assert np.isclose(float((1-a.nav.astype(float)/local).max()),r.max_drawdown)
                begin=a.date.iloc[0];end=a.date.iloc[-1];xs=eg[eg.closed & eg.exit_date.fillna("").between(begin,end)]
                openings=eg[eg.entry_date.between(begin,end)]
                assert len(openings)==r.entries
                held=eg[(eg.entry_date<=end)&(eg.exit_date.fillna("9999")>end)]
                calendar_days=(pd.Timestamp(end)-pd.Timestamp(begin)).days+1
                values=dict(calendar_days_inclusive=calendar_days,dollars_per_calendar_year=net*365.2425/calendar_days,cagr=(r.end_NAV/r.start_NAV)**(252/n)-1,dollars_per_252_sessions=net*252/n,openings_per_100_sessions=len(openings)*100/n,closed=len(xs),open_at_end=len(held),closed_net_win=stats(xs)["win_rate"],avg_win=stats(xs)["avg_win"],avg_loss=stats(xs)["avg_loss"],median_daily_ret=rets.median(),mean_daily_ret=rets.mean(),positive_days=(rets>0).sum(),negative_days=(rets<0).sum(),flat_days=(rets==0).sum(),VaR95_loss=-rets.quantile(.05),worst_drawdown_from_account_high=-a.drawdown.min(),trough_date=a.date.iloc[int(a.drawdown.argmin())],best_day=a.date.iloc[int(a.daily_pnl.argmax())],worst_day=a.date.iloc[int(a.daily_pnl.argmin())],best5_USD=a.daily_pnl.nlargest(5).sum(),worst5_USD=a.daily_pnl.nsmallest(5).sum(),longest_underwater_sessions=max((len(list(chunk)) for flag,chunk in __import__("itertools").groupby(a.drawdown< -1e-12) if flag),default=0),turnover_per_100_sessions=r.turnover*100/n,drag_bps_turnover=ratio(r.total_cost*1e4,r.turnover))
                for k,val in values.items():card.at[i,k]=val
                af=fg[fg.date.between(begin,end)]
                for label in ("LONG","SHORT"):
                    sub=xs[xs.side==label];op=openings[openings.side==label];ff=af[af.side==label];prior=mg.loc[mg.index<begin];mm=mg.loc[end]
                    gross=a["long_value" if label=="LONG" else "short_value"].astype(float)
                    expo=r["mean_RTH_"+label.lower()]
                    sr=dict(**key,side=label,opened=len(op),closed=len(sub),open_at_end=(held.side==label).sum(),mean_RTH_fraction=expo,signed_mean_fraction=expo*(1 if label=="LONG" else -1),mean_EOD_gross_USD=gross.mean(),median_EOD_gross_USD=gross.median(),EOD_dollar_years=gross.sum()/252,turnover_raw=(ff.shares.abs()*ff.raw).sum(),price=r[label+"_price"],actions=r[label+"_actions"],cost=r[label+"_cost"],net=r[label.lower()+"_net"],commission=ff.commission.sum(),spread=ff.spread.sum(),impact=ff.impact.sum(),borrow=r.borrow if label=="SHORT" else 0.,realized_change=mm[label+"_realized"]-(prior.iloc[-1][label+"_realized"] if len(prior) else 0.),unrealized_change=mm[label+"_unrealized"]-(prior.iloc[-1][label+"_unrealized"] if len(prior) else 0.))
                    sr["special_execution_cost"]=float(str(sr["cost"]))-sum(float(str(sr[k])) for k in ("commission","spread","impact","borrow"))
                    assert abs(float(str(sr["price"]))-float(str(sr["realized_change"]))-float(str(sr["unrealized_change"])))<1e-6
                    side.append(sr);trades.append(dict(**key,side=label,**stats(sub)))
                    for sign,part in [("ALL",sub),("WIN",sub[sub.net>1e-8]),("LOSS",sub[sub.net< -1e-8])]:
                        holding.append(dict(**key,side=label,result=sign,N=len(part),**{f"sessions_p{pct}":part.hold_sessions.quantile(pct/100) for pct in (10,50,90,95)},mean_hours=part.elapsed_hours.mean(),median_hours=part.elapsed_hours.median()))
                    for dim in ("ticker","sector"):
                        for val,subg in sub.groupby(dim):dist.append(dict(**key,side=label,dimension=dim,group=val,**stats(subg)))
                for pos,sub in [("highest",xs.nlargest(5,"net")),("lowest",xs.nsmallest(5,"net"))]:
                    for e in sub.itertuples():tails.append(dict(**key,tail=pos,ticker=e.ticker,side=e.side,entry=e.entry_date,exit=e.exit_date,net=e.net))
                aa=ag[ag.date.between(begin,end)];ready=aa[aa.accepted]
                for sign,sg in aa.groupby("side"):
                    sz.append(dict(**key,side=sign,N=len(sg),mean_q=sg.q.mean(),median_q=sg.q.median(),q_lower=(sg.q==.5).sum(),q_upper=(sg.q==1.5).sum(),q_observed=sg.q.notna().sum(),submitted=sg.accepted.sum(),mean_tentative_USD=sg.target_USD.mean(),fraction_reduced_among_submitted=(abs((sg[sg.accepted].prior_shares+sg[sg.accepted].submitted_delta)*sg[sg.accepted].mark)+sg[sg.accepted].mark<sg[sg.accepted].target_USD).mean()))
                cx=a.merge(context,on="date");cx=cx[(cx.valid_peers>=10)&cx.mean_log_move.notna()]
                bench.append(dict(**key,N=len(cx),panel_mean_daily_log=cx.mean_log_move.mean(),account_mean_daily_return=cx.daily_ret.mean(),daily_correlation=cx.daily_ret.corr(cx.mean_log_move) if cx.daily_ret.std()>0 else np.nan,source="mean observed split-adjusted close log move, >=10 names; contextual only"))
    nav=pd.concat(daily);tab(T/"NAV_DAILY.parquet",nav)
    for name,rows in [("MONTHLY_QUARTERLY_ANNUAL_RETURNS",annual),("DRAWDOWN_EPISODES",ddrows),("LONG_SHORT_SIDE_ATTRIBUTION",side),("LONG_SHORT_TRADE_STATS",trades),("CLOSED_EPISODE_STATS",dist),("HOLD_DURATION_STATS",holding),("TOP_BOTTOM_TRADES",tails),("BENCHMARK_CONTEXT",bench),("POSITION_SIZING_Q_AND_CAPS",sz)]:
        tab(T/(name+".csv"),pd.DataFrame(rows))
    tab(T/"NAV_MONTH_END.csv",pd.DataFrame(annual).query("frequency=='month'"))
    tab(T/"DRAWDOWN_SERIES.csv",nav[["account_id","design","date","nav","highwater","drawdown"]])
    tab(T/"FUNDED_ACCOUNT_PERIOD_SCORECARD.csv",card)
    for name,cols in [("ACCOUNT_RISK_STATS","Sharpe annualized_Sortino annualized_volatility max_drawdown daily_ES95_loss VaR95_loss worst_drawdown_from_account_high trough_date longest_underwater_sessions best_day worst_day"),("FEES_AND_BORROW","price_pnl action_pnl commission spread impact borrow total_cost net_USD drag_bps_turnover"),("TURNOVER_AND_EXPOSURE","turnover mean_RTH_gross mean_RTH_net mean_RTH_long mean_RTH_short gross_dollar_years peak_gross peak_long peak_short peak_name peak_sector orders entries invested_days gross_cap_breach_days name_cap_breach_days")]:
        tab(T/(name+".csv"),card[["account_id","design","period",*cols.split()]])
    cov=pd.read_csv(SRC/"FEATURE_AND_ENTRY_COVERAGE.csv");cov=cov[cov.account_id.isin(IDS)].copy();cov.design=cov.design.replace("VARIANT","DEVELOPMENT")
    cov["first_missing"]=cov[["first_MISSING_GENUINE_M","confirmation_unavailable_first_reject","first_MISSING_Q_OR_FRESH_PRICE","first_MISSING_ATR"]].sum(axis=1);cov["missing_fraction"]=cov.first_missing/cov.attempts.replace(0,np.nan)
    tab(T/"ENTRY_EXIT_COVERAGE.csv",cov);tab(T/"DATA_QUALITY_AND_FALLBACK_USAGE.csv",cov[[k for k in cov if not k.startswith("first_")]])
    stocks=[];inventory=[]
    for d in DESIGNS:
        prefix="VARIANT" if d=="DEVELOPMENT" else d
        for kind,out in [("stock",stocks),("inventory",inventory)]:
            for path in sorted(SRC.glob(prefix+"_20??_"+kind+".parquet")):
                f=pd.read_parquet(path)
                if f.empty:continue
                f=f[f.account_id.isin(IDS)].copy();f["design"]=d;f["sector"]=f.ticker.map(SECTOR);out.append(f)
    st=pd.concat(stocks);con=[]
    for (d,p),g in st.groupby(["design","account_id"]):
        for per in periods(d):
            a=g if per in ("DEV","LATER","Q1_FRESH") else g[g.year==int("2026" if per=="Q1_CARRIED" else per)]
            for dim in ("ticker","sector"):
                v=a.groupby(dim).net.sum()
                for s,n in v.items():con.append(dict(account_id=p,design=d,period=per,dimension=dim,name=s,net=n,positive_share=ratio(max(0,n),v.clip(lower=0).sum()),absolute_share=ratio(abs(n),v.abs().sum())))
    tab(T/"STOCK_SECTOR_CONTRIBUTION.csv",pd.DataFrame(con));tab(T/"OPEN_POSITIONS_AND_CENSORING.csv",pd.concat(inventory))
    forecast=pd.read_csv(OLD/"tables/LSTM_FORECAST_METRICS_BY_PERIOD.csv");panel=pd.read_parquet(OLD/"data/LSTM_VALID_ORIGINS.parquet")
    valid=panel[panel.label_status.eq("MATCHED")].copy()
    for i,r in forecast.iterrows():
        year=str(r.period)
        mask=(valid.year<=2024 if year=="Development" else valid.year>=2025 if year=="Later pooled" else valid.year.between(2023,2024) if year=="Zoom" else valid.year==int(year))
        a=valid[mask];assert len(a)==r.n and np.isclose(np.mean((a.magnitude-a.A)**2),r.MSE)
        forecast.loc[i,"M_domain_MAE"]=(np.log1p(a.A/a.Mscale)-a.Mhat).abs().mean()
    tab(T/"FORECAST_MAGNITUDE_SKILL.csv",forecast)
    frames=[]
    for k in ("LSTM_MATCHED_MAGNITUDE_BASELINES","LSTM_CALIBRATION_BINS","LSTM_Q_CLIPPING_AND_SIZING"):
        a=pd.read_csv(OLD/"tables"/(k+".csv"));a["analysis"]=k;frames.append(a)
    tab(T/"FORECAST_CALIBRATION_AND_BASELINES.csv",pd.concat(frames,ignore_index=True))
    tab(T/"PERIOD_COMPARISON_MATRIX.csv",card)
    dump(OUT/"G1.json",dict(scores=len(card),daily_rows=len(nav),episodes=len(ep),closed=len(closed),forecast_rows=len(valid),days_by_design=nav.groupby("design").size().to_dict()))
if __name__=="__main__":run()
