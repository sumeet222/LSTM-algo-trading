"""Join original funded account-days and physical episodes to the locked states."""
import numpy as np
import pandas as pd
from inputs import A, B, CAL, E, FIRST, IDS, KEY, L, LAST, NAVKEY, PIT, S, SIDES, SRC, SYMBOLS, X, both, csv, dump, parquet, read, sha, verified_daily
from states import AXES

def episodes_and_paths(states: pd.DataFrame) -> tuple[pd.DataFrame,pd.DataFrame,pd.DataFrame]:
    events=pd.read_parquet(L/"LATER_EPISODE_EVENTS.parquet")
    physical=both("episodes")
    pd.testing.assert_frame_equal(events[physical.columns].sort_values(KEY).reset_index(drop=True),physical.sort_values(KEY).reset_index(drop=True),check_dtype=False)
    assert not events.duplicated(KEY).any()
    fills=both("fills").sort_values("minute")
    first=fills.groupby(KEY,as_index=False).first()
    assert len(first)==len(events) and (first.after==first.shares).all()
    events=events.merge(first[KEY+["order","decision","minute"]],on=KEY,validate="one_to_one")
    assert (events.entry_order==events.order).all() and (events.entry_decision==events.decision).all() and (events.entry_minute==events.minute).all()
    for k,out in [("entry_decision","submission_et"),("entry_minute","entry_fill_et"),("exit_minute","exit_fill_et")]:
        events[out]=pd.to_datetime(events[k]*60,unit="s",utc=True).dt.tz_convert("America/New_York")
    events["selection_date"]=events.submission_et.dt.strftime("%Y-%m-%d")
    events=events.merge(states.rename(columns={"date":"selection_date"}),on="selection_date",validate="many_to_one")
    assert (events.entry_fill_et>events.submission_et).all() and (events.state_asof_et<=events.submission_et).all()
    assert (events.latest_source_receipt_et<events.state_asof_et).all()
    assert (events.submission_et==events.selection_et).all()
    prop=both("proposals")
    submitted=prop[prop.accepted]
    events=events.merge(submitted[["design","account_id","order","genuine_m","submitted_delta","mark","quality","strength"]].rename(columns={"quality":"proposal_quality","strength":"native_entry_strength","mark":"decision_mark"}),on=["design","account_id","order"],validate="one_to_one")
    assert len(events)==len(physical)
    np.testing.assert_allclose(events.price+events.actions-events[["commission","spread","impact","borrow"]].sum(axis=1),events.net,atol=1e-8)
    stock=pd.read_parquet(S/"PANEL_CLOSES_AND_LOG_RETURNS.parquet").pivot(index="date",columns="ticker",values="r")
    proxy=pd.read_csv(S/"MARKET_PROXY_DAILY.csv").set_index("date").log_return
    beta=stock.rolling(60).cov(proxy).div(proxy.rolling(60).var(),axis=0).shift()
    m=np.load(E/"later_market.npz")
    marks=pd.DataFrame(m["adjclose"][m["offsets"][1:]-1]/m["factors"],index=m["dates"],columns=list(SYMBOLS))
    fills["trade_flow"]=fills.shares*fills.raw
    fills["turnover_USD"]=fills.trade_flow.abs()
    fills["fill_count"]=1
    group=fills.groupby(KEY+["date"])[["shares","trade_flow","turnover_USD","commission","spread","impact","fill_count"]].sum()
    groups={k:v.reset_index().set_index("date").drop(columns=KEY) for k,v in group.groupby(level=KEY)}
    paths=[]
    for r in events.to_dict("records"):
        key=tuple(r[k] for k in KEY)
        dates=marks.loc[r["entry_date"]:r["exit_date"] if r["closed"] else LAST].index
        path=groups[key].reindex(dates,fill_value=0).copy()
        shares=path.shares.cumsum()
        previous=shares.shift(fill_value=0)
        px=marks[r["ticker"]].reindex(dates)
        prev_px=marks[r["ticker"]].shift().reindex(dates)
        path["gross_price_USD"]=shares*px-(previous*prev_px).fillna(0)-path.trade_flow
        path["BOD_USD"]=(previous*prev_px).abs().fillna(0)
        path["EOD_USD"]=(shares*px).abs()
        assert abs(path.gross_price_USD.sum()-r["price"])<1e-6
        for k in ("commission","spread","impact"): assert abs(path[k].sum()-r[k])<1e-7
        b=float(str(beta.at[r["selection_date"],r["ticker"]]))
        path["entry_beta60"]=b
        path["proxy_log_expost"]=proxy.reindex(dates)
        held=(previous!=0)&path.fill_count.eq(0)
        sign=1 if r["side"]=="LONG" else -1
        path["signed_full_hold_log"]=stock[r["ticker"]].reindex(dates).where(held)*sign
        path["signed_beta_adjusted_full_hold_log"]=path.signed_full_hold_log-sign*b*path.proxy_log_expost
        for k in KEY+["side"]: path[k]=r[k]
        for axis in AXES: path["entry_"+axis]=r[axis]
        paths.append(path.rename_axis("date").reset_index())
    paths=pd.concat(paths,ignore_index=True).merge(states[["date",*AXES]],on="date",validate="many_to_one")
    events=events.merge(paths[KEY+["entry_beta60"]].drop_duplicates(),on=KEY,validate="one_to_one")
    events["view"]="ENTRY_STATE_COHORT"
    parquet(A/"ENTRY_EPISODES_WITH_ENTRY_STATES.parquet",events)
    parquet(A/"PHYSICAL_EPISODE_SESSION_PATHS.parquet",paths)
    return events,paths,fills

def join():
    assert sha(X/"PRE_ANALYSIS_CONTRACT.json")==read(X/"provenance/G1.json")["contract"]
    states=pd.read_csv(S/"MARKET_STATES_ASOF_DAILY.csv")
    for k in ("state_asof_et","selection_et","latest_source_receipt_et"):
        states[k]=pd.to_datetime(states[k],utc=True).dt.tz_convert("America/New_York")
    daily=verified_daily()
    events,paths,fills=episodes_and_paths(states)
    group=["design","account_id"]
    daily["prior_nav"]=daily.groupby(group).nav.shift().fillna("100000").astype(float)
    daily["daily_nav_delta"]=daily.nav.astype(float)-daily.prior_nav
    daily["funded_daily_return"]=daily.daily_nav_delta/daily.prior_nav
    daily["funded_drawdown"]=daily.nav.astype(float)/daily.nav.astype(float).groupby([daily[k] for k in group]).cummax().clip(lower=100000)-1
    tickerpaths=paths.groupby([*NAVKEY,"side"]).agg(gross_price_USD=("gross_price_USD","sum"),BOD_USD=("BOD_USD","sum"),EOD_USD=("EOD_USD","sum"),
                commission=("commission","sum"),spread=("spread","sum"),impact=("impact","sum"),turnover_USD=("turnover_USD","sum"),
                fill_count=("fill_count","sum"),N_names=("ticker","nunique"))
    for side in SIDES:
        trace=tickerpaths.xs(side,level="side").reindex(pd.MultiIndex.from_frame(daily[NAVKEY]),fill_value=0)
        for k in trace.columns.astype(str).tolist(): daily[side+"_"+k]=trace[k].to_numpy()
        for k in ("price","actions","cost"):
            col=side+"_"+k
            daily[col+"_delta"]=daily[col].astype(float)-daily.groupby(group)[col].shift().fillna("0").astype(float)
        gross=side+"_gross_price_USD"
        np.testing.assert_allclose(daily[gross],daily[side+"_price_delta"],rtol=0,atol=1e-7)
        v=side.lower()+"_value"
        np.testing.assert_allclose(daily[side+"_EOD_USD"],daily[v].astype(float),rtol=0,atol=1e-7)
        np.testing.assert_allclose(daily[side+"_BOD_USD"],daily.groupby(group)[v].shift().fillna("0").astype(float),rtol=0,atol=1e-7)
        daily[side+"_borrow"]=daily.borrow.astype(float)-daily.groupby(group).borrow.shift().fillna("0").astype(float) if side=="SHORT" else 0.
        costs=sum(daily[side+"_"+k] for k in ["commission","spread","impact","borrow"])
        np.testing.assert_allclose(costs,daily[side+"_cost_delta"],rtol=0,atol=1e-7)
        daily[side+"_net"]=daily[side+"_price_delta"]+daily[side+"_actions_delta"]-daily[side+"_cost_delta"]
        daily[side+"_active"]=daily[side+"_N_names"].gt(0)
        assert ((daily[side.lower()+"_fraction_minutes"]>0)==daily[side+"_active"]).all()
    daily["unassigned_cash_roundoff"]=daily.daily_nav_delta-daily.LONG_net-daily.SHORT_net
    assert daily.unassigned_cash_roundoff.abs().max()<1e-7
    daily=daily.merge(states,on="date",validate="many_to_one")
    daily=daily.merge(pd.read_csv(S/"MARKET_PROXY_DAILY.csv")[["date","log_return"]].rename(columns={"log_return":"expost_proxy_log_return"}),on="date",validate="many_to_one")
    parquet(A/"ACCOUNT_DAILY_PNL_JOINED_TO_STATES.parquet",daily)
    # Scheduled native candidates, first rejection and actual fills are distinct grains.
    from lstm_data.trading.track2.hybrid_screen_v02.rules import cadence_flags
    import exchange_calendars as xc
    calendar=pd.DatetimeIndex(xc.get_calendar("XNYS").schedule.loc["2021-01-04":LAST].index).strftime("%Y-%m-%d").tolist()
    sched={date:cadence_flags(date,i,calendar[i-1] if i else None) for i,date in enumerate(calendar) if date>=FIRST}
    native=pd.read_parquet(B/"evidence/native_candidate_cohort.parquet").rename(columns={"policy":"account_id"})
    native["side"]=native.side.map({1:"LONG",-1:"SHORT"})
    counts=native.groupby(["account_id","date","side"]).agg(native_candidates=("ticker","size"),model_ready=("common","sum"))
    prop=both("proposals")
    flat=prop[prop.prior_shares==0].copy()
    flat["reason"]=np.where(flat.reason.eq("ATR_OR_MOMENTUM_MISSING") & flat.atr.isna(),"MISSING_ATR",np.where(flat.reason.eq("ATR_OR_MOMENTUM_MISSING"),"MISSING_GENUINE_M",flat.reason))
    rejects=flat.groupby(NAVKEY+["side","reason"]).size().unstack(fill_value=0).add_prefix("first_")
    grid=daily[NAVKEY+list(AXES)].merge(pd.DataFrame({"side":SIDES}),how="cross")
    grid["scheduled"]=[sched[date][0 if "_F4" in p else 2] for date,p in zip(grid.date,grid.account_id)]
    funnel=grid.merge(counts.reset_index(),on=["account_id","date","side"],how="left",validate="many_to_one").merge(rejects.reset_index(),on=NAVKEY+["side"],how="left",validate="one_to_one")
    num=["native_candidates","model_ready",*rejects.columns]
    funnel[num]=funnel[num].fillna(0).astype(int)
    assert (funnel.scheduled|funnel.native_candidates.eq(0)).all()
    funnel["scheduled_no_signed_native_candidate"]=funnel.scheduled&funnel.native_candidates.eq(0)
    csv(A/"NATIVE_OPPORTUNITY_AND_FIRST_REJECTIONS.csv",funnel)
    dump(X/"provenance/G2_G3.json",dict(books=10,account_days=len(daily),episodes=len(events),portions=len(fills),physical_episode_sessions=len(paths),
         max_float_daily_bridge_USD=float(daily.unassigned_cash_roundoff.abs().max()),episode_price_net="physical trace reconciled including marked open",
         checks="per-episode gross & execution fees, per-side per-day price, costs, long/short inventory, original financed NAV"))

