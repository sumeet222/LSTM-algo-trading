"""Compose the side profiles and slide notes from the saved analysis tables."""
import numpy as np
import pandas as pd
from inputs import A, IDS, S, SIDES, X, csv
from states import PRIMARY
from figures import LABEL, P, SHORT, FIGS

def money(x):
    return ("−" if x<0 else "+")+f"${abs(x):,.0f}"
def pct(x):
    return "undefined" if pd.isna(x) else f"{x:.1%}"
def label(s) -> str: return str(LABEL.get(s,str(s).replace("_"," ").lower()))
def write(n,lines): (X/n).write_text("\n".join(lines)+"\n")

def run():
    joint=pd.read_csv(A/"LONG_SHORT_BY_STATE_COMPARISON.csv")
    q=joint[joint.period.eq("FULL")&joint.N_state_days.gt(0)].copy()
    stock=pd.read_csv(A/"STOCK_AND_COST_CONCENTRATION_BY_STATE.csv")
    stops=pd.read_csv(A/"STATE_DEPENDENT_STOP_AND_EXIT.csv")
    cond=pd.read_csv(S/"CONTINUOUS_FEATURE_CONDITIONALS.csv")
    trans=pd.read_csv(S/"MARKET_STATE_TRANSITIONS.csv")
    days=pd.read_parquet(A/"ACCOUNT_DAILY_PNL_JOINED_TO_STATES.parquet")
    events=pd.read_parquet(A/"ENTRY_EPISODES_WITH_ENTRY_STATES.parquet")
    opportunity=pd.read_csv(A/"NATIVE_OPPORTUNITY_AND_FIRST_REJECTIONS.csv")
    headings=["| Frozen policy | Side | Strongest supported direction | Weakest supported direction | 2025 net | Carried Q1 net | 15-month net |",
              "|---|---|---|---|---:|---:|---:|"]
    profiles=[]; slides=[]
    for policy in IDS:
        for side in SIDES:
            all_p=joint[joint.account_id.eq(policy)&joint.side.eq(side)]
            p=q[q.account_id.eq(policy)&q.side.eq(side)]
            totals=all_p[all_p.axis.eq("direction")].groupby("period").net_USD.sum()
            d=p[p.axis.eq("direction")];ok=d[d.held_support.eq("SUPPORTED_DESCRIPTIVE")].sort_values("net_USD")
            extremes=[label(r.state)+" "+money(r.net_USD) for _,r in ok.iterrows()]
            strongest=extremes[-1] if extremes else "No supported state"
            weakest=extremes[0] if extremes else "No supported state"
            headings.append(f"| {policy} | {side.title()} | {strongest} | {weakest} | {money(totals['2025'])} | {money(totals['Q1_CARRIED'])} | {money(totals['FULL'])} |")
            profiles+=["",f"## {policy} · {side.title()}","",
                f"The side contributed **{money(totals['FULL'])}** across {int(d.N_active_days.sum())} active sessions. The contribution was {money(totals['2025'])} in 2025 and {money(totals['Q1_CARRIED'])} in carried Q1. The independently funded fresh Q1 side contributed {money(totals['Q1_FRESH'])}."]
            for axis in PRIMARY:
                a=p[p.axis.eq(axis)&p.held_support.eq("SUPPORTED_DESCRIPTIVE")].sort_values("net_USD")
                if len(a)<2:
                    profiles+=["",f"{axis.title()} had {len(a)} supported held-day buckets. The available exposure cannot support a comparison."]
                    continue
                lo,hi=a.iloc[0],a.iloc[-1]
                profiles+=["",f"**{axis.title()}.** {label(hi.state)} contributed {money(hi.net_USD)} on {hi.N_active_days} invested days, or {pct(hi.net_per_exposure_year)} per gross exposure dollar-year. {label(lo.state)} contributed {money(lo.net_USD)} on {lo.N_active_days} invested days ({pct(lo.net_per_exposure_year)})."]
            profiles+=["","| Entry direction | Opportunity days | Entries / resolved | Distinct entry dates / tickers | Entries per 100 days | Resolved win rate | Resolved mean net | Evidence |",
                       "|---|---:|---:|---:|---:|---:|---:|---|"]
            for r in d.itertuples():
                profiles.append(f"| {label(r.state)} | {r.N_state_days} | {r.N_entries} / {r.N_closed} | {r.N_distinct_entry_dates} / {r.N_distinct_stocks} | {100*float(str(r.entries_per_state_day)):.1f} | {pct(r.win_rate)} | {money(r.expectancy_USD) if r.N_closed else '—'} | {r.episode_support} |")
            dd=days[days.account_id.eq(policy)&days.design.eq("CONTINUOUS")&days[side+"_active"]].nsmallest(3,side+"_net")
            sd=stock[stock.period.eq("FULL")&stock.axis.eq("direction")&stock.account_id.eq(policy)&stock.side.eq(side)&stock.view.eq("HELD_STATE")].groupby("ticker").gross_price_USD.sum().sort_values()
            opp=opportunity[(opportunity.account_id==policy)&(opportunity.side==side)&(opportunity.design=="CONTINUOUS")]
            e=events[(events.account_id==policy)&(events.side==side)&(events.design=="CONTINUOUS")]
            profiles+=["",f"Across {int(opp.scheduled.sum())} scheduled selection days, {int(opp.scheduled_no_signed_native_candidate.sum())} produced no native candidate on this side. The trace contains {len(e)} opening episodes and {int((~e.closed).sum())} terminal open positions. The largest and smallest ticker price contributions were {sd.index[-1]} {money(sd.iloc[-1])} and {sd.index[0]} {money(sd.iloc[0])}. Ticker price contributions precede signed actions and costs.",
                       "", "The largest adverse daily marks were "+", ".join(f"{r['date']} ({money(r[side+'_net'])})" for r in dd.to_dict("records"))+".",
                       "", f"One-way filled turnover totaled ${d.turnover_USD.sum():,.0f}. Commission, spread, impact and borrow were ${d.commission.sum():,.0f}, ${d.spread.sum():,.0f}, ${d.impact.sum():,.0f} and ${d.borrow.sum():,.0f}, respectively."]
            high=p[p.state.eq("ELEVATED_RELATIVE_VOL")].iloc[0]
            st=stops[stops.account_id.eq(policy)&stops.side.eq(side)&stops.period.eq("FULL")&stops.state.eq("ELEVATED_RELATIVE_VOL")]
            if high.N_active_days:
                names=stock[(stock.period=="FULL")&(stock.account_id==policy)&(stock.side==side)&(stock.state=="ELEVATED_RELATIVE_VOL")&(stock.view=="HELD_STATE")].sort_values("gross_price_USD")
                profiles+=["",f"On {high.N_active_days} elevated-volatility invested days, gross price P&L was {money(high.gross_price_USD)}, signed actions {money(high.signed_actions_USD)}, and costs ${high.total_cost_USD:,.0f}. Net was {money(high.net_USD)}. The weakest ticker price contribution was {names.iloc[0].ticker} ({money(names.iloc[0].gross_price_USD)}). Of {int(st.N_closed.sum())} resolved elevated-volatility **entries**, {int(st.N_stop.sum())} closed through a stop. Those exits may have occurred under another state."]
            else: profiles+=["","Elevated volatility had no invested days on this side."]
            held=p[(p.axis=="direction")&(p.N_complete_stock_holds>0)]
            if len(held):
                signed=np.average(held.mean_signed_log_full_holds,weights=held.N_complete_stock_holds)
                adj=np.average(held.mean_signed_beta_adjusted_full_hold_log,weights=held.N_complete_stock_holds)
                profiles+=["",f"Across {int(held.N_complete_stock_holds.sum())} complete stock-episode sessions without fills, mean side-signed stock log return was {pct(signed)}. Removing the panel move times the fixed pre-entry stock beta gave {pct(adj)}. These equally weighted observations overlap. The funded result above includes fees, intraday fills and actual share sizes."]
            rev=p[p.state.eq("REVERSAL_LIKE_ACF")].iloc[0]
            profiles+=["",f"The reversal-like tag had {rev.N_active_days} invested side-days out of four market sessions and {rev.N_entries} entries. Its side contribution was {money(rev.net_USD)}. Every reversal-like cell falls below the held-day support rule."]
            for r in p[p.axis.isin(PRIMARY)].to_dict("records"):
                slides.append({k:r[k] for k in ["account_id","side","axis","state","N_state_days","N_active_days","dollar_exposure_days","gross_dollar_years","net_USD","net_per_exposure_year","held_support","N_entries","N_closed","N_distinct_entry_dates","N_distinct_stocks","win_rate","episode_support"]})
    overview=["# Market-state dependence of the frozen five","",
       "Five separate $100,000 accounts carried their cash and positions from January 2025 through March 2026. The 20-stock panel had 34 bearish, 159 neutral and 118 bullish prior-close sessions. Every session classified. The table measures actual dollars earned or lost while positions were held.","",*headings,"",
       "Neutral-direction days accounted for the largest supported short-side dollar loss in each of the four more active strategies. Their long sides differed. BN-D04 earned most on bearish days, M06 on bullish days, and BN-M02 and M05 on neutral days. R07 had seven longs and one short in the entire period. Its holding-day totals describe a handful of positions.","",
       "The support rule requires 20 active days and $20,000 of summed beginning-of-day exposure. Episode comparisons separately require 20 resolved entries across 20 resolved entry dates and three names. The same dollar can appear in one direction, one volatility state, and one persistence state. Read each axis separately.","",
       "The course index and archived SPY end in June 2025. The fallback is an equal-dollar price-return index of 20 surviving stocks. All 20 contributed to every measured daily return, including warm-up. The prior close was assumed available two minutes after the exchange close. Vendor publication and revision history is unobserved.","",
       "[Ten side profiles](FINDINGS_BY_STRATEGY_LONG_SHORT.md) · [Course narrative](WHEN_WE_WON_WHEN_WE_LOST.md) · [Presentation guide](PRESENTATION_GUIDE.md) · [Daily and entry denominators](account_tables/LONG_SHORT_BY_STATE_COMPARISON.csv) · [Methods](MARKET_STATE_METHODS.md) · [QA](QA_AND_RECONCILIATION.md) · [Reproduction](REPRODUCE.md)"]
    write("README.md",overview)
    write("FINDINGS_BY_STRATEGY_LONG_SHORT.md",["# Long and short results by frozen strategy","","Dollar extrema below rank only supported buckets within each axis. Percentages per exposure dollar-year use beginning-of-day notional. Entry wins use closed physical episode net. Full cohort and held-day denominators appear in the [side-by-state comparison](account_tables/LONG_SHORT_BY_STATE_COMPARISON.csv).","",*headings,*profiles])
    csv(P/"SLIDE_TABLES.csv",pd.DataFrame(slides))
    # A counted cross-state observation uses an episode once per encountered held direction.
    crossed=trans[(trans.period=="FULL")&(trans.axis=="direction")&(trans.view=="ENTRY_TO_HELD_STATE")&(trans.entry_or_prior!=trans.held_state)]
    path=pd.read_parquet(A/"PHYSICAL_EPISODE_SESSION_PATHS.parquet")
    crossed_ep=path[(path.design=="CONTINUOUS")&(path.direction!=path.entry_direction)]
    key=["account_id","ticker","entry_minute"]
    n_cross=len(crossed_ep.drop_duplicates(key));n_loss=len(crossed_ep[crossed_ep.gross_price_USD<0].drop_duplicates(key))
    active=events[events.design=="CONTINUOUS"]
    sensitivity=cond[(cond.period=="FULL")&(cond.N_active_days>=20)].groupby("feature").spearman_active_daily_net.agg(["min","max"])
    write("WHEN_WE_WON_WHEN_WE_LOST.md",["# When the frozen strategies earned and lost money","",
        "## Neutral days split the long and short results","",
        "BN-M02 longs earned $7,325 on 156 neutral-direction holding days. Its neutral-state shorts lost $3,664 on 152 invested days. For neutral-state entries, 37 of 72 resolved BN-M02 longs won, compared with 15 of 60 shorts. The similar time invested makes a simple difference in market opportunity an incomplete explanation.","",
        "M05 longs earned $3,751 on neutral days and lost $3,177 on bullish days. M06 longs earned $2,765 on bullish days. BN-D04 longs earned $2,244 on 33 bearish holding days, while its bearish-entry cohort had just 16 resolved longs. R07 shorts provide only one four-day episode. The data do not support a common directional entry rule.","",
        "## Volatility, exposure and costs","",
        "BN-M02 longs earned $5,444 in low relative volatility and lost $702 in elevated relative volatility. BN-D04 longs earned $1,281 during elevated volatility. M05 shorts lost $2,397 during low relative volatility. A volatility state that accompanied gains in one side could accompany losses in another.","",
        "M06 shorts lost $781 during persistent trends and $3,215 in choppy markets. After scaling by beginning exposure, the figures were −96.8% and −80.7% per gross exposure dollar-year. Fewer dollars lost can reflect less capital at risk. These are annualized descriptive ratios over partial exposure, not independent side returns.","",
        f"## Entry, holding and exits","",""+f"{n_cross} of {len(active)} continuous episodes were held in a different direction state from their entry. Of those episodes, {n_loss} recorded at least one adverse daily gross price mark in a different state. Net episode wins include fees, signed claims and borrow through closure. Daily ledgers assign each day's price movement and cost to that day's pre-open state.","",
        "The profile for each side separates gross price movement, signed actions and cost drag, reports adverse dates and ticker contributions, and gives the stop count among resolved elevated-volatility entries. The stop cohort and the daily loss have different time boundaries. They cannot establish that the exit rule caused the loss.","",
        "## How far the evidence travels","",
        "The lag-one correlation tag was reversal-like on four sessions and continuation-like on three. The 60-return windows overlap, and the other 304 sessions were inconclusive. A choppy path measures directional efficiency and can have little lag-one correlation. Neither measure establishes mean reversion.","",
        "The following rank correlations compare each continuous feature with net daily side P&L on active days. Ranges span sides with at least 20 active dates. A near-zero relationship can coexist with an extreme-looking threshold cell.","",
        "| Continuous feature | Lowest correlation | Highest correlation |","|---|---:|---:|",*[f"| {k} | {r['min']:.2f} | {r['max']:.2f} |" for k,r in sensitivity.iterrows()],"",
        "The accounts share dates, constituents and some signals. The window was inspected previously. A 61-session carried Q1 cannot independently confirm the 15-month finding. The fixed 240-minute LSTM forecast measures unsigned movement, while native strategy rules determine long or short direction.","",
        "[Opportunity, fill and rejection counts](account_tables/NATIVE_OPPORTUNITY_AND_FIRST_REJECTIONS.csv) · [Hold transitions](state_tables/MARKET_STATE_TRANSITIONS.csv) · [Ex-post forward outcomes](account_tables/ENTRY_STATE_FORWARD_STUDIES.csv) · [Continuous-feature sensitivity](state_tables/CONTINUOUS_FEATURE_CONDITIONALS.csv)"])
    index=pd.read_csv(P/"FIGURE_DATA_INDEX.csv")
    citations=["# Slide figure index","","Each PNG has a matching SVG. The CSV beside each figure contains its source values and cell counts.",""]
    for r in index.itertuples():
        citations.append(f"- [{r.figure}](../figures/{r.figure}.png) · [SVG](../figures/{r.figure}.svg) · [Chart data](chart_data/{r.data})")
    write("presentation_assets/SLIDE_FIGURE_INDEX.md",citations)
    write("PRESENTATION_GUIDE.md",["# Presenting the market-state evidence","",
      "1. Open with figure 01. Show the 20-stock panel and point to the April 2025 drawdown. Explain that each day's color was known by the morning open. The line shows the subsequent close.",
      "2. Place figures 02 and 03 next to one another. Read one policy across directions before comparing long and short rows. Quote the dollars alongside invested days. For R07, say seven long episodes and one short episode.",
      "3. Use figures 04–06 to compare market volatility, persistence and capital committed. For M06 shorts, the ranking by dollars differs from the ranking by exposure-normalized loss.",
      "4. Figure 07 asks a different question. It follows trades opened in a state through closure. Use the resolved count beside each percentage. Gray cells lack sufficient support.",
      "5. Figure 09 splits the same account into 2025 and carried Q1. For a fresh start, use the explicitly labeled Q1_FRESH tables. Figure 10 explains how a trade can contribute dollars across states.",
      "6. Close with the panel and sample limitations. The states describe a previously inspected period. The analysis estimates no prospective timing advantage.","",
      "[Slide table](presentation_assets/SLIDE_TABLES.csv) · [All figures and chart data](presentation_assets/SLIDE_FIGURE_INDEX.md) · [Selected images for slides](presentation_assets/slide_figures/)"])

