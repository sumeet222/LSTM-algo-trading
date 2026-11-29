"""Independent timing, accounting, population, outcome frontier and chart checks."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from inputs import A, CAL, E, FIRST, IDS, LAST, NAVKEY, PERIODS, S, SRC, X, KEY, read, sha, verified_daily
from states import AXES, classify, partition

def fixture():
    dates=CAL.iloc[:90]
    rng=np.random.default_rng(125)
    moves=rng.normal(.0004,.009,len(dates))
    px=pd.DataFrame(dict(log_return=moves,received=dates.close+pd.Timedelta(minutes=2)),index=dates.index)
    stock=pd.DataFrame(np.tile(moves[:,None],(1,20)),index=dates.index)
    return px,stock,dates

def test_asof_and_independent_numeric():
    px,stock,dates=fixture()
    state=classify(px,stock,dates)
    i=75
    past=px.log_return.iloc[i-60:i].to_numpy()
    short=past[-20:]
    expect=[short.sum(),short.sum()/(np.std(past,ddof=1)*np.sqrt(20)),abs(short.sum())/abs(short).sum(),np.std(short,ddof=1)/np.std(past,ddof=1)]
    v=state.iloc[i]
    np.testing.assert_allclose([v.R20,v.Z20,v.ER20,v.Vratio],expect)
    a,b=past[:-1]-past[:-1].mean(),past[1:]-past[1:].mean()
    assert abs(v.rho1-np.dot(a,b)/np.sqrt(np.dot(a,a)*np.dot(b,b)))<1e-12
    new=px.copy();new.loc[dates.index[i]:,"log_return"]=.5
    changed_stock=stock.copy();changed_stock.loc[dates.index[i]:]=-.1
    pd.testing.assert_frame_equal(state.iloc[:i+1],classify(new,changed_stock,dates).iloc[:i+1])

def test_gaps_late_receipts_and_thresholds():
    px,stock,dates=fixture()
    at=dates.index[61]
    px.loc[at,"received"]=dates.open.iloc[62]+pd.Timedelta(minutes=1)
    row=classify(px,stock,dates).iloc[62]
    assert row.direction=="UNKNOWN_SOURCE" and row.breadth=="UNKNOWN_BREADTH"
    row22=px.index[22];px.loc[row22,"log_return"]=np.nan
    assert classify(px,stock,dates).iloc[60].volatility=="UNKNOWN_SOURCE"
    for axis,lo,hi in [("direction",-.75,.75),("persistence",.20,.40),("volatility",.8,1.25),("acf",-.2,.2)]:
        assert list(partition(pd.Series([lo,(lo+hi)/2,hi,np.nan]),lo,hi,AXES[axis]))==[*AXES[axis],"UNKNOWN_SOURCE"]
    px,stock,dates=fixture()
    px.loc[dates.index[-21:-1],"log_return"]=0
    assert classify(px,stock,dates).persistence.iloc[-1]=="UNKNOWN_ZERO_DENOMINATOR"
    stock.iloc[-5,:8]=np.nan
    assert classify(px,stock,dates).breadth.iloc[-1]=="UNKNOWN_BREADTH"

def test_exchange_alignment_and_first_day():
    states=pd.read_csv(S/"MARKET_STATES_ASOF_DAILY.csv").set_index("date")
    for date,prev,utc in [("2025-01-02","2024-12-31",14),("2025-03-10","2025-03-07",13),("2025-11-03","2025-10-31",14),("2025-07-07","2025-07-03",13)]:
        row=states.loc[[date]].iloc[0]
        assert row.previous_session==prev and pd.Timestamp(str(row.state_asof_et)).tz_convert("UTC").hour==utc
        assert pd.Timestamp(str(row.latest_source_receipt_et))==pd.Timestamp(str(CAL.at[prev,"close"]))+pd.Timedelta(minutes=2)
    assert pd.Timestamp(str(states.at["2025-07-07","latest_source_receipt_et"])).hour==13
    assert states.N_returns60.eq(60).all() and states.N_breadth.eq(20).all()
    assert list(states.index)==list(CAL.loc[FIRST:].index)
    for axis,cats in AXES.items(): assert states[axis].isin(cats).all()

def test_economics_and_population():
    original=verified_daily().set_index(NAVKEY).sort_index()
    got=pd.read_parquet(A/"ACCOUNT_DAILY_PNL_JOINED_TO_STATES.parquet").set_index(NAVKEY).sort_index()
    pd.testing.assert_frame_equal(original,got[original.columns])
    np.testing.assert_allclose(got.LONG_net+got.SHORT_net+got.unassigned_cash_roundoff,got.daily_nav_delta,atol=1e-10)
    assert set(got.index.get_level_values("account_id"))==set(IDS)
    bridges=pd.read_csv(A/"ACCOUNT_TOTAL_STATE_BRIDGES.csv")
    for (p,account,axis),g in bridges.groupby(["period","account_id","axis"]):
        assert abs(g.nav_delta_USD.sum()-g.axis_full_account_delta_USD.iloc[0])<1e-7
        design,start,end=PERIODS[str(p)]
        assert g.N_state_days.sum()==len(CAL.loc[start:end])
    totals=bridges.query("axis=='direction'").groupby(["account_id","period"]).nav_delta_USD.sum().unstack()
    np.testing.assert_allclose(totals.FULL,totals["2025"]+totals.Q1_CARRIED,atol=1e-7)
    p=pd.read_parquet(A/"PHYSICAL_EPISODE_SESSION_PATHS.parquet")
    for side in ["LONG","SHORT"]:
        for k in ["gross_price_USD","commission","spread","impact","BOD_USD"]:
            matches=p[p.side==side].groupby(NAVKEY)[k].sum().reindex(got.index,fill_value=0)
            np.testing.assert_allclose(matches,got[side+"_"+k],atol=1e-7)
    for k in ("commission","spread","impact","borrow"):
        actual=got[k].astype(float)
        delta=actual-actual.groupby(level=["design","account_id"]).shift().fillna(0)
        np.testing.assert_allclose(delta,got["LONG_"+k]+got["SHORT_"+k],atol=1e-7)

def test_episode_identity_support_and_censoring():
    e=pd.read_parquet(A/"ENTRY_EPISODES_WITH_ENTRY_STATES.parquet")
    assert len(e)==1035 and not e.duplicated(KEY).any() and set(e.design)=={"CONTINUOUS","FRESH"}
    card=pd.read_csv(A/"ENTRY_STATE_EPISODE_SCORECARD.csv")
    for (period,axis),g in card.groupby(["period","axis"]):
        design,start,end=PERIODS[str(period)]
        cohort=e[e.design.eq(design)&e.selection_date.between(start,end)]
        assert g.N_entries.sum()==len(cohort) and g.N_closed.sum()==(cohort.closed&cohort.exit_date.le(end)).sum()
    good=card.episode_support.eq("SUPPORTED_DESCRIPTIVE")
    assert (good==(card.N_closed.ge(20)&card.N_resolved_entry_dates.ge(20)&card.N_resolved_stocks.ge(3))).all()
    assert card.loc[card.N_closed.eq(0),"win_rate"].isna().all()
    sums=pd.read_csv(A/"DAILY_SIDE_STATE_ATTRIBUTION.csv")
    assert sums.loc[sums.dollar_exposure_days.lt(20000),"net_per_exposure_year"].isna().all()
    closed=e[e.closed]
    np.testing.assert_allclose(closed.net,closed.price+closed.actions-closed[["commission","spread","impact","borrow"]].sum(axis=1))
    for design in ("CONTINUOUS","FRESH"):
        rec=read(E/f"{design}_parity.json")
        for year,r in rec["proof"].items(): assert r["order_digest"]==read(SRC/f"{design}_{year}_YEAR.json")["qa"]["order_digest"]

def test_snapshot_and_forward_outcomes():
    contract=read(X/"PRE_ANALYSIS_CONTRACT.json")
    for name,h in contract["source_code"].items():
        assert sha(X/"provenance"/(Path(name).stem+"_pre_analysis.py.txt"))==h
    events=pd.read_parquet(A/"ENTRY_EPISODES_WITH_ENTRY_STATES.parquet")
    stats=pd.read_csv(A/"ENTRY_STATE_FORWARD_STUDIES.csv")
    for period,(design,start,end) in PERIODS.items():
        g=events[events.design.eq(design)&events.selection_date.between(start,end)]
        book=stats[stats.period.eq(period)&stats.axis.eq("direction")&stats.diagnostic.eq("entry_plus")]
        for h in (1,5,10,20):
            target=list(CAL.loc[:end].index)[-1-h]
            expect=g[g.entry_date.le(target)][f"entry_h{h}"].count()
            assert expect==book[book.h==h].N_mature.sum()

def test_chart_inputs_and_exports():
    idx=pd.read_csv(X/"presentation_assets/FIGURE_DATA_INDEX.csv")
    assert len(idx)==15
    for v in idx.itertuples():
        name=str(v.figure)
        for ext in ("png","svg"):
            assert (X/"figures"/(name+"."+ext)).stat().st_size>3000
        data=pd.read_csv(X/"presentation_assets/chart_data"/str(v.data))
        if "value" not in data: continue
        if "net_USD" in data:
            col="net_per_exposure_year" if name.startswith("06_") else "win_rate" if name.startswith("07_") else "net_USD"
            np.testing.assert_allclose(data.value,data[col],equal_nan=True)
            expected=(data.episode_support if name.startswith("07_") else data.held_support).eq("SUPPORTED_DESCRIPTIVE")
            assert (expected==data.support).all()

