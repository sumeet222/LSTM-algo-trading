"""Render self-contained research notes, slide outline and separate policy profiles."""

import xml.etree.ElementTree as ET
import pandas as pd
import numpy as np
from shared import OUT, T, DATA, FIG, P1, P2, IDS, FREEZE, POL, NAMES, read
from figures import load, short


def md(name, text):
    (OUT / name).write_text(text.strip() + "\n")


def table(headers, rows):
    body = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    return "\n".join(body + ["| " + " | ".join(map(str, row)) + " |" for row in rows])


def number(x, fmt=".2f"):
    return format(x, fmt) if pd.notna(x) else "—"


def pct(x):
    return number(x * 100) + "%" if pd.notna(x) else "—"


def asset(stem, title):
    return f"[{title}](figures/{stem}.png)"


def run():
    s = load("PERIOD_SCORECARD")
    tr = load("TRADE_METRICS")
    sig = load("SIDE_METRICS")
    cause = load("MODEL_VS_SIGNAL_CAUSE_MATRIX")
    f = load("LSTM_FORECAST_METRICS_BY_PERIOD")
    bl = load("LSTM_MATCHED_MAGNITUDE_BASELINES")
    ep = pd.read_parquet(DATA / "COMPACT_EPISODES.parquet")
    profiles = []
    comp = []
    detail = {
        "BN-D04": "The close’s location within the previous 20 complete daily high/low ranges drives the weekly channel ranking. The 20-session completeness rule removed the 2025 opportunity set. All 52 weekly reviews had 2–9 rankable names. Q1 2026 had five qualifying weekly pools, and both sides lost money.",
        "M05": "Price must break the completed 09:30–10:00 range by five basis points. J1 requires six-hour relative confirmation on both sides. Short price losses of $3,406 in 2025 exceeded the $2,248 long price gain before costs. In carried Q1, shorts gained $704 net while longs lost $1,643.",
        "MICRO-CROSS-60": "The initial 60-minute stock return is compared with its available peer median. The selected wider long stop earned $4,904 more than the archived same-exit BASE in development. In 2025 long net contribution outweighed short losses. Both sides lost money in carried Q1.",
        "M04": "A large standardized gap requires a confirming first-hour move and above-reference volume. This was the original BASE book. In 2025 long net was positive, while short raw price P&L alone was −$1,901. Its low average gross exposure limits the dollar scale of both gains and losses.",
        "BN-D05": "The native divergence score sums ten prior overnight gap returns less their intraday returns. H1 vetoes a new short unless its past six-hour return trails the eligible peer median. In 2025 long raw price P&L was roughly flat and short raw price P&L was negative. Carried Q1 short gains partly offset long losses.",
    }
    for pp in FREEZE:
        p = IDS[pp["account_id"]]
        native = pp["id"]
        profiles.append(f"[{p}](profiles/{p}.md)")
        z = s[(s.policy == p) & s.period.isin(["Development", "Zoom", "2025", "2026"])].copy()
        z["order"] = (
            z.period.map({"Development": 0, "Zoom": 1, "2025": 2, "2026": 3})
            + (z.design == "FRESH") * 0.5
        )
        z = z.sort_values("order")
        rows = []
        trows = []
        model = []
        for r in z.itertuples():
            lab = ("2023–24 zoom" if r.period == "Zoom" else r.period) + (
                " fresh" if r.design == "FRESH" else " carried" if r.period == "2026" else ""
            )
            rows.append(
                [
                    lab,
                    f"${r.net_USD:+,.2f}",
                    pct(r.net_return),
                    number(r.annualized_Sharpe),
                    pct(r.max_drawdown),
                    pct(r.mean_RTH_gross),
                    f"{int(r.entries)} / {int(r.closed)}",
                ]
            )
            tt = tr[(tr.policy == p) & (tr.period == r.period) & (tr.design == r.design)]
            for a in tt.itertuples():
                trows.append(
                    [
                        lab,
                        a.side,
                        f"{a.entries} / {a.closed} / {a.open_at_end}",
                        f"{a.wins}/{a.wins + a.losses}",
                        f"{a.price_wins}/{a.price_wins + a.price_losses}",
                        number(a.mean_win, ".0f"),
                        number(a.mean_loss, ".0f"),
                        number(a.held_sessions_p50, ".0f"),
                    ]
                )
            if r.period in ("Development", "2025", "2026"):
                g = ep[
                    (ep.policy == p)
                    & (ep.design == r.design)
                    & ep.entry_date.between(r.start_date, r.last_date)
                ]
                model.append(
                    [
                        lab,
                        len(g),
                        number(g.q.median()),
                        int((g.q == 0.5).sum()),
                        number(g.magnitude.mean() * 100, ".3f"),
                        f"{int((g.entry_h10 > 0).sum())}/{g.entry_h10.count()}",
                    ]
                )
        extremes = []
        for group in ("DEVELOPMENT", "CONTINUOUS", "FRESH"):
            e = ep[(ep.policy == p) & (ep.design == group) & (ep.reason != "OPEN")].dropna(
                subset=["net"]
            )
            if len(e):
                for rank, ix in [("highest", e.net.idxmax()), ("lowest", e.net.idxmin())]:
                    a = e.loc[ix]
                    extremes.append(
                        [
                            group.lower(),
                            rank,
                            a.ticker,
                            a.side,
                            a.entry_date,
                            a.exit_date,
                            f"${a.net:+,.2f}",
                        ]
                    )
        md(
            "profiles/" + p + ".md",
            f"""# {p}

![Policy portrait](../figures/profile_{native}.png)

{detail[native]}

**Frozen rules.** {pp["cadence"]} cadence, {pp["exit_method"]} exit, {pp["arm"]} arm. Long/short notional coefficients {pp["long_notional_coefficient"]:.3f}/{pp["short_notional_coefficient"]:.3f}, ATR intercepts {pp["long_atr_intercept"]:.2f}/{pp["short_atr_intercept"]:.2f}, six-hour confirmation {pp["long_rel6"]}/{pp["short_rel6"]}. Each morning q review uses the unsigned 240-minute magnitude. {("Hourly C also uses contemporaneous relative magnitude rank where available." if pp["exit_method"] == "C" else "The B exit uses the ATR/momentum stop without the neural rank adjustment.")}

{table(["Window", "Net", "Return", "Sharpe", "Max DD", "Mean gross", "Entries / closes"], rows)}

### Side and trade quality

{table(["Window", "Side", "Entry / close / open", "Net wins / classified", "Price wins / classified", "Mean gain $", "Mean loss $", "Median sessions"], trows)}

Dollar summaries cover uniquely attributable closes. Price winners use external first/last fills. An empty denominator means there was no classified outcome. Final inventory stays marked.

### Actual forecast use

{table(["Window", "Entries", "Median q", "At 0.50", "Mean forecast %", "Favorable at 10 sessions / observed"], model)}

### Identified extremes

{table(["Design", "Identified rank", "Ticker", "Side", "Entry", "Exit", "Net"], extremes)}

Later extremes rank the observed dollar subset. The [top/bottom table](../tables/TOP_AND_BOTTOM_TRADES.csv) gives the observed pool, possible signed-price rankings and separate annual windows. Read alongside the [shared magnitude evaluation](../LSTM_FORECAST_EVALUATION.md) and [side attribution](../tables/SIDE_METRICS.csv).""",
        )
        vals = [
            z[(z.period == k) & (z.design == d)].iloc[0]
            for k, d in [
                ("Development", "DEVELOPMENT"),
                ("2025", "CONTINUOUS"),
                ("2026", "CONTINUOUS"),
                ("2026", "FRESH"),
            ]
        ]
        comp.append([native, *[pct(v.net_return) for v in vals]])
    frows = [
        [
            r.period,
            f"{r.n:,}",
            number(float(str(r.MAE)) * 10000, ".2f"),
            number(float(str(r.MSE)) * 1e6),
            number(float(str(r.bias)) * 10000),
            number(r.rank_IC, ".3f"),
            f"{r.positive_IC}/{r.origins_IC}",
            pct(r.tail_miss),
        ]
        for r in f.itertuples()
    ]
    brows = [
        [
            r.period,
            r.benchmark,
            f"{r.n:,}",
            pct(r.skill),
            number(float(str(r.model_MAE)) * 10000),
            number(float(str(r.benchmark_MAE)) * 10000),
        ]
        for r in bl[bl.period.isin(["Development", "2025", "2026"])].itertuples()
    ]
    md(
        "LSTM_FORECAST_EVALUATION.md",
        f"""# Did the frozen magnitude forecast generalize?

**It retained useful relative information on its own target, with weaker ranking and limited tail discrimination.** In 2025 the frozen F24 model reduced raw squared error by 19.1% relative to the pre-existing stock/slot magnitude on 34,260 matched observations. In Q1 2026 it reduced squared error by 17.3% on 8,415. Mean Spearman IC declined from 0.333 across original scientific folds to 0.292 and 0.259. Retrospective fit of physical equity trades answers a different question. [Forecast skill](figures/forecast_skill.png) · [Monthly rank IC](figures/forecast_rank_ic.png)

{table(["Origin window", "Labeled N", "MAE (bp)", "MSE × 10⁶", "Bias (bp)", "Mean IC", "Positive / defined IC", "Tail miss"], frows)}

All observations have equal weight in this descriptive comparison. One basis point is 0.0001 of absolute log return. Bias is predicted less realized. Rank uses contemporaneous cross-sections with at least ten valid pairs. Ties and zero correlations are distinct from negative correlations. Overlapping forecast windows and a shared stock panel limit inferential precision. The [original prefix-scale transformed losses](tables/ORIGINAL_WEIGHTED_LOSS.csv) retain the scientific fold weights.

### Benchmarks and calibration

{table(["Window", "Benchmark", "Pairwise N", "MSE reduction", "Model MAE (bp)", "Benchmark MAE (bp)"], brows)}

The prefix b is a stock-and-clock-slot baseline. The rolling control is the median of strictly matured, same-slot absolute 240-minute endpoint moves. EWMA is an RMS endpoint-movement proxy with 0.94 decay and a different loss target. Their availability depends on valid trailing observations. Q1 2026 rolling median and model MAE were essentially tied on their 5,927 common rows. All pairwise MSE comparisons use the very same realized labels. The calibrated model retained rank information while underpredicting many extreme realized moves. Of 910 Q1 observations above the historical 90th percentile (0.02420), 99.1% had a forecast below that threshold. An absolute-movement point forecast targets typical conditional magnitude, so that exceedance statistic describes its limitations as a tail alarm. [Calibration](figures/forecast_calibration.png) · [Full-range density](figures/forecast_density.png) · [Ticker error](figures/forecast_ticker_errors.png)

### Chronology, vintage and forecast support

Historic F21–F24 rows come directly from each annual scientific OOS file. Their eligibility, mixture of trading slots and training vintages differ from the all-hour transfer opportunity grid. The original F24 scientific panel alone had MAE 64.77 bp and IC 0.315 on 19,820 rows. That same frozen checkpoint supplied the later predictions. Its training ended September 29, 2023. Its last calibration label matured December 29, 2023 at 19:32 UTC. The archived 140-key operational parity fixture matched exactly. Decode uses the frozen prefix scale 0.00617444719514992 and conditional C3 factors 1.116060942657516 intraday and 1.1827459536995002 overnight. Original M-domain loss uses log1p(A/scale). The archived later decoded values allow recovery of unconstrained Mhat only above the zero decoder clamp. [Model and parity receipt](../hf20_final_p2_frozen_five_v1_0/FORECAST_READYNESS_AND_VINTAGE.json)

2025 issued 34,749 of 34,820 stock-slot opportunities. Q1 issued 8,535 of 8,540. Eighty December 2025 stock-origin endpoints crossed into 2026, with 78 genuine later labels. Annual primary measurements exclude that group. Eighty March endpoints reached beyond the data frontier and were censored. At other origins, absent orderable forecasts and missing genuine anchors or endpoint prints explain the remaining gaps. The [coverage table](tables/LSTM_FORECAST_COVERAGE.csv) accounts for every opportunity. The [operational historical grid](tables/ORIGINAL_OPERATIONAL_MODEL_COVERAGE.csv) includes opportunities omitted by the original scientific evaluation.

### Where model use diverged from trade performance

The model estimated unsigned movement over 240 scheduled minutes. Its ordering can reward forecasts of both rising and falling names. Native rules determine direction, q determines tentative size, and only BN-D04 C adjusts stop distance directly with the model rank. Of 333 continuous later closes with unique clocks, 332 lasted longer than the forecast horizon. The median was 3,270 trading minutes. Daily q updates use fresh forecasts inside these positions. They do not turn a four-hour label into a multi-session forecast.

In 2025, 58 of 94 source-matched short entries moved adversely by the tenth session. In carried Q1 2026 only 18 of 55 observed long entries moved favorably at the same horizon. BN-D04's 2025 account stayed dormant while model coverage exceeded 99%. MICRO-CROSS produced different funded outcomes under the archived sizing controls, which carried different exposures. Neither the model's decaying rank IC nor its retained benchmark skill uniquely explains these trading results. [Forecast versus native direction](figures/forecast_vs_direction.png) · [q bins at entry](figures/forecast_trade_bins.png) · [Funded controls](figures/funded_sizing_controls.png)

The original trade-selection years were inspected repeatedly. A qualitative 2025 annotation had been viewed before freeze. A 2026 Merck dividend metadata response was seen after the policy/model lock and before the 2025 seal. The recorded arithmetic excluded the incidental information. Both later evaluations retain those qualifications. The short quarter, changing opportunity set and shared stock exposures limit generalization beyond March 2026.""",
    )
    md(
        "EXECUTIVE_FINDINGS.md",
        f"""# What changed after development?

{table(["Frozen native", "2021–24", "2025", "Q1 2026 carried", "Q1 2026 fresh"], comp)}

**Model skill persisted; the funded gains did not.** Relative to the stock/slot reference, the original-fold, 2025 and Q1 2026 MSE reductions were 19.1%, 19.1% and 17.3%. Magnitude rank IC weakened, and MAE rose from 69.61 bp to about 72.37 bp. The switch from historical fold vintages and scientific eligibility to hourly F24 transfer matters. [Forecast evaluation](LSTM_FORECAST_EVALUATION.md)

**MICRO-CROSS-60 had the strongest development Sharpe, 1.03**, with a 15.82% gain, 3.37% maximum drawdown and 22.74% average gross. M04's drawdown was marginally smaller at 3.34%, alongside a 3.35% gain and 0.38 Sharpe. MICRO-CROSS was the only profitable book in 2025 (+$1,231.58). Its carried Q1 loss of $1,276.43 put the continuous book $44.85 below initial capital. All five lost money under both Q1 starting conventions. [Period scorecard](tables/PERIOD_SCORECARD.csv)

**The failure changed sides.** In 2025, 108 of 168 matched long entries moved favorably at 10 sessions, compared with 36 of 94 shorts. Two books show the cost of the short direction particularly clearly. M05 lost $3,406 in short raw price before costs, and M04 lost $1,901. BN-D05 also had negative short price P&L, while costs turned its small positive long price contribution into a long net loss. In carried Q1, 18/55 observed long entries and 13/25 shorts were favorable. M05 shorts contributed +$704 and longs −$1,643. These are correlated episodes within funded books. [Direction after entry](figures/entry_direction.png) · [Side bridge](figures/side_contributions.png)

**Stops sometimes surrendered subsequent gains and sometimes protected capital.** Across 153 measured long stop exits in 2025, the median subsequent 10-session signed move was +2.01%. For 46 measured long exits in carried Q1 it was −0.68%. Post-exit prices were unknown when the trade closed. Pre-exit adverse excursions, fill costs and the availability of capital all matter to an attainable counterfactual. [Loss-stop paths](figures/stop_cost_of_waiting.png)

**A source gate explains one entire year.** BN-D04 required ten names with 20 complete prior daily highs and lows. Its 52 weekly 2025 panels contained 2–9. It placed no trade, earned 0% and had undefined Sharpe. Five of thirteen Q1 weekly pools cleared the quorum. This prevented exposure even though 4,992/5,000 stock-level morning forecasts were ready in 2025. [Opportunity gate](figures/bn_d04_gate.png)

**Sizing changed exposure, and the historical advantage was conditional.** On the full later MICRO-CROSS path, S2-C lost $44.85 at 17.12% average gross, equal sizing lost $1,160.46 at 27.50%, rolling risk gained $3,503.71 at 24.15%, and EWMA gained $349.81 at 14.82%. Three AVGO availability differences qualify the original 2024 controls. Every BN-D04 control retains its neural C exit. [Matched funded controls](tables/CLASSICAL_FUNDED_COMPARISON.csv)

**Short hedging remains a counterfactual question.** In 2025 MICRO shorts gained on 25 of 125 down-NAV days even though their annual net was −$1,389. M05 shorts gained on 11 of 119 down days. These observations establish some contemporaneous offsets. They cannot establish what the drawdown or ES would have been with different collateral, capital, and orders. The optional long-only funding experiment was omitted to keep this pass on the actual approved books. [Hedge-day receipts](tables/HEDGE_AND_WORST_DAYS.csv)

The 2021–24 period was repeatedly used to choose these five. The 2025 annotation and 2026 Merck disclosure qualify the later evaluations. Evidence ends March 31. Future research could separate how well sizing allocates a fixed gross budget from how well the unsigned model ranks movement. That comparison would need a prospective design.""",
    )
    docs = [
        "# Failure diagnosis",
        "",
        "The accounting bridge can establish a source gate, a price loss, and a cost debit. Different stops, gross exposures or admission rules would change the later funding path. The classifications below describe the strongest observed evidence.",
        "",
    ]
    for pp in FREEZE:
        p = IDS[pp["account_id"]]
        docs += ["## " + p, "", detail[pp["id"]], ""]
        g = sig[(sig.policy == p) & sig.period.isin(["Development", "2025", "2026"])]
        docs += [
            table(
                [
                    "Window / design",
                    "Side",
                    "Entries",
                    "Marked price $",
                    "Net $",
                    "Median 10s from entry",
                    "Median 10s post-stop",
                ],
                [
                    [
                        r.period + " " + r.design.lower(),
                        r.side,
                        r.entries,
                        number(r.price_USD, "+,.0f"),
                        number(r.net_USD, "+,.0f"),
                        pct(r.signed_h10_median),
                        pct(r.post_stop_10_median),
                    ]
                    for r in g.itertuples()
                ],
            ),
            "",
        ]
    docs += [
        "[Full per-side evidence](tables/FAILURE_ATTRIBUTION_MATRIX.csv) · [Model versus signal classifications](tables/MODEL_VS_SIGNAL_CAUSE_MATRIX.csv) · [Forecast quality](LSTM_FORECAST_EVALUATION.md)",
        "",
        "SUPPORTED applies to recorded account dollars, observed clocks, source counts and matched forward marks. Exit and sizing explanations remain PLAUSIBLE_NOT_CAUSAL. Inactive periods have NOT_APPLICABLE directional outcomes. Missing allocation, unresolved clock assignments and counterfactual risk use UNRESOLVED_OR_UNOBSERVABLE.",
    ]
    md("FAILURE_DIAGNOSTIC_MATRIX.md", "\n".join(docs))
    slides = [
        (
            "Five ways to choose trade direction",
            "profile_M05",
            "Five independent $100,000 books share one unsigned risk forecast. Four use B exits and one uses C.",
            "A single account's gains cannot be added to another as an investable ensemble.",
        ),
        (
            "Three evaluation windows",
            "equity_carried",
            "1,005 development sessions, 250 in 2025 and 61 in Q1 2026.",
            "Development and later funding starts are separate. Both later periods have disclosed access qualifications.",
        ),
        (
            "Development stability",
            "annual_returns",
            "All five finished development above initial capital. MICRO-CROSS had the highest Sharpe at 1.03.",
            "Repeated historical selection affects these results.",
        ),
        (
            "Did gains persist?",
            "equity_2025",
            "Only MICRO-CROSS gained in 2025, +1.23%. BN-D04 stayed flat.",
            "One year of zero exposure supplies no directional evidence.",
        ),
        (
            "Risk and capital at work",
            "drawdown_exposure",
            "MICRO-CROSS fell from 22.74% mean development gross to 17.07% in 2025.",
            "Use whole-book drawdown, with exposure alongside.",
        ),
        (
            "How many trades?",
            "entry_activity",
            "The continuous books opened 271 positions in 2025 and 97 in Q1 2026.",
            "A resize is not an opening. Compare per 100 sessions.",
        ),
        (
            "Payoff and observability",
            "win_loss_payoff",
            "All 2,527 development closes have net dollars. Later observed dollars cover only uniquely attributable trades.",
            "Price outcomes have a larger observable sample.",
        ),
        (
            "Where the dollars went",
            "cost_bridge_2025",
            "M05 lost $3,406 on the short price component before trading fees and borrow.",
            "Count spread and impact once.",
        ),
        (
            "Why one model-ready book stayed in cash",
            "bn_d04_gate",
            "None of 52 weekly 2025 pools reached ten valid ranges, while 34,749 stock-hour forecasts were issued.",
            "Complete daily extrema have stricter source requirements.",
        ),
        (
            "Were the entries directionally useful?",
            "entry_direction",
            "Only 36/94 observed 2025 shorts were favorable ten sessions later. In carried Q1 just 18/55 longs were favorable.",
            "Fixed ex-post price horizon; not funded horizon P&L.",
        ),
        (
            "What happened after stops?",
            "stop_cost_of_waiting",
            "Median subsequent ten-session long performance shifted from +2.01% in 2025 to −0.68% in carried Q1.",
            "Show MAE/MFE before exit alongside later follow-through.",
        ),
        (
            "Did the frozen LSTM forecast movement?",
            "forecast_skill",
            "Stock/slot MSE skill was +19.1% in 2025 and +17.3% in Q1.",
            "Matched raw absolute endpoints from the original 240-scheduled-minute clock.",
        ),
        (
            "Ranking and tail calibration",
            "forecast_rank_ic",
            "Mean magnitude IC fell from 0.333 to 0.292 and 0.259.",
            "Compare original fold vintages to fixed F24. The high-target tail was often underpredicted.",
        ),
        (
            "Forecast, sign and size",
            "forecast_vs_direction",
            "332 of 333 timed continuous later closes lasted more than 240 trading minutes.",
            "Daily risk reviews and native direction serve distinct roles.",
        ),
        (
            "The Q1 carry and hedge questions",
            "side_contributions",
            "M05 carried short +$704 and long −$1,643. Every funded Q1 account lost.",
            "Fresh-start trades and carried positions form separate populations.",
        ),
        (
            "What the evidence supports",
            "funded_sizing_controls",
            "On the later MICRO-CROSS path S2-C lost $45, rolling gained $3,504, and equal lost $1,160.",
            "Gross exposures differ, so the controls do not isolate predictor quality.",
        ),
    ]
    md(
        "PRESENTATION_STORYBOARD.md",
        "# A 16-slide research presentation\n\n"
        + table(
            ["Slide", "Asset", "Numerical takeaway", "Speaker qualification"],
            [
                [i, asset(stem, title), take, lim]
                for i, (title, stem, take, lim) in enumerate(slides, 1)
            ],
        ),
    )
    idx = []
    for p in sorted(FIG.glob("*.png")):
        if p.with_suffix(".svg").exists():
            nodes = ET.parse(p.with_suffix(".svg")).findall(".//{http://www.w3.org/2000/svg}text")
            title, note = ["".join(n.itertext()) for n in nodes[-2:]]
        else:
            title, note = (
                "Large endpoint moves exceeded the forecast range",
                "Log count density on original full target range. Genuine matched observations only.",
            )
        idx.append([asset(p.stem, title), note])
    md("FIGURE_INDEX.md", "# Figure index\n\n" + table(["Slide-ready PNG", "How to read it"], idx))
    md(
        "README_START_HERE.md",
        "# Frozen five · trading and forecast diagnostics\n\nThe magnitude model kept measurable skill. Native direction, sparse eligible ranges, costs and different exposures explain why the five funded books had very different outcomes. This packet covers January 2021 through March 2026. The [executive findings](EXECUTIVE_FINDINGS.md) give the numbers and interpretation. The [16-slide storyboard](PRESENTATION_STORYBOARD.md) gives a presentation sequence.\n\n## Ten starting figures\n\n"
        + "\n".join(
            f"{i}. " + asset(k, t)
            for i, (k, t) in enumerate(
                [
                    ("forecast_skill", "Matched forecast skill"),
                    ("forecast_vs_direction", "Model skill versus native direction"),
                    ("annual_returns", "Calendar returns"),
                    ("equity_carried", "Later continuous NAV"),
                    ("bn_d04_gate", "BN-D04 eligibility"),
                    ("side_contributions", "Long and short P&L"),
                    ("entry_direction", "Fixed-horizon direction"),
                    ("stop_cost_of_waiting", "Adverse excursion and post-stop moves"),
                    ("funded_sizing_controls", "Funded sizing controls"),
                    ("later_trade_examples", "Four actual later trades"),
                ],
                1,
            )
        )
        + "\n\n## Five strategy profiles\n\n"
        + " · ".join(profiles)
        + "\n\n[All figures](FIGURE_INDEX.md) · [Tables](tables/) · [Forecast evaluation](LSTM_FORECAST_EVALUATION.md) · [Failure matrix](FAILURE_DIAGNOSTIC_MATRIX.md) · [Definitions](METRIC_DICTIONARY.md) · [Source and censoring](SOURCE_COVERAGE_AND_CENSORING.md) · [Reproduction](RUN_COMMANDS.md)\n\nDevelopment was repeatedly inspected. Later periods are qualified by documented prior access. Q1 carried and fresh results describe independently funded paths. Closed-trade net distributions state the number of identifiable outcomes.",
    )


if __name__ == "__main__":
    run()
