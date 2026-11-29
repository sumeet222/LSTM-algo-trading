"""Compact research figures from the frozen tables, with explicit sampling units."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .contract import OUT,ARMS,POLICIES
from .forensics import panel

COLORS=["#1b3446","#858b91","#087f76","#c25a30"]
NAMES=[p["id"] for p in POLICIES]
POL=[p["account_id"] for p in POLICIES]
FIG=OUT/"PRESENTATION_FIGURES"
INDEX=[]


def finish(fig,name,title,caption):
    fig.suptitle(title,x=.07,y=.97,ha="left",fontsize=15,fontweight="bold",color="#193a48")
    fig.text(.07,.025,caption,fontsize=8,color="#405662")
    fig.tight_layout(rect=(.035,.08,.985,.90))
    fig.savefig(FIG/(name+".png"),dpi=150);plt.close(fig)
    INDEX.append(f"- [{title}]({name}.png) — {caption}")


def run():
    plt.rcParams.update({"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.18,"axes.axisbelow":True})
    d=panel("daily");w=pd.read_csv(OUT/"WEEKLY_QUORUM.csv");d["year"]=d.date.str[:4]
    fig,axs=plt.subplots(6,1,figsize=(10,8))
    for ax,(year,g) in zip(axs,d.groupby("year"),strict=True):
        counts=g.groupby("date")[["atr_r0","atr_r2","atr_r3","score_r0","score_r2"]].count().T
        ax.imshow(counts.to_numpy(),vmin=0,vmax=20,aspect="auto",cmap="viridis",extent=(0,len(counts.columns),4.5,-.5))
        ax.set_xlim(0,253);ax.set_ylabel(year,rotation=0,labelpad=22);ax.set_yticks([0,2,4],["ATR strict","ATR R3","Channel R2"],fontsize=7)
    axs[-1].set_xlabel("XNYS sessions from start of year")
    finish(fig,"01_session_heatmap","Daily support across 20 stocks","Rows within each year: ATR strict / R2 / R3, channel strict / R2. Dark = 0 names, yellow = 20. Q1 ends March 31.")
    fig,axs=plt.subplots(2,1,figsize=(10,5.2),sharex=True)
    for ax,col,color in zip(axs,w.columns[1:],(COLORS[0],COLORS[2]),strict=True):
        ax.plot(pd.to_datetime(w.date),w[col],lw=1,color=color);ax.axhline(10,ls="--",color="#b15d3f");ax.set_ylabel("Names");ax.set_title(col.replace("_"," "),loc="left",fontsize=10)
    finish(fig,"02_weekly_quorum","BN-D04 weekly channel coverage","Each point is one scheduled weekly selection. The dashed line is the frozen ten-name minimum.")
    a=pd.read_csv(OUT/"YEARLY_SOURCE_SUMMARY.csv")
    fig,ax=plt.subplots(figsize=(9,4.4));x=np.arange(len(a))
    for j,(lab,col,total) in enumerate([("Invalid minutes","valid","scheduled"),("Incomplete channel windows","score_r0","stock_sessions"),("Incomplete ATR windows","atr_r0","stock_sessions")]):
        ax.bar(x+(j-1)*.24,100*(1-a[col]/a[total]),.24,label=lab,color=COLORS[[1,2,3][j]])
    ax.set_xticks(x,["2021","2022","2023","2024","2025","2026 Q1"]);ax.set_ylabel("Unavailable (%)");ax.legend(frameon=False)
    finish(fig,"03_amplification","Small minute gaps disable many later windows","Minute denominator is scheduled stock-minutes. Window denominator is daily stock reviews.")
    cov=pd.read_csv(OUT/"ORIGINAL_VS_RECOVERED_COVERAGE.csv")
    ctr=pd.read_csv(OUT/"counters_R0_CONTINUOUS.csv").query("year==2025").set_index("policy").reindex(POL).fillna(0)
    flat=cov.query("year==2025 and treatment=='R0' and design=='CONTINUOUS'").groupby("policy").sum(numeric_only=True).reindex(POL)
    fig,ax=plt.subplots(figsize=(9,4.8));x=np.arange(5)
    for j,(lab,val) in enumerate([("All protection vetoes",ctr.ATR_OR_MOMENTUM_MISSING),("Flat entry vetoes",flat.unique_first_protection_veto),("New episodes",flat.first_fills)]):
        ax.bar(x+(j-1)*.24,val,.24,label=lab,color=COLORS[[0,3,2][j]])
    ax.set_xticks(x,NAMES);ax.set_ylabel("2025 events");ax.legend(frameon=False)
    finish(fig,"04_entry_veto","Which protection vetoes were new-entry attempts?","All vetoes include attempted increases. New episodes count first physical fills in the original continuous books.")
    summ=cov.query("design=='CONTINUOUS'").groupby("treatment").sum(numeric_only=True).reindex(ARMS)
    fig,ax=plt.subplots(figsize=(8,4.6));x=np.arange(4)
    ax.bar(x-.18,summ.newly_eligible,.36,color=COLORS[0],label="Newly source eligible");ax.bar(x+.18,summ.newly_eligible_fills,.36,color=COLORS[2],label="First fills from those candidates")
    ax.set_xticks(x,ARMS);ax.set_ylabel("Signed policy × ticker × review events");ax.legend(frameon=False)
    finish(fig,"05_recovery_funnel","From source eligibility to funded entry","Continuous accounts, 2025 through Q1 2026. Already-held names and later rejections can be source eligible.")
    accounts=pd.read_csv(OUT/"ACCOUNT_COMPARISON.csv");comb=accounts.query("period=='COMBINED'")
    fig,axs=plt.subplots(3,2,figsize=(11,8),sharex=True);axs=axs.ravel();axs[-1].axis("off")
    for arm,color in zip(ARMS,COLORS,strict=True):
        nav=pd.read_parquet(OUT/f"ledger_{arm}_CONTINUOUS.parquet")
        for ax,pol in zip(axs,POL):
            data=nav[nav.policy==pol];ax.plot(pd.to_datetime(data.date),data.nav.astype(float)/1000,lw=1.4,ls=":" if arm=="R1" else "-",label=arm,color=color);ax.set_title(pol,fontsize=10,loc="left");ax.tick_params(axis="x",rotation=20,labelsize=8);ax.set_ylabel("NAV ($k)")
    axs[0].legend(ncol=4,fontsize=7,frameon=False)
    finish(fig,"06_funded_nav","Five separately funded policy paths","Simulated $100,000 per book. R0 and R1 coincide. Positions and financing carry across the year boundary.")
    fig,ax=plt.subplots(figsize=(9,4.6));x=np.arange(5)
    for j,arm in enumerate(["R0","R2","R3"]):
        q=comb[comb.treatment==arm].set_index("policy").reindex(POL)
        ax.bar(x+(j-1)*.24,q.max_drawdown*100,.24,label=arm,color=COLORS[[0,2,3][j]])
    ax.set_xticks(x,NAMES);ax.set_ylabel("Maximum drawdown (%)");ax.legend(frameon=False)
    finish(fig,"07_drawdown","Deeper drawdowns after recovery","Peak-to-trough daily NAV, continuous simulation through March 2026. R1 equals R0.")
    fig,axs=plt.subplots(1,3,figsize=(10,4.7),sharey=True)
    for ax,arm in zip(axs,["R0","R2","R3"],strict=True):
        q=comb[comb.treatment==arm].set_index("policy").reindex(POL);x=np.arange(5)
        ax.barh(x-.18,q.long_net,.36,label="Long",color=COLORS[2]);ax.barh(x+.18,q.short_net,.36,label="Short",color=COLORS[3]);ax.axvline(0,lw=.6,color="black");ax.set_title(arm);ax.set_yticks(x,NAMES);ax.set_xlabel("Net dollars")
    axs[0].legend(frameon=False)
    finish(fig,"08_side_pnl","Long and short contributions after costs","Full continuous simulated paths. Each side includes its allocated price change, actions and costs.")
    fig,ax=plt.subplots(figsize=(8,4.8))
    for j,pol in enumerate(POL):
        q=comb[comb.policy==pol].set_index("treatment").loc[["R0","R2","R3"]]
        ax.plot(100*q.mean_RTH_gross,q.net_USD,marker=["o","^","s","d","v"][j],label=NAMES[j])
    ax.axhline(0,color="black",lw=.6);ax.set_xlabel("Mean regular-hours gross exposure (%)");ax.set_ylabel("Net P&L (USD)");ax.legend(frameon=False,fontsize=8)
    finish(fig,"09_exposure","More exposure produced different outcomes by policy","Connected points follow R0, R2, R3 for each continuous book. R1 equals R0.")
    events=pd.read_csv(OUT/"NEWLY_RECOVERED_ENTRIES.csv").query("design=='CONTINUOUS' and filled==True")
    fig,axs=plt.subplots(1,2,figsize=(9,4.2),sharey=True)
    for ax,arm in zip(axs,["R2","R3"],strict=True):
        for side,lab,col in [(1,"Long",COLORS[2]),(-1,"Short",COLORS[3])]:
            q=events[(events.treatment==arm)&(events.side==side)]
            means=[q["signed_return_"+str(h)].mean()*100 for h in [240,1,5,10]]
            ax.plot(range(4),means,marker="o",label=lab,color=col)
        ax.set_xticks(range(4),["240m","1 sess.","5 sess.","10 sess."]);ax.set_title(arm);ax.axhline(0,color="black",lw=.7)
    axs[0].set_ylabel("Mean signed price return (%)");axs[0].legend(frameon=False)
    finish(fig,"10_recovered_returns","Price movement after newly eligible fills","Ex-post scheduled endpoints, censored at the data frontier. Independent of stop exits and costs. Counts in EVENT_STUDY.csv.")
    e=pd.read_parquet(OUT/"MASKED_REFERENCE.parquet");s=d[(d.date<"2025")&d.atr_r0.notna()&d.stat_estimate.notna()]
    fig,axs=plt.subplots(1,2,figsize=(9,4.3))
    axs[0].hist((100*e.atr_rel.dropna()),bins=40,log=True,color=COLORS[2]);axs[0].set_xlabel("Masked R2 ATR error (%)");axs[0].set_ylabel("Supported cases (log)")
    axs[1].hexbin(s.atr_r0/s.prior_close*100,s.stat_estimate/s.prior_close*100,gridsize=45,bins="log",cmap="viridis");axs[1].plot([0,10],[0,10],color=COLORS[3],lw=1)
    axs[1].set_xlabel("Observed ATR (% of prior close)");axs[1].set_ylabel("As-of R3 estimate (%)")
    finish(fig,"11_proxy_error","A partial range and a statistical scale have different errors","2021–2024. Left: masked complete sessions. Right: strictly earlier pooled calibration on original observable targets.")
    (FIG/"FIGURE_INDEX.md").write_text("# Stage I figures\n\n"+"\n".join(INDEX)+"\n")


if __name__=="__main__":
    run()
