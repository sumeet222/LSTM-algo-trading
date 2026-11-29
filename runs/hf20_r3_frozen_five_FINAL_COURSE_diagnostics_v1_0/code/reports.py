"""Build course narratives and presentation tables using only published diagnostics."""
from common import A, DEEP, IDS, L, OUT, S, STD, T, five, np, pd, read, tab, write

def frame(path):
    return pd.read_csv(path) if path.suffix==".csv" else pd.read_parquet(path)

def grid(data, columns):
    """Markdown table with field, display name and Python format per column."""
    rows=["| "+" | ".join(c[1] for c in columns)+" |","|"+"|".join("---" for _ in columns)+"|"]
    for row in data.to_dict("records"):
        vals=[]
        for field,_,fmt in columns:
            val=row[field]
            vals.append("—" if pd.isna(val) else format(val,fmt))
        rows.append("| "+" | ".join(vals)+" |")
    return "\n".join(rows)

def doc(path,title,*blocks):
    write(path,"\n\n".join(["# "+title,*blocks]))

def run():
    card=frame(T/"FUNDED_ACCOUNT_PERIOD_SCORECARD.csv")
    trade=frame(T/"LONG_SHORT_TRADE_STATS.csv")
    side=frame(T/"LONG_SHORT_SIDE_ATTRIBUTION.csv")
    sc=frame(T/"STOCK_SECTOR_CONTRIBUTION.csv")
    e=frame(L/"LATER_EPISODE_EVENTS.parquet")
    later=e[e.design=="CONTINUOUS"]
    ex=frame(L/"PREMATURE_VS_PROTECTIVE_EXITS.csv")
    wh=frame(L/"WRONG_SIGN_AND_CENSORING.csv")
    matched=frame(L/"MATCHED_FORECAST_AND_NATIVE_SIGN.csv")
    model=frame(T/"FORECAST_MAGNITUDE_SKILL.csv")
    g4=read(OUT/"QA_AND_RECONCILIATION.json")
    figs=read(OUT/"FIGURE_DATA.json")
    fg={v["name"]:v for v in figs}
    def link(name):return "["+fg[name]["title"]+"]("+fg[name]["png"]+")"
    per=[("period","Population",""),("sessions","Sessions",".0f"),("net_USD","Net $",",.0f"),("cagr","Annualized",".1%"),("Sharpe","Sharpe",".2f"),("max_drawdown","Max DD",".1%"),("mean_RTH_gross","Mean gross",".1%"),("entries","Opened",".0f"),("closed","Closed",".0f"),("closed_net_win","Closed win %",".1%"),("total_cost","Costs $",",.0f")]
    s_cols=[("side","Side",""),("opened","Opened",".0f"),("closed","Closed",".0f"),("wins","Winners",".0f"),("losses","Losers",".0f"),("avg_win","Avg win $",",.0f"),("avg_loss","Avg loss $",",.0f"),("net","Net incl. marks $",",.0f"),("cost","Costs $",",.0f")]
    evcols=[("account_id","Policy",""),("side","Side",""),("opened","Opened",".0f"),("mature","Mature",".0f"),("nonpositive","Nonpositive",".0f"),("wrong_sign","Rate",".1%"),("mean_signed","Mean signed log",".2%")]
    base=(wh.design=="CONTINUOUS")&(wh.dimension=="all")&(wh.h==10)
    supp=side.merge(trade,on=["account_id","design","period","side"],validate="one_to_one")
    facts=[]; profiles=[]
    for i,p in enumerate(IDS,1):
        native=p.split("_")[0];a=card[card.account_id==p];b=a[a.period=="LATER"].iloc[0];d=a[a.period=="DEV"].iloc[0]
        rows=supp[(supp.account_id==p)&(supp.period=="LATER")];long=rows[rows.side=="LONG"].iloc[0];short=rows[rows.side=="SHORT"].iloc[0]
        stock=sc[(sc.account_id==p)&(sc.dimension=="ticker")&(sc.period=="LATER")].sort_values("net")
        win=stock.iloc[-1];lose=stock.iloc[0]
        w=wh[base&(wh.account_id==p)&(wh.side=="SHORT")].iloc[0]
        f=f"Longs contributed ${long.net:,.0f} on {long.opened:.0f} openings and shorts ${short.net:,.0f} on {short.opened:.0f}. At ten sessions {w.nonpositive:.0f}/{w.mature:.0f} mature short entries had nonpositive signed price returns."
        caveat="One short opening and seven longs leave almost no independent evidence about side reliability." if i==1 else "Ticker mix, overlapping entries and exposure can also explain the side difference."
        facts.append(dict(evidence=f"E{i}",account_id=p,fact=f,N=int(b.entries),severity="material loss" if b.net_USD < -1000 else "thin sample" if i==1 else "offsetting side contributions",strength="funded attribution reconciled; descriptive horizon evidence",alternative=caveat,source="LONG_SHORT_SIDE_ATTRIBUTION.csv; WRONG_SIGN_AND_CENSORING.csv (CONTINUOUS/all/h=10)",plot="../standard_analytics/figures/side_LATER.png"))
        con=f"{win['name']} contributed ${win.net:,.0f} and accounted for {win.positive_share:.1%} of positive ticker contributions. {lose['name']} contributed ${lose.net:,.0f}."
        if win.positive_share>.5:con+=" More than half of gains came from one stock."
        stop=ex[(ex.design=="CONTINUOUS")&(ex.account_id==p)].sum(numeric_only=True)
        foc=f"{int(stop.possible_premature)}/{int(stop.early_losing_eligible)} eligible early losing stops recovered by entry +10. The subsequent move remained adverse for {int(stop.possible_protective)}/{int(stop.post10_eligible)} mature stop exits at exit +10."
        devstocks=sc[(sc.account_id==p)&(sc.dimension=="ticker")&(sc.period=="DEV")].sort_values("net")
        devbest=devstocks.iloc[-1]
        doc(STD/"profiles"/(p+".md"),p,
            f"Development produced ${d.net_USD:,.0f} across 1,005 sessions. The separately funded continuous later account earned ${b.net_USD:,.0f} across 311 sessions. [NAV and drawdown](../figures/NAV_DD_{native}.png)",
            "## Standard funded results",grid(a,per),
            "## Development long and short episodes",grid(supp[(supp.account_id==p)&(supp.period=="DEV")],s_cols),
            f"{devbest['name']} supplied {devbest.positive_share:.1%} of positive development ticker contributions.",
            "## Continuous later long and short episodes",grid(rows,s_cols),con,"## Later direction and exits",f,foc,caveat,
            "Fresh Q1 starts from empty inventory. Win statistics count completed net episodes. Marked side P&L includes open holdings. [Full period comparison](../../CROSS_PERIOD_COMPARISON.md) · [Later evidence](../../later_mechanism_diagnostics/FAILURE_EVIDENCE_MATRIX.md)")
        profiles.append(f"[{p}](standard_analytics/profiles/{p}.md)")
    evidence=pd.DataFrame(facts);tab(L/"POLICY_EVIDENCE_MATRIX.csv",evidence)
    doc(DEEP/"FAILURE_EVIDENCE_MATRIX.md","Evidence by frozen policy",
        *[f"**{r['evidence']} · {r['account_id']}** ({r['N']} openings). {r['fact']} {r['alternative']} Severity: {r['severity']}. Strength: funded attribution reconciled to cash and inventory. The conditional horizon result is descriptive." for r in facts],
        "[Side dollars](../standard_analytics/tables/LONG_SHORT_SIDE_ATTRIBUTION.csv) · [Horizon counts](tables/WRONG_SIGN_AND_CENSORING.csv) · [Side chart](../standard_analytics/figures/side_LATER.png) · [Evidence table](tables/POLICY_EVIDENCE_MATRIX.csv)")
    doc(DEEP/"README_SCOPE.md","Later diagnostic population",
        "The population comprises 860 openings in five continuous accounts from January 2, 2025 through March 31, 2026. Five independently funded fresh Q1 books contribute 175 more rows. Filter design before counting. Shared names and dates yield correlated observations. The reporting code rejects a development entry date or account design before computing horizons.",
        "Price labels use observed split-consistent minute closes and end at March 31. An exit can precede a fixed-horizon label. A post-exit outcome is measured from the final physical exit fill. All such outcomes were calculated after trading. Holding-period paths for positions still open are marked to the frontier.",
        "[Later event rows](tables/LATER_EPISODE_EVENTS.parquet) · [Policy evidence](FAILURE_EVIDENCE_MATRIX.md) · [Stops and gaps](STOP_BEHAVIOR_AND_EXCURSIONS.md)")
    labels=frame(L/"ENTRY_RETURNS_1_5_10_20_SESSIONS.csv")
    lab=labels.groupby(["design","h","status"],as_index=False).size()
    doc(DEEP/"ENTRY_AND_EXIT_EVENT_STUDY.md","Entry and exit outcomes",
        "Signed log returns compare the external first fill with the exact close h XNYS sessions after the entry session. A missing exact close and a horizon beyond March 31 have separate statuses. Post-exit returns use the final external exit fill and the exit session as origin. Physical P&L includes all fills, resizes, carry and fees.",grid(lab,[("design","Account",""),("h","Horizon","d"),("status","Availability",""),("size","Rows","d")]),
        grid(wh[base],evcols),"[Entry returns](tables/ENTRY_RETURNS_1_5_10_20_SESSIONS.csv) · [Post-exit returns](tables/POST_EXIT_RETURNS_5_10_20_SESSIONS.csv) · [Term structure](figures/entry_sign.png)")
    for sg in ["LONG","SHORT"]:
        ss=supp[(supp.period=="LATER")&(supp.side==sg)].copy()
        ss["net_per_gross_dollar_year"]=ss.net/ss.EOD_dollar_years.replace(0,np.nan)
        scols=[("account_id","Policy","")]+s_cols[1:]+[("net_per_gross_dollar_year","Net / EOD gross $-year",".1%")]
        doc(DEEP/(sg+"_SIDE_FAILURES.md"),sg.title()+" entries in continuous later accounts",grid(ss,scols),grid(wh[base&(wh.side==sg)],evcols),
            "Gross dollar-years use the sum of end-of-day absolute marked dollars divided by 252. An intraday-only position can have zero end-of-day support. Average winners and losers use closed net episodes. The ten-session sign includes mature openings regardless of actual future closure. Full fresh-account outcomes are tagged FRESH in the accompanying tables.",
            "[Price, dividends, costs and realized/unrealized bridge](../standard_analytics/tables/LONG_SHORT_SIDE_ATTRIBUTION.csv) · [Stock and entry-date clusters](tables/LATER_LOSS_CONTRIBUTOR_MATRIX.csv)")
    intra=frame(L/"BETWEEN_CHECK_AND_FILL_PATH.csv");inter=intra[intra.design=="CONTINUOUS"]
    stops=frame(L/"STOP_SUBMISSION_AND_FILL.csv");st=stops[stops.design=="CONTINUOUS"]
    doc(DEEP/"STOP_BEHAVIOR_AND_EXCURSIONS.md","Observed stops, gaps and subsequent prices",
        grid(ex[ex.design=="CONTINUOUS"],[(k,n,"" if k in ("account_id","side") else ".0f") for k,n in [("account_id","Policy"),("side","Side"),("stops","Stops"),("possible_premature","Recovered"),("early_losing_eligible","Eligible early losses"),("possible_protective","Adverse later"),("post10_eligible","Eligible post +10"),("large_adverse_observed","Large adverse")]]),
        f"For {len(st)} continuous trigger records the median observed delay to first recorded stop fill was {st.delay_minutes.median():.0f} elapsed minutes. The execution study records the previous and ratcheted stop, watermark, received hourly mark, ATR source, q, order and actual fill portions. A signed adverse gap compares the stop level to first external fill. Overnight delays include calendar minutes.",
        f"Between the previous completed review (or entry) and the actual trigger, {int(inter.large_adverse_before_trigger.sum())}/{len(inter)} continuous stop events already showed at least the prespecified adverse move. {int(inter.first_observed_cross_of_prior_stop.notna().sum())} had an observed minute close across the previously standing stop. Intrabar order and executable prices are unknown. [Between-check observations](tables/BETWEEN_CHECK_AND_FILL_PATH.csv) · [Actual hourly source readiness](tables/STOP_REVIEW_SOURCE_BY_SLOT.csv)",
        "An early losing stop is eligible if closed before entry +10 with a negative signed exit price move and a mature +10 close. Recovery means that close exceeds the signed break-even level. Protective observations have an adverse signed move from exit to +10. These events can overlap. A large adverse holding path reaches signed log(0.95) on observed closes. Its causal avoidability and the executable price of an alternative stop are unobservable.",
        "The excursion table gives observed adverse/favorable signed log moves and peak-to-trough loss for actual holdings, entry +1/5/10/20 and exit +5/10/20. Missing minutes do not create zero returns. The hourly-sampled timelines include median and tail cases selected by fixed rank in closed-net P&L. Sparse R07 short contributes its single case.",
        "[Excursion table](tables/MINUTE_CLOSE_MAE_MFE.csv) · [Trigger and fill trace](tables/STOP_SUBMISSION_AND_FILL.csv) · [Stop results](figures/stop_outcomes.png)")
    cond=frame(L/"LATER_CONDITIONAL_MARKET_STATES.csv");reg=cond[(cond.design=="CONTINUOUS")&(cond.dimension=="future_state")&(cond.group!="censored")]
    clusters=frame(L/"LATER_LOSS_CONTRIBUTOR_MATRIX.csv")
    clustered=clusters[(clusters.design=="CONTINUOUS")&(clusters.dimension=="entry_date")].nsmallest(8,"net")
    doc(DEEP/"MARKET_REGIME_AND_SIGNAL.md","Market conditions and clustered losses",
        "Pre-entry trend uses the previous 20 comparable sessions, excluding the entry day. The ten-session panel trend, standard deviation and absolute net move divided by total absolute moves are retrospective. The panel requires at least ten valid stocks. Signal quintiles require at least 25 same-policy, same-design and same-side observations. Bins and final holding age are retrospective descriptive groups.",
        grid(reg,[("account_id","Policy",""),("side","Side",""),("group","Future market",""),("mature10","Mature",".0f"),("mean_entry10","Signed +10",".2%"),("nonpositive10","Nonpositive",".1%")]),"## Eight lowest-net entry-date groups",grid(clustered,[("account_id","Policy",""),("side","Side",""),("group","Entry date",""),("closed","Closed",".0f"),("net","Net $",",.0f")]),
        "Each group contains the completed positions opened on the stated date for that policy and side. Quarter, signal strength, sector, quality and age splits are included in the conditional table. Market direction, clustering and changing exposure make causal attribution uncertain. A pre-entry beta estimate was optional and is unreported.",
        "[Conditions](tables/LATER_CONDITIONAL_MARKET_STATES.csv) · [Subsequent market chart](figures/market_regime.png)")
    doc(DEEP/"SIGNAL_VS_SIZING_VS_FRICTION.md","Native direction, magnitude sizing and friction",
        "At each physical entry, the signed native proposal was matched by ticker and lawful origin to the archived unsigned 240-minute magnitude forecast. Mean error is predicted minus observed absolute log return. The directional result uses ten sessions. Marginally undersized or oversized risk predictions do not identify the outcome of a different funded position.",
        grid(matched[matched.design=="CONTINUOUS"],[("account_id","Policy",""),("side","Side",""),("native_signed_h10","Direction +10",""),("N","Matched",".0f"),("mean_model","Predicted abs",".2%"),("mean_observed","Observed abs",".2%"),("mean_error","Bias",".2%"),("mean_q","Mean q",".2f")]),
        "On the 70 matched M05 shorts with a nonpositive ten-session move, the model forecast an average 0.927% absolute move over 240 minutes versus 0.998% observed, an underestimate of 7.1 bp. On the 45 matched positive shorts it underestimated by 1.2 bp. The sample supports modest magnitude underprediction alongside weak native short direction. These two targets and horizons cannot establish that model error caused the funded loss.",
        f"Of {int(later.closed.sum())} completed continuous episodes, {int(later.friction_reversal.sum())} had positive price plus actions and a negative net after recorded costs. For M05 short, that count was {int(later[(later.account_id==IDS[2])&(later.side=='SHORT')].friction_reversal.sum())}. These figures isolate sign reversals on actual sizes. Costs also reduce gains and deepen existing losses.",
        "[Matched forecasts](tables/MATCHED_FORECAST_AND_NATIVE_SIGN.csv) · [Actual funded proposals and size](tables/LATER_CAP_AND_SIZING_DECISION_TRACES.csv)")
    cv=frame(T/"ENTRY_EXIT_COVERAGE.csv");cc=cv[cv.design=="CONTINUOUS"]
    srcquality=later.groupby("quality",as_index=False).agg(opened=("q","size"),closed=("closed","sum"),net=("net","sum"),mean_q=("q","mean"),mean_signed10=("entry_h10","mean"))
    doc(DEEP/"SOURCE_AVAILABILITY.md","What was available at the decision",
        f"The five continuous books had 1,028 flat candidate attempts at their scheduled 10:35 ET selections. Missing data were the first rejection for 71 (6.9%). Of these, 56 lacked genuine momentum, 14 lacked required six-hour confirmation and one lacked q or a fresh mark. ATR accounted for zero first rejections. They submitted and opened 860. Neutral exit-only momentum was used on {int(cc.neutral_stop_reviews.sum()):,}/{int(cc.source_eligible_stop_reviews.sum()):,} source-eligible stop reviews.",
        grid(srcquality,[("quality","Entry ATR source",""),("opened","Opened",".0f"),("closed","Closed",".0f"),("net","Marked net $",",.0f"),("mean_q","Mean q",".2f"),("mean_signed10","Mean mature +10",".2%")]),
        "The exact and proxy groups traded different tickers on different dates. This selection confounding prevents attributing the difference in net dollars to the proxy. Source eligibility, attempted entries, submissions and funded openings have distinct denominators. The source-eligible neutral-review denominator differs from all hourly scheduled reviews.",
        "[First reason by policy, side and year](tables/LATER_MISSING_FIRST_REJECTIONS.csv) · [Funded source groups](tables/LATER_CONDITIONAL_MARKET_STATES.csv)")
    doc(OUT/"LATER_FAILURE_MECHANISMS.md","Where the later accounts lost money",
        *[f"**{r['evidence']} · {r['account_id']}**. {r['fact']} {r['alternative']}" for r in facts],
        "[Evidence matrix](later_mechanism_diagnostics/FAILURE_EVIDENCE_MATRIX.md) · [Stop timing](later_mechanism_diagnostics/STOP_BEHAVIOR_AND_EXCURSIONS.md) · [Signal, sizing and cost](later_mechanism_diagnostics/SIGNAL_VS_SIZING_VS_FRICTION.md) · [Market context](later_mechanism_diagnostics/MARKET_REGIME_AND_SIGNAL.md)")
    doc(OUT/"EXECUTIVE_SUMMARY.md","Five frozen policies across two market periods",
        "All five accounts finished development above their separate $100,000 starting balances. Three finished the continuous later period above funding. The largest deterioration came from M05, whose $13,401 development gain was followed by a $5,328 loss. M05 shorts contributed −$5,278 across 120 openings, while longs contributed −$49. Its later maximum drawdown was 7.8%.",
        grid(card[card.period=="LATER"],[("account_id","Independent account","")]+per[2:]),
        "BN-M02 went from a $1,291 loss in 2025 to a $2,765 gain in carried Q1. Its fresh Q1 account earned $506. The difference reflects opening cash and inventory. R07 earned $669 with eight openings and 1.8% mean gross exposure. Its single short lost $73. Its fresh Q1 book stayed in cash.",
        "Across five separate $100,000 accounts, later net totaled −$3,537 on $500,000 of initial capital after $10,359 in combined costs. All five short-side contributions were negative. AMD supplied 94.8% of R07’s positive ticker contributions and 59.3% of M06’s.",
        "The later data gates rejected 71 of 1,028 attempts for missing inputs. There were zero first rejections for ATR. Annualized later Sharpe values spanned −0.97 to 0.38. Screening and prior inspection of both windows limit claims of independent forward validation.",
        "[Funded comparison](CROSS_PERIOD_COMPARISON.md) · [Five policy profiles](README_START_HERE.md) · [Trading mechanisms](LATER_FAILURE_MECHANISMS.md) · [Presentation storyboard](PRESENTATION_STORYBOARD.md)")
    desc=["Low-volatility channel breakout. R03 breakout requires latest completed RV10 below the prior 60 RV10 observations’ 20th percentile.","Channel location. Map the latest completed close within the prior 20-session high–low range to [−1,1].","Opening-range breakout. The received price crosses the completed 09:30–10:00 range by five basis points.","Residual continuation. Rank the stock’s latest 60-minute return minus the contemporaneous leave-one-out peer mean, with the native same-slot residual-z and peer-support gates.","Gap and opening-return blend. Equally weight the normalized current gap and opening return using their separate historical scales."]
    doc(OUT/"FINAL_FIVE_STRATEGY_RULES.md","Frozen course trading rules",
        *[f"**{r['account_id']}**. {desc[j]} Cadence {r['cadence']}, B stop, {r['arm']}. Long/short ATR intercepts {r['long_k']:.2f}/{r['short_k']:.2f}. Long/short base notionals {r['long_size']:.1%}/{r['short_size']:.1%} of current NAV before q and caps." for j,r in enumerate(five)],
        "R07 and M05 use J1 and require genuine six-hour peer-relative confirmation above zero on new longs and below zero on new shorts. The other three use L2, modifying only the long stop intercept. The two J1 accounts also use the frozen 1.55 short intercept and 7.5% base long size.",
        "F4 selects every fourth XNYS session. W2 selects the first session of every second ISO week using the original 2021 anchor. Entry decisions occur at 10:35 ET. Existing holdings continue until the physical engine exits them. Daily resizes use the existing forecast and capacity tests. A normal resize needs both a greater-than-20% and greater-than-$1,000 change.",
        "B ratchets from the favorable watermark using prior 14 qualifying days of ATR and favorable 6/24-hour momentum. Long distance lies between 2.5% and 20%, short between 2% and 15%. Hourly checks run from 09:35 to 15:35 when valid. The original 30% favorable move activates its 10% profit lock. Integer shares, the 1% recorded volume participation cap, $2,000 new ticket minimum, signed actions and collateral are retained.",
        "At submission the gross, long, short, single-name and sector limits are 100%, 85%, 40%, 10% and 30% of NAV. The original 25% drawdown breaker has a five-session pause. The full replicated settings, native kernels and SHA-256 lock identify the controlling behavior.",
        "[Authoritative replication specification](source_snapshots/original_freeze_and_receipts/NEW_FIVE_REPLICATION_SPEC.md) · [Freeze](source_snapshots/original_freeze_and_receipts/NEW_FIVE_FREEZE.json)")
    doc(OUT/"LSTM_MODEL_VS_TRADING.md","What the LSTM predicts and how the portfolio uses it",
        "S2-C predicts the absolute stock log-price move over 240 scheduled XNYS trading minutes. Each native rule supplies direction. The engine uses q = clip(b / max(predicted magnitude, floor), 0.5, 1.5), with b and floor frozen by stock, slot and forecast vintage. Greater predicted magnitude can reduce share size. Whole-share rounding, capital checks, stops and costs intervene before that size becomes a funded result.",
        grid(model[model.period.isin(["Development","2025","2026","Later pooled"])],[("period","Window",""),("n","Matched",".0f"),("mean_pred","Predicted abs",".2%"),("mean_actual","Observed abs",".2%"),("bias","Bias",".3%"),("MAE","Raw MAE",".6f"),("M_domain_MAE","Transformed MAE",".4f"),("rank_IC","Mean rank IC",".3f")]),
        "F21–F24 are fold-specific OOS checkpoints. Later dates use the frozen F24 transfer. Only matured, exact matched endpoints score. Original later endpoint QA records 80 frontier-censored opportunities. The later pooled forecast underestimated mean absolute movement by 2.12 basis points. Relative to the stock/slot reference b on identical support, later raw MSE improved 18.8%. The trailing rolling comparison improved 12.5% on its smaller 31,026-row support. The 240-minute error has a distinct horizon and target from ten-session native direction and trade P&L.",
        "[Calibration, clipping and matched trailing baselines](standard_analytics/tables/FORECAST_CALIBRATION_AND_BASELINES.csv) · [Sizing and cap use](standard_analytics/tables/POSITION_SIZING_Q_AND_CAPS.csv) · [Matched later entries](later_mechanism_diagnostics/SIGNAL_VS_SIZING_VS_FRICTION.md)")
    root_docs(card,per,figs,profiles,g4,link)
def root_docs(card,per,figs,profiles,g4,link):
    doc(OUT/"README_START_HERE.md","HF20 R3 · final five course diagnostics",
        "Start with the [executive summary](EXECUTIVE_SUMMARY.md), [cross-period comparison](CROSS_PERIOD_COMPARISON.md) and [16-slide storyboard](PRESENTATION_STORYBOARD.md).",
        "The five frozen policies each have independent $100,000 books. The standard tables cover 2021–2024 development, 2025–March 2026 continuous evaluation and a separately funded Q1. The retrospective event studies cover later dates only.",
        "## Each funded policy"," · ".join(profiles),"## Tables and figures",
        "[45 funded scorecards](standard_analytics/tables/FUNDED_ACCOUNT_PERIOD_SCORECARD.csv) · [Figure index](FIGURE_INDEX.md) · [Slide table](presentation_assets/slide_tables/metric_comparison.csv) · [Later evidence](later_mechanism_diagnostics/FAILURE_EVIDENCE_MATRIX.md)",
        "## Reading and reproducing the results","[Rules](FINAL_FIVE_STRATEGY_RULES.md) · [LSTM semantics](LSTM_MODEL_VS_TRADING.md) · [Metric definitions](METRIC_DICTIONARY.md) · [Methods](METHODS_AND_LIMITATIONS.md) · [Reproduction](REPRODUCE.md) · [Sources](INPUT_INVENTORY.md) · [Financial QA](QA_AND_RECONCILIATION.json) · [Manifest](OUTPUT_MANIFEST.json) · [Session report](SESSION_REPORT.md)")
    doc(OUT/"METRIC_DICTIONARY.md","Metric dictionary",
        "**Calendar and P&L.** DEV has 1,005 sessions. LATER has 311, made up of 250 in 2025 and 61 in carried Q1. Q1_FRESH covers the same 61 dates with independent empty starting inventory. Daily net equals the change in marked NAV from the prior session or initial $100,000. Cumulative return divides net dollars by starting NAV. CAGR uses (ending NAV / starting NAV) to the power 252/N, minus one. Dollars per 252 sessions equals net × 252/N. Dollars per calendar year equals net × 365.2425 / calendar days from the first through the last session inclusive. Q1 annualizations are short-sample estimators.",
        "**Risk.** Sharpe uses the mean daily funded return divided by its sample standard deviation, multiplied by √252, with zero risk-free rate. Volatility annualizes that standard deviation. The original Sortino uses downside deviation relative to zero. VaR95 is the negative fifth percentile of daily returns. Expected shortfall averages the lower tail under the archived risk convention. Empty or constant risk samples yield undefined ratios where applicable. Daily drawdown is NAV / account high-water mark − 1. Scorecard max drawdown is positive and local to the period. The accompanying account-high series preserves peaks across calendar boundaries.",
        "**Closed inventory episode.** A flat-to-long or flat-to-short first fill starts the clock. Resizes, partial fills and splits remain within that episode. Closing is the final fill to flat. Lifetime net includes realized price P&L, signed actions, actual event costs and short borrow. The closed group is assigned by exit date. Open positions appear in marked NAV and frontier inventories. Wins use net > $0.00000001, losses net < −$0.00000001. Average win and loss condition on sign. Payoff divides average win by absolute average loss. Profit factor divides total gains by absolute losses. Expectancy is mean closed-net dollars, including flats. Holding sessions are exit index minus entry index. Elapsed hours include nights and weekends.",
        "**Attribution and exposure.** Side net is price plus signed actions less costs. Price splits into changes in realized and unrealized P&L; cash receivables and restricted collateral retain their economic sign. Both sides share one book. RTH means regular trading hours. Mean RTH fractional exposure weights scheduled minutes. EOD dollar-years sum daily absolute marked side dollars / 252. Turnover is absolute physical traded notional. Cost drag = 10,000 × total cost / turnover in basis points. Peak marked exposure can exceed a submission limit after price changes.",
        "**Eligibility and funding.** A flat native candidate attempt is the first-rejection denominator. Source readiness, submitted proposals, entry fills and qualified stop reviews have separate counts. Proposal q includes observed selection proposals; model-wide q uses all eligible origins. Quantity reductions use target dollars compared to submitted marked dollars allowing one share of rounding.",
        "**Forecasts.** A is the absolute endpoint log return 240 scheduled minutes after origin. M is log1p(A/Mscale). Raw error and transformed error are reported on matured comparable rows. Bias equals predicted minus observed magnitude. Rank IC averages within-origin cross-sectional Spearman magnitude correlations. Baseline MSE skill is 1 − model MSE / baseline MSE on the same support.",
        "**Retrospective price labels.** A signed price log move is positive for a favorable underlying move on the actual entry side. MAE is the lowest observed signed log move including zero and MFE is the highest. Peak-to-trough measures deterioration from the running favorable extreme. Entry and exit windows use exact observed closing prices. The source status distinguishes missing endpoints from right censoring. Subsequent paths, realized regime, age and outcome bins have no role in trading decisions.")
    doc(OUT/"METHODS_AND_LIMITATIONS.md","Methods, comparability and limitations",
        "The authoritative path is each funded R3 VARIANT daily book in development and the saved CONTINUOUS or FRESH book later. All account-wide net, risk and side measures are reproduced against those records. To recover missing granular economics, the diagnostic observer used the original event engine for these five configurations. Each later annual order digest agreed byte-for-byte. The original development digest covers 120 books together. For its five-book subset the available independent evidence is every saved daily field, per-policy annual event counts and all nine order totals, archived exit time and reason, and ending inventory and cash. One nonmonetary peak-sector ratio differed by 5.55 × 10⁻¹⁷. The maximum decimal financial discrepancy across all account-days was "+g4["Decimal_max_residual"]+" dollars.",
        "Archived bars are assumed received two minutes after bar end. Provider first-publication and revision vintages are unavailable. History, parameters and forecast issuance follow the archived as-of conventions; independent verification of what a vendor displayed in real time is unavailable. Proxy tiers inherit the locked historical calibration vintage, with pre-2025 calibration in the later window. Observed-day and statistical proxies reflect different missingness patterns. Neutral momentum applies only at exit. All forward labels are retrospective and remain outside strategy code.",
        "The survivor universe contains 20 names. Development selection used a 216-account screen, ten selections and 120 interventions. Later dates have already been inspected. Both within-year and cross-policy trades share tickers, dates and market conditions. Reported differences are descriptive. Effective independent sample sizes are smaller than the number of rows, particularly for R07 and for the 61-session Q1 accounts.",
        "Funding assumes 150% short collateral and 2% ACT/365 short borrow. Fills use archived minute price proxies, adverse rounding, 5 bp spread and 5 bp impact per side plus $0.005/share with a cumulative $1 physical-order minimum. Exchange quotes, real fills, stock-specific locate availability, alternate strategy outcomes and tick-level stop-touch sequencing are unobservable. Corporate actions and claims are booked separately from split-consistent diagnostic prices. The available daily panel is a survivor-stock market context with different exposure from the five strategies.",
        "[Data vintages](source_snapshots/repaired_feature_provenance/FEATURE_TREATMENTS_LOCK.json) · [Parity evidence](QA_AND_RECONCILIATION.json) · [Market comparison](standard_analytics/tables/BENCHMARK_CONTEXT.csv)")
    inv=pd.read_csv(OUT/"SOURCE_COPY_MANIFEST.csv")
    doc(OUT/"INPUT_INVENTORY.md","Input inventory and copy provenance",
        f"The intake verified 2,791 input hashes and 139 members of the successful parent R3 bundle. The copy register lists {len(inv)} selected files and {int(inv['copy'].notna().sum())} local byte-identical snapshots. The parent input manifest enumerates lower-level source hashes and repo-relative locations. Each CSV/Parquet entry includes row count and schema. Dates, key choices and account selection are summarized below.",
        "| Status | Input and keys | Actual coverage and use |\n|---|---|---|\n| FOUND | Frozen five, original R3 feature partitions and schema receipts | 20-stock panel, partitioned by year, archived timestamps and locked quality hierarchy |\n| FOUND | VARIANT and replay account ledgers keyed by design/account/date | 2021-01-04–2024-12-31, 2025-01-02–2026-03-31 and 2026-01-02–2026-03-31. Filter the five exact IDs. |\n| RECONSTRUCTABLE, verified | Account/fill/order/ticker/minute and signed episode entry | Only the frozen five. Funded daily accounting, annual event counters and exit clocks reconcile. |\n| FOUND | Forecast and realized magnitude keyed by stock/origin and checkpoint | F21–F24 and transferred F24, 122,935 matured outcomes across both periods |\n| FOUND | Stock panel daily market context | Comparable dates require ≥10 stocks. No external benchmark acquisition. |\n| UNOBSERVABLE_AT_SAVED_GRAIN | Vendor first release, revisions, real fills, actual locates and quotes | Assumed receipt time and modeled execution are documented separately. |",
        "Original snapshot scorecards can contain additional policies or repeated summary windows. The canonical derived scorecard filters immutable IDs and uses exactly one row per design/account/period. The earlier diagnostics contributed only strategy-independent model and panel evidence.",
        "[Copy and source hashes](SOURCE_COPY_MANIFEST.csv) · [Parent source inventory](source_snapshots/original_freeze_and_receipts/INPUT_AND_CODE_MANIFEST.json) · [Yearly R3 feature store manifest](source_snapshots/repaired_feature_provenance/FEATURE_STORE_MANIFEST.json)")
    fi=[]
    for i,x in enumerate(figs,1):
        data=" · ".join(f"[{PathName(p)}]({p})" for p in x["tables"])
        fi.append(f"{i}. **{x['title']}** · [PNG]({x['png']}) · [editable SVG]({x['svg']}). {x['caption']} Data: {data}.")
    doc(OUT/"FIGURE_INDEX.md","Course figures and source tables","Each numbered item has one PNG, one editable SVG and the data needed to reproduce it.",*fi)
    cols=["account_id"]+[v[0] for v in per]+["long_net","short_net","avg_win","avg_loss","turnover_per_100_sessions"]
    tab(A/"slide_tables/metric_comparison.csv",card[cols])
    doc(A/"CHART_DATA_INDEX.md","Presentation assets","[All chart sources and captions](../FIGURE_INDEX.md) · [Slide-by-slide graph choices](../PRESENTATION_STORYBOARD.md) · [Comparable funded results](slide_tables/metric_comparison.csv)",
        "The slide table uses the same units and definitions across 1,005 development sessions, 311 continuous later sessions and 61 fresh Q1 sessions. It also contains the calendar subperiods. Both historical windows were previously inspected. Each account has independent $100,000 funding.")
    doc(A/"slide_figures/README.md","Slide figure sources","[Publication PNGs, editable SVGs and captions](../../FIGURE_INDEX.md) · [Storyboard](../../PRESENTATION_STORYBOARD.md)")
    slides=[
      ("Five native policies","Two use W2 and three use F4. All five use B exits and keep their own $100,000 balance.","01_funded_paths","FINAL_FIVE_STRATEGY_RULES.md"),
      ("The forecast sets size","The S2-C target is a 240-trading-minute absolute move; q ranges from 0.5 to 1.5.","mean_q","LSTM_MODEL_VS_TRADING.md"),
      ("R3 source reconstruction","365 of 860 continuous openings used exact original ATR; 386 used observed-day and 109 statistical ATR proxies.","atr_quality","later_mechanism_diagnostics/SOURCE_AVAILABILITY.md"),
      ("Selection history","216 funded screen accounts preceded 120 intervention arms. The five selected policies are a development-selected set.","Sharpe","source_snapshots/original_freeze_and_receipts/NEW_FIVE_SELECTION_AUDIT.md"),
      ("Development paths","All five gained over 1,005 sessions. M05 earned $13,401 and reached a 6.4% maximum drawdown.","NAV_DD_M05","CROSS_PERIOD_COMPARISON.md"),
      ("Continuous and fresh Q1","BN-M02 earned $2,765 in carried Q1 and $506 in fresh Q1 across the same 61 sessions.","NAV_DD_BN-M02","standard_analytics/profiles/BN-M02_F4-B_L2.md"),
      ("Capital and risk","Mean later gross exposure ranged from 1.8% for R07 to 38.7% for BN-M02.","mean_RTH_gross","CROSS_PERIOD_COMPARISON.md"),
      ("Signed contributions","M06 earned $4,980 long and lost $4,930 short, leaving $49 after costs.","side_LATER","later_mechanism_diagnostics/FAILURE_EVIDENCE_MATRIX.md"),
      ("Transaction costs","M05 incurred $2,897 in later fees, spread, impact and borrow. Both physical sides pay 5 bp spread and 5 bp impact per fill.","cost_LATER","METRIC_DICTIONARY.md"),
      ("Closed episodes","M05 won 35.3% of 221 continuous closed-net episodes. R07 had only eight closures.","win_rate","standard_analytics/tables/LONG_SHORT_TRADE_STATS.csv"),
      ("Concentration","AMD supplied 94.8% of positive ticker contributions for R07 and 59.3% for M06 during the continuous later period.","stock_contribution","standard_analytics/tables/STOCK_SECTOR_CONTRIBUTION.csv"),
      ("First rejection","71 of 1,028 flat attempts first failed for missing inputs, including 56 missing genuine momentum.","entry_funnel","later_mechanism_diagnostics/SOURCE_AVAILABILITY.md"),
      ("Entry direction","M05 placed 120 short openings and lost $5,278 on that side. The chart compares four fixed forward horizons.","entry_sign","later_mechanism_diagnostics/SHORT_SIDE_FAILURES.md"),
      ("Timing of actual stops","Three M05 short cases show the 10th, 50th and 90th closed-P&L ranks. The vertical line marks the physical exit.","paths_M05_SHORT","later_mechanism_diagnostics/STOP_BEHAVIOR_AND_EXCURSIONS.md"),
      ("Magnitude transfer","42,675 later realized endpoints matched the frozen forecast. Mean predicted magnitude was 1.078% versus 1.099% realized.","forecast_skill","LSTM_MODEL_VS_TRADING.md"),
      ("What holds up","Three of five continuous books finished above funding. M05 lost in both 2025 and carried Q1; BN-M02’s Q1 reversed its 2025 loss.","cagr","EXECUTIVE_SUMMARY.md")]
    doc(OUT/"PRESENTATION_STORYBOARD.md","Final course presentation · 16-slide storyboard",
        *[f"## {i}. {title}\n\n{take} {link(fig)} · [Slide source and definitions]({src})." for i,(title,take,fig,src) in enumerate(slides,1)],
        "Use the [common-convention slide table](presentation_assets/slide_tables/metric_comparison.csv). Footnote each economics slide with the independent account population, previously inspected window and cost convention. Q1 has 61 sessions. Event studies use correlated retrospective outcomes. Missing provider vintage, estimated fills and unavailable locates limit external validity.")
    doc(OUT/"extensions/README.md","Future append-only work","Use a new YYYY-MM-DD_topic_vN directory for each future authorized extension. Preserve the archived file hashes and stage snapshots. Record parent manifest digest and new inputs in the extension index.")
def PathName(p):
    return p.rsplit("/",1)[-1]
if __name__=="__main__":run()
