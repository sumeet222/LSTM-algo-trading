"""Prior-close states on the complete exchange calendar. Outcomes are never read here."""
import numpy as np
import pandas as pd
from inputs import CAL, E, FIRST, LAST, PIT, S, X, IDS, SYMBOLS, csv, dump, parquet, read, sha

AXES={"direction":["BEARISH","NEUTRAL_DIRECTION","BULLISH"],
      "persistence":["CHOPPY_RANGE_LIKE","MIXED_PERSISTENCE","PERSISTENT_TREND"],
      "volatility":["LOW_RELATIVE_VOL","NORMAL_RELATIVE_VOL","ELEVATED_RELATIVE_VOL"],
      "acf":["REVERSAL_LIKE_ACF","INCONCLUSIVE_ACF","CONTINUATION_LIKE_ACF"],
      "shock":["SHOCK_DOWN","NO_PRIOR_DAY_SHOCK","SHOCK_UP"],
      "breadth":["BROADLY_NEGATIVE","MIXED_BREADTH","BROADLY_POSITIVE"]}
PRIMARY=list(AXES)[:3]
def partition(values,low,high,labels,unknown="UNKNOWN_SOURCE"):
    return np.select([values.isna(),values<=low,values>=high],[unknown,labels[0],labels[2]],default=labels[1])

def classify(proxy,stock_returns,calendar):
    """Use only contiguous, already received prior dates; calendar holes stay missing."""
    px=proxy.reindex(calendar.index)
    prior=px.log_return.shift()
    opened=calendar.open
    received=px.received.shift()
    timely=received.lt(opened)
    # Reject the entire affected window for any late daily receipt.
    legal=prior.where(timely)
    result=pd.DataFrame(index=calendar.index)
    result["state_asof_et"]=opened.dt.tz_convert("America/New_York")
    result["selection_et"]=(opened+pd.Timedelta(minutes=65)).dt.tz_convert("America/New_York")
    result["previous_session"]=pd.Series(calendar.index,index=calendar.index).shift()
    result["latest_source_receipt_et"]=received.dt.tz_convert("America/New_York")
    result["N_returns60"]=legal.rolling(60,min_periods=1).count()
    window=legal.rolling(20)
    s60=legal.rolling(60).std(ddof=1)
    valid=s60.gt(0)
    result["R20"]=window.sum().where(valid)
    result["sigma20"]=window.std(ddof=1).where(valid)
    result["sigma60"]=s60.where(valid)
    result["Z20"]=result.R20/(s60*np.sqrt(20))
    path=legal.abs().rolling(20).sum()
    result["ER20"]=result.R20.abs()/path.where(path>0)
    result["Vratio"]=result.sigma20/result.sigma60
    result["rho1"]=legal.rolling(60).apply(lambda a: np.corrcoef(a[:-1],a[1:])[0,1] if a[:-1].std()>0 and a[1:].std()>0 else np.nan,raw=True)
    result["ann_vol20"]=result.sigma20*np.sqrt(252)
    result["ann_vol60"]=result.sigma60*np.sqrt(252)
    result["prior_log_return"]=legal
    breadth_input=stock_returns.reindex(calendar.index).shift().where(timely,axis=0).rolling(20).sum()
    result["N_breadth"]=breadth_input.count(axis=1)
    result["positive_fraction"]=breadth_input.gt(0).sum(axis=1)/result.N_breadth.where(result.N_breadth>=15)
    for axis,col,low,high in [("direction","Z20",-.75,.75),("persistence","ER20",.20,.40),
                              ("volatility","Vratio",.80,1.25),("acf","rho1",-.20,.20),
                              ("breadth","positive_fraction",.35,.65)]:
        result[axis]=partition(result[col],low,high,AXES[axis],"UNKNOWN_BREADTH" if axis=="breadth" else "UNKNOWN_SOURCE")
    result.loc[path.eq(0)&result.N_returns60.eq(60),"persistence"]="UNKNOWN_ZERO_DENOMINATOR"
    result["shock"]=partition(legal/result.sigma60,-2,2,AXES["shock"])
    return result.rename_axis("date")

def build():
    frame=pd.concat([pd.read_parquet(PIT/"FEATURE_STORE"/f"daily_{y}.parquet",columns=["date","ticker","prior_available","prior_close","factor"],
                                  filters=[("date",">=","2024-10-01")]) for y in (2024,2025,2026)])
    frame["price"]=frame.prior_close*frame.factor
    frame["received"]=pd.to_datetime(frame.prior_available*60,unit="s",utc=True)
    # The store's prior_close refers to the preceding session, proven by its receipt.
    frame["source_session"]=(frame.received-pd.Timedelta(minutes=2)).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
    prices=frame.pivot(index="source_session",columns="ticker",values="price").reindex(index=CAL.index,columns=list(SYMBOLS))
    archive=np.load(E/"later_market.npz")
    raw=archive["adjclose"][archive["offsets"][1:]-1]/archive["factors"]
    factor=frame.pivot(index="date",columns="ticker",values="factor").reindex(index=archive["dates"],columns=list(SYMBOLS))
    adjusted=raw*factor.to_numpy()
    np.testing.assert_allclose(prices.loc[FIRST:].to_numpy()[:-1],adjusted[:-1],rtol=1e-12,equal_nan=True)
    prices.loc[LAST]=adjusted[-1]
    coverage=pd.concat([pd.read_parquet(PIT/"FEATURE_STORE"/f"coverage_{y}.parquet",columns=["date","ticker","assumed_available","last"],filters=[("date",">=","2024-10-01")]) for y in (2024,2025,2026)])
    last=coverage.pivot(index="date",columns="ticker",values="last").reindex_like(prices)
    assert np.array_equal(last.to_numpy(),prices.notna().to_numpy()) and np.all(prices.to_numpy()[prices.notna().to_numpy()]>0)
    receipts=pd.to_datetime(coverage.groupby("date").assumed_available.max()*60,unit="s",utc=True).reindex(CAL.index)
    assert (receipts==CAL.close+pd.Timedelta(minutes=2)).all()
    prev_dates=pd.Series(CAL.index,index=CAL.index).shift()
    checked=frame[frame.date>CAL.index[0]]
    assert (checked.source_session==checked.date.map(prev_dates)).all()
    assert (checked.received==checked.source_session.map(receipts)).all()
    ret=pd.DataFrame(np.log((prices/prices.shift()).to_numpy()),index=prices.index,columns=prices.columns)
    n=ret.count(axis=1)
    # Arithmetic mean of constituent simple returns is the equal-dollar portfolio
    # return. Convert back to log units before chaining across sessions.
    proxy=pd.DataFrame(dict(N_valid=n,log_return=pd.Series(np.log1p(pd.DataFrame(np.expm1(ret.to_numpy())).mean(axis=1).to_numpy()),index=ret.index).where(n>=15),
                mean_component_log=ret.mean(axis=1),received=receipts,session_close_et=CAL.close.dt.tz_convert("America/New_York"),
                missing_names=ret.apply(lambda row:"|".join(row.index[row.isna()]),axis=1)),index=CAL.index)
    proxy["price_index"]=100*np.exp(proxy.log_return.iloc[1:].cumsum(skipna=False))
    proxy.at[CAL.index[0],"price_index"]=100
    if proxy.loc[FIRST:].log_return.notna().sum()==0: raise ValueError("HOLD_MARKET_PROXY")
    proxy.index.name="date"
    states=classify(proxy,ret,CAL).loc[FIRST:]
    assert len(states)==311
    csv(S/"MARKET_PROXY_DAILY.csv",proxy.reset_index())
    csv(S/"MARKET_STATES_ASOF_DAILY.csv",states.reset_index())
    csv(S/"MARKET_STATE_COVERAGE.csv",states[["previous_session","latest_source_receipt_et","N_returns60","N_breadth",*AXES]].join(proxy[["N_valid","missing_names"]].shift().add_prefix("previous_")).reset_index())
    parquet(S/"PANEL_CLOSES_AND_LOG_RETURNS.parquet",pd.concat({"close":prices,"r":ret},axis=1).stack().rename_axis(["date","ticker"]).reset_index())
    dump(X/"MARKET_PROXY_MANIFEST.json",dict(primary="equal-weight price-return index of fixed HF20 20-name survivor panel",constituents=list(SYMBOLS),
        source="R3 daily prior_close × decision-day factor, authenticated exact scheduled final minute. Final March close from parent later_market.npz; its 310 overlapping closes agree.",
        priority="Archived course USA500 and Alpaca SPY end June 2025. Neither covers Q1 2026.",currency="USD; forward split-adjusted share units; price returns exclude dividends",
        daily="log(1 + mean(expm1(component log return))) for at least 15 observed adjacent close pairs; index starts at 100. Equal dollar weights at prior close. No interpolation.",
        coverage=[CAL.index[0],LAST],min_names_after_seed=int(n.iloc[1:].min()),source_receipt="XNYS close + 2 minutes assumed; vendor vintage unverified",
        source_hashes=sha(X/"INPUT_MANIFEST.csv"),sessions=len(states),survivorship=True))
    contract=dict(protocol="HF20-R3-COURSE-DIAGNOSTICS-MARKET-STATE-v1.0",proxy_manifest=sha(X/"MARKET_PROXY_MANIFEST.json"),input_manifest=sha(X/"INPUT_MANIFEST.csv"),
        source_code={p.name:sha(p) for p in (X/"code").glob("*.py")},account_ids=IDS,sizing="S2C_RISK",initial_independent_USD=100000,
        windows=["continuous 2025-01-02 to 2026-03-31","2025","Q1 carried","Q1 fresh supplementary"],
        state_clock="XNYS open, completed and received prior close; same label at 10:35 ET selection; entry uses actual submission session",
        cuts=dict(Z20=[-.75,.75],ER20=[.20,.40],Vratio=[.8,1.25],rho1=[-.2,.2],prior_sigma=[-2,2],breadth=[.35,.65]),categories=AXES,
        formula="Z20=sum(last 20)/(sample sd60*sqrt(20)); ER20=abs(sum20)/sum(abs20); Vratio=sample sd20/sd60; rho1=Pearson of 59 adjacent pairs. Require 60 consecutive returns. Breadth needs 15 valid 20-return histories.",
        unknown="Unknown Source, Unknown Zero Denominator or Unknown Breadth; retain all dates",material_BOD_USD_days=20000,
        support="Held: 20 active dates and >=20000 prior-close USD-days (0.2 initial account-days). Normalization blank below this dollar threshold. Entry: 20 resolved, 20 distinct resolved entry dates and 3 resolved names.",
        cohort="Entry cohorts sliced by selection date. 2025 censors at Dec 31; Q1 carried excludes earlier openings from entry counts but includes carry in daily P&L.",
        sensitivity="Spearman continuous feature vs daily net across active days; no fit, threshold search, alternative proxy or bootstrap",
        beta="60 complete pre-selection stock and panel daily log returns; descriptive beta-adjusted signed log returns on complete overnight-to-close holding intervals without fills",
        outlier="trim price-only means outside within-cell 5th and 95th percentiles when >=20 closed; no filtering economic P&L",
        chart_scope="10 numbered figures and five separate policy panels, descriptive support flags; direction x volatility and direction x persistence only")
    dump(X/"PRE_ANALYSIS_CONTRACT.json",contract)
    dump(X/"provenance/G1.json",dict(contract=sha(X/"PRE_ANALYSIS_CONTRACT.json"),states=sha(S/"MARKET_STATES_ASOF_DAILY.csv"),proxy=sha(S/"MARKET_PROXY_DAILY.csv")))

