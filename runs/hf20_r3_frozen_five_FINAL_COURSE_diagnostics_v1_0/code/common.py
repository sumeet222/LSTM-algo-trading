"""Paths, source authorities, calendar populations and publication helpers."""
from pathlib import Path
import hashlib,json,sys,shutil,time,os
from datetime import datetime,timezone
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
SRC=OUT.parent/"hf20_r3_full_reselection_36_120_five_later_v1_0"
PIT=OUT.parent/"hf20_pit_feature_repair_2021_2026_v2_0"
OLD=OUT.parent/"hf20_final_five_presentation_and_lstm_diagnostics_v1_1"
STD=OUT/"standard_analytics"; DEEP=OUT/"later_mechanism_diagnostics"
T=STD/"tables"; L=DEEP/"tables"; S=OUT/"source_snapshots"; A=OUT/"presentation_assets"
def read(p):return json.loads(Path(p).read_text())
def sha(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def dump(p,obj):Path(p).write_text(json.dumps(obj,indent=2,default=str,allow_nan=False)+"\n")
def write(p,s):Path(p).write_text(s.rstrip()+"\n")
def tab(p,df):
    if p.suffix==".parquet":df.to_parquet(p,index=False,compression="zstd")
    else:df.to_csv(p,index=False)
five=read(SRC/"NEW_FIVE_FREEZE.json")["five"]
IDS=[r["account_id"] for r in five]
def canonical(design):
    dev=design=="DEVELOPMENT"
    df=pd.read_parquet(SRC/("VARIANT_DAILY_NAV.parquet" if dev else "REPLAY_DAILY_NAV.parquet"),filters=[("account_id","in",IDS),("design","==","VARIANT" if dev else design)])
    df["design"]=design
    return df.sort_values(["account_id","date"]).reset_index(drop=True)
DESIGNS=["DEVELOPMENT","CONTINUOUS","FRESH"]
def periods(d):
    return (["DEV","2021","2022","2023","2024"] if d=="DEVELOPMENT" else ["LATER","2025","Q1_CARRIED"] if d=="CONTINUOUS" else ["Q1_FRESH"])
def selected(df,period,col="date"):
    if period in ("DEV","LATER","Q1_FRESH"):return df
    return df[df[col].str[:4]==("2026" if period=="Q1_CARRIED" else period)]
def init():
    for folder in [T/"event_evidence",L,STD/"figures",DEEP/"figures",STD/"profiles",A/"slide_figures",A/"slide_tables",OUT/"extensions",*[S/n for n in ("development_2021_2024","later_2025_2026","original_freeze_and_receipts","methodology_references","repaired_feature_provenance")]]:folder.mkdir(parents=True,exist_ok=True)
    import pyarrow.parquet as pq
    from lstm_data.p2_closure import load_deferred_work
    assert load_deferred_work(Path("configs/track_a_p2_engineering_handoff_v1.json"))
    bundle=read(SRC/"BUNDLE_SHA256.json")["files"]
    assert sha(SRC/"NEW_FIVE_FREEZE.json")== (SRC/"NEW_FIVE_FREEZE_SHA256.txt").read_text().split()[0]
    assert IDS==["R07_W2-B_J1","BN-D04_W2-B_L2","M05_F4-B_J1","M06_F4-B_L2","BN-M02_F4-B_L2"]
    for n,e in bundle.items():assert sha(SRC/n)==e["sha256"],n
    ins=read(SRC/"INPUT_AND_CODE_MANIFEST.json")
    items=[]
    def add(p,category,copy=False,period="source",policies="shared",status="FOUND"):
        rel=p.relative_to(ROOT);dest=S/category/p.name if copy else None
        if dest:shutil.copyfile(p,dest)
        digest=sha(p)
        if dest:assert sha(dest)==digest
        schema="";n=None
        if p.suffix==".parquet":
            pf=pq.ParquetFile(p);schema=",".join(pf.schema_arrow.names);n=pf.metadata.num_rows
        elif p.suffix==".csv":
            import csv
            with p.open() as f:
                rows=csv.reader(f);schema=",".join(next(rows));n=sum(1 for _ in rows)
        fields=schema.split(",")
        clock=next((col for col in ("date","origin","start_date","year","period") if col in fields),None)
        support_start=support_end=""
        if clock is not None and p.suffix in (".csv",".parquet"):
            dates=pd.read_parquet(p,columns=[clock])[clock] if p.suffix==".parquet" else pd.read_csv(p,usecols=[clock])[clock]
            dates=dates.dropna().astype(str)
            if len(dates):support_start,support_end=dates.min(),dates.max()
        if p.suffix==".csv" and "last_date" in fields:
            support_end=pd.read_csv(p,usecols=["last_date"])["last_date"].dropna().astype(str).max()
        keys=[k for k in ("design","account_id","native","cadence","method","arm","year","period","date","slot","ticker","symbol","origin","review_utc","side","bin","benchmark") if k in fields]
        vintage="F21–F24 by historical fold; later F24 transfer" if p.parent.parent==OLD else "R3 causal archive; see feature store and freeze" if p.is_relative_to(PIT) or p.is_relative_to(SRC) else "protocol reference"
        items.append(dict(support_field=clock or "see source manifest",support_min=support_start,support_max=support_end,key_fields=",".join(keys),vintage=vintage,origin=str(rel),sha256=digest,bytes=p.stat().st_size,copy=str(dest.relative_to(OUT)) if dest else "",period=period,account_ids=policies,status=status,feature_view="R3" if p.parent==SRC or p.parent==PIT else "see source vintage",schema=schema,rows=n,used_for_report=True,read_command=f"pandas.read_parquet({str(rel)!r})" if p.suffix==".parquet" else f"open({str(rel)!r})"))
    for k,v in ins["sources"].items():assert sha(ROOT/k)==v["sha256"],k
    for p in sorted(SRC.iterdir()):
        if not p.is_file() or p.suffix not in (".md",".json",".txt",".csv",".parquet",".png"):continue
        if p.name.startswith("STATIC") or p.name in ("SCREEN_H2_EVIDENCE.parquet","CADENCE_AND_EXIT_ALTERNATIVES.csv"):continue
        category="development_2021_2024" if p.name.startswith(("SCREEN","VARIANT","DEVELOPMENT")) else "later_2025_2026" if p.name.startswith(("REPLAY","FRESH","CONTINUOUS","FUNDED_NAV")) else "original_freeze_and_receipts"
        add(p,category,p.stat().st_size<8000000,"2021–24" if category.startswith("development") else "2025–March 2026" if category.startswith("later") else "both",";".join(IDS))
    for p in sorted((SRC/"checkpoints").glob("*.pkl.gz")):
        if p.name.startswith(("VARIANT","CONTINUOUS","FRESH")):add(p,"original_freeze_and_receipts",False,"2021–24" if p.name.startswith("VARIANT") else "2025–March 2026",";".join(IDS))
    for p in [PIT/n for n in ("FEATURE_STORE_MANIFEST.json","FEATURE_TREATMENTS_LOCK.json","FEATURE_APPROXIMATION_ERROR.csv","FEATURE_GATES_AND_FINANCIAL_CHECKS.json","PRE_FUND_QA.json")]:
        add(p,"repaired_feature_provenance",True)
    for p in sorted((PIT/"FEATURE_STORE").glob("*.parquet")):add(p,"repaired_feature_provenance")
    for p in [*sorted((OLD/"tables").glob("LSTM_*.csv")),OLD/"tables/DEV_PANEL_CONTEXT.csv",OLD/"tables/PANEL_CONTEXT.csv",OLD/"tables/ORIGINAL_WEIGHTED_LOSS.csv",OLD/"data/LSTM_VALID_ORIGINS.parquet",OLD/"data/forecast_qa.json"]:
        add(p,"methodology_references",p.suffix!=".parquet",policies="strategy-independent original S2-C forecasts or source panel")
    for pat in ["HF20_R3_Frozen_Five_Final*md","HF20_Hybrid_Trading_Methodology*md","HF20_Point_in_Time_Feature*md","HF20_Repaired_Data_36*md","HF20_Final_Five_Presentation_Trading*md"]:
        for p in ROOT.glob(pat):add(p,"methodology_references",True)
    tab(OUT/"SOURCE_COPY_MANIFEST.csv",pd.DataFrame(items))
    for d,n,first,last in zip(DESIGNS,[1005,311,61],["2021-01-04","2025-01-02","2026-01-02"],["2024-12-31","2026-03-31","2026-03-31"],strict=True):
        f=canonical(d);assert f.groupby("account_id").size().eq(n).all() and set(f.account_id)==set(IDS) and f.date.min()==first and f.date.max()==last
    dump(OUT/"G0.json",dict(freeze=sha(SRC/"NEW_FIVE_FREEZE.json"),inputs=len(ins["sources"]),bundle_members=len(bundle),ids=IDS,git=ins["git"],start=read(OUT/"G0.json")["start"] if (OUT/"G0.json").exists() else time.time()))
    dump(OUT/"STAGE_STATUS.json",dict(G0="PASS",G1="IN_PROGRESS",G2="PENDING",G3="PENDING",G4="PENDING",G5="PENDING"))
if __name__=="__main__":init()
