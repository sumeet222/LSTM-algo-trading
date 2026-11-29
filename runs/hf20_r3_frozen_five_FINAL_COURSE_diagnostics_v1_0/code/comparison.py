from common import *
def run():
    assert (OUT/"G1.json").exists()
    c=pd.read_csv(T/"PERIOD_COMPARISON_MATRIX.csv")
    text=["# Comparing the frozen accounts","","Each account started with $100,000. Development covers 1,005 sessions and the continuous later period covers 311. The 61-session fresh book is reported separately. Net and costs below are USD; the exposure and trade-rate columns account for the unequal windows.","","| Policy | Window | N sessions | Net | Annualized return | Sharpe | Max DD | Mean gross | Entries / 100 sessions | Closed net wins (N) | Costs |","|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for p in IDS:
        for per in ("DEV","LATER","2025","Q1_CARRIED","Q1_FRESH"):
            r=c[(c.account_id==p)&(c.period==per)].iloc[0]
            win=f"{r.closed_net_win:.1%} ({int(r.closed)})" if r.closed else "undefined (0)"
            sh=f"{r.Sharpe:.2f}" if pd.notna(r.Sharpe) else "undefined"
            text.append(f"| {p} | {per} | {r.sessions} | {r.net_USD:,.0f} | {r.cagr:.1%} | {sh} | {r.max_drawdown:.1%} | {r.mean_RTH_gross:.1%} | {r.openings_per_100_sessions:.1f} | {win} | {r.total_cost:,.0f} |")
    text+=["","Annualized return is the geometric 252-session estimator. Three-month estimates are particularly uncertain. P&L is measured from marked period-boundary NAV. Win rates use completed inventory episodes assigned by closing date.",""]
    for p in IDS:
        block=c[c.account_id==p].set_index("period");a=block.loc["DEV"];b=block.loc["LATER"]
        text.append(f"- **{p}**. Net long/short attribution per 252 sessions moved from ${a.long_net*252/a.sessions:,.0f} / ${a.short_net*252/a.sessions:,.0f} in development to ${b.long_net*252/b.sessions:,.0f} / ${b.short_net*252/b.sessions:,.0f} later. Mean gross exposure moved from {a.mean_RTH_gross:.1%} to {b.mean_RTH_gross:.1%}. These components share the same funded balance sheet.")
    q=pd.read_csv(T/"POSITION_SIZING_Q_AND_CAPS.csv")
    text+=["","## Proposal size across periods","","Means use observed q on proposals, including proposals on existing positions. The size multiplier and market exposure have different denominators.","","| Policy | Window | Long mean q (N) | Short mean q (N) |","|---|---|---:|---:|"]
    for p in IDS:
        for per in ("DEV","LATER"):
            rows=q[(q.account_id==p)&(q.period==per)].set_index("side")
            values=[f"{rows.at[side,'mean_q']:.2f} ({rows.at[side,'q_observed']:.0f})" if side in rows.index else "undefined (0)" for side in ("LONG","SHORT")]
            text.append("| "+" | ".join([p,per,*values])+" |")
    text.append("\n[Machine-readable comparison](standard_analytics/tables/PERIOD_COMPARISON_MATRIX.csv) · [Trade distributions](standard_analytics/tables/LONG_SHORT_TRADE_STATS.csv)")
    write(OUT/"CROSS_PERIOD_COMPARISON.md","\n".join(text));dump(OUT/"G2.json",dict(rows=len(c),source=sha(T/"PERIOD_COMPARISON_MATRIX.csv")))
if __name__=="__main__":run()
