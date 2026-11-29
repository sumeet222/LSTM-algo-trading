"""Reconcile delivered numbers to immutable accounts and original physical events."""
import gzip,pickle
from decimal import Decimal as D
from common import *
from standard import load_events,E
from runs.hf20_r3_full_reselection_36_120_five_later_v1_0.accounting import finance,MONEY
def run():
    assert all((OUT/f"G{i}.json").exists() for i in range(4))
    nav=pd.read_parquet(T/"NAV_DAILY.parquet");ep=load_events("episodes");fills=load_events("fills")
    scores=pd.read_csv(T/"FUNDED_ACCOUNT_PERIOD_SCORECARD.csv")
    side=pd.read_csv(T/"LONG_SHORT_SIDE_ATTRIBUTION.csv")
    cv=pd.read_csv(T/"ENTRY_EXIT_COVERAGE.csv")
    mx=D(0);diff=0.;closed_count=0;receipts={}
    for d in DESIGNS:
        old="VARIANT" if d=="DEVELOPMENT" else d
        verified=read(E/f"{d}_parity.json");receipts[d]=verified
        path=SRC/"checkpoints"/(old+".pkl.gz")
        assert sha(path)==read(SRC/f"{old}_{2024 if d=='DEVELOPMENT' else 2026}_YEAR.json")["checkpoint_sha256"]
        with gzip.GzipFile(filename=path,mode="rb") as f:state=pickle.load(f)
        terminal=pickle.loads(state["state"])
        for p in IDS:
            sub=ep[(ep.design==d)&(ep.account_id==p)];g=nav[(nav.design==d)&(nav.account_id==p)].copy()
            for k in MONEY:g[k]=g[k].map(D)
            mx=max(mx,finance(g))
            b=next(b for b in terminal["books"] if b.account_id==p)
            actual=sorted((r.ticker,r.side,r.entry_index,int(r.exit_index),r.reason) for r in sub[sub.closed].itertuples())
            from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
            expected=sorted((SYMBOLS[r["ticker"]],r["side"],r["entry_session"],r["exit_session"],r["reason"]) for r in b.durations)
            assert actual==expected
            closed_count+=len(actual)
            assert abs(sub.net.sum()-float(g.iloc[-1].nav-D(100000)))<1e-6
            for r in sub[sub.closed].itertuples():
                native=next(row for row in five if row["account_id"]==p)
                key=(p,native["cadence"],SYMBOLS.index(r.ticker),r.origin,native["method"])
                archived=state["extra"]["episode_exits"][key]
                assert archived==(r.exit_minute,r.reason)
            for per in periods(d):
                s=scores[(scores.account_id==p)&(scores.design==d)&(scores.period==per)].iloc[0]
                sides=side[(side.account_id==p)&(side.design==d)&(side.period==per)]
                diff=max(diff,abs(sides.net.sum()-s.net_USD),abs(s.price_pnl+s.action_pnl-s.total_cost-s.net_USD))
                assert abs(sides.net.sum()-s.net_USD)<1e-6
                assert s.entries==len(sub[sub.entry_date.between(s.start_date,s.last_date)])
    assert (fills.volume_available<=fills.attempt_decision).all() and (fills.attempt_decision<fills.minute).all() and (fills.shares.abs()<=fills.volume_cap).all()
    g=cv[cv.design=="CONTINUOUS"]
    reasons=[x for x in cv.columns if x.startswith("first_") and not x.endswith("_per_attempt") and x!="first_missing"]
    assert np.allclose(g[reasons].sum(axis=1),g.attempts)
    actual={k:int(g[k].sum()) for k in ["attempts","first_missing","first_MISSING_GENUINE_M","confirmation_unavailable_first_reject","first_MISSING_Q_OR_FRESH_PRICE","first_MISSING_ATR","first_SUBMITTED","opened"]}
    assert g.opened.sum()==len(ep[ep.design=="CONTINUOUS"])
    ds=pd.read_parquet(L/"LATER_EPISODE_EVENTS.parquet");assert ds.entry_date.min()>="2025-01-02" and len(ds)==len(ep[ep.design!="DEVELOPMENT"])
    for name in ["ENTRY_RETURNS_1_5_10_20_SESSIONS","POST_EXIT_RETURNS_5_10_20_SESSIONS"]:
        labels=pd.read_csv(L/(name+".csv"));assert labels.target_date.dropna().max()<="2026-03-31" and labels[labels.status!="MATURED"].signed_log.isna().all()
    assert not any(x.startswith(("entry_h","exit_h","mae","mfe")) for x in pd.read_parquet(E/"DEVELOPMENT_episodes.parquet").columns)
    dump(OUT/"QA_AND_RECONCILIATION.json",dict(status="PASS",freeze=sha(SRC/"NEW_FIVE_FREEZE.json"),account_days=len(nav),closed_clock_and_terminal_reason_matches=closed_count,Decimal_max_residual=str(mx),scorecard_float_residual=diff,actual_later_coverage=actual,parity=receipts,publication="bar end + 2 min assumed, no independently measured first-publication or revision history",development_deep_labels=0,forecast_reference=read(OLD/"data/forecast_qa.json"),later_frontier="2026-03-31"))
    dump(OUT/"G4.json",dict(status="PASS",qa=sha(OUT/"QA_AND_RECONCILIATION.json")))
if __name__=="__main__":run()
