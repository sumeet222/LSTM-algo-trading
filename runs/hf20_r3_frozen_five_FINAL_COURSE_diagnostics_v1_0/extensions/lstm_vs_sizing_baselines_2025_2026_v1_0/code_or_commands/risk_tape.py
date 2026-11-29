"""Reconstruct the original finite-support multipliers at the actual sizing review."""
from authority import *
from lstm_data.trading.track2.stage_b_60pct_source_repair_v1.inputs import estimate,history_window,Inputs
from lstm_data.trading.track2.final_directional_slate.risk_inputs import factor
def minute(series):
    return pd.DatetimeIndex(series).to_numpy(dtype="datetime64[ns]").astype(np.int64)//60_000_000_000
def build():
    assert (E/"G0.json").exists()
    geo=pd.read_parquet(CACHE/"movement_geometry.parquet")
    hist=geo[geo.slot.eq("10:30")].copy()
    old=np.load(CACHE/"matured_source_moves.npy",mmap_mode="r")[hist.index]
    origins=minute(hist.entry_end_utc);receipts=minute(hist.exit_end_utc)+2
    slot=hist.slot.to_numpy(str)
    cache=Inputs(CONTROL)
    fixtures=0
    for t in origins:
        if int(t) not in cache.index:continue
        i=cache.index[int(t)];w=history_window(origins,receipts,slot,"10:30",int(t)+5);s=estimate(old[w])
        for col,k in (("rolling",1),("ewma",2)):
            np.testing.assert_array_equal(factor(cache.data["b"][i],cache.data["floor"][i],s[col]),cache.data["g"][i,:,k])
        np.testing.assert_array_equal(s["count"],cache.data["control_count"][i]);fixtures+=1
    f=pd.concat([pd.read_parquet(P2/f"F24_TRANSFER_{y}.parquet",filters=[("slot","==","10:30")]) for y in (2025,2026)])
    g=f.drop_duplicates("origin").sort_values("origin")[["origin","slot","scheduled_endpoint"]].rename(columns={"origin":"entry_end_utc","scheduled_endpoint":"exit_end_utc"})
    cal=Calendar()
    assert all(pd.Timestamp(cal.endpoint(at))==end for at,end in zip(g.entry_end_utc,g.exit_end_utc))
    assert len(g)==311 and max(hist.exit_end_utc)<min(g.entry_end_utc)
    keys=(pd.DatetimeIndex(g.entry_end_utc).union(pd.DatetimeIndex(g.exit_end_utc)))-pd.Timedelta(minutes=1)
    prices=[]
    for m in sorted(set(keys.strftime("%Y-%m"))):
        if m>"2026-03":continue
        part=keys[keys.strftime("%Y-%m")==m]
        prices.append(pd.read_parquet(RAW/(m+".parquet"),columns=["ticker","timestamp","open","close"],filters=[("timestamp","in",part),("is_genuine","==",True),("is_rth","==",True)]))
    moves=np.vstack([old,source_movements(g,pd.concat(prices))])
    origins=np.r_[origins,minute(g.entry_end_utc)];receipts=np.r_[receipts,minute(g.exit_end_utc)+2]
    slots=np.repeat("10:30",len(origins));rows=[]
    refs={(r["ticker"],r["slot"]):r for r in read(RISK)["payload"]["records"] if r["fold"]=="F24"}
    for at,frame in f.groupby("origin",sort=True):
        t=int(pd.Timestamp(str(at)).timestamp()//60);d=t+5
        block=frame.set_index("ticker").loc[list(SYMBOLS)]
        assert (minute(block.received)<=d).all()
        w=history_window(origins,receipts,slots,"10:30",d);assert len(w)==60 and receipts[w].max()<d
        state=estimate(moves[w])
        b=block.b.to_numpy(float);floor=block.floor.to_numpy(float)
        np.testing.assert_array_equal(b,[refs[(s,"10:30")]["b"] for s in SYMBOLS]);np.testing.assert_array_equal(floor,[refs[(s,"10:30")]["m_floor"] for s in SYMBOLS])
        ref=block.q.to_numpy(float);np.testing.assert_array_equal(ref,factor(b,floor,block.magnitude.to_numpy(float)))
        fields={}
        for name,arm in [("rolling","ROLLING_RISK"),("ewma","EWMA_RISK")]:
            strict=block[name].to_numpy(float);ok=np.isfinite(strict)
            np.testing.assert_allclose(state[name][ok],strict[ok],atol=1e-14,rtol=1e-12)
            fields[arm]=np.where(np.isfinite(ref),factor(b,floor,state[name]),np.nan)
        for j,sym in enumerate(SYMBOLS):
            rows.append(dict(date=str(at)[:10],ticker=sym,origin=t,decision=d,received=int(minute(block.received)[j]),earliest_origin=int(origins[w[0]]),latest_endpoint_receipt=int(receipts[w].max()),window=60,finite=int(state["count"][j]),effective_observations=state["ess"][j],weight_mass=state["mass"][j],b=b[j],floor=floor[j],rolling=state["rolling"][j],ewma=state["ewma"][j],S2C_RISK=ref[j],EQUAL=1. if np.isfinite(ref[j]) else np.nan,ROLLING_RISK=fields["ROLLING_RISK"][j],EWMA_RISK=fields["EWMA_RISK"][j],COMMON_S2C_ADMISSIBLE=np.isfinite(ref[j]),CONTROL_NOT_READY=state["count"][j]<40,FOUR_WAY_COMMON_SUPPORT=np.isfinite(fields["EWMA_RISK"][j])))
    p=pd.DataFrame(rows);tab(X/"SOURCE_READINESS_AND_Q_COVERAGE.csv",p);tab(E/"risk_tape.parquet",p)
    dump(E/"risk_qa.json",dict(historical_fixture_mornings=fixtures,historical_q_comparisons=fixtures*20*2,stock_reviews=len(p),model_ready=int(p.COMMON_S2C_ADMISSIBLE.sum()),four_way_ready=int(p.FOUR_WAY_COMMON_SUPPORT.sum()),holes=int((p.COMMON_S2C_ADMISSIBLE & p.CONTROL_NOT_READY).sum()),first_review=p.date.min(),first_history_origin=int(p.earliest_origin.iloc[0]),min_finite=int(p.finite.min()),max_finite=int(p.finite.max()),min_maturity_lead_minutes=int((p.decision-p.latest_endpoint_receipt).min())))
if __name__=="__main__":build()
