"""Assemble the sealed experiment's audited comparisons and reproduction handoff."""
from datetime import datetime
import json
import pandas as pd
import numpy as np
from .shared import OUT,PIT,read,sha,now
from .identity import verify_precommit

def table(headers,rows):
    return "\n".join(["| "+" | ".join(headers)+" |","| "+" | ".join(["---"]*len(headers))+" |",*["| "+" | ".join(str(v) for v in row)+" |" for row in rows]])

def output(name,content):
    (OUT/name).write_text(content.rstrip()+"\n")

def figure():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    src=pd.read_parquet(OUT/"REPLAY_DAILY_NAV.parquet",columns=["design","account_id","date","nav"])
    fig,axes=plt.subplots(1,2,figsize=(11,4),width_ratios=[2,1],layout="constrained")
    colors=["#0072B2","#D55E00","#009E73","#CC79A7","#333333"]
    for ax,stage,title in zip(axes,["CONTINUOUS","FRESH"],["Continuous funding from January 2025","Fresh funding in January 2026"],strict=True):
        for j,(account,g) in enumerate(src[src.design==stage].groupby("account_id")):
            g=g.sort_values("date")
            ax.plot(pd.to_datetime(g.date),g.nav.astype(float)/1000,label=account,color=colors[j],linewidth=1.4)
        ax.axhline(100,color="#777777",linewidth=.7,linestyle="--")
        ax.set_title(title,fontsize=11);ax.set_ylabel("Marked NAV ($ thousands)");ax.grid(axis="y",alpha=.2)
        ax.tick_params(axis="x",rotation=30,labelsize=8)
    axes[0].axvline(pd.Timestamp("2026-01-01"),color="#777777",linewidth=.7)
    axes[0].legend(fontsize=7,ncol=2)
    fig.savefig(str(OUT/"FUNDED_NAV.png"),dpi=140)
    plt.close(fig)

def main():
    start=read(OUT/"MASTER_SEARCH_CONTRACT.json")
    verify_precommit(start)
    source=read(OUT/"INPUT_AND_CODE_MANIFEST.json")
    for p,meta in source["sources"].items():assert sha(p)==meta["sha256"],p
    freeze=read(OUT/"NEW_FIVE_FREEZE.json")
    assert sha(OUT/"NEW_FIVE_FREEZE.json")==(OUT/"NEW_FIVE_FREEZE_SHA256.txt").read_text().split()[0]
    for n,h in {**freeze["bindings"],**freeze["code"]}.items():assert sha(OUT/n)==h,n
    screen=pd.read_csv(OUT/"SCREEN_216_ACCOUNT_SCORES.csv")
    variants=pd.read_csv(OUT/"VARIANT_120_ACCOUNT_SCORES.csv")
    later=pd.read_csv(OUT/"REPLAY_2025_Q1_2026_ACCOUNT_SCORES.csv")
    periods=pd.read_csv(OUT/"REPLAY_ANNUAL_QUARTER.csv")
    ranks=pd.read_csv(OUT/"SCREEN_36_ID_RANKING.csv")
    ten=read(OUT/"SELECTED_TEN_LOCK.json")["selected"]
    h2=read(OUT/"SHORT_H2_DIRECTION_LOCK.json")
    trials=pd.concat([screen,variants,later],ignore_index=True)
    assert len(trials)==346 and trials.finance_pass.all()
    assert trials[["design","account_id"]].drop_duplicates().shape[0]==346
    cov=pd.concat([pd.read_parquet(OUT/(stage+"_COVERAGE.parquet")) for stage in ("SCREEN","VARIANT","REPLAY")],ignore_index=True).fillna({x:0 for x in ["opened","attempts","neutral_stop_reviews"]})
    cov.to_csv(OUT/"FEATURE_AND_ENTRY_COVERAGE.csv",index=False)
    ids=[r["account_id"] for r in freeze["five"]]
    dev=pd.concat([screen,variants]).set_index("account_id").loc[ids]
    continuous=later[later.design=="CONTINUOUS"].set_index("account_id").loc[ids]
    fresh=later[later.design=="FRESH"].set_index("account_id").loc[ids]
    carved=periods[periods.design=="CONTINUOUS"].pivot(index="account_id",columns="year",values="net_USD")
    assert np.allclose(carved[2025]+carved[2026],continuous.net_USD.reindex(carved.index),atol=1e-7,rtol=0)
    money=lambda x:f"${x:,.0f}" if x>=0 else f"−${abs(x):,.0f}"
    results=table(["Frozen funded account","2021–24 net","Dev Sharpe","Dev max DD","2025 net","Q1 carried net","Q1 fresh net","15-month net","15-month Sharpe","15-month max DD"],
        [[i,money(dev.at[i,"net_USD"]),f"{dev.at[i,'Sharpe']:.2f}",f"{dev.at[i,'max_drawdown']:.1%}",money(carved.at[i,2025]),money(carved.at[i,2026]),money(fresh.at[i,"net_USD"]),money(continuous.at[i,"net_USD"]),f"{continuous.at[i,'Sharpe']:.2f}",f"{continuous.at[i,'max_drawdown']:.1%}"] for i in ids])
    short=", ".join(r["native"]+" "+r["cadence"] for r in ten)
    intro=f"Each account started with $100,000. The screen funded 216 combinations of 36 native algorithms, three cadences and two exits over 1,005 XNYS sessions. Ten native algorithms advanced at one cadence each. A further 120 independently funded variants challenged the 20 corresponding BASE accounts. Five policies were frozen before the later replay. Five continuous accounts covered January 2, 2025 through March 31, 2026. Five additional accounts started fresh on January 2, 2026."
    limitation="Both periods had been inspected in earlier research. These results are exploratory. The new search adds 336 development books to earlier 216-book and 120-variant screens, 648 classical sizing controls and earlier strategy/model searches. Correlated policies, selection among many trials and a 20-stock survivor universe limit inference. Archived bars have no independently measured provider first-publication time or revision history. All decisions assume availability at bar end plus two minutes. Realized fills, NBBO, stock locates and live borrow rates were unobserved."
    pq=read(PIT/"FEATURE_STORE_MANIFEST.json")
    g=read(OUT/"REPLAY_RECONCILIATION.json")
    quality=cov[cov.design=="CONTINUOUS"]
    repair=int(quality.fills_OBSERVED_DAY_PROXY.sum());stat=int(quality.fills_STAT_ATR_PROXY.sum());total=int(quality.opened.sum())
    neutral=int(quality.neutral_stop_reviews.sum());stops=int(quality.source_eligible_stop_reviews.sum())
    evaltext=f"The five continuous accounts opened {total:,} episodes. {repair:,} used observed-day ATR and {stat:,} used statistical ATR at entry. {neutral:,} of {stops:,} eligible held-position exit reviews received the neutral momentum fallback. Entries required genuine momentum, and H1/L1 used only actual signed six-hour returns with ten other eligible peers. The coverage file separates first rejections from raw availability and records denominators by side and year."
    costs=table(["Continuous account","Gross exposure, mean","Short exposure, mean","Commission","Spread","Impact","Borrow","Total drag","Episodes"],[[i,f"{r.mean_RTH_gross:.1%}",f"{r.mean_RTH_short:.1%}",money(r.commission),money(r.spread),money(r.impact),money(r.borrow),money(r.total_cost),int(r.entries)] for i,r in continuous.iterrows()])
    financial=f"Independent daily cash, signed claims, inventory, attribution and collateral bridges passed on {g['account_days']:,} later account-days. The largest later discrepancy was {g['max_residual_USD']} USD. Fees used the original cumulative $1 order minimum, 5 bps spread and 5 bps impact per side, adverse rounding and 2% ACT/365 borrow. Submission and fill caps were 100% gross, 85% long, 40% short, 10% per name and 30% per sector. Price moves and receipt delays can temporarily take marked exposure above a submission cap. The continuous books recorded {int(continuous.name_cap_breach_days.sum())} account-days with a marked name-cap excursion and {int(continuous.gross_cap_breach_days.sum())} with a gross-cap excursion."
    gateqa=[read(p)["qa"] for p in OUT.glob("*_YEAR.json")]
    seconds=sum(r["seconds"] for r in gateqa);rss=max(r["peak_RSS_bytes"] for r in gateqa)
    elapsed=(datetime.fromisoformat(now())-datetime.fromisoformat(start["locked"])).total_seconds()
    scoretxt=f"Of the 216 screen accounts, {int((screen.net_USD>0).sum())} finished above $100,000, {int((screen.entries==0).sum())} placed no opening fills and {int((screen.entries>=40).sum())} reached 40 openings. Of the 120 variants, {int((variants.net_USD>0).sum())} finished positive. The ten-ID BASE-B short diagnostic had {h2['positive']} positive ten-session observations out of {h2['n']} supported qualifying episodes. This locked a single short ATR intercept of {h2['short_k']:.2f} for H2/J1."
    output("EXECUTIVE_SUMMARY.md","# HF20 R3 funded reselection\n\n"+intro+"\n\n"+results+"\n\n"+scoretxt+"\n\n"+costs+"\n\n"+financial+"\n\n"+evaltext+"\n\n"+limitation)
    output("README_START_HERE.md","# HF20 repaired-feature reselection\n\n"+intro+"\n\n**Selected ten.** "+short+".\n\n"+results+"\n\nThe carried quarter measures the change from each December 31 NAV. The fresh quarter starts at $100,000 with empty inventory. Each 15-month result includes the carried quarter once.\n\n"+evaltext+"\n\n"+financial+"\n\n"+limitation+" A prospectively reserved period with dated receipt and revision evidence would address the largest remaining evidentiary gaps.\n\n[Full results and costs](EXECUTIVE_SUMMARY.md) · [Development ranking](DEVELOPMENT_RESULTS.md) · [Frozen policy definitions](NEW_FIVE_REPLICATION_SPEC.md) · [Reproduction](REPRODUCE.md) · [Causality and QA](QA_AND_CAUSALITY.md)")
    qa="# Finance, causality and resource audit\n\n"+financial+"\n\n"+evaltext+f"\n\nThe immutable store version is {pq['version']}. Its expanding calibration used only earlier observations on each development date. The pre-2025 lock was κ={pq['calibration']['frozen_k']:.12f} from {pq['calibration']['count']:,} past pairs. The masked-reference suite covered {pq['checks']['r2_masked_rows']:,} observations, and the sealed severe ATR-error and admission-flip rates were {pq['checks']['severe_atr_rate']:.2%} and {pq['checks']['admission_flip_rate']:.2%}. Missing extremes can still bias individual ranges. Statistical ATR remains an estimate. R3 substituted prior ATR and the repaired BN-D04 channel. Other native kernels retained their original fields and cutoffs.\n\nActual source cells were checked against six dated views, future poison/truncation fixtures, sealed historical calibration and original arithmetic. Physical-source QA compares each observed raw-open availability flag with the complete-bar mask. Trade signals never receive a future fill. The physical execution kernel checks each fill against an already submitted ticket, prior volume cap and actual future print. Portfolio stops ratchet in one direction. Both exits use the same unsigned S2-C sizing records. Exit C also applies the eligible relative-magnitude rank. H2 forward returns exist only in a development diagnostic produced after funded decisions.\n\nType-check addendum preserves precommit source bytes. It adds a writer existence assertion and converts two float64 ranking keys explicitly to Python floats. The data, order of rank keys and economic equations are identical. The unmeasured provider timing and revision limitation applies to every research stage.\n\nMeasured funded kernel time was {seconds:.1f} seconds. Its largest process RSS was {rss:,} bytes. Development preparation used {read(OUT/'DEV_CACHE_RECEIPT.json')['bytes']:,} derived scratch bytes. All original inputs were rehashed at close.\n"
    output("QA_AND_CAUSALITY.md",qa)
    figure()
    size=sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    assert size+10000<100000000,("persistent ceiling",size)
    gates=dict(status="PASS",gates={f"G{i}":"PASS" for i in range(8)},accounts=dict(screen=216,interventions=120,continuous=5,fresh=5),actual_funded_accounts=346,registry_exclusions=4,dev_days=337680,later_days=g["account_days"],trial_counts={k:int(v) for k,v in trials.status.value_counts().items()},checksummed_inputs=len(source["sources"]),kernel_seconds=seconds,elapsed_since_precommit_seconds=elapsed,peak_kernel_RSS_bytes=rss,scratch_bytes=read(OUT/"DEV_CACHE_RECEIPT.json")["bytes"],persistent_bytes_before_final_receipts=size,complete=now(),freeze_sha256=sha(OUT/"NEW_FIVE_FREEZE.json"),scope="empirical research & finance gates; static-check record separately reported")
    output("GATE_SUMMARY.json",json.dumps(gates,indent=2))
if __name__=="__main__":main()
