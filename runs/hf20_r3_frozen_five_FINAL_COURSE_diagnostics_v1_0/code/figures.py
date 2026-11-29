"""Slide-sized SVG and PNG research figures with indexed chart data and units."""
from common import *
from standard import E
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import matplotlib.dates as mdates
COL=["#156e86","#c35a28","#47844c","#80518a","#344766"]
names={p:p.split("_")[0] for p in IDS}
DNAME={"DEVELOPMENT":"Development · 1,005 sessions","CONTINUOUS":"Continuous later · 311 sessions","FRESH":"Fresh Q1 · 61 sessions"}
index=[]
def finish(fig,name,title,sources,caption,policies=IDS,deep=False):
    folder=(DEEP if deep else STD)/"figures";fig.suptitle(title,fontsize=15,fontweight="bold",x=.07,ha="left",y=.985,color="#1d3240")
    fig.text(.025,.012,"HF20 R3 frozen five  ·  "+"  /  ".join(p.name for p in sources),fontsize=7,color="#475963",ha="left")
    fig.tight_layout(rect=(0,.045,1,.93))
    for ext in ("png","svg"):fig.savefig(str(folder/(name+"."+ext)),dpi=160,bbox_inches="tight",metadata=({"Title":title,"Date":None} if ext=="svg" else {"Title":title}))
    plt.close(fig);index.append(dict(name=name,title=title,png=str((folder/(name+".png")).relative_to(OUT)),svg=str((folder/(name+".svg")).relative_to(OUT)),tables=[str(p.relative_to(OUT)) for p in sources],caption=caption,policies=policies,period="2025–March 2026" if deep else "see caption"))
def axes_axes(n=1):return plt.subplots(1,n,figsize=(max(7,4*n),4),squeeze=False)
def yearaxis(ax):
    loc=mdates.AutoDateLocator(minticks=3,maxticks=6);ax.xaxis.set_major_locator(loc);ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(loc))
def bars(a,cols,title,ylabel,source,file,cap,scale=1):
    fig,ax=plt.subplots(figsize=(9,4.6));pos=np.arange(len(IDS));w=.78/len(cols)
    for j,(field,label) in enumerate(cols):
        vals=a.set_index("account_id").reindex(IDS)[field].to_numpy(float)*scale
        ax.bar(pos+(j-(len(cols)-1)/2)*w,vals,width=w,label=label,color=COL[j])
    ax.set_xticks(pos,[names[p] for p in IDS]);ax.set_ylabel(ylabel);ax.axhline(0,color="#777",lw=.7);ax.legend(frameon=False,fontsize=8,ncol=len(cols))
    finish(fig,file,title,[source],cap)
def run():
    assert (OUT/"G4.json").is_file()
    plt.rcParams.update({"font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"axes.axisbelow":True,"grid.alpha":.17,"svg.fonttype":"none","svg.hashsalt":"hf20-course"})
    nav=pd.read_parquet(T/"NAV_DAILY.parquet");nav["x"]=pd.to_datetime(nav.date)
    card=pd.read_csv(T/"FUNDED_ACCOUNT_PERIOD_SCORECARD.csv");returns=pd.read_csv(T/"MONTHLY_QUARTERLY_ANNUAL_RETURNS.csv")
    fig,axs=plt.subplots(1,3,figsize=(13,4.5))
    for ax,d in zip(axs,DESIGNS):
        for i,p in enumerate(IDS):
            a=nav[(nav.account_id==p)&(nav.design==d)];ax.plot(a.x,a.index100,color=COL[i],label=names[p],lw=1.15)
        yearaxis(ax);ax.set_title(DNAME[d]);ax.axhline(100,color="#777",ls="--",lw=.6)
    axs[0].set_ylabel("Account NAV index · initial funding = 100");axs[0].legend(fontsize=8,ncol=2)
    finish(fig,"01_funded_paths","Five separately funded accounts",[T/"NAV_DAILY.parquet"],"Daily marked NAV indexed to the original $100,000 of each account. Development, continuous later and fresh Q1 have independent starting balances. Q1 dates overlap.")
    for p in IDS:
        fig,ax=plt.subplots(2,3,figsize=(12,5.6),sharex="col",gridspec_kw={"height_ratios":[2,1]})
        for j,d in enumerate(DESIGNS):
            a=nav[(nav.account_id==p)&(nav.design==d)]
            ax[0,j].plot(a.x,a.nav.astype(float)/1000,color=COL[IDS.index(p)]);ax[0,j].axhline(100,ls="--",color="#888",lw=.7)
            ax[1,j].fill_between(a.x,a.drawdown*100,0,color="#d28765");ax[0,j].set_title(DNAME[d]);yearaxis(ax[1,j])
        ax[0,0].set_ylabel("Marked NAV ($ thousands)");ax[1,0].set_ylabel("Underwater (%)")
        finish(fig,"NAV_DD_"+names[p],p.replace("_"," · "),[T/"NAV_DAILY.parquet",T/"DRAWDOWN_SERIES.csv"],f"{p}. Daily NAV and drawdown from each account's own funding/high-water mark. Separate panels contain 1,005, 311 and 61 sessions. Cash-only days remain in the curve.",[p])
        months=returns[(returns.account_id==p)&(returns.frequency=="month")].copy()
        months["year"]=months.bucket.str[:4]+np.where(months.design=="FRESH"," fresh","");months["month"]=months.bucket.str[5:]
        wide=months.pivot(index="year",columns="month",values="net_return").reindex(columns=[f"{i:02d}" for i in range(1,13)])*100
        fig,ax=plt.subplots(figsize=(9,4.1));mx=max(.1,np.nanmax(abs(wide.to_numpy())))
        im=ax.imshow(np.ma.masked_invalid(wide),cmap="RdBu",vmin=-mx,vmax=mx,aspect="auto")
        for i in range(len(wide)):
            for j in range(12):
                v=wide.iloc[i,j]
                if pd.notna(v):ax.text(j,i,f"{v:.1f}",ha="center",va="center",fontsize=8,color="white" if abs(v)>.55*mx else "#172b36")
        ax.set_xticks(range(12),wide.columns);ax.set_yticks(range(len(wide)),wide.index);ax.grid(False);ax.set_xlabel("Calendar month");fig.colorbar(im,ax=ax,label="Funded return (%)")
        finish(fig,"monthly_"+names[p],names[p]+" monthly funded returns",[T/"MONTHLY_QUARTERLY_ANNUAL_RETURNS.csv"],f"{p}. Entries are net monthly percentages from actual prior month-end NAV. Fresh Q1 is a separate book. Blank cells are outside coverage.",[p])
    for field,title,label,factor in [("Sharpe","Daily-return Sharpe by funding period","Annualized Sharpe",1),("cagr","Geometric annualized return","252-session annualized return (%)",100),("max_drawdown","Peak-to-trough account losses","Maximum drawdown (%)",100),("mean_RTH_gross","Capital used during trading hours","Mean gross / NAV (%)",100),("turnover_per_100_sessions","Trading activity at comparable duration","Turnover ($ thousands per 100 sessions)",.001)]:
        a=card.pivot(index="account_id",columns="period",values=field).reset_index()
        bars(a,[(x,x) for x in ("DEV","2025","Q1_CARRIED","Q1_FRESH")],title,label,T/"FUNDED_ACCOUNT_PERIOD_SCORECARD.csv",field,"Five policies. Development covers 1,005 sessions, 2025 covers 250, and each Q1 covers 61. Q1 annualization has substantial sampling uncertainty. Missing bars represent undefined metrics.",factor)
    for per in ["DEV","LATER"]:
        a=card[card.period==per];cap=f"{per} funded accounts; USD over the complete window for each of five policies. Attributions share cash and financing."
        bars(a,[("long_net","Long"),("short_net","Short")],per+" · long and short net contribution","Net attributed USD",T/"FUNDED_ACCOUNT_PERIOD_SCORECARD.csv","side_"+per,cap)
        bars(a,[("commission","Commission"),("spread","Spread"),("impact","Impact"),("borrow","Borrow")],per+" · cost of trading and financing","Cost in USD",T/"FEES_AND_BORROW.csv","cost_"+per,cap)
    win=pd.read_csv(T/"LONG_SHORT_TRADE_STATS.csv")
    for field,unit,factor in [("win_rate","Profitable closed episodes (%)",100),("avg_win","Mean winning episode (net USD)",1),("avg_loss","Mean losing episode (net USD)",1)]:
        fig,axs=plt.subplots(1,3,figsize=(13,4),sharey=True)
        for ax,per in zip(axs,["DEV","LATER","Q1_FRESH"]):
            for j,side in enumerate(["LONG","SHORT"]):
                g=win[(win.period==per)&(win.side==side)].set_index("account_id").reindex(IDS)
                ax.bar(np.arange(5)+(.18 if j else -.18),g[field]*factor,.34,label=side,color=COL[j])
                for i,n in enumerate(g.N):ax.text(i+(.18 if j else -.18),.97 if j else .89,str(int(n)),transform=ax.get_xaxis_transform(),ha="center",fontsize=6,color=COL[j])
            ax.set_xticks(range(5),[names[p] for p in IDS],rotation=25);ax.set_title(per)
        axs[0].set_ylabel(unit);axs[-1].legend(loc="lower left",fontsize=7)
        finish(fig,field,unit,[T/"LONG_SHORT_TRADE_STATS.csv"],"Numbers above bars are total closed net episodes by side. Mean winners and losers are conditional on sign. Empty groups have undefined estimates. Independent DEV, continuous LATER and Q1_FRESH accounts.")
    closed=pd.read_parquet(T/"CLOSED_EPISODES.parquet")
    for d in ["DEVELOPMENT","CONTINUOUS"]:
        fig,axs=plt.subplots(1,5,figsize=(14,3.7))
        for ax,p in zip(axs,IDS):
            g=closed[(closed.design==d)&(closed.account_id==p)].net
            ax.hist(g,bins=min(30,max(3,int(np.sqrt(len(g))))),color=COL[IDS.index(p)],alpha=.8)
            for x,ls in [(0,"-"),(g.mean(),"--"),(g.median(),":")]:ax.axvline(x,color="#20252a",ls=ls,lw=1.2)
            ax.set_title(f"{names[p]}  n={len(g)}");ax.set_xlabel("Net USD")
        axs[0].set_ylabel("Closed episodes");finish(fig,"distribution_"+d,"Closed episode outcomes · "+d.title(),[T/"CLOSED_EPISODES.parquet"],"Histogram counts per closed inventory episode, five independent accounts. Solid black = zero, dashed = mean, dotted = median. Scales differ by policy; open marks excluded.")
    sc=pd.read_csv(T/"STOCK_SECTOR_CONTRIBUTION.csv");fig,axs=plt.subplots(1,2,figsize=(12,5.6),sharey=True)
    for ax,per in zip(axs,["DEV","LATER"]):
        g=sc[(sc.period==per)&(sc.dimension=="ticker")].pivot(index="name",columns="account_id",values="net").reindex(columns=IDS)
        mx=abs(g.to_numpy()).max();im=ax.imshow(g,cmap="RdBu",vmin=-mx,vmax=mx,aspect="auto");ax.set_yticks(range(len(g)),g.index,fontsize=7);ax.set_xticks(range(5),[names[p] for p in IDS]);ax.set_title(per);ax.grid(False);fig.colorbar(im,ax=ax,label="Net USD")
    finish(fig,"stock_contribution","Where each account made and lost money",[T/"STOCK_SECTOR_CONTRIBUTION.csv"],"Full-period signed stock contributions, including actions and costs, across 20 names. Two color scales reflect unequal funding windows.")
    cov=pd.read_csv(T/"ENTRY_EXIT_COVERAGE.csv");a=cov[cov.design=="CONTINUOUS"].groupby("account_id").sum(numeric_only=True).reset_index()
    bars(a,[("attempts","Flat attempts"),("first_SUBMITTED","Submitted"),("opened","Opened"),("first_missing","Missing input")],"From native entry attempt to funded position","Event count",T/"ENTRY_EXIT_COVERAGE.csv","entry_funnel","Continuous later accounts, five policies. Missing input is the first reason for rejection. Submitted and opened are nested counts; they must not be added.")
    bars(a,[("fills_EXACT_ORIGINAL","Exact"),("fills_OBSERVED_DAY_PROXY","Observed day"),("fills_STAT_ATR_PROXY","Statistical")],"ATR available at the first funded fill","Opening episodes",T/"DATA_QUALITY_AND_FALLBACK_USAGE.csv","atr_quality","Continuous 2025–March 2026. Each actual opening is counted once by entry-time ATR source. Conditional differences can reflect stock and date selection.")
    model=pd.read_csv(T/"FORECAST_MAGNITUDE_SKILL.csv");ms=model[model.period.astype(str).isin([str(y) for y in range(2021,2027)])]
    fig,axs=plt.subplots(1,2,figsize=(10,4.4));x=np.arange(len(ms))
    axs[0].plot(x,100*ms.mean_pred,"o-",label="Predicted");axs[0].plot(x,100*ms.mean_actual,"s--",label="Realized");axs[0].legend();axs[0].set_ylabel("Absolute endpoint log return × 100")
    axs[1].bar(x,ms.rank_IC,color=COL[0]);axs[1].set_ylabel("Mean origin magnitude rank IC")
    for ax in axs:ax.set_xticks(x,ms.period,rotation=20)
    finish(fig,"forecast_skill","Frozen magnitude forecasts across vintages",[T/"FORECAST_MAGNITUDE_SKILL.csv"],"Matched stock-origin targets at 240 scheduled minutes. Development used F21–F24, later years used transferred F24. 2026 ends March 31. Skill is shared across policies.")
    wh=pd.read_csv(L/"WRONG_SIGN_AND_CENSORING.csv");wh=wh[(wh.design=="CONTINUOUS")&(wh.dimension=="all")]
    fig,axs=plt.subplots(1,2,figsize=(10,4.2),sharey=True)
    for ax,sg in zip(axs,["LONG","SHORT"]):
        for i,p in enumerate(IDS):
            a=wh[(wh.account_id==p)&(wh.side==sg)];ax.plot(a.h,a.wrong_sign*100,"o-",color=COL[i],label=names[p])
        ax.set_title(sg);ax.set_xticks([1,5,10,20]);ax.set_xlabel("Sessions after entry");ax.axhline(50,ls=":",color="#888")
    axs[0].set_ylabel("Nonpositive signed price return (%)");axs[1].legend(fontsize=7)
    finish(fig,"entry_sign","Entry direction at four fixed horizons",[L/"WRONG_SIGN_AND_CENSORING.csv"],"Continuous later actual openings by sign; denominator is matured exact closing marks at each horizon. Overlapping events and very small R07 samples limit inference.",deep=True)
    exi=pd.read_csv(L/"PREMATURE_VS_PROTECTIVE_EXITS.csv");grp=exi[exi.design=="CONTINUOUS"].groupby("account_id").sum(numeric_only=True).reindex(IDS)
    fig,ax=plt.subplots(figsize=(8,4));x=np.arange(5)
    for i,(key,den,name) in enumerate([("possible_premature","early_losing_eligible","Recovered by entry +10"),("possible_protective","post10_eligible","Adverse through exit +10")]):
        bar=ax.bar(x+(.18 if i else -.18),100*grp[key]/grp[den].replace(0,np.nan),.34,label=name,color=COL[i])
        ax.bar_label(bar,labels=[f"{int(n)}/{int(d)}" if d else "n=0" for n,d in zip(grp[key],grp[den])],fontsize=7,padding=2)
    ax.margins(y=.16)
    ax.set_xticks(x,[names[p] for p in IDS]);ax.set_ylabel("Fraction of eligible stops (%)");ax.legend(fontsize=8)
    finish(fig,"stop_outcomes","What happened after actual stops",[L/"PREMATURE_VS_PROTECTIVE_EXITS.csv"],"Continuous later stops. Early losing stops and all mature post-exit stops have different denominators; classifications can overlap and do not establish an alternative exit profit.",deep=True)
    states=pd.read_csv(L/"LATER_CONDITIONAL_MARKET_STATES.csv")
    fig,axs=plt.subplots(1,2,figsize=(11,4.4),sharey=True)
    for ax,sg in zip(axs,["LONG","SHORT"]):
        a=states[(states.design=="CONTINUOUS")&(states.side==sg)&(states.dimension=="future_state")]
        for i,k in enumerate(["up","down"]):
            g=a[a.group==k].set_index("account_id").reindex(IDS)
            ax.bar(np.arange(5)+(.18 if i else -.18),g.mean_entry10*100,.35,label=k,color=COL[i])
        ax.set_xticks(range(5),[names[p] for p in IDS]);ax.set_title(sg);ax.axhline(0,color="#777",lw=.7)
    axs[0].set_ylabel("Mean signed 10-session log return × 100");axs[1].legend(title="Future panel move")
    finish(fig,"market_regime","Native direction and the subsequent market",[L/"LATER_CONDITIONAL_MARKET_STATES.csv"],"Matched continuous later episodes, conditional on the subsequent ten-session panel move. This future market label was unavailable at entry.",deep=True)
    paths=pd.read_parquet(L/"REPRESENTATIVE_PATHS.parquet")
    for (p,side),g in paths.groupby(["account_id","side"]):
        groups=list(g.groupby(["entry_minute","ticker"]));fig,axs=plt.subplots(1,len(groups),squeeze=False,figsize=(max(7,4*len(groups)),3.8))
        for ax,((entry,ticker),a) in zip(axs[0],groups):
            a=a.sort_values("minute");entry_value=int(str(entry));x=(a.minute-entry_value)/1440;end=(a.exit_minute.iloc[0]-entry_value)/1440
            ax.plot(x,a.physical_close,color=COL[0],lw=1,label="Observed close");ax.step(x,a.stop,where="post",color=COL[1],ls="--",label="Stop");ax.scatter([0,end],[a.entry_price.iloc[0],a.exit_price.iloc[0]],c=["#277c54","#a12e42"],zorder=3);ax.axvline(end,lw=.7,color="#777");ax.set_title(f"{ticker} · {a.entry_date.iloc[0]}");ax.set_xlabel("Elapsed calendar days");ax.set_ylabel("Price (entry-share USD)")
        axs[0,0].legend(fontsize=7)
        finish(fig,"paths_"+names[p]+"_"+side,names[p]+" · "+str(side).lower()+" episode timelines",[L/"REPRESENTATIVE_PATHS.parquet",E/"CONTINUOUS_stops.parquet"],f"{p}, {side}, continuous later. Actual fills and hourly-sampled observed closes; lines after exit are descriptive. Cases are closed-net rank percentiles 10/50/90 or the available sparse subset.",[p],True)
    hold=pd.read_csv(T/"HOLD_DURATION_STATS.csv")
    fig,axs=plt.subplots(1,2,figsize=(11,4),sharey=True)
    for ax,per in zip(axs,["DEV","LATER"]):
        for j,res in enumerate(["WIN","LOSS"]):
            g=hold[(hold.period==per)&(hold.result.str.upper()==res)]
            for i,p in enumerate(IDS):
                subset=g[g.account_id==p]
                for marker,side,shift in [("o","LONG",-.12),("s","SHORT",.12)]:
                    val=subset[subset.side==side].sessions_p50
                    if len(val):ax.scatter(i+shift,val.iloc[0],color=COL[j],marker=marker)
        ax.set_xticks(range(5),[names[p] for p in IDS]);ax.set_title(per)
    axs[0].set_ylabel("Median completed session intervals");axs[-1].set_xlabel("Circle = long, square = short · blue = win, orange = loss")
    finish(fig,"holding_time","How long winning and losing positions stayed open",[T/"HOLD_DURATION_STATS.csv"],"Per-side median holding time for closed episodes. Development and continuous later are separate funded books.")
    q=pd.read_csv(T/"POSITION_SIZING_Q_AND_CAPS.csv")
    for field,title in [("mean_q","Mean frozen multiplier at entry proposals"),("fraction_reduced_among_submitted","Submitted proposals reduced by capacity")]:
        fig,axs=plt.subplots(1,2,figsize=(11,4),sharey=True)
        for ax,per in zip(axs,["DEV","LATER"]):
            for j,side in enumerate(["LONG","SHORT"]):
                g=q[(q.period==per)&(q.side==side)].set_index("account_id").reindex(IDS)
                ax.bar(np.arange(5)+(j-.5)*.35,g[field],.34,label=side,color=COL[j])
            ax.set_xticks(range(5),[names[p] for p in IDS]);ax.set_title(per)
        axs[0].set_ylabel("Multiplier" if field=="mean_q" else "Fraction of submitted proposals");axs[1].legend()
        finish(fig,field,title,[T/"POSITION_SIZING_Q_AND_CAPS.csv"],"Five independent policies, DEV and continuous LATER. Undefined support is blank. Counts and denominators are in the sizing table.")
    yrs=returns[returns.frequency=="year"].copy()
    yrs["panel"]=yrs.bucket.astype(str)+np.where(yrs.design=="FRESH"," fresh","")
    wide=yrs.pivot(index="panel",columns="account_id",values="net_return").reindex(columns=IDS)
    fig,ax=plt.subplots(figsize=(10,4.3))
    for j,p in enumerate(IDS):ax.bar(np.arange(len(wide))+(j-2)*.15,wide[p]*100,.145,label=names[p],color=COL[j])
    ax.set_xticks(range(len(wide)),wide.index)
    ax.set_xlabel("2026 ends March 31 · fresh Q1 is separate");ax.set_ylabel("Funded return (%)");ax.axhline(0,lw=.7,color="#777");ax.legend(ncol=5,fontsize=8)
    finish(fig,"calendar_returns","Funded calendar returns for the five accounts",[T/"MONTHLY_QUARTERLY_ANNUAL_RETURNS.csv"],"Actual marked returns over each calendar year or supported quarter. 2026 shows carried and fresh Q1 separately. Annual bars use their preceding session NAV.")
    cal=pd.read_csv(T/"FORECAST_CALIBRATION_AND_BASELINES.csv")
    fig,ax=plt.subplots(figsize=(7,4.2))
    for period in ["Development","Later pooled"]:
        a=cal[(cal.analysis=="LSTM_CALIBRATION_BINS")&(cal.period==period)].sort_values("bin")
        ax.plot(a.mean_pred*100,a.mean_actual*100,"o-",label=period)
    ax.axline((0,0),slope=1,color="#888",ls=":");upper=max(float(cal.mean_actual.max()),float(cal.mean_pred.max()))*108;ax.set_xlim(0,upper);ax.set_ylim(0,upper);ax.set_aspect("equal",adjustable="box");ax.legend();ax.set_xlabel("Mean forecast magnitude (%)");ax.set_ylabel("Mean realized magnitude (%)")
    finish(fig,"forecast_calibration","Realized versus forecast magnitude in fixed bins",[T/"FORECAST_CALIBRATION_AND_BASELINES.csv"],"Frozen S2-C across all supported tickers and slots. Development and later are measured on 80,260 and 42,675 matched stock-origins. Fixed development bin edges; diagonal denotes equal mean magnitudes.")
    dump(OUT/"FIGURE_DATA.json",index)
if __name__=="__main__":run()
