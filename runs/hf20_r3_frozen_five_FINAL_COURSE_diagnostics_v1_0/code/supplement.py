"""Measure observed price losses between actual hourly reviews and the eventual stop fill."""
from common import L,T,pd,np,tab
from mechanisms import KEY,later_rows
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS

def run():
    market=np.load(T/"event_evidence/later_market.npz")
    times=market["times"];close=market["adjclose"];off=market["offsets"];fac=market["factors"]
    entries=pd.read_parquet(L/"LATER_EPISODE_EVENTS.parquet").set_index(KEY)
    checks=later_rows("stops").sort_values("minute")
    checks["previous_check"]=checks.groupby(KEY).minute.shift()
    checks=checks[checks.trigger].set_index(KEY)
    outs=[]
    for row in pd.read_csv(L/"STOP_SUBMISSION_AND_FILL.csv").to_dict("records"):
        key=tuple(row[k] for k in KEY)
        r=entries.loc[key];check=checks.loc[key]
        t=int(row["trigger"]);prev=int(check.previous_check) if pd.notna(check.previous_check) else int(row["entry_minute"])
        j=SYMBOLS.index(str(row["ticker"]));sign=1 if r.side=="LONG" else -1
        i=int(np.searchsorted(times,prev,side="right"));end=int(np.searchsorted(times,t,side="left"))
        basis=r.entry_external*r.entry_factor
        x=sign*np.log(close[i:end,j]/basis);x=x[np.isfinite(x)]
        # Convert the pre-trigger standing stop to the same split-consistent basis.
        d=int(np.searchsorted(off[1:],end,side="right"))
        stop=float(row["prior_stop"])*fac[d,j]
        seen=sign*(close[i:end,j]-stop)
        cross=np.flatnonzero(seen<=0)
        outs.append({**{k:row[k] for k in KEY},"side":r.side,"previous_check_or_entry":prev,"trigger":t,"first_stop_fill":row["first_stop_fill"],"minutes_observed_between_checks":len(x),"worst_signed_from_entry_before_trigger":x.min() if len(x) else np.nan,"large_adverse_before_trigger":bool(len(x) and x.min()<=np.log(.95)),"first_observed_cross_of_prior_stop":int(times[i+cross[0]]) if len(cross) else None,"gap_at_actual_first_fill":row["adverse_gap_frac"],"delay_minutes":row["delay_minutes"]})
    tab(L/"BETWEEN_CHECK_AND_FILL_PATH.csv",pd.DataFrame(outs))
    grouped=checks.reset_index()
    allchecks=later_rows("stops")
    tab(L/"STOP_REVIEW_SOURCE_BY_SLOT.csv",allchecks.groupby(["design","account_id","slot","quality"],as_index=False).agg(actual_reviews=("minute","size"),neutral_exit_only=("neutral","sum"),triggers=("trigger","sum")))
if __name__=="__main__":run()
