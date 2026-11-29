"""Reconcile real account records and compute calendar-matched sizing contrasts."""
from decimal import Decimal as D
from authority import *
from runs.hf20_r3_full_reselection_36_120_five_later_v1_0.accounting import finance,MONEY
from runs.hf20_final_p2_frozen_five_v1_0.report import frame_stats
from runs.hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0.code.standard import stats,SECTOR
DAYS={"CONTINUOUS":("LATER","2025","Q1_CARRIED"),"FRESH":("Q1_FRESH",)}
def reference(kind: str,design: str) -> pd.DataFrame:
    if kind=="daily":g=pd.read_parquet(SRC/"REPLAY_DAILY_NAV.parquet",filters=[("design","==",design)])
    elif kind=="counts":g=pd.read_csv(SRC/"REPLAY_SIGNAL_AND_SIDE_COUNTS.csv").query("design==@design").copy()
    elif kind=="coverage":g=pd.read_csv(SRC/"FEATURE_AND_ENTRY_COVERAGE.csv").query("design==@design").copy()
    elif kind=="stock":
        g=pd.concat([pd.read_parquet(p) for p in sorted(SRC.glob(design+"_20??_stock.parquet"))]);g["sector"]=g.ticker.map(SECTOR)
    else:g=pd.read_parquet(T/"event_evidence"/f"{design}_{kind}.parquet")
    g=g[g.account_id.isin(IDS)].copy();g["policy"]=g.account_id;g["sizing"]="S2C_RISK";g["design"]=design
    g["book_id"]=g.policy+"_S2C_RISK__"+design
    return g
def load(kind: str) -> pd.DataFrame:
    pieces: list[pd.DataFrame]=[]
    for d in DAYS:
        pieces.append(reference(kind,d))
        for arm in ARMS:pieces.append(pd.read_parquet(E/f"{arm}_{d}_{kind}.parquet"))
    return pd.concat(pieces,ignore_index=True)
def window(g,period,column):
    if period in ("2025","Q1_CARRIED"):return g[g[column].astype(str).str[:4]==("2025" if period=="2025" else "2026")]
    return g
def rate(n,d):
    return n/d if d and np.isfinite(d) else np.nan
def counter(frame,name):return int(frame[name].sum()) if name in frame else 0
def run():
    assert (E/"G1.json").exists()
    daily=load("daily");episodes=load("episodes");fills=load("fills");props=load("proposals");counts=load("counts");stock=load("stock");coverage=load("coverage")
    risk=pd.read_parquet(E/"risk_tape.parquet")
    for k in MONEY:daily[k]=daily[k].map(D)
    original=pd.read_csv(T/"FUNDED_ACCOUNT_PERIOD_SCORECARD.csv")
    reference_days=pd.read_parquet(T/"NAV_DAILY.parquet").query('design!="DEVELOPMENT"').set_index(["design","account_id","date"]).sort_index()
    check=daily[daily.sizing=="S2C_RISK"].set_index(["design","account_id","date"]).sort_index()
    assert check.index.equals(reference_days.index)
    for k in MONEY:assert check[k].equals(reference_days[k].map(D))
    assert not daily.duplicated(["book_id","date"]).any() and daily.book_id.nunique()==40
    assert (fills.volume_available<=fills.attempt_decision).all() and (fills.attempt_decision<fills.minute).all()
    assert (fills.shares.abs()<=fills.volume_cap).all()
    for _,order in fills.groupby(["book_id","order"]):
        shares=int(order.shares.abs().sum())
        fee=max(D(1),D(".005")*shares).quantize(D(".01"))
        assert abs(order.commission.sum()-float(fee))<1e-7
    concession=fills.shares.abs()*(fills.external-fills.raw).abs()/2
    np.testing.assert_allclose(fills.spread,concession,atol=1e-8)
    np.testing.assert_allclose(fills.impact,concession,atol=1e-8)
    navs=[];scores=[];sides=[];trades=[];sizes=[];months=[];residual=D(0);max_episode=0.;book_qa=[]
    for (book,design,policy,arm),g in daily.groupby(["book_id","design","policy","sizing"],sort=True):
        ep=episodes[episodes.book_id==book];ff=fills[fills.book_id==book];pr=props[props.book_id==book];ct=counts[counts.book_id==book];stocks=stock[stock.book_id==book]
        g=g.sort_values("date").copy()
        assert len(g)==(311 if design=="CONTINUOUS" else 61)
        physical_residual=finance(g);residual=max(residual,physical_residual)
        v=g.nav.astype(float);prior=v.shift().fillna(100000);g["daily_ret"]=v/prior-1;g["daily_net_USD"]=v-prior;g["drawdown"]=v/v.cummax().clip(lower=100000)-1
        navs.append(g)
        key=dict(book_id=book,design=design,policy=policy,sizing=arm)
        for freq,buckets in (("month",g.date.str[:7]),("quarter",pd.to_datetime(g.date).dt.to_period("Q").astype(str)),("year",g.date.str[:4])):
            for label,part in g.groupby(buckets):
                base=float(part.nav.iloc[0])-part.daily_net_USD.iloc[0];end=float(part.nav.iloc[-1])
                months.append(dict(**key,frequency=freq,bucket=label,sessions=len(part),start=part.date.iloc[0],end=part.date.iloc[-1],start_NAV=base,end_NAV=end,net_USD=end-base,net_return=end/base-1))
        episode_residual=abs(ep.net.sum()-(v.iloc[-1]-100000))
        max_episode=max(max_episode,episode_residual)
        book_qa.append(dict(**key,sessions=len(g),start_date=g.date.iloc[0],end_date=g.date.iloc[-1],initial_NAV=100000,end_NAV=v.iloc[-1],finance_residual_USD=str(physical_residual),lifetime_episode_residual_USD=episode_residual,episodes=len(ep),closed=int(ep.closed.sum()),open_right_censored=int((~ep.closed).sum()),paid_orders=ff.order.nunique(),fill_portions=len(ff)))
        for period in DAYS[str(design)]:
            a=window(g,period,"date");start=a.date.iloc[0];end=a.date.iloc[-1];n=len(a)
            before=g[g.date<start];initial=before.iloc[-1].to_dict() if len(before) else {}
            base=frame_stats(a,initial,key,period);r=a.daily_ret;net=float(base["net_USD"]);total=sum(float(base[k]) for k in ("spread","impact","commission","borrow","funding"))
            opened=window(ep,period,"entry_date");closed=window(ep[ep.closed],period,"exit_date")
            held=ep[(ep.entry_date<=end)&(ep.exit_date.fillna("9999")>end)]
            in_period=ep[(ep.entry_date<=end)&(ep.exit_date.fillna("9999")>=start)]
            trades_f=window(ff,period,"date");proposals=window(pr,period,"date");cc=window(ct,period,"year")
            notional=trades_f.shares.abs()*trades_f.raw;turn=notional.sum()
            m=a.groupby(a.date.str[:7]).daily_net_USD.sum()
            cost=total;avg_nav=a.nav.astype(float).mean();cagr=(float(base["end_NAV"])/float(base["start_NAV"]))**(252/n)-1
            s=dict(**base,cagr=cagr,calmar=rate(cagr,base["max_drawdown"]),downside_vol=np.sqrt(np.mean(np.minimum(r,0)**2)*252),ES95_N=int(np.ceil(.05*n)),positive_months=(m>1e-8).sum(),negative_months=(m< -1e-8).sum(),worst_day=a.date.iloc[int(r.argmin())],worst_day_return=r.min(),total_cost=cost,turnover=turn,turnover_fraction=turn/avg_nav,annualized_turnover=turn/avg_nav*252/n,cost_bps_turnover=rate(cost*1e4,turn),peak_gross=a.peak_gross.max(),peak_abs_net=a.peak_abs_net.max(),peak_long=a.peak_long.max(),peak_short=a.peak_short.max(),distinct_held_stocks=in_period.ticker.nunique(),openings=len(opened),closures=len(closed),open_at_end=len(held),physical_fill_portions=len(trades_f),funded_orders=counter(cc,"ORDERS"),breaker_events=counter(cc,"EOD_BREAKER"),forced_fill_portions=trades_f.kind.isin(["HARD_RISK","BREAKER"]).sum(),long_openings=(opened.side=="LONG").sum(),short_openings=(opened.side=="SHORT").sum(),annual_net_over_vol=rate(cagr,base["annualized_volatility"]),source_hold_candidate=0,source_hold_held_review=0)
            # Support holes are computed using the shared ex-ante tape rather than a P&L filter.
            tape=window(risk[risk.date.between(start,end)],period,"date")
            s["source_control_holes"]=int((tape.COMMON_S2C_ADMISSIBLE & tape.CONTROL_NOT_READY).sum()) if arm in ARMS[1:] else 0
            assert s["source_control_holes"]==0,"Explicitly enumerate account-specific source holds before publishing"
            assert s["openings"]==counter(cc,"NEW_EPISODES") and s["physical_fill_portions"]==counter(cc,"FILL_PORTIONS")
            assert abs(stocks[stocks.year.astype(str).between(start[:4],end[:4])].net.sum()-net)<1e-6
            if arm=="S2C_RISK":
                archived=original[(original.account_id==policy)&(original.period==period)].iloc[0]
                for k,source_col in [("net_USD","net_USD"),("annualized_Sharpe","Sharpe"),("max_drawdown","max_drawdown"),("turnover","turnover"),("total_cost","total_cost"),("openings","entries")]:
                    np.testing.assert_allclose(float(s[k]) if s[k] is not None else np.nan,archived[source_col],atol=1e-7,equal_nan=True)
            scores.append(s);keys=dict(**key,period=period)
            for side in ["LONG","SHORT"]:
                rows=closed[closed.side==side];op=opened[opened.side==side];sidefills=trades_f[trades_f.side==side];details=stats(rows)
                amount=float(base[side+"_price"])+float(base[side+"_actions"])-float(base[side+"_cost"])
                fees={k:float(sidefills[k].sum()) for k in ("commission","impact","spread")};fees["borrow"]=float(base["borrow"]) if side=="SHORT" else 0.
                assert abs(sum(fees.values())-float(base[side+"_cost"]))<1e-6
                sides.append(dict(**keys,side=side,price=float(base[side+"_price"]),actions=float(base[side+"_actions"]),**fees,cost=float(base[side+"_cost"]),net=amount,mean_RTH=base["mean_RTH_"+side.lower()],EOD_exposure_dollar_years=a[side.lower()+"_value"].astype(float).sum()/252,opened=len(op),closed=len(rows),open_at_end=(held.side==side).sum()))
                trades.append(dict(**keys,side=side,opened=len(op),right_censored_at_boundary=(held.side==side).sum(),median_hold_sessions=rows.hold_sessions.median(),p10_closed_net_USD=rows.net.quantile(.1),p90_closed_net_USD=rows.net.quantile(.9),median_net_over_initial_fill_notional=(rows.net/rows.entry_notional).median(),**details))
            accepted=proposals[proposals.accepted];q=proposals.q.dropna();allq=tape[str(arm)].dropna()
            flat=int((proposals.prior_shares==0).sum())
            reasons=["RESIZE_BAND","TICKET_LT2000","CAPITAL_OR_HARD_CAP_AT_SUBMISSION","ROUNDTRIP_COST_35BP","FILL_CAPITAL_OR_CAP_REDUCTION","MISSING_Q_OR_FRESH_PRICE"]
            z=dict(**keys,source_ready=len(allq),source_q_mean=allq.mean(),source_q_median=allq.median(),source_q_lower=(allq==.5).mean(),source_q_upper=(allq==1.5).mean(),proposals=len(proposals),flat_attempts=flat,q_observed=len(q),mean_q=q.mean(),median_q=q.median(),fraction_q_lower=rate((q==.5).sum(),len(q)),fraction_q_upper=rate((q==1.5).sum(),len(q)),submitted=len(accepted),intended_USD_mean=proposals.target_USD.mean(),mean_submitted_target_USD=accepted.target_USD.mean(),mean_submitted_delta_USD=(accepted.submitted_delta.abs()*accepted.mark).mean(),mean_executed_initial_order_USD=opened.entry_notional.mean(),mean_physical_fill_notional=notional.mean(),mean_EOD_held_gross_USD=(a.long_value.astype(float)+a.short_value.astype(float)).mean(),mean_EOD_gross_USD_per_occupied_stock_day=rate((a.long_value.astype(float)+a.short_value.astype(float)).sum(),sum(((ep.entry_date<=dt)&(ep.exit_date.fillna("9999")>dt)).sum() for dt in a.date)),max_name_to_submission_limit=a.peak_name.max()/.1,max_sector_to_submission_limit=a.peak_sector.max()/.3,mean_participation_cap_used=(trades_f.shares.abs()/trades_f.volume_cap).mean(),delayed_first_fills=counter(cc,"LATE_FIRST_FILL"),**{k:counter(cc,k) for k in reasons})
            for k in reasons[:4]:z[k+"_per_proposal"]=rate(z[k],len(proposals))
            sizes.append({**z,**{k:s[k] for k in ("turnover","annualized_turnover","mean_RTH_gross","mean_RTH_long","mean_RTH_short","mean_RTH_net","peak_gross","peak_abs_net","physical_fill_portions","openings","closures","cost_bps_turnover")}})
    assert max_episode<1e-6
    nav=pd.concat(navs);cards=pd.DataFrame(scores);side_table=pd.DataFrame(sides);size=pd.DataFrame(sizes)
    for k in MONEY:nav[k]=nav[k].astype(str)
    tab(X/"DAILY_NAV_ALL_ARMS.parquet",nav);tab(X/"ACCOUNT_PERIOD_SCORECARD.csv",cards);tab(X/"LONG_SHORT_COST_ATTRIBUTION.csv",side_table);tab(X/"SIZING_EXPOSURE_TURNOVER.csv",size);tab(X/"TRADE_EPISODE_DISTRIBUTIONS.csv",pd.DataFrame(trades));tab(X/"ANNUAL_QUARTER_MONTHLY_RESULTS.csv",pd.DataFrame(months))
    tab(E/"marked_episode_records.parquet",episodes)
    coverage.to_csv(E/"FUNDED_FIRST_REJECTION_COUNTS.csv",index=False)
    tab(E/"BOOK_RECONCILIATION.csv",pd.DataFrame(book_qa))
    tab(E/"STOCK_SECTOR_YEAR_ATTRIBUTION.csv",stock)
    tab(E/"SECTOR_ATTRIBUTION.csv",stock.groupby(["policy","sizing","design","year","sector"],as_index=False).net.sum())
    reasons=sorted(k for k in coverage.columns if k.startswith("first_") and not k.endswith("_per_attempt") and k!="first_missing")
    eligible=coverage[["book_id","policy","sizing","design","year","side","attempts","opened",*reasons]].copy()
    eligible[["attempts","opened",*reasons]]=eligible[["attempts","opened",*reasons]].fillna(0)
    np.testing.assert_array_equal(eligible[reasons].sum(axis=1),eligible.attempts)
    for k in reasons:eligible[k+"_per_flat_attempt"]=eligible[k]/eligible.attempts.replace(0,np.nan)
    tab(E/"FLAT_ATTEMPTS_AND_FIRST_REJECTION_RATES.csv",eligible)
    pairs=[];matched=[]
    for (p,per),a in cards.groupby(["policy","period"]):
        v=a.set_index("sizing");o=v.loc["S2C_RISK"]
        for arm in ARMS:
            b=v.loc[arm];a1=window(nav[nav.book_id==o.book_id],per,"date").set_index("date");a2=window(nav[nav.book_id==b.book_id],per,"date").set_index("date")
            assert a1.index.equals(a2.index)
            dif=a1.daily_ret-a2.daily_ret;n=len(dif);y=dif.to_numpy(float);yc=y-y.mean()
            lrv=np.dot(yc,yc)/n+sum(2*(1-k/10)*np.dot(yc[k:],yc[:-k])/n for k in range(1,10));se=np.sqrt(max(0,lrv)/n)
            matched.append(pd.DataFrame(dict(policy=p,period=per,control=arm,date=a1.index,S2C_return=a1.daily_ret.to_numpy(),control_return=a2.daily_ret.to_numpy(),paired_difference=y)))
            co=dict(policy=p,period=per,control=arm,N=n,mean_paired_daily=y.mean(),HAC9_se=se,descriptive_low95=y.mean()-1.96*se,descriptive_high95=y.mean()+1.96*se,S2C_book=o.book_id,control_book=b.book_id)
            for k in ("net_USD","net_return","cagr","annualized_Sharpe","annualized_Sortino","annualized_volatility","max_drawdown","daily_ES95_loss","mean_RTH_gross","mean_RTH_long","mean_RTH_short","turnover","total_cost","cost_bps_turnover","short_net","long_net","return_per_gross_dollar_year","openings","open_at_end","source_control_holes","source_hold_candidate","source_hold_held_review"):
                left=o[k];right=b[k];co["delta_"+k]=float(left)-float(right) if pd.notna(left) and pd.notna(right) else np.nan
            pairs.append(co)
    tab(X/"BASELINE_VS_S2C_PAIRED_DELTAS.csv",pd.DataFrame(pairs));tab(E/"PAIRED_CALENDAR_RETURNS.parquet",pd.concat(matched))
    anchors=cards.pivot_table(index=["policy","sizing"],columns="period",values="net_USD",aggfunc="first").astype(float)
    np.testing.assert_allclose(anchors.LATER,anchors["2025"]+anchors.Q1_CARRIED,atol=1e-7)
    assert len(cards)==80 and len(nav)==7440 and len(pairs)==60
    dump(E/"G2.json",dict(unique_books=40,scorecards=80,paired_contrasts=60,account_days=len(nav),max_decimal_residual=str(residual),max_episode_net_residual=max_episode,saved_money_rows=len(check),physical_fill_portions=len(fills),actual_order_commissions_checked=fills.groupby(["book_id","order"]).ngroups,closed_episodes=int(episodes.closed.sum()),source_ready=read(E/"risk_qa.json")))
if __name__=="__main__":run()
