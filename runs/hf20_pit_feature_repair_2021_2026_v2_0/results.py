"""Financial reconciliation, paired entry funnels and matched episode attribution."""
from decimal import Decimal
import numpy as np
import pandas as pd
from .contract import OUT,ARMS,POLICIES
from .forensics import panel
from runs.hf20_final_p2_frozen_five_v1_0.report import MONEY,frame_stats


def gather(name):
    return pd.concat([pd.read_parquet(f) for f in sorted(OUT.glob(name+"_*.parquet"))],ignore_index=True)


def accounts():
    rows=[]
    for arm in ARMS:
        for design in ("CONTINUOUS","FRESH"):
            tag=arm+"_"+design
            ledger=pd.read_parquet(OUT/f"ledger_{tag}.parquet")
            ct=pd.read_csv(OUT/f"counters_{tag}.csv").fillna(0)
            st=pd.read_csv(OUT/f"stock_{tag}.csv")
            for k in ["nav","cash","claims","physical_value","restricted",*MONEY]:
                ledger[k]=ledger[k].map(Decimal)
            for pol,g in ledger.groupby("policy"):
                for label in (["2025","2026Q1","COMBINED"] if design=="CONTINUOUS" else ["2026Q1"]):
                    q=g if label=="COMBINED" else g[g.date.str.startswith(label[:4])]
                    initial=g.iloc[list(g.index).index(q.index[0])-1].to_dict() if q.index[0]!=g.index[0] else {}
                    key=dict(policy=pol,treatment=arm,design=design,experimental_id=f"{pol}__{arm}" if arm!="R0" else pol)
                    stats=frame_stats(q,initial,key,label)
                    nav=q.nav.astype(float)
                    change=nav.diff()
                    change.iloc[0]=nav.iloc[0]-float(stats["start_NAV"])
                    months=change.groupby(q.date.str[:7]).sum()
                    stats["largest_abs_month"]=months.abs().idxmax() if months.abs().sum() else None
                    stats["largest_abs_month_share"]=months.abs().max()/months.abs().sum() if months.abs().sum() else None
                    subset=ct[(ct.policy==pol)&ct.year.astype(str).isin(q.date.str[:4].unique())]
                    for out,col in [("long_entries","OPEN_LONG"),("short_entries","OPEN_SHORT"),("closed","CLOSED_EPISODES"),("turnover","turnover"),
                            ("stop_checks","STOP_CHECKS"),("stop_updates","STOP_LEVEL_UPDATES"),("submitted_orders","ORDERS"),("fill_portions","FILL_PORTIONS")]:
                        stats[out]=subset[col].sum() if col in subset else 0
                    stats["open_inventory"]=subset.iloc[-1].open_inventory
                    stats["pending_orders"]=subset.iloc[-1].pending
                    sy=st[(st.policy==pol)&(st.year==int(q.date.iloc[-1][:4]))].set_index("ticker").cumulative_net
                    if initial:
                        sy=sy-st[(st.policy==pol)&(st.year==2025)].set_index("ticker").cumulative_net
                    stats["largest_absolute_contributor"]=sy.abs().idxmax() if sy.abs().sum() else None
                    stats["largest_abs_share"]=sy.abs().max()/sy.abs().sum() if sy.abs().sum() else None
                    assert abs(float(sy.sum())-float(stats["net_USD"]))<1e-6
                    rows.append(stats)
    pd.DataFrame(rows).to_csv(OUT/"ACCOUNT_COMPARISON.csv",index=False)


def funnel() -> tuple[pd.DataFrame,pd.DataFrame]:
    gates=pd.read_parquet(OUT/"CANDIDATE_SOURCE_GATES.parquet")
    reviews=pd.read_parquet(OUT/"SCHEDULED_REVIEWS.parquet")
    proposals=gather("proposals");fills=gather("fills")
    keys=["date","minute","ticker","side","policy"]
    prior_fields=["legal_features","protection","confirm_pass","q","atr","m","strength","hour6","hour24"]
    orig=gates[gates.treatment=="R0"][keys+prior_fields].rename(columns={k:"orig_"+k for k in prior_fields})
    g=gates.merge(orig,on=keys,how="left",validate="many_to_one")
    g["original_block"]=np.select([g.orig_legal_features.isna(),~g.orig_confirm_pass.eq(True),g.orig_q.isna(),~g.orig_protection.eq(True)],
        ["NATIVE_CHANNEL_OR_RANK","ENTRY_CONFIRMATION","Q_MISSING","ATR_OR_MOMENTUM_MISSING"],default="ORIGINALLY_ELIGIBLE")
    g["recovered"]=g.legal_features & ~g.orig_legal_features.eq(True)
    # Align native signed candidate with the entry-side action, excluding all independent resize calls.
    attempts=proposals[proposals.kind!="RESIZE"].copy()
    assert not attempts.duplicated(keys+["design","treatment"]).any()
    orders=fills[fills.kind=="ENTRY"].sort_values("minute").drop_duplicates(["treatment","design","policy","order"]).rename(columns={"minute":"first_fill","execution_price":"fill_price"})
    attempts=attempts.merge(orders[["treatment","design","policy","order","first_fill","fill_price"]],on=["treatment","design","policy","order"],how="left",validate="many_to_one")
    joined=g.merge(attempts[keys+["design","treatment","old","kind","reason","submitted","mark","attempted_distance","order","first_fill","fill_price"]],on=keys+["treatment"],how="left",validate="one_to_many")
    joined["year"]=joined.date.str[:4].astype(int)
    joined["filled"]=joined.first_fill.notna()
    joined["entry_block"]=joined.kind.eq("ENTRY")&joined.reason.eq("ATR_OR_MOMENTUM_MISSING")
    joined["source_unblocked_fill"]=joined.recovered&joined.filled
    realized=joined[joined.design.notna()]
    assert realized.filled.sum()==len(orders)
    assert len(realized)==len(attempts)
    labels=[]
    for arm in ARMS:
        for design in ("CONTINUOUS","FRESH"):
            q=pd.read_parquet(OUT/f"labels_{arm}_{design}.parquet")
            labels.append(q.assign(treatment=arm,design=design))
    event=realized[realized.year>=2025].merge(pd.concat(labels),on=["minute","ticker","treatment","design"],how="left",validate="many_to_one")
    paired=event[event.treatment=="R0"][keys+["design","kind","reason","old","first_fill"]].rename(columns={k:"r0_"+k for k in ["kind","reason","old","first_fill"]})
    event=event.merge(paired,on=keys+["design"],how="left",validate="many_to_one")
    event["r0_reason"]=event.r0_reason.fillna("NO_NATIVE_SIGNED_PROPOSAL")
    event["review_ET"]=pd.to_datetime(event.minute*60,unit="s",utc=True).dt.tz_convert("America/New_York")
    for horizon in (240,1,5,10):
        event["signed_return_"+str(horizon)]=event["return_"+str(horizon)]*event.side
    event[event.recovered].to_csv(OUT/"NEWLY_RECOVERED_ENTRIES.csv",index=False)
    event[event.protection & ~event.orig_protection.eq(True) & event.treatment.isin(["R2","R3"])].to_parquet(OUT/"POTENTIAL_RECOVERIES.parquet",index=False,compression="zstd")
    aggregates=[]
    for keys2,q in event[event.legal_features].groupby(["treatment","design","policy","year","side","recovered","filled"]):
        for horizon in (240,1,5,10):
            x=q["signed_return_"+str(horizon)].dropna()
            aggregates.append(dict(zip(["treatment","design","policy","year","side","recovered","filled"],keys2),horizon=horizon,events=len(q),uncensored=len(x),mean_signed_return=x.mean(),median=x.median()))
    pd.DataFrame(aggregates).to_csv(OUT/"EVENT_STUDY.csv",index=False)
    rev=reviews.assign(year=reviews.date.str[:4].astype(int))
    minutes=panel("coverage").groupby("date")[["scheduled","valid"]].sum()
    out=[]
    for (year,pol,arm),r in rev.groupby(["year","policy","treatment"]):
        year=int(str(year))
        selected_minutes=minutes.loc[r.date]
        design_list=["DEVELOPMENT"] if year<2025 else ["CONTINUOUS"] if year==2025 else ["CONTINUOUS","FRESH"]
        for design in design_list:
            for side in [1,-1]:
                candidate=g[(g.date.str[:4]==str(year))&(g.policy==pol)&(g.side==side)&(g.treatment==arm)]
                sub=realized[(realized.year==year)&(realized.policy==pol)&(realized.side==side)&(realized.treatment==arm)&(realized.design==design)]
                funded=year>=2025 or arm=="R0"
                out.append(dict(year=year,policy=pol,side=side,treatment=arm,design=design,scheduled_dates=len(r),
                    scheduled_stock_minutes_shared=selected_minutes.scheduled.sum(),authentic_stock_minutes_shared=selected_minutes.valid.sum(),
                    source_review_names_shared=r.reviewed.sum(),rankable_names_shared=r.rankable.sum(),native_counter_shared=r.native_counter.sum(),
                    quorum_dates=(r.rankable>=10).sum() if pol.startswith("BN-D04") else None,atr_shared=r.atr.sum(),
                    hour6_shared=r.hour6.sum(),hour24_shared=r.hour24.sum(),q_shared=r.q.sum(),signed_native_candidates=len(candidate),
                    missing_atr_flag=candidate.atr.isna().sum(),missing_m_flag=candidate.m.isna().sum(),entry_confirmation_pass=candidate.confirm_pass.sum(),
                    q_pass=candidate.q.notna().sum(),legal_source=candidate.legal_features.sum(),newly_eligible=candidate.recovered.sum(),
                    flat_proposals=sub.kind.eq("ENTRY").sum() if funded else None,unique_first_protection_veto=sub.entry_block.sum() if funded else None,
                    downstream_cost_or_cap=sub.reason.isin(["TICKET_LT2000","ROUNDTRIP_COST_35BP","CAPITAL_OR_HARD_CAP_AT_SUBMISSION"]).sum() if funded else None,
                    submitted=sub.submitted.eq(True).sum() if funded else None,first_fills=sub.filled.sum() if funded else None,
                    newly_eligible_fills=sub.source_unblocked_fill.sum() if funded else None))
    pd.DataFrame(out).to_csv(OUT/"ORIGINAL_VS_RECOVERED_COVERAGE.csv",index=False)
    proposals.assign(year=proposals.date.str[:4]).groupby(["policy","design","treatment","side","year","kind","reason"]).size().rename("events").to_csv(OUT/"FIRST_REJECT_FUNNEL.csv")
    root=pd.read_csv(OUT/"ROOT_CAUSE_COUNTS.csv")
    root=root[~root.grain.str.startswith("funded ")]
    flat=proposals[(proposals.treatment=="R0")&(proposals.design!="FRESH")&(proposals.kind!="RESIZE")].copy()
    flat["group"]=np.select([flat.reason.eq("ALREADY_HELD"),flat.reason.isin(["TICKET_LT2000","ROUNDTRIP_COST_35BP","CAPITAL_OR_HARD_CAP_AT_SUBMISSION"])],
        ["ALREADY_HELD","COST_OR_CAP"],default="OTHER")
    extra=flat[~flat.reason.isin(["SUBMITTED","ATR_OR_MOMENTUM_MISSING"])].groupby([flat.date.str[:4],"group"]).size().rename("count").reset_index()
    extra=extra.rename(columns={"date":"year","group":"reason"}).assign(grain="funded R0 signed native proposal, first reason, development or continuous")
    pd.concat([root,extra],ignore_index=True).to_csv(OUT/"ROOT_CAUSE_COUNTS.csv",index=False)
    return event,fills


def exits(event,fills):
    stops=gather("stops").merge(panel("daily")[["date","ticker","atr2_quality","atr3_quality"]],on=["date","ticker"],validate="many_to_one")
    stops=stops.merge(panel("hourly")[["date","ticker","slot","neutral_missing"]],on=["date","ticker","slot"],validate="many_to_one")
    stops["level_move"]=abs(stops.new_stop-stops.old_stop)
    assert (stops.side*(stops.new_stop-stops.old_stop)>=0).all()
    usable=stops.fresh&~stops.old_breach
    stops["use_observed"]=usable&(((stops.treatment=="R2")&(stops.atr2_quality=="OBSERVED_DAY_PROXY"))|((stops.treatment=="R3")&(stops.atr3_quality=="OBSERVED_DAY_PROXY")))
    stops["use_stat"]=usable&(stops.treatment=="R3")&(stops.atr3_quality=="STAT_ATR_PROXY")
    stops["use_neutral"]=usable&(stops.treatment=="R3")&stops.neutral_missing&stops.atr3_quality.isin(["STAT_ATR_PROXY","OBSERVED_DAY_PROXY","EXACT_ORIGINAL"])
    stops["year"]=stops.date.str[:4]
    fields=["design","policy","ticker","side","entry","minute"]
    pairs=stops.merge(stops[stops.treatment=="R0"][fields+["new_stop"]].rename(columns={"new_stop":"r0_stop"}),on=fields,validate="many_to_one")
    pairs["signed_stop_delta"]=pairs.side*(pairs.new_stop-pairs.r0_stop)
    pairs.groupby(["treatment","design","policy","year","side"]).agg(matched_checkpoints=("minute","size"),mean_signed_lock_delta=("signed_stop_delta","mean"),
        tighter=("signed_stop_delta",lambda x:(x>1e-9).sum()),looser=("signed_stop_delta",lambda x:(x< -1e-9).sum())).to_csv(OUT/"PAIRED_STOP_LEVELS.csv")
    stops.groupby(["treatment","design","policy","year","side"]).agg(checkpoints=("minute","size"),observed_updates=("use_observed","sum"),stat_updates=("use_stat","sum"),
        neutral_updates=("use_neutral","sum"),changed_locks=("level_move",lambda x:(x>0).sum()),mean_abs_move=("level_move","mean"),triggers=("trigger","sum")).to_csv(OUT/"STOP_UPDATES.csv")
    episodes=[]
    for key,grp in fills[fills.design!="DEVELOPMENT"].groupby(["policy","treatment","design","ticker"]):
        active: dict | None=None
        for r in grp.sort_values("minute").itertuples():
            if active is None:
                assert r.kind=="ENTRY"
                active=dict(zip(["policy","treatment","design","ticker"],key),side=r.side,entry=r.minute,decision=r.decision,
                            cash_from_executions=0.,close=None,exit_reason=None,quantity=0)
            active["cash_from_executions"]-=r.quantity*r.execution_price+r.commission
            active["quantity"]+=r.quantity
            assert active["quantity"]==r.position_after
            if not r.position_after:
                active.update(close=r.minute,exit_reason=r.kind)
                episodes.append(active);active=None
        if active:episodes.append(active)
    ep=pd.DataFrame(episodes)
    paired=["policy","design","ticker","side","entry"]
    base=ep[ep.treatment=="R0"][paired+["close","cash_from_executions"]].rename(columns={"close":"baseline_close","cash_from_executions":"baseline_cash"})
    ep=ep.merge(base,on=paired,how="left",validate="many_to_one")
    ep["matched"]=ep.baseline_cash.notna()
    ep["exit_delta_wall_minutes"]=ep.close-ep.baseline_close
    ep["closed_execution_pnl"]=ep.cash_from_executions.where(ep.close.notna())
    flags=event[event.filled][["policy","treatment","design","ticker","first_fill","recovered"]].rename(columns={"first_fill":"entry"})
    ep=ep.merge(flags,on=["policy","treatment","design","ticker","entry"],how="left",validate="one_to_one")
    assert ep.recovered.notna().all()
    ep.to_parquet(OUT/"PAIRED_EPISODES.parquet",index=False,compression="zstd")
    ep["fill_latency_minutes"]=ep.entry-ep.decision
    ep["closed_age_wall_hours"]=(ep.close-ep.entry)/60
    ep.groupby(["treatment","design","policy","side","recovered"]).agg(entries=("entry","size"),closed=("close","count"),median_fill_latency_minutes=("fill_latency_minutes","median"),
        median_closed_age_hours=("closed_age_wall_hours","median"),p90_closed_age_hours=("closed_age_wall_hours",lambda x:x.quantile(.9))).to_csv(OUT/"ENTRY_AND_EXIT_AGE.csv")
    ep.groupby(["treatment","design","policy","side","recovered","matched"]).agg(episodes=("entry","size"),closed=("close","count"),
        sooner=("exit_delta_wall_minutes",lambda x:(x<0).sum()),same=("exit_delta_wall_minutes",lambda x:(x==0).sum()),
        later=("exit_delta_wall_minutes",lambda x:(x>0).sum()),closed_execution_pnl=("closed_execution_pnl",lambda x:x.sum(min_count=1))).to_csv(OUT/"MATCHED_EXITS.csv")


if __name__=="__main__":
    accounts()
    exits(*funnel())
