"""Axis-specific denominators, conditional economics and frontier-aware event cohorts."""
from itertools import product
import numpy as np
import pandas as pd
from inputs import A, FIRST, IDS, KEY, L, LAST, PERIODS, S, SIDES, X, csv, dump
from states import AXES, PRIMARY

def div(a,b): return a/b if b else np.nan

def held(g,side):
    p=side+"_"
    net=g[p+"net"]
    days=len(g)
    active=g[g[p+"active"]]
    invested=len(active)
    exposure=g[p+"BOD_USD"].sum()
    loss=net[net<0]
    amounts={k:g[p+k].sum() for k in ["commission","spread","impact","borrow","turnover_USD","fill_count"]}
    return dict(N_state_days=days,N_active_days=invested,dollar_exposure_days=exposure,gross_dollar_years=exposure/252,
                EOD_dollar_days=g[p+"EOD_USD"].sum(),mean_BOD_side_USD=div(exposure,days),mean_EOD_side_USD=g[p+"EOD_USD"].mean(),
                gross_price_USD=g[p+"price_delta"].sum() if days else np.nan,signed_actions_USD=g[p+"actions_delta"].sum() if days else np.nan,
                total_cost_USD=g[p+"cost_delta"].sum() if days else np.nan,net_USD=net.sum() if days else np.nan,
                net_per_exposure_year=252*net.sum()/exposure if exposure>=20000 else np.nan,
                normalization_status="DEFINED" if exposure>=20000 else "UNDEFINED_LOW_EXPOSURE",
                funded_mean_daily_return=g.funded_daily_return.mean(),funded_median_daily_return=g.funded_daily_return.median(),
                funded_q05_daily_return=g.funded_daily_return.quantile(.05),funded_q95_daily_return=g.funded_daily_return.quantile(.95),
                min_actual_account_drawdown=g.funded_drawdown.min(),positive_active_day_fraction=(active[p+"net"]>0).mean(),
                gross_losing_days_USD=loss.sum(),worst_3_loss_days_share=div(loss.nsmallest(3).sum(),loss.sum()),
                worst_day=g.loc[net.idxmin(),"date"] if invested else None,worst_day_net=net.min() if invested else np.nan,
                held_day_mean_proxy_log_return=active.expost_proxy_log_return.mean(),
                signed_market_alignment_fraction=((1 if side=="LONG" else -1)*active.expost_proxy_log_return>0).mean(),
                held_support="SUPPORTED_DESCRIPTIVE" if invested>=20 and exposure>=20000 else "LOW_SUPPORT_EXPLORATORY" if invested else "NO EVIDENCE",**amounts)

def cohort(g,end,opportunities,all_entries,dates):
    closed=g[g.closed & g.exit_date.le(end)]
    n=len(closed)
    v=closed.net
    winners=v[v>1e-8]; losers=v[v< -1e-8]
    logs=closed.signed_price_log
    limited=logs[logs.between(logs.quantile(.05),logs.quantile(.95))] if n>=20 else logs.iloc[:0]
    eligible=(n>=20 and closed.selection_date.nunique()>=20 and closed.ticker.nunique()>=3)
    eligible_stop=closed[closed.reason=="STOP"]
    return dict(N_entries=len(g),N_closed=n,N_open_or_truncated=len(g)-n,N_distinct_entry_dates=g.selection_date.nunique(),N_distinct_stocks=g.ticker.nunique(),
                N_resolved_entry_dates=closed.selection_date.nunique(),N_resolved_stocks=closed.ticker.nunique(),
                entries_per_state_day=div(len(g),opportunities),entry_share=div(len(g),all_entries),censored_fraction=div(len(g)-n,len(g)),
                closed_gross_price_USD=closed.price.sum() if n else np.nan,closed_actions_USD=closed.actions.sum() if n else np.nan,
                closed_net_USD=v.sum() if n else np.nan,closed_commission=closed.commission.sum() if n else np.nan,
                closed_spread=closed.spread.sum() if n else np.nan,closed_impact=closed.impact.sum() if n else np.nan,closed_borrow=closed.borrow.sum() if n else np.nan,
                win_rate=div(len(winners),n),N_winners=len(winners),N_losers=len(losers),mean_winner=winners.mean(),median_winner=winners.median(),
                mean_loser=losers.mean(),median_loser=losers.median(),win_loss_payoff=div(winners.mean(),-losers.mean()) if len(winners) and len(losers) else np.nan,
                profit_factor=div(winners.sum(),-losers.sum()) if len(winners) and len(losers) else np.nan,expectancy_USD=v.mean(),
                mean_signed_price_log=logs.mean(),median_signed_price_log=logs.median(),trimmed_mean_signed_price_log=limited.mean(),N_trimmed=len(limited),
                median_hold_sessions=closed.hold_sessions.median(),hold_p10=closed.hold_sessions.quantile(.1),hold_p90=closed.hold_sessions.quantile(.9),
                STOP_fraction=div(len(eligible_stop),n),other_exit_fraction=div(n-len(eligible_stop),n),
                episode_support="SUPPORTED_DESCRIPTIVE" if eligible else "LOW_SUPPORT_EXPLORATORY" if len(g) else "NO EVIDENCE",
                view="ENTRY_STATE_COHORT")

def grouped_table(df,keys):
    return {k:g for k,g in df.groupby(keys,sort=False)}

def run():
    daily=pd.read_parquet(A/"ACCOUNT_DAILY_PNL_JOINED_TO_STATES.parquet")
    events=pd.read_parquet(A/"ENTRY_EPISODES_WITH_ENTRY_STATES.parquet")
    paths=pd.read_parquet(A/"PHYSICAL_EPISODE_SESSION_PATHS.parquet")
    states=pd.read_csv(S/"MARKET_STATES_ASOF_DAILY.csv")
    idx=list(states.date)
    opp=[]; sides=[]; cohorts=[]; bridges=[]; crosses=[]; stock=[]; stops=[]; forward=[]; trans=[]; sens=[]
    for period,(design,start,end) in PERIODS.items():
        day=daily[daily.design.eq(design)&daily.date.between(start,end)]
        ep=events[events.design.eq(design)&events.selection_date.between(start,end)]
        path=paths[paths.design.eq(design)&paths.date.between(start,end)]
        dates=states[states.date.between(start,end)]
        for axis,cats in AXES.items():
            cats=[*cats,*sorted(set(states[axis])-set(cats)),*(["UNKNOWN_BREADTH"] if axis=="breadth" else ["UNKNOWN_SOURCE"])]
            cats=list(dict.fromkeys(cats))
            egroup=grouped_table(ep,["account_id","side",axis])
            pgroup=grouped_table(path,["account_id","side",axis])
            dgroup=grouped_table(day,["account_id",axis])
            counts=dates[axis].value_counts()
            for cat in cats:
                opp.append(dict(period=period,axis=axis,state=cat,N_state_days=counts.get(cat,0),N_calendar_days=len(dates)))
            for policy in IDS:
                for cat in cats:
                    g=dgroup.get((policy,cat),day.iloc[:0])
                    key=dict(period=period,account_id=policy,axis=axis,state=cat)
                    bridges.append(dict(**key,N_state_days=len(g),long_USD=g.LONG_net.sum(),short_USD=g.SHORT_net.sum(),
                        residual_USD=g.unassigned_cash_roundoff.sum(),nav_delta_USD=g.daily_nav_delta.sum(),
                        axis_full_account_delta_USD=day.loc[day.account_id==policy,"daily_nav_delta"].sum()))
                    for side in SIDES:
                        k=(policy,side,cat)
                        e=egroup.get(k,ep.iloc[:0])
                        pp=pgroup.get(k,path.iloc[:0])
                        detail=held(g,side)
                        fullhold=pp[pp.signed_full_hold_log.notna()]
                        detail.update(N_complete_stock_holds=len(fullhold),mean_entry_beta60_full_holds=fullhold.entry_beta60.mean(),
                            mean_signed_log_full_holds=fullhold.signed_full_hold_log.mean(),mean_signed_beta_adjusted_full_hold_log=fullhold.signed_beta_adjusted_full_hold_log.mean())
                        sides.append(dict(**key,side=side,**detail))
                        stats=cohort(e,end,len(g),int(((ep.account_id==policy)&(ep.side==side)).sum()),idx)
                        cohorts.append(dict(**key,side=side,**stats))
                        if not len(e) and not len(pp): continue
                        cl=e[e.closed & e.exit_date.le(end)]
                        def mature(h,at):
                            return at.map(dict(zip(idx,idx[h:]+[None]*h))).le(end).fillna(False)
                        for h in (1,5,10,20):
                            for kind,at in ([("entry","entry_date")] if h==1 else [("entry","entry_date"),("exit","exit_date")]):
                                v=e[f"{kind}_h{h}"].where(mature(h,e[at])).dropna()
                                forward.append(dict(**key,side=side,diagnostic=kind+"_plus",h=h,N_entries=len(e),N_mature=len(v),N_missing_or_censored=len(e)-len(v),
                                    mean_signed_log=v.mean(),median_signed_log=v.median(),wrong_sign_fraction=(v<=0).mean(),positive_fraction=(v>0).mean()))
                        st=cl[cl.reason.eq("STOP")]
                        prem=st[st.signed_price_log.lt(0)&st.hold_sessions.lt(10)&st.entry_h10.notna()&mature(10,st.entry_date)]
                        prot=st[st.exit_h10.notna()&mature(10,st.exit_date)]
                        observed=e if end==LAST else cl
                        stops.append(dict(**key,side=side,N_entries=len(e),N_closed=len(cl),N_open_or_truncated=len(e)-len(cl),N_stop=len(st),
                            exit_reason_counts="|".join(f"{a}={b}" for a,b in cl.reason.value_counts().items()),N_other=len(cl)-len(st),
                            possible_premature_n=int(prem.possible_premature.sum()),possible_premature_den=len(prem),possible_protective_n=int(prot.possible_protective.sum()),possible_protective_den=len(prot),
                            mean_observed_MAE=observed.mae.mean(),mean_observed_MFE=observed.mfe.mean(),N_excursion=observed.mae.count()))
                        for ticker,sg in pp.groupby("ticker"):
                            stock.append(dict(**key,side=side,ticker=ticker,view="HELD_STATE",N_episode_days=len(sg),N_episodes=sg.entry_minute.nunique(),
                                gross_price_USD=sg.gross_price_USD.sum(),turnover_USD=sg.turnover_USD.sum(),commission=sg.commission.sum(),spread=sg.spread.sum(),impact=sg.impact.sum(),
                                closed_net_USD=np.nan))
                        for ticker,sg in cl.groupby("ticker"):
                            stock.append(dict(**key,side=side,ticker=ticker,view="ENTRY_STATE_COHORT",N_episodes=len(sg),gross_price_USD=sg.price.sum(),
                                turnover_USD=sg.turnover.sum(),commission=sg.commission.sum(),spread=sg.spread.sum(),impact=sg.impact.sum(),borrow=sg.borrow.sum(),actions=sg.actions.sum(),closed_net_USD=sg.net.sum()))
            if axis not in PRIMARY: continue
            # Calendar transitions include the previous session when available in study.
            previous=states[axis].shift().reindex(dates.index)
            for a,b,ct in pd.DataFrame({"prior":previous,"now":dates[axis]}).value_counts().reset_index().itertuples(index=False,name=None):
                trans.append(dict(period=period,axis=axis,view="ADJACENT_CALENDAR_SESSIONS",entry_or_prior=a,held_state=b,N_dates=ct))
            for (p,side,a,b),sg in path.groupby(["account_id","side","entry_"+axis,axis]):
                episode=sg.groupby(["ticker","entry_minute"]).gross_price_USD.sum()
                trans.append(dict(period=period,axis=axis,view="ENTRY_TO_HELD_STATE",account_id=p,side=side,entry_or_prior=a,held_state=b,
                    N_dates=sg.date.nunique(),N_episode_sessions=len(sg),N_episodes=len(episode),N_episodes_negative_gross_in_held_state=int((episode<0).sum()),
                    N_episodes_with_a_losing_mark=len(sg[sg.gross_price_USD.lt(0)][["entry_minute","ticker"]].drop_duplicates()),gross_price_USD=episode.sum()))
        for policy in IDS:
            g=day[day.account_id==policy]
            for side in SIDES:
                active=g[g[side+"_active"]]
                for feature in ["Z20","ER20","Vratio","rho1"]:
                    valid=active[[feature,side+"_net"]].dropna()
                    corr=valid.rank().corr().iloc[0,1] if len(valid)>1 and valid.nunique().min()>1 else np.nan
                    sens.append(dict(period=period,account_id=policy,side=side,feature=feature,N_active_days=len(active),N_paired=len(valid),
                                mean_feature=valid[feature].mean(),mean_daily_net=valid[side+"_net"].mean(),spearman_active_daily_net=corr))
                for axis in ["volatility","persistence"]:
                    for a,b in product(AXES["direction"],AXES[axis]):
                        sub=g[g.direction.eq(a)&g[axis].eq(b)]
                        ce=ep[ep.account_id.eq(policy)&ep.side.eq(side)&ep.direction.eq(a)&ep[axis].eq(b)]
                        crosses.append(dict(period=period,account_id=policy,side=side,axis2=axis,direction=a,state2=b,**held(sub,side),
                            **cohort(ce,end,len(sub),int(((ep.account_id==policy)&(ep.side==side)).sum()),idx)))
    joint=pd.DataFrame(sides).merge(pd.DataFrame(cohorts),on=["period","account_id","side","axis","state"],validate="one_to_one")
    joint["missing_state_days"]=np.where(joint.state.str.startswith("UNKNOWN"),joint.N_state_days,0)
    joint["N_missing_episode_net"]=joint.N_open_or_truncated
    result={"DAILY_SIDE_STATE_ATTRIBUTION":pd.DataFrame(sides),"ENTRY_STATE_EPISODE_SCORECARD":pd.DataFrame(cohorts),
            "ACCOUNT_TOTAL_STATE_BRIDGES":pd.DataFrame(bridges),"LONG_SHORT_BY_STATE_COMPARISON":joint,"STATE_CROSS_TABS":pd.DataFrame(crosses),
            "STOCK_AND_COST_CONCENTRATION_BY_STATE":pd.DataFrame(stock),"STATE_DEPENDENT_STOP_AND_EXIT":pd.DataFrame(stops),
            "ENTRY_STATE_FORWARD_STUDIES":pd.DataFrame(forward),"LOW_SUPPORT_AND_UNOBSERVABLE_CELLS":joint[(joint.held_support!="SUPPORTED_DESCRIPTIVE")|(joint.episode_support!="SUPPORTED_DESCRIPTIVE")]}
    for name,frame in result.items(): csv(A/(name+".csv"),frame)
    for name,rows in [("MARKET_STATE_OPPORTUNITY_DAYS",opp),("MARKET_STATE_TRANSITIONS",trans),("CONTINUOUS_FEATURE_CONDITIONALS",sens)]: csv(S/(name+".csv"),pd.DataFrame(rows))
    dump(X/"provenance/G4.json",dict(rows={k:len(v) for k,v in result.items()},calendars={p:len(states[states.date.between(a,b)]) for p,(_,a,b) in PERIODS.items()}))

