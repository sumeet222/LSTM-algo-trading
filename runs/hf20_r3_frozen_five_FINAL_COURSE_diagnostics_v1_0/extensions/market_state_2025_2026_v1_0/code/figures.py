"""Render course figures only from canonical, saved display datasets."""
from pathlib import Path
import shutil
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors as colors
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd
from inputs import A, IDS, S, SIDES, X, csv
from states import AXES

F=X/"figures"
P=X/"presentation_assets"
DATA=P/"chart_data"
SHORT=dict(zip(IDS,["R07","BN-D04","M05","M06","BN-M02"]))
LABEL=dict(zip(AXES["direction"]+AXES["volatility"]+AXES["persistence"],
               ["Bearish","Neutral","Bullish","Low vol","Normal vol","Elevated vol","Choppy","Mixed","Persistent"]))
FIGS=["01_MARKET_STATE_TIMELINE","02_5_STRATEGIES_LONG_PNL_BY_DIRECTION","03_5_STRATEGIES_SHORT_PNL_BY_DIRECTION",
      "04_LONG_SHORT_PNL_BY_VOLATILITY","05_LONG_SHORT_PNL_BY_PERSISTENCE","06_EXPOSURE_NORMALIZED_SIDE_RETURN_BY_STATE",
      "07_ENTRY_STATE_EPISODE_WINRATE_AND_N","08_DIRECTION_X_VOLATILITY_WITH_SUPPORT","09_STATE_ATTRIBUTION_2025_VS_2026Q1",
      "10_STATE_TO_STATE_HOLD_TRANSITIONS"]
INK="#172f3b";GRAY="#f0f1ef"
def figure(title,subtitle):
    fig=plt.figure(figsize=(15,8.45),facecolor="white")
    fig.text(.035,.95,title,fontsize=24,fontweight="bold",color=INK,va="top")
    fig.text(.036,.878,subtitle,fontsize=12,color="#41545d",va="top")
    return fig

def save(fig,name,note):
    fig.text(.036,.047,note,fontsize=10,color="#3a5059",va="bottom")
    for suffix in ["png","svg"]:
        fig.savefig(F/(name+"."+suffix),dpi=125,metadata={"Date":None} if suffix=="svg" else {})
    plt.close(fig)

def cellplot(ax,data,rows,cols,mode,limit=None):
    ax.set(xlim=(0,len(cols)),ylim=(len(rows),0))
    ax.set_xticks(np.arange(len(cols))+.5,cols,fontsize=10)
    ax.set_yticks(np.arange(len(rows))+.5,rows,fontsize=10)
    ax.xaxis.tick_top();ax.tick_params(length=0,pad=7)
    for spine in ax.spines.values():spine.set_visible(False)
    lookup={(v.row,v.col):v for v in data.itertuples()}
    observed=data.loc[data.support&data.value.notna(),"value"]
    cap=limit or (max(observed.abs().max(),1) if len(observed) else 1)
    for i,row in enumerate(rows):
        for j,col in enumerate(cols):
            v=lookup.get((row,col))
            if v is None: continue
            supported=bool(v.support) and pd.notna(v.value)
            val=float(v.value)
            fill=GRAY
            if supported:
                hue="#19817b" if val>=0 else "#c26946"
                weight=.15+.60*min(abs(val)/cap,1)
                red,green,blue=colors.to_rgb(hue)
                fill=colors.to_hex((1-weight+weight*red,1-weight+weight*green,1-weight+weight*blue))
            ax.add_patch(Rectangle((j,i),1,1,fc=fill,ec="white",lw=2))
            if pd.isna(val): label="—"
            elif mode=="usd": label=f"${val:,.0f}" if val>=0 else f"−${-val:,.0f}"
            elif mode=="count":label=f"{val:.0f}"
            else:label=f"{val:.1%}"
            ax.text(j+.5,i+.38,label,ha="center",va="center",fontsize=11,color=INK,weight="bold" if supported else "normal")
            ax.text(j+.5,i+.72,str(v.annotation),ha="center",va="center",fontsize=8,color="#344953")

def charts():
    DATA.mkdir(exist_ok=True)
    plt.rcParams.update({"font.family":"DejaVu Sans","svg.hashsalt":"markets2025","axes.spines.top":False,"axes.spines.right":False})
    states=pd.read_csv(S/"MARKET_STATES_ASOF_DAILY.csv")
    proxy=pd.read_csv(S/"MARKET_PROXY_DAILY.csv")
    data=states.merge(proxy[["date","price_index"]],on="date")
    name=FIGS[0]
    csv(DATA/(name+".csv"),data)
    data=pd.read_csv(DATA/(name+".csv"))
    fig=figure("Market conditions across 311 trading sessions","Prior-close states at the XNYS open  •  January 2025 through March 2026  •  20-stock equal-weight price index")
    grid=fig.add_gridspec(4,1,left=.12,right=.83,top=.79,bottom=.16,height_ratios=[3,1,1,1],hspace=.28)
    ax=fig.add_subplot(grid[0,0]);ax.plot(np.arange(len(data)),data.price_index,color="#205c72",lw=2)
    ax.set_ylabel("Index level");ax.set_xlim(-.5,len(data)-.5);ax.tick_params(bottom=False,labelbottom=False)
    palette=["#c98361","#d4dcd9","#46978d"]
    for i,axis in enumerate(["direction","volatility","persistence"],1):
        ax=fig.add_subplot(grid[i,0])
        ax.imshow([[AXES[axis].index(v) if v in AXES[axis] else 3 for v in data[axis]]],cmap=colors.ListedColormap([*palette,"#3a3938"]),vmin=0,vmax=3,aspect="auto",interpolation="nearest")
        ax.set_yticks([]);ax.set_ylabel(axis.title(),rotation=0,ha="right",va="center")
        for n,s in enumerate(AXES[axis]):
            ax.text(1.025,.82-.32*n,LABEL[s],transform=ax.transAxes,ha="left",va="center",fontsize=8,
                    bbox=dict(facecolor=palette[n],edgecolor="white",alpha=.96,pad=1.1))
        ix=np.arange(0,len(data),30);ax.set_xticks(ix,[s[:7] for s in data.date.iloc[ix]],fontsize=10);ax.tick_params(axis="x",length=0,labelbottom=i==3)
    save(fig,name,"Index line shows session-end prices. Color strips use only prior closes. Index base = 100 on Oct 1, 2024. Source: repaired R3 closes.")
    joint=pd.read_csv(A/"LONG_SHORT_BY_STATE_COMPARISON.csv")
    full=joint[joint.period.eq("FULL")&joint.state.isin(LABEL)].copy()
    labels=[f"{SHORT[p]} · {s.title()}" for p in IDS for s in SIDES]
    def prepare(g,metric,entry=False):
        g=g.copy();g["row"]=[f"{SHORT[p]} · {s.title()}" for p,s in zip(g.account_id,g.side)]
        g["col"]=g.state.map(LABEL);g["value"]=g[metric];g["support"]=g.episode_support.eq("SUPPORTED_DESCRIPTIVE") if entry else g.held_support.eq("SUPPORTED_DESCRIPTIVE")
        g["annotation"]=[f"n={n} closed" for n in g.N_closed] if entry else [f"{v} active d" for v in g.N_active_days]
        return g
    registry=[dict(figure=name,source="MARKET_STATES_ASOF_DAILY + MARKET_PROXY_DAILY",data=name+".csv")]
    def display(name,g,rows,cols,title,sub,mode,note,source):
        file=Path(name).name
        csv(DATA/(file+".csv"),g);obs=pd.read_csv(DATA/(file+".csv"))
        fig=figure(title,sub);ax=fig.add_axes((.15,.14,.81,.62))
        cellplot(ax,obs,rows,cols,mode);save(fig,name,note)
        registry.append(dict(figure=name,data=file+".csv",source=source))
    base="Continuous funded accounts, Jan 2025–Mar 2026  •  USD earned on days with the stated prior-close condition"
    foot="Gray = fewer than 20 active days or $20,000 beginning-exposure dollar-days. n counts active sessions. Source: R3 funded ledgers."
    for i,axis,side,title in [(1,"direction","LONG","Long-side P&L by market direction"),(2,"direction","SHORT","Short-side P&L by market direction"),
                              (3,"volatility",None,"Long and short P&L by relative volatility"),(4,"persistence",None,"Long and short P&L by trend persistence")]:
        g=prepare(full[full.axis==axis],"net_USD")
        if side: g=g[g.side==side]
        display(FIGS[i],g,[r for r in labels if side is None or r.endswith(side.title())],[LABEL[s] for s in AXES[axis]],title,base,"usd",foot,"LONG_SHORT_BY_STATE_COMPARISON")
    cols=[LABEL[s] for axis in ["direction","volatility","persistence"] for s in AXES[axis]]
    display(FIGS[5],prepare(full,"net_per_exposure_year"),labels,cols,"Net P&L per gross exposure dollar-year",
            "Continuous 15 months  •  252 × side net P&L ÷ sum of beginning-of-day absolute side exposures","pct",
            "Descriptive efficiency, not an account return. Dash = denominator below $20,000 USD-days. Gray = limited support. Source: R3 funded ledgers.","LONG_SHORT_BY_STATE_COMPARISON")
    display(FIGS[6],prepare(full[full.axis=="direction"],"win_rate",True),labels,cols[:3],"How often did entries close at a net profit?",
            "Episode cohorts by direction at submission  •  Continuous 15 months  •  Percent of resolved physical episodes","pct",
            "Gray = fewer than 20 closures, 20 distinct resolved entry dates or 3 resolved tickers. Dash = no closures. Source: parity-checked episode ledger.","LONG_SHORT_BY_STATE_COMPARISON")
    ct=pd.read_csv(A/"STATE_CROSS_TABS.csv").query("period=='FULL' and axis2=='volatility'").copy()
    ct["state"]=ct.direction
    g=prepare(ct,"net_USD");g["col"]=[LABEL[a]+"\n"+LABEL[b] for a,b in zip(g.direction,g.state2)]
    display(FIGS[7],g,labels,[LABEL[a]+"\n"+LABEL[b] for a in AXES["direction"] for b in AXES["volatility"]],"Direction and relative volatility together",
            base,"usd",foot,"STATE_CROSS_TABS")
    g=prepare(joint[joint.period.isin(["2025","Q1_CARRIED"])&joint.axis.eq("direction")&joint.state.isin(LABEL)],"net_USD")
    g["col"]=g.period.map({"2025":"2025","Q1_CARRIED":"Q1 2026"})+"\n"+g.col
    display(FIGS[8],g,labels,[p+"\n"+a for p in ["2025","Q1 2026"] for a in cols[:3]],"Where did the carried account earn its P&L?",
            "Calendar 2025 and carried Q1 2026  •  Additive side P&L in USD  •  Shorter Q1 has fewer opportunity days","usd",foot,"LONG_SHORT_BY_STATE_COMPARISON")
    tr=pd.read_csv(S/"MARKET_STATE_TRANSITIONS.csv").query("period=='FULL' and axis=='direction' and view=='ENTRY_TO_HELD_STATE'")
    g=tr.groupby(["side","entry_or_prior","held_state"],as_index=False)[["N_episodes","N_episode_sessions"]].sum()
    grid=pd.MultiIndex.from_product([SIDES,AXES["direction"],AXES["direction"]],names=["side","entry_or_prior","held_state"]).to_frame(index=False)
    g=grid.merge(g,how="left").fillna(0)
    g["row"]=g.side.str.title()+" · entered "+g.entry_or_prior.map(LABEL);g["col"]=g.held_state.map(LABEL)
    g["value"]=g.N_episodes;g["support"]=True;g["annotation"]=[f"{int(n)} episode-days" for n in g.N_episode_sessions]
    display(FIGS[9],g,list(g.row.unique()),cols[:3],"Positions often outlasted their entry state",
            "Number of physical episodes observed in each held direction  •  Five continuous accounts  •  Jan 2025–Mar 2026","count",
            "Rows may count an episode under several held states. Counts pool descriptive activity across accounts. Source: position lifetimes and prior-close states.","MARKET_STATE_TRANSITIONS")
    for policy in IDS:
        g=prepare(full[full.account_id==policy],"net_USD")
        file=policy+"_side_profile";name="five_strategy_panels/"+file
        csv(DATA/(file+".csv"),g);obs=pd.read_csv(DATA/(file+".csv"))
        fig=figure(policy,"P&L earned on state days, USD  •  Continuous funded account, Jan 2025–Mar 2026  •  Cells show dollars and invested days")
        types=["direction","volatility","persistence"];rows=["Direction","Relative volatility","Persistence"]
        vmax=max(obs.value.abs().max(),1)
        for i,side in enumerate(SIDES):
            ax=fig.add_axes((.13+i*.47,.23,.34,.46));sub=obs[obs.side==side].copy()
            sub["row"]=sub.axis.map(dict(zip(types,rows)));sub["col"]=[str(AXES[axis].index(s)) for axis,s in zip(sub.axis,sub.state)]
            cellplot(ax,sub,rows,["0","1","2"],"usd",vmax)
            ax.set_xticks([]);ax.set_title(side,pad=15,color=INK,fontsize=15)
        fig.text(.13,.13,"Left to right by row: Bearish / Neutral / Bullish      ·      Low / Normal / Elevated volatility      ·      Choppy / Mixed / Persistent",fontsize=11)
        save(fig,name,foot);registry.append(dict(figure=name,data=file+".csv",source="LONG_SHORT_BY_STATE_COMPARISON"))
    for name in [FIGS[i] for i in [0,1,2,5,6,8]]:
        for ext in ["png","svg"]:shutil.copyfile(F/(name+"."+ext),P/"slide_figures"/(name+"."+ext))
    csv(P/"FIGURE_DATA_INDEX.csv",pd.DataFrame(registry))

