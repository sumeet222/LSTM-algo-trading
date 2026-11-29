"""Compact slide figures and exact chart source mappings."""
from authority import *
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as md
COL=["#115d87","#ca702e","#28805b","#805394"]
LABEL=["S2-C","Equal","Rolling","EWMA"]
def run():
    assert (E/"G2.json").exists()
    plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"axes.axisbelow":True,"grid.alpha":.15,"svg.fonttype":"none","svg.hashsalt":"hf20-sizing-controls"})
    nav=pd.read_parquet(X/"DAILY_NAV_ALL_ARMS.parquet");nav["date"]=pd.to_datetime(nav.date)
    c=pd.read_csv(X/"ACCOUNT_PERIOD_SCORECARD.csv").query('period=="LATER"')
    sz=pd.read_csv(X/"SIZING_EXPOSURE_TURNOVER.csv").query('period=="LATER"')
    figures=[]
    def save(fig,n,title,table,cap,design="CONTINUOUS"):
        fig.suptitle(title,x=.06,y=.99,ha="left",fontweight="bold",fontsize=16,color="#1f3243")
        fig.text(.05,.012,"HF20 R3   •   "+cap,fontsize=8,color="#33485b",wrap=True)
        fig.tight_layout(rect=(.015,.055,.99,.945))
        for ext in ("png","svg"):
            fig.savefig(X/"figures"/(n+"."+ext),dpi=175,bbox_inches="tight",metadata=({"Date":None,"Title":title} if ext=="svg" else {"Title":title}))
        plt.close(fig);figures.append(dict(figure=n,title=title,caption=cap,source=table,design=design,png="figures/"+n+".png",svg="figures/"+n+".svg",account_ids=";".join(f"{p}_{arm}__{design}" for p in IDS for arm in ALL)))
    for n,title,design,field in [("01_equity_curves_continuous_by_strategy","Funded NAV through March 2026","CONTINUOUS","nav"),("02_underwater_drawdowns_by_strategy","Drawdown from each book’s previous peak","CONTINUOUS","drawdown"),("07_q1_fresh_equity_curves","Fresh Q1 accounts · January to March 2026","FRESH","nav")]:
        fig,axes=plt.subplots(2,3,figsize=(13.5,7.4));arr=axes.ravel()
        for ax,p in zip(arr,IDS):
            for arm,label,color in zip(ALL,LABEL,COL):
                g=nav[(nav.design==design)&(nav.policy==p)&(nav.sizing==arm)]
                y=g[field].astype(float)*(100 if field=="drawdown" else .001)
                ax.plot(g.date,y,color=color,label=label,lw=1.5)
            loc=md.AutoDateLocator(minticks=3,maxticks=5);ax.xaxis.set_major_locator(loc);ax.xaxis.set_major_formatter(md.ConciseDateFormatter(loc));ax.set_title(p);ax.set_ylabel("Drawdown (%)" if field=="drawdown" else "NAV (USD thousands)")
        arr[-1].axis("off");h,l=arr[0].get_legend_handles_labels();arr[-1].legend(h,l,loc="center",frameon=False)
        save(fig,n,title,"DAILY_NAV_ALL_ARMS.parquet",("311 continuous" if design=="CONTINUOUS" else "61 fresh Q1")+" sessions per separately funded $100,000 account. Daily marked balances include costs and open positions.",design)
    def group_bars(ax,df,field,factor):
        pos=np.arange(5)
        for i,(arm,label,color) in enumerate(zip(ALL,LABEL,COL)):
            g=df[df.sizing==arm].set_index("policy").reindex(IDS)
            ax.bar(pos+(i-1.5)*.2,g[field]*factor,.195,color=color,label=label)
        ax.set_xticks(pos,[p.split("_")[0] for p in IDS]);ax.axhline(0,color="#666",lw=.6)
    fig,axes=plt.subplots(3,1,figsize=(10,9))
    for ax,(k,unit,factor) in zip(axes,[("net_return","15-month net return (%)",100),("annualized_Sharpe","Annualized Sharpe",1),("max_drawdown","Maximum drawdown (%)",100)]):group_bars(ax,c,k,factor);ax.set_ylabel(unit)
    axes[0].legend(ncol=4,fontsize=9);save(fig,"03_net_return_sharpe_dd_comparison","Returns, volatility-adjusted performance and drawdowns","ACCOUNT_PERIOD_SCORECARD.csv","Continuous 311-session books. Sharpe uses all sessions and zero risk-free rate. Returns are cumulative.")
    fig,axes=plt.subplots(2,1,figsize=(10,6.5))
    for ax,(k,unit,factor) in zip(axes,[("mean_q","Mean q on proposals",1),("mean_RTH_gross","Mean gross exposure (% NAV)",100)]):group_bars(ax,sz,k,factor);ax.set_ylabel(unit)
    axes[0].legend(ncol=4);save(fig,"04_sizing_q_and_gross_exposure","The same signals produced different funded exposures","SIZING_EXPOSURE_TURNOVER.csv","311 sessions. Proposal-weighted q and regular-hours time-weighted gross have different denominators.")
    fig,axes=plt.subplots(3,1,figsize=(10,8.5))
    for ax,(k,unit) in zip(axes,[("long_net","Long contribution (USD)"),("short_net","Short contribution (USD)"),("total_cost","Total costs (USD)")]):group_bars(ax,c,k,1);ax.set_ylabel(unit)
    axes[0].legend(ncol=4);save(fig,"05_long_short_PnL_and_cost_drag","Long and short contributions after costs","ACCOUNT_PERIOD_SCORECARD.csv;LONG_SHORT_COST_ATTRIBUTION.csv","Continuous 15-month allocation. Net side P&Ls already include their costs. Cost bars show their separate total.")
    m=pd.read_csv(X/"ANNUAL_QUARTER_MONTHLY_RESULTS.csv").query('design=="CONTINUOUS" and frequency=="month"')
    wide=m.pivot(index=["policy","bucket"],columns="sizing",values="net_return")
    fig,axes=plt.subplots(3,1,figsize=(13,8.8),sharex=True);mx=max((wide.S2C_RISK-wide[arm]).abs().max()*100 for arm in ARMS)
    for ax,arm in zip(axes,ARMS):
        a=((wide.S2C_RISK-wide[arm])*100).unstack().reindex(IDS)
        im=ax.imshow(a,cmap="RdBu",vmin=-mx,vmax=mx,aspect="auto");ax.grid(False);ax.set_yticks(range(5),[p.split("_")[0] for p in IDS]);ax.set_title("S2-C minus "+arm);ax.set_xticks(range(len(a.columns)),a.columns,rotation=35,ha="right");fig.colorbar(im,ax=ax,label="Percentage points")
    save(fig,"06_monthly_relative_performance","How sizing differences varied month by month","ANNUAL_QUARTER_MONTHLY_RESULTS.csv","Paired monthly net-return differences, January 2025–March 2026. Positive values favor S2-C.")
    tab(X/"FIGURES_INDEX.csv",pd.DataFrame(figures))
if __name__=="__main__":run()
