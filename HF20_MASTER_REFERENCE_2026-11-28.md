# HF20: master research reference

**Project:** LSTM for Algorithm Trading  
**Version:** 2.0 - 28 November 2026  
**Role:** primary reference for the project history, final frozen model, final five policies, results and completed diagnostics.  
**Development period:** 4 January 2021 to 31 December 2024.  
**Later trading period:** 2 January 2025 to 31 March 2026; fresh Q1 accounts are separate.  
**Status:** integrates the earlier research-history audit, the supplied freeze/specification and the completed final diagnostic archive. Unknown answers remain blank. Preparation used document inspection and recalculation from saved outputs; no new model training, inference, optimization or funded replay was performed.

This version supersedes the earlier `HF20_MASTER_RESEARCH_HISTORY.md` as the primary narrative reference. Historical sources and frozen artifacts retain their identities. The PDF and Markdown contain the same substantive report; the accompanying reference bundle preserves cited sources, figures and verification receipts.

## Contents

1. [Research outcome and central narrative](#1-research-outcome-and-the-central-narrative)
2. [Evidence basis and conventions](#2-audit-basis-evidence-strength-and-reading-conventions)
3. [Original question and signed-prediction program](#3-research-history-the-original-question-and-signed-prediction-program)
4. [Magnitude model and validation](#4-research-history-the-magnitude-model-and-its-validation)
5. [Trading, repair and selection history](#5-research-history-trading-repair-and-final-selection)
6. [Authoritative final five and standard performance](#6-authoritative-final-five-and-standard-performance)
7. [Later failure and mechanism diagnostics](#7-later-failure-and-mechanism-diagnostics)
8. [LSTM sizing versus classical controls](#8-lstm-sizing-versus-classical-controls)
9. [Market-state diagnostics](#9-market-state-diagnostics)
10. [Evidence audit findings](#10-evidence-audit-findings)
11. [Logical conclusions and project accomplishments](#11-reconstructed-logical-conclusions)
12. [Resolved gaps and remaining blanks](#12-resolved-gaps-and-remaining-blanks)
13. [Complete research-family register](#13-complete-family-register)
14. [Source register and literature](#14-source-register-and-literature)
15. [Primary-reference handoff](#15-primary-reference-handoff)

## 1. Research outcome and the central narrative

HF20 began with a signed prediction question: could a shared recurrent model rank short-horizon equity returns, and would broad-market information improve that ranking? The research record documents repeated attempts to improve the data, targets, optimization, temporal models, cross-stock information, and market conditioning. Those experiments did not establish a robust signed-ranking advantage. The team then pursued a distinct, more promising task: forecasting the **absolute endpoint movement over 240 scheduled trading minutes**. That branch produced S9-MAG and subsequently the calibrated, schedule-aware S2-C C-A model. [P01; P06; P11–P16; C_INV §§DESIGN–S2C-CA.]

The final magnitude predictor retained measurable information on its own target, including in the later descriptive evaluation. Its native equal-year development MSE was **0.0001065481678442692**, corroborated by the saved weighted-loss summary, and the Codex-transcribed equal-year magnitude IC was **0.3312359769**. The saved later tables give IC **0.2915636331 in 2025** and **0.2594842342 in Q1 2026**. The IC figures measure magnitude ordering; MSE measures magnitude forecast error. The final trading systems obtained direction from separate native rules and used S2-C chiefly to adjust position size. [D_WEIGHTED; D_PERIOD; R_CONT §§6–7; C_INV final predictor tables.]

Trading research progressed through an initial funded engine, eighteen native directional rules, holding/exit and exposure investigations, an early three-policy slate, a twenty-rule/four-sizing-arm comparison, literature-inspired mechanisms, the 216-account hybrid screen, 648 classical sizing controls, and 120 bounded interventions. The first five finalists subsequently performed poorly. The missingness investigation then exposed a distinct implementation mechanism: strict strategy-feature requirements could reject many intended entries even when forecasts were available. R2/R3 relaxed specific derived-feature requirements under explicit approximations. That restored activity without consistently improving economic selection. A separate repaired-data 36-to-10-to-120 search produced the final five. [R_CONT §§9–13; R_CV; T216; T120; T648; U_REPAIR; U_R3; C_INV trading and repair families.]

The final five are **R07_W2-B_J1, BN-D04_W2-B_L2, M05_F4-B_J1, M06_F4-B_L2 and BN-M02_F4-B_L2**. The supplied freeze and saved daily records now corroborate their continuous January 2025-March 2026 net results: **+$668.76, -$401.41, -$5,327.76, +$49.47 and +$1,473.73**, respectively. Return, Sharpe, drawdown and trade-statistic arithmetic was reproduced for all 45 account-period scorecards. Three books were positive; the five separate $100,000 accounts summed to **-$3,537.21**, after **$10,358.55** of modeled costs. This is a sum of separate books, not a jointly funded portfolio result. [N_F1; N_P1-N_P6; E_FINAL.]

The historical accomplishment is consequently a documented investigation with a positive magnitude-forecasting result, substantial data and execution work, explicit negative trading results, and a concrete diagnosis of how missing derived inputs affected decisions. The record does **not** establish a persistent trading edge, a universal advantage for LSTM sizing, exact method replication, or a unique causal explanation for the development-to-later deterioration. Those distinctions are central findings of the history rather than qualifications to remove from it. [C_DEC; C_CONFLICT; D_FORECAST; T648; U_R3.]

### 1.1. The final system's components

```mermaid
flowchart TD
    A["Frozen S2-C magnitude forecast"] -->|"Magnitude to sizing multiplier"| C["Funded trading account"]
    B["Native directional rules"] -->|"Long or short admission"| C
    D["R3 strategy features"] -->|"Feature and confirmation eligibility"| B
    D -->|"ATR and exit momentum"| C
    C --> E["Performance and diagnostics"]
```

R3 repaired the strategy-feature treatment. It did not refit the frozen LSTM or turn unsigned forecasts into signed predictions. [TRESELECT; U_R3; C_INV §§PIT-R0-R3, R3-LATER.]

### 1.2. The findings that should anchor the course report

**The development hit rate needs its selected-parent denominator.** The repaired screen had 42 profitable books out of 216. All 20 BASE accounts subsequently used as parents were already profitable. Among their 120 variants, 117 remained profitable, but only 75 improved net dollars against the matching BASE; 41 worsened and four were unchanged. The 97.5% headline is not a 97.5% intervention-improvement rate. [N_D1-N_D3.]

**Short-side weakness was already present in development.** All five final short sides lost in both periods. In the later period, shorts were negative before costs as well as after costs. M05 lost most because short losses remained substantial and its development long-side gain disappeared. M06's near-zero total conceals roughly $5,000 of profit on longs offset by a similar short loss. [N_P5; N_M04.]

**Forecast information and profitable sizing are separate findings.** The later magnitude forecast retained positive rank IC. Yet S2-C sizing beat equal sizing on net in four of five policies, rolling risk in two and EWMA risk in two; no policy beat all three. Every full-period descriptive confidence interval for mean daily return differences included zero. These comparisons support a qualified forecast result and mixed trading results. [N_M18-N_M19; B/ACCOUNT_PERIOD_SCORECARD.csv; B/BASELINE_VS_S2C_PAIRED_DELTAS.csv.]

**Repair improved participation without resolving the economic problem.** For the final five, missing-input first rejections were 388/3,485 (11.13%) in development and 71/1,028 (6.91%) later. The older 2.32% figure belongs to a different five-policy cohort. A repaired data gate is not proof of a profitable recovered opportunity. [N_C1; TOLD.]

**The later replay remains exploratory.** Both periods had been inspected during prior research. The final freeze precedes its particular replay, and its available hash bindings can be checked; that does not recreate an untouched test. Provider publication/revision history, real fills and live short financing are not observed. Quantitative causal shares for selection bias, regime change and intervention design remain blank. [N_F1; N_Q2; C_CONFLICT.]

### 1.3. A reading route

Sections 3-5 reconstruct the logical research sequence and retain unsuccessful experiments. Section 4 identifies the final model and separates scientific weighting from pooled diagnostics. Sections 6-9 contain the final policies and checked economic evidence. Sections 10-12 explain resolved contradictions, conclusions and remaining unknowns. Sections 13-14 preserve the complete family register and source trail. For presentations, exact final-model and final-five numbers should come from these sections; older experimental numbers are historical context.

## 2. Audit basis, evidence strength and reading conventions

### 2.1 What was available

The uploaded Codex archive contains **six Markdown documents and one CSV source index**. Direct inspection confirms **58 research families**, **3,659 source-index rows** and **3,582 distinct cited source paths**. These counts describe a reconstruction and its references, not 3,659 executed experiments. The referenced repository's original run directories, checkpoints and most result files are not included in that ZIP. The index's `in working index` and `local working tree` labels describe the environment Codex inspected. [C_INV opening register; C_INDEX, direct row/path count.]

The audit also used the **sixteen supplied course-project files**, including the original proposal PDF, and recovered earlier methodology documents, continuation records, original screen scorecards, the new final-five coverage table, and the completed **old-five** diagnostics archive. That older archive contains 196 non-directory files after excluding macOS metadata. Relevant text, tables and receipts were inspected; the existence of the archive is not a claim that every figure or code path was revalidated. It supplies additional final-model evidence, but its trading results describe the earlier five. [P01–P16; R_CONT; R_CV; T216; T120; TCOV; D_FORECAST; D_WEIGHTED; D_PERIOD.]

Some recovered documents are later preserved versions of earlier-named files. A filename's date and a present-day copy do not establish that those exact bytes were available at the historical decision. Current copies, original names, evidence roles and SHA-256 digests are recorded in `evidence/SOURCE_MANIFEST.csv`. Source IDs below map to the source register in §14. Supplied inputs were preserved, and the source bundle retains the Codex reconstruction as received.

The newly supplied final diagnostics ZIP contributes **593 retained non-directory content files**, after archive metadata is excluded. It contains the final-five freeze/specification, development screen and variant scorecards, 6,885 saved final-five account-days, 3,616 closed episodes, later event studies and both diagnostic extensions. The two separately supplied freeze/spec files are byte-identical to the archive copies. All 591 retained content entries named in the top-level output manifest matched their SHA-256 records; the market-state extension's 120 manifest entries also matched. Manifest agreement checks the delivered content, not the truth of every underlying historical observation. [N_F1-N_F5; N_Q1; E_MANIFEST.]

This update reproduced the final-five scorecard arithmetic, all 90 side-statistic rows and daily accounting identities. It also checked all 80 sizing scorecards from 7,440 saved daily rows, the saved classical q calculations, the market proxy and six state labels, and 480 state-accounting bridge rows. These totals overlap across reports and must not be added as independent observations. Historical engine tests and replay parity receipts were inspected; the engine, raw market feed and model were not rerun for this document. [E_FINAL; E_MECHANISMS; E_BASESTATE.]

### 2.2 Four evidence descriptions used throughout

| Description | What this audit can claim | What it does not establish |
|---|---|---|
| **Checked in an available table or receipt** | The cited fields were inspected; stated counts or arithmetic were checked where identified | That the underlying market archive, execution, training or metric implementation has been independently reproduced |
| **Corroborated by supplied documents** | Multiple available documents consistently describe an objective, result or decision | Independent empirical replication when those documents summarize the same underlying run |
| **Codex-reported** | The reconstruction states an outcome and points to an original record | Direct inspection of a primary artifact that is absent here |
| **Unresolved / blank** | Required evidence or a sufficiently precise answer was not found | Zero performance, proof that an event never occurred, or permission to fill the gap with a plausible story |

Prompts and design menus establish intended tests. Completed-result claims need saved output or a receipt. Synthetic proofs establish engineering behavior in fixtures. A financial reconciliation establishes an accounting identity; it does not authenticate historical provider arrivals or establish a trading edge. The source index occasionally assigns misleading evidence-status labels, so its metadata was not used as an automatic completion classifier. [P09 §§18–21; C_CONFLICT; audit findings A01-A03 in §10.]

The narrative cites internal sources in brackets, for example `[P14 §D.3]` or `[TCOV, design=CONTINUOUS]`. These are reference keys, not claims of primary status. Section headings and row filters are the principal locators; line numbers retained from working papers are supplementary. Original repository paths in the Codex files are evidence leads unless the relevant bytes are also present in this bundle.

### 2.3 Available conversation evidence

The visible conversation directly establishes the user's later decisions to freeze the repaired five for the course, restrict further work to diagnostics, compare standard performance across both periods, and apply deeper failure diagnostics only to 2025–2026. It also supplies the repaired results quoted above. [U_R3; U_DEV; U_DIAG.]

A history retrieval returned summaries of earlier user and assistant messages. It supports the recorded priority of equity Track 2 before options and preserves earlier requests to continue failed research honestly. It did not recover a complete linked transcript or a specific personal rationale for choosing C-A over near-tied CLOCK-C3. Some returned relative-age annotations were inconsistent, so they were not used to date experiments. Retrieved assistant recollections were not promoted into execution evidence. The formal course-objective reframing and exact C-A choice rationale remain blank. [H_REC; C_CONFLICT §Questions for conversation recovery.]

### 2.4 Research date, market period and evaluation status

Research activity occurred in 2026; the market data span several earlier windows. The initial pilot, short native-hour HF20, long-history architecture screens, annual F21–F24 studies and later funded replays use different samples. In particular, earlier studies had inspected 2025 and parts of early 2026 before the final repaired freeze. A later policy lock preceding a new replay is a valid local ordering claim; it does not restore a globally untouched test. Annual fold predictions can be chronological out-of-fold forecasts while the overall research program remains adaptive and retrospectively inspected. [C_INV §Market samples and shared methods; C_CONFLICT §Which periods were protected?; P15 §2; D_FORECAST §Chronology.]

The final economic evaluation should therefore be described as a **frozen-policy, out-of-development-period, retrospectively inspected exploratory replay**. No live or genuinely untouched full-pipeline confirmation was located. [U_REPAIR; U_R3; C_CONFLICT.]

## 3. Research history: the original question and signed-prediction program

### 3.1. What the project originally set out to answer

The starting question was whether a small shared LSTM could rank short-horizon **relative equity returns**, and whether adding broad-market information from the course's USA500 series improved ranking and trading after costs. A successful course result could be negative: the proposal explicitly allowed the conclusion that recurrence or market conditioning did not survive honest evaluation. It was not originally a raw-price prediction contest. [P01, pp. 1–2, 4–6; P06, §§1–3.]

The universe was deliberately staged. The proposal describes a five-stock prototype, approximately twenty stocks for the main experiment, and twenty to thirty for final scope; it explicitly reduces an earlier fifty-to-one-hundred-stock idea. The initial names AAPL/JPM/JNJ/WMT/CAT were a proposal, not the final HF20 panel. The shared contract then separated an across-sector Track A from a five-technology-stock Track B. Track A's required market comparison concerned USA500; Track B also required an incremental USATECH.IDX comparison. [P01, pp. 1–2; P06, §1, lines 14–25.]

The original scientific ambitions included four different questions: whether historical stock information predicted relative returns; whether external market information helped; whether recurrence improved on information-matched momentum/ridge controls; and whether a predictive improvement survived physical execution and costs. A later successful magnitude forecast would answer a different question. No supplied dated decision establishes that the team formally declared the original course-USA500 objective fully completed or retired. That final framing decision remains blank.

### 3.2. The architecture discussion established hypotheses, not tested discoveries

The early literature work treated published models as sources of mechanisms. MASTER motivated market-guided feature weighting; StockMixer motivated explicit cross-stock exchange; factor-oriented work motivated common/local structure; adaptive approaches motivated conditioning on **already matured** forecast outcomes. The design menu organized these into information access, temporal processing, market conditioning, factor structure, adaptation, targets, and validation. It did not authorize a Cartesian-product architecture search. [P02, introduction and §§15–20; P03, introduction and §16.]

The subsequent recurrent-cell review corrected an overbroad premise: more gates cannot recover observations that the model never receives. Shared parameters across stockwise LSTMs are not the same as observing other stocks' histories. The review separated information available, functions representable, and functions learnable reliably. Its proposed C1–C4 cells—separate write paths, coupled memories, common/local memory, and filtered conditional recurrence—were theoretical designs with falsification tests. The document states that no financial experiments or numerical replications were performed. [P04, §1, lines 5–63; §3, lines 184–218.]

Two particularly useful logical corrections should survive into the report. First, adding the same pooled vector to each stock representation and then applying an identical linear head can leave all pairwise rankings unchanged. Second, a signed latent edge or a state-dependent correlation is not automatically an identified predictive economic relationship. The signed-interaction review recommended first testing an interpretable restricted interaction, then asking whether recurrent memory helped, and only then learning communication structure. It also explicitly states that it performed no model training. [P04, §1, lines 33–41; P05, §1, lines 23–41; §§3, 13.]

These discussions were substantive design accomplishments. They do not establish that a novel recurrent cell was implemented, that a financial causal relationship was discovered, or that any proposed architecture outperformed a baseline.

### 3.3. The initial implementation plan and the engineering phase

The October 10 contract froze a staged design, not an already working system. It required separate decision, issuance, target-maturity, and execution clocks; training-only transformations; causal entry eligibility; physical portfolio arithmetic; and progressively more demanding model comparisons. P09's preflight table explicitly marks source, clock, features, simulator, neural tests, and confirmation as unverified, untested, pending, or unlocked. It states that no mandatory training or OOS result had been run or verified **as part of that design conversation**. [P09, §§18–21, lines 835–931; P08, §§1–3; P10, §§0–3.]

The Codex reconstruction reports the subsequent work needed to make those ideas executable. Native SIP hourly bars did not fit the intended session clock, so the team acquired thirty-minute bars and built session-anchored hours. Missing JPM bars, incomplete action information, formation-history questions, and uncertain USA500 timestamp semantics prevented a simple clean release. Synthetic tests exercised labels, matured historical M2, baselines, market gates, peer inputs, directed lags, and stock-mixing fixtures. Those were engineering and mechanism checks, not market-performance results. [C_INV, DATA-01 through P3-P4, lines 54–115.]

The separately retrieved `Track_A_Codex_P2.2A_REVISED_Hourly_Close_Proxy_Labels_and_Causal_Eligibility_2026-10-11.md` directly corroborates the **intended proxy amendment**. Its §§2–3 distinguish a 10:30 observed close from a simulated 10:33 entry, require future-label validity to remain separate from entry eligibility, and forbid presenting proxy prices as broker fills. Its opening and §5 say collaborator acceptance of that particular proxy was not yet evidenced and authorization covered engineering/synthetic tests, not neural training or scientific gate clearance. This is direct evidence of the amended design and outstanding approval at that date; it is still not the later execution receipt.

The reconstruction further reports a separately amended SPY source and a conditional replacement universe AAPL/COST/CMCSA/SBUX/CME after successive source screens. This distinction matters: an SPY-conditioned pilot is not the same empirical experiment as the original course-USA500 comparison. Nor does later use of endogenous panel averages establish an external-market-information effect. These amendments and source-screen receipts have repository pointers, but the underlying originals are not present in the supplied course-source set. [C_INV, P2-MARKET and UNIVERSE, lines 87–126.]

Track B belongs in the history as a separate collaborator branch. Codex reports six exploratory ridge/LSTM context variants on five technology stocks and 2023 validation, citing a distinct Git object. Those results cannot be counted as HF20 neural starts or as evidence that Track A's original hypothesis succeeded. The partner score files and Git object are not directly inspectable from this attachment. [C_INV, TRACK-B, lines 131–137.]

### 3.4. Why the investigation moved beyond the first five-stock pilot

According to the reconstruction, the real five-stock pilot compared stock-only TM0, market concatenation/conditioning, a peer-information model, and inexpensive controls. Market additions weakened ranking on two successive pilot windows. A peer model offered a small ranking point gain accompanied by worse error behavior. Heavy tails and clipping motivated controlled changes to loss, transformation, optimization, and feature scaling. These did not establish that a universal gradient failure was causing the disappointing predictions. [C_INV, TA005-009 and TA010-012, lines 145–164.]

Codex then reports a shorter native-hour HF20 panel and two-seed C0/T2 comparison. Widening the panel helped make twenty-name learning feasible, but the results remained weak; both T2 seeds improved their C0 counterparts without beating the zero predictor's MSE in that particular short-panel study. This dataset used development observations extending from March 2025 into January 2026. Those dates must not be erased from the complete exposure history when a later experiment describes 2026 as protected within its own scope. [C_INV, HF-HOURLY, lines 167–175; C_CHRON, October 16–22 row.]

A longer minute-derived archive followed, spanning July 2010 through March 2026 at the acquisition level. The field-level preparation distinguished genuine observations, bounded input proxies, target endpoints, and action-related quarantines. The operative long-history signed study had a training prefix through June 2025 and a repeatedly inspected July–December 2025 development sample of only 109 retained sessions. Acquiring roughly fifteen years of source history therefore did not create fifteen years of independent evaluation evidence. The source, window, and support also changed, so the history does not identify the isolated causal effect of “adding more years.” [C_INV, HF1M-SOURCE and P021; P11, §§1.3, 2.1; P14, §C.1.]

The long-panel features were own-stock FT16 sequences with a forty-eight-completed-hour lookback. Some indicators reached further into the past than those forty-eight explicit steps. Important conventions included a 15:30 daily-close surrogate, field-specific source fallbacks, and price-label starts preceding the assumed issuance time. These are disclosed design/data qualifications; the supplied evidence does not establish that any one of them caused the weak ranking. [P11, §§2.2–2.3; P14, §§1.1–1.2.]

### 3.5. The signed-return and optimization investigations

The C0/T2 studies asked whether the target transformation helped a compact shared LSTM. T2 used an asinh transformation of cross-sectionally median-centered, MAD-scaled forward returns. It improved C0 in the two reported seeds, but the ranking gain was seed-sensitive. The later reviews correctly rejected “make predictions larger” as a research objective. Forecast dispersion is meaningful only alongside alignment, calibration, ranking, and economics. A numerically correct inverse transform also does not automatically convert a transformed conditional mean into the original target's conditional mean. [P11, executive assessment and §§2.2, 5.1–5.4; P14, §2.1.]

The completed exploratory family comprised Huber loss, tail weighting, an auxiliary ranking term, direction/magnitude decomposition, importance-corrected sampling, lower learning rate, dropout removal, weight-decay removal, an altered stopping rule, wider hidden states, and extra recurrent depth. The bounded outcomes were mixed or negative; none established stable signed alpha. Turning dropout off lowered one MSE while worsening ranking. Extra width/depth did not help the tested ranking benchmark. Reducing clipping or numerical tails was not itself a predictive improvement. [P11, §§3.1–3.4; P14, §2.1 and §I.1; C_INV, P022-023 and P024-025.]

The event and quantile branches answered different questions. The early event model discriminated rare cases better than a pooled prevalence baseline but scored probabilities worse and had weak signed ordering. Early quantile gains were concentrated in outer quantiles, while the median carried weak directional information. The direction/magnitude decomposition did not solve the signed problem. These results motivated a more precise separation of mean, ranking, event probabilities, quantiles, and movement size; they were not interchangeable demonstrations of “predictive edge.” [P11, §3.2; P14, §2.1; P12, §8.]

The heavy-tail diagnosis became more specific. Large outcomes disproportionately affected loss, but the transformed objective was not shown to be dominated by only one or two catastrophic points. Source reviews distinguished original-scale loss concentration, transformed-loss concentration, and gradient behavior. This weakened the case for another undirected tail-suppression exercise. [P11, executive findings and §§5.7–5.8; P14, §§C, I.]

### 3.6. Nine tested architecture candidates and three untested candidates

The architecture screen reported nine tested A-arms: temporal attention (A1), multiscale temporal processing (A2), a GRU (A3), peer mean/dispersion (A4), post-compression cross-stock mixing (A5), final-state peer attention (A6), an endogenous state-conditioned feature gate (A7), reduced one-way common/local memory (A8), and two soft state-routed learned heads (A12). A9 coupled specialized memories, A10 signed recurrent interactions, and A11 xLSTM remained paused/unrun. “We tested twelve architectures” is unsupported. [P11, §3.3; P14, §3, lines 202–225; C_INV, P026–P028 and DEFERRED.]

None of the nine established an improved signed-ranking reference. A1's gain was tiny. Active cross-stock Jacobians and nonzero pathways in A5/A8 showed computational use, not economic usefulness. Near-uniform A6 attention did not prove a dead module or exclude every selective-peer mechanism. A8 was one-way common-to-local recurrence, not the proposed full two-way global/local architecture. A12 routed learned heads, not a fixed menu of interpretable indicator strategies. [P11, §3.3; P13, §1.2; P14, §3.]

A decisive interpretive correction concerns A7/A12. The October 24 review proposed improved common-level prediction as one explanation for slightly lower raw MSE despite worse ranking. The later diagnostic account in the October 26/27 sources **refuted that explanation**: common-level error worsened; centered extreme-target errors improved enough to offset worse ordinary-row behavior. The master history should retain the initial hypothesis and its rejection, rather than retell the rejected conjecture as the finding. [P11, §3.3, line 184 and §5.6; P13, §1.2, line 60; P14, §3, line 221 and §D.3.]

Architecture-only attribution remained limited. A7/A8/A12 received two additional endogenous panel-derived channels beyond T2's sixteen own-stock features. A trained ordinary eighteen-input comparator was not documented. A4's summaries were not information-equivalent to full peer histories. The defensible result is that those tested packages failed to improve the chosen benchmark, not that market information, peer effects, or structured recurrence were disproved in general. [P11, §3.3, line 188; P14, §3, lines 223–225.]

### 3.7. Reframing the study around ranking and repeated chronological folds

The October 24 reassessment first recommended pausing open-ended architecture work, performing focused diagnostics, and considering universe expansion. The focused addendum shifted the immediate goal to stable ranking, carefully separating minute inputs, issuance frequency, and prediction horizon. The October 27 archive then recorded an interest in one new structured architecture while keeping the magnitude/options branch separate. These are successive research decisions, not one immutable plan. [P11, executive decision and §1.2; P12, introduction and §§1.2–1.3; P14, §0.]

The S1/S2 studies addressed reliance on one repeatedly viewed 2025 development sample and the mismatch between regression loss and ranking. They used earlier-only annual F21–F24 fits for 2021–2024, with momentum/reversal, fixed stock profiles, full-history ridge, and attempted linear-pairwise controls. T2R, normalized-rank LSTM (NR), and pairwise LSTM (PW) were separate fold-trained models. T2R used rank-led selection and was **not** the old T2/42 checkpoint trained into 2025. Reusing that old checkpoint as an OOS comparator for earlier years would be invalid. [P14, §§5.1, E.1–E.2.]

Eleven of twelve neural starts completed; F21 PW failed and has no four-year score. Linear pairwise optimization also failed. Missing results must stay blank, not be coded as zero or replaced by a three-year average. Among the complete named models, the simple momentum comparator exceeded the available equal-year LSTM point estimates, although its own ranking was weak. No stable recurrent advantage was established. [P14, §4.1, §§5.1, E.1–E.2; C_INV, S1-S2.]

A recent-thirty-six-month ridge comparison then asked whether an expanding training prefix diluted changing relationships. Its improvement was mixed, largely associated with 2024, and uncertain. This was a linear training-window experiment, not a rolling-LSTM success. One P14 summary row incorrectly labels it “2025 recent-36 linear history”; the detailed section and Codex inventory place the comparison in the annual-fold setting. The master history should use the detailed account and flag the label inconsistency. [P13, §1.1, line 38; P14, §E.3, line 779 versus §I.1, line 1050; C_INV, RECENT36.]

S3 separated shorter outcome horizons from the historical-input horizon. Its first common-training-population plan failed sufficiency; the accepted design trained on natural horizon support and reported a matched-key sensitivity. S3-A shortened the target while retaining the original historical M2 feature. S3-B aligned M2 to the one-/two-hour target. The two-hour T2R paired improvement was a useful follow-up hypothesis, but its uncertainty interval included zero and its absolute ranking remained weak relative to simple controls. Shortening the horizon alone did not solve the task. [P14, §§5.2, F; C_INV, S3-HORIZON.]

S4-A expanded from two morning origins to up to seven origins and allowed a 240-trading-minute endpoint to cross a session. That supplied more eligible outcomes and exposed intraday/overnight differences, without establishing incremental signed-ranking skill. Forecast persistence and top-set stability were descriptive behavior, not accuracy or profitability. The longer multiday S4-B branch was dropped/unrun. S5 added six verified clock fields and found an inconclusive increment; it was not an experiment on independently verified vendor-arrival ages or missingness-aware recurrent memory. [P14, §§4–5.4, G; C_INV, S4-CLOCK and S5-S9.]

### 3.8. Why S9-MAG became a separate promising branch

The focused review had already distinguished absolute endpoint movement, squared movement, realized path variation, tail events, and conditional quantiles. It also demonstrated why knowing movement size alone need not identify the better long or short. Accordingly, S9 ran **three different-target studies**, rather than claiming a new signed-ranking architecture. [P12, §8; P14, §§5.5–5.5a.]

S9-MAG used the same FT16 backbone to predict a log1p-transformed absolute four-trading-hour endpoint log return. The retained documentary result is a historical improvement over stock-specific transformed-target constants and a trailing-volatility heuristic across all four annual folds, coupled with underprediction of large movements and average scale. S9-EVENT and S9-QUANTILE failed to beat their stronger stock-specific proper-score controls, even where plots or pooled-prior comparisons looked encouraging. This was the rationale for investigating magnitude calibration as a separate forecast product. [P14, §§5.5–5.5a, H.3–H.5; C_INV, S5-S9.]

The important logical conclusion is narrower than “LSTM works” or “direction does not work.” The particular research program found more encouraging historical conditional **movement-size** evidence than robust incremental **signed stock ordering**. That justified a separate calibration/risk application. It did not prove latent directional alpha was recoverable, that realized volatility had been predicted, or that an option/stock trading strategy would be profitable. [P14, §§5.6, I.]

The reported approximately 0.408 S9 magnitude association must retain its exact aggregation definition. P14 itself says to consult the metric file. C_CONFLICT distinguishes the annual all-row weighted association from the lower within-origin Spearman statistic. Those are not interchangeable “IC” values. Similarly, S9's transformed-loss reductions are not the final S2-C raw-magnitude MSE, and the S9 model did not yet contain the later CLOCK inputs or masked signed auxiliary supervision. [P14, §§5.5a, H.4; C_CONFLICT, “Which accuracy figure?”; C_INV, MAG-D0 and S2C-CA.]

### 3.9. Deferred ideas and honest project accomplishments

The unused research menu remains part of the history: coupled/signed/xLSTM candidates A9–A11; indicator-anchored correction, indicator routing, centered factor-style interactions, clock-aware memory, lagged peer attention, and pair comparison in N1–N6; and broader smoothing, minute-encoder, factor, robust-training, adaptation, and formal-null ambitions. Their presence in detailed mathematical documents is not a completion receipt. Later experiments with minute summaries have their own names and do not retroactively complete every original S7 design. [P13, introduction and §§4–11; P14, §§3–4, 6; C_INV, DEFERRED.]

The defensible early accomplishments are: a progressively specified causal forecasting framework; practical source/clock/eligibility investigations; a qualified broader historical panel; controlled objective, optimization, architecture, horizon, and ranking screens; preserved technical failures and negative findings; correction of an initially plausible but unsupported mechanism story; and discovery of a distinct magnitude-forecasting direction worth further testing. The evidence does not support an invented count of fully completed original roadmap items, a universal explanation for failure, an untouched confirmation claim, or proof that a novel recurrent architecture was necessary.


## 4. Research history: the magnitude model and its validation

### 4.1. Why the forecast objective changed

The original problem was signed return or cross-sectional return ranking. P15 records a deliberate alternative hypothesis: recent price and volume histories might contain more useful information about how far a stock would move than which direction it would move. The hypothesis followed weak signed-ranking results and suggestive, but incomplete, earlier distributional results. DM1 had suggested magnitude information without reliable sign; E1’s better average precision did not translate into a superior proper probability score; QR1’s limited gains were concentrated away from the median. None of those results established a profitable trade or proved that direction was inherently unpredictable. [P15 §1.1–1.2, lines 35–54.]

The S5/S9 campaign then separated four questions. S5 added clock metadata to the signed task; S9-MAG predicted movement size; S9-EVENT predicted event classes; S9-QUANTILE predicted signed quantiles. P15 reports four folds for each of those four arms, sixteen completed technical lifecycles, and no failed starts or retries in that particular campaign. The three S9 objectives reused the S4 FT16 backbone and did **not** inherit S5’s six extra metadata inputs. It is therefore incorrect to treat every successful technical completion as a scientific improvement, or to call all sixteen runs a magnitude study. [P15 §1.3, lines 56–69; P14 Part II chronology and Part III source extraction.]

S9-MAG provided the positive result within this group: transformed-target MSE was lower than both stock-specific constants and the historical-volatility proxy in each annual fold. S5’s incremental signed-rank result was inconclusive; EVENT and QUANTILE lost to their stock-specific controls on their respective proper scores. These comparisons motivated continued work on the magnitude estimand while retaining the negative signed-prediction findings. They did not establish that replacing the original course objective with magnitude had fulfilled the original market-context hypothesis. [P15 §1.3 and §6; C_DEC “Why magnitude became the frozen forecast,” item 1.]

The precise personal or team decision formally retiring the original signed/USA500 question remains undocumented in the supplied model sources. That decision field should remain blank. The documents establish what was pursued next, not every conversation-level reason why other branches ceased to receive attention. [C_CONFLICT “Questions for conversation recovery.”]

### 4.2. What S9-MAG actually predicted

S9-MAG’s economic target was the absolute endpoint log return over 240 scheduled XNYS trading minutes:

\[
A_{i,t}=\left|\log\left(P_{i,e(t)}/P_{i,t}\right)\right|.
\]

Its optimized target was a transformed magnitude, \(m=\log(1+A/s_f)\), where the scale was fitted on the appropriate earlier fold/phase. The model was trained by squared error in that transformed quantity. Its raw reported forecast was obtained by decoding once, with a lower clamp on the predicted transformed value. P15 explicitly distinguishes this endpoint target from path variance, high-low range, signed return, and option value. [P15 §3, lines 186–252.]

This distinction explains the calibration work. Even an accurate estimate of the mean transformed target does not generally become the raw conditional mean after nonlinear inversion. P15 explicitly warns that the decoded score was not certified as \(E[|R|\mid X]\). An empirically compressed forecast range therefore did not automatically imply a broken LSTM: the loss and decoder were targeting a different functional. That explanation is a statistical rationale, not proof that retransformation alone caused every observed underprediction. Missing predictors, rare shocks, model misspecification, and sample limitations remained possible. [P15 §3; P16 §1 “Central statistical distinction.”]

The original model was small and shared across stocks: 48 completed hourly FT16 vectors, one 32-unit LSTM, dropout 0.10 on the final hidden representation, and a scalar linear readout. The document reports 6,433 parameters. Each stock sequence was encoded separately using common weights; there was no direct peer mixer, ticker embedding, or USA500 channel in this backbone. The fixed twenty-name panel and the exact scheduled-hour and endpoint rules are part of its definition. [P15 §§2.1–2.3 and 4.1, lines 73–180 and 269–304.]

The initial controls also need their original meanings preserved. STOCK was a stock-specific earlier-prefix mean of the transformed magnitude; GLOBAL was a pooled transformed mean. VOL was a parameter-free decoder of FT16 V2’s floored hourly open-to-close RMS60, using a fixed normal-absolute-move scaling factor. It was not the later EWMA, HAR, GARCH, or a fitted volatility regression. Thus the original 13.3% improvement over VOL cannot be described as having already beaten every strong volatility model. [P15 §5, lines 377–414.]

### 4.3. The calibration and refinement sequence

The following sequence separates a dated plan from Codex-reported execution. P16 is a research menu, not proof that all its alternatives ran. In particular, C2 monotone calibration and O2–O7 objectives must not be silently counted as completed merely because they have detailed formulas in the menu. [P16 §§3, 7–9; C_DEC “Why magnitude became the frozen forecast,” item 2.]

| Stage | Question and recorded decision | Supported outcome and limit |
|---|---|---|
| S9-MAG discovery | Can the existing stockwise input history predict endpoint movement size? | P15 reports lower transformed MSE than STOCK and VOL in all four years; raw forecasts remained compressed and tail misses persisted. This is exploratory predictive evidence. |
| D0 | Where is underprediction concentrated, and what does the transformed objective estimate? | Codex reports a read-only diagnostic of the saved 80,260 scientific rows, separating tail and intraday/overnight behavior. Earlier calibration-bank and threshold gaps restricted some diagnostics. |
| B0/C1, Design A | Can an honest earlier calibration period improve raw-scale predictions without fitting the reported outer years? | Codex reports separate epoch selection, restricted refit, and prior October–December calibration. Original Design A admitted only F21; amended earlier selectors enabled the remaining folds. Global corrections lowered raw MSE but worsened MAE and ordinary-period accuracy. |
| O1 | Does directly learning raw expected magnitude beat causal correction of the transformed model? | Codex reports that the direct raw-magnitude objective lost on primary MSE to the corrected references. This is a negative result for that specified objective and comparison, not every possible raw-magnitude architecture. |
| C3 | Does an overnight-crossing target need a different retransformation correction? | Codex reports partially pooled intraday/overnight residual smearing, with shrinkage parameter 25. Raw MSE improved across four years against global corrections; ranking stayed unchanged, and the ordinary-versus-tail trade-off remained. |
| S2-A/E | Does a separately trained overnight specialist improve the combined forecast? | Codex reports that the routed specialist lost to C3 in all years. A more favorable-looking raw variant was not selected after inspection. |
| CLOCK-C3 / S2-B | Does known schedule geometry add information to the readout? | Codex reports ten deterministic clock fields added to the readout, a small MSE reduction, and improved magnitude IC, with worse tail MSE. |
| Original S2-C/S2-D | Can all required overnight components be demanded on every stock? | The original strict definitions were blocked by genuine-observation support. They produced no fitted evidence under those original definitions. |
| S2-C C-A | Can auxiliary supervision use genuine component triples without discarding the main population? | Codex reports a stock-cell mask on three training-only signed auxiliary losses, while retaining the full primary task; the final comparison was a small near tie against CLOCK-C3. |
| S2-D masked gap | Can a separate close-to-next-open magnitude task outperform a gap baseline? | Codex reports a positive MSE result on its own smaller support. That gap task is distinct from the full 240-minute endpoint task. |
| Minute summaries | Would genuine finer-resolution history improve CLOCK-C3? | Codex reports no useful improvement for S3-B or the authorized price-only S3-C amendment; strict volume-normalized S3-C stayed unexecuted. |
| Magnitude ranking losses | Would normalized rank, pairwise rank, or a hybrid objective improve the ordering? | Codex reports that S5-A/B did not improve CLOCK’s IC; S5-C’s small IC advantage came with weaker top-four retrieval and worse calibrated MSE than S2-C. |
| Strong classical controls | Does magnitude skill survive matched dynamic-volatility comparisons and calibration? | Codex reports competitive raw HAR, a small calibrated S2-C lead, strong ROLL60 rank performance, and later completed strict GARCH controls. This supports a qualified package comparison, not proof that recurrence is necessary. |

Stage-specific locators: C_INV MAG-D0 lines 324–332; MAG-C1 335–343; MAG-C3 346–354; CLOCK-C3 357–365; S2C-CA 368–376; S2D-GAP 379–387; MINUTE-B-C 390–398; MAG-RANK 401–409; VOL-CONTROLS 412–420. P16 §§3 and 5 directly document why the calibration alternatives were proposed and why calibration itself must use earlier honest forecast–label pairs.

The central logical progress was therefore not “increasing complexity until one model won.” It was a series of narrower attempts to identify the forecast quantity, correct its level, account for known schedule geometry, and compare the incremental benefit with simpler alternatives. Several alternatives failed or changed one score at another’s expense. The final operational choice retained those qualifications. [C_DEC “Why magnitude became the frozen forecast,” items 2–4.]

### 4.4. Final S2-C C-A definition and authoritative numbers

#### What is documented as frozen

Codex describes the final original S2-C C-A as the shared H32 LSTM using 48 completed scheduled hourly FT16 bars plus a clock-aware magnitude readout. Three signed auxiliary heads were used only during training, with a complete-triple mask and auxiliary weight 0.10. The predictor’s downstream output remained unsigned magnitude. Weak auxiliary signed correlations did not turn it into a reliable sign predictor. [C_INV S2C-CA; “What was frozen,” lines 681–685.]

| Item | Codex-transcribed final original S2-C C-A record | Audit qualification |
|---|---|---|
| Target | Absolute endpoint log return over 240 scheduled XNYS trading minutes | Agrees with the S9 foundation in P15; not a multi-day direction target. |
| Encoder | One shared stockwise H32 LSTM, 48 × FT16 input | Directly documented for S9 in P15; final architecture is transcribed by Codex. |
| Schedule inputs | Seven slot flags, remaining trading minutes, cross-session indicator, calendar gap | Deterministic information, ten fields in total; exact scaling requires the original spec. |
| Training-only additions | Three signed linear auxiliary heads; primary loss plus 0.10 times mean masked auxiliary loss | Masks apply to auxiliary supervision, not deletion of the primary scientific population. |
| Parameters, seed, dropout | 6,572; seed 42; head dropout 0.10 | Not independently counted from the final checkpoint in this audit. |
| Epoch selection | Main transformed magnitude loss, 0.1% qualifying improvement; minimum stopping duration 12, patience 10, maximum 60 | A selected epoch below 12 is not inherently inconsistent: training must continue for at least 12, but may retain an earlier best epoch. P15 documents that distinction explicitly for the inherited selector. |
| Selected epochs F21–F24 | 8 / 13 / 22 / 17 | Final values transcribed by Codex; distinct from original S9-MAG’s 27 / 20 / 41 / 27. |
| Final transferred vintage | Original F24; training ended 2023-09-29 | “F24” denotes the fold evaluated in 2024; it does not mean fitting through the end of 2024. |
| Last calibration-label maturity | 2023-12-29, 19:32 UTC | Codex-transcribed; primary `FORECAST_READYNESS_AND_VINTAGE.json` is not in the ZIP. |
| F24 scale | 0.00617444719514992 | Different restricted-fit lineage from the original S9 scale; do not mix them. |
| F24 C3 factors | Intraday 1.116060942657516; overnight 1.1827459536995002 | These recorded coefficients are not a license to assume identical calibration in a collaborator’s different dataset. |
| Operational checkpoint | `ccab2dad08dabf7cb3aad9e05faed1699dbb5f95a739d6d5fc17a92426700852` | Recorded SHA-256, not recomputed here because checkpoint bytes are absent. |
| Independent reconstruction substituted? | No | Codex reports original F24 remained the trading authority after the replication mismatch. |

The detailed final values above come from C_INV “What was frozen,” lines 681–685, which cites `S2C_CA_PROTOCOL.json`, `fit_summary.csv`, and `FORECAST_READYNESS_AND_VINTAGE.json`. The inspected supplied archives do not contain those three primary files; the final diagnostics preserve their identity through downstream receipts rather than supplying the original training checkpoint. The separately recovered D_FORECAST report's “Chronology, vintage and forecast support” corroborates the training cutoff, calibration maturity, scale, and two C3 factors; D_QA contains the same recorded checkpoint digest and reports `new_inference=0` for its diagnostic generation. This is receipt corroboration, not hashing the checkpoint bytes. The personal motivation for choosing C-A over a near-tied CLOCK-C3 is left blank; the documented operational fact is that later trading contracts fixed the original C-A/F24 reference. [C_CONFLICT “Was S2-C decisively best or exactly replicated?” and conversation questions; R_CONT §6.]

#### The input history in practical terms

FT16 consists of four momentum channels (M1-M4), three volatility channels (V1-V3), two bar-shape channels (B1-B2), two volume channels (Q1-Q2) and five trend channels (T1-T5). They include hourly and longer-horizon momentum, same-origin matured historical returns, short/long RMS measures, observed range and close location, same-slot relative volume, moving-average/EMA features and normalized RSI. The model receives 48 completed scheduled bars. Exact formulas, training-prefix floors/scalers, share-regime rules and genuine-source coverage requirements are retained in R_FT16; a simplified list is not a replacement for those dependencies. [R_FT16 §§2-5.]

Earlier recipe tables for S1-S9 and the final restricted-fit calibration pipeline must retain their separate cutoffs. The final operational F24 training cutoff above is September 29, 2023, rather than a generic claim that every final preprocessing or fitting stage ran through December 2023 or through 2024. The earlier October-December block supplies the separate mature calibration information. [C_INV final predictor table; D_FORECAST chronology.]

#### Final scientific result, with the weighting preserved

The following is the final original S2-C table transcribed by Codex from `metrics.csv`, rows `scope=FULL, arm=S2C-C3`. Its hierarchy is stock → origin → session → year, with an equal-year final mean. These are absolute-log-return MAE and squared-log-return MSE, not return or profitability percentages. [C_INV “Original scientific results on complete twenty-stock cross-sections,” lines 687–700.]

| Evaluation fold | Stock rows | Sessions | Origins | Raw MAE | Raw MSE | Magnitude IC | Top-four retrieval |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2021 | 19,100 | 188 | 955 | 0.006384710302 | 0.000082575787 | 0.3274607114 | 0.3979388298 |
| 2022 | 23,600 | 210 | 1,180 | 0.008314501581 | 0.000145764972 | 0.3517644971 | 0.4336706349 |
| 2023 | 17,740 | 187 | 887 | 0.005981576476 | 0.000086148245 | 0.3263007340 | 0.4226476954 |
| 2024 | 19,820 | 208 | 991 | 0.006343595656 | 0.000111703667 | 0.3194179649 | 0.4643057463 |
| Equal-year summary; counts summed | 80,260 | 793 | 4,013 | **0.006756096004** | **0.000106548168** | **0.3312359769** | **0.4296407266** |

The aggregate values in this transcription are arithmetically consistent with the four displayed annual rows: the equal-year means and counts were checked in this audit. The recovered D_WEIGHTED table supplies the four original weighted decoded MSEs and row counts; their mean is 0.00010654816784426912, matching the Codex value to floating-point precision. R_CONT §6 also reports the same MSE, MAE, and IC rounded. This checks the saved summaries and arithmetic, not the original per-row predictions or eligibility decisions. The exact Codex-transcribed equal-year MSE is **0.0001065481678442692** and IC **0.33123597687174317**. The original weighted annual MAE/IC/top-four table remains a Codex transcription rather than an independently recomputed table.

The decisive comparison is much smaller than the earlier S9 transformed-loss headline: Codex reports S2-C C-A’s raw MSE only **0.1104% below CLOCK-C3**, with F21 worse, approximately **68.5%** of the mean advantage contributed by F24, nearly tied MAE, slightly worse intraday performance, and weak signed auxiliary-head correlations. The original report’s stated conclusion was a **provisional near tie**. A frozen operational choice should not be rewritten as a decisive architectural breakthrough. [C_INV S2C-CA, lines 368–376.]

#### Later descriptive transfer is a different aggregation

Codex also transcribes an old-five diagnostic table that pools stock observations for level errors and averages eligible contemporaneous cross-sections for IC. The actual saved table D_PERIOD was recovered and directly inspected; its values agree with the transcription. It should be kept separate from the preceding equal-year scientific table. Its development figure is MSE **0.00011196351637481664** and IC **0.33326715216600744**; it is not an alternative transcription of the equal-year metric. [C_INV “Descriptive transfer and historical comparison,” lines 702–715; C_CONFLICT “Which accuracy figure?”; D_PERIOD rows Development, 2024, 2025, 2026, Later pooled; D_DICT “Forecast.”]

| Window | Rows | Defined ICs | MAE | MSE | Mean IC | Forecast-minus-observed bias |
|---|---:|---:|---:|---:|---:|---:|
| 2025 | 34,260 | 1,737 | 0.007237520070 | 0.000135561017 | 0.2915636331 | −0.000185582636 |
| Q1 2026 | 8,415 | 423 | 0.007236617271 | 0.000114207612 | 0.2594842342 | −0.000319377878 |
| Later pooled | 42,675 | 2,160 | 0.007237342049 | 0.000131350381 | 0.2852814174 | −0.000211965459 |

The later original F24 transfer retained a positive magnitude-ordering association in this descriptive record, with lower IC than the development diagnostic. That does not mean it correctly chose trade direction, timed a multi-day exit, or improved a funded account relative to alternative sizing. The strategy repair R0–R3 changes strategy-feature availability; it must not be narrated as retraining this final LSTM. [C_INV “Descriptive transfer”; C_DEC “Separate sign, size, and execution”; Codex HANDOFF_FOR_CHATGPT reading steps 5–6.]

D_BENCH directly verifies the often-quoted later benchmark claims: relative to the stock/slot baseline b, model MSE was 19.06695% lower on 34,260 matched 2025 observations and 17.26404% lower on 8,415 Q1 2026 observations. Rolling and EWMA comparisons use smaller common samples (25,099 and 5,927, respectively). Their MSE reductions cannot be applied to all issued forecasts as if support were identical. In Q1 the model and the rolling-median baseline had effectively tied MAE, while the model retained a lower MSE. D_FORECAST explicitly interprets the 99.1% tail-miss statistic as limited usefulness of a typical-magnitude point forecast as a tail alarm, not a 99.1% error rate across all predictions. [D_BENCH rows period=2025/2026, benchmark=b/rolling/ewma; D_FORECAST “Benchmarks and calibration.”]

### 4.5. Stronger baselines and the GARCH chronology

The Codex record distinguishes three GARCH states: a missing-dependency block; a subsequent fit with 557 of 560 admissible outputs and three COP boundary problems; and a uniformly constrained specification with \(\alpha+\beta\leq0.999\) that completed 560 of 560. The last record is dated October 29. Therefore an earlier account saying “GARCH remains untested” can be historically correct at that point and superseded later; it is not evidence that the final constrained GARCH study never happened. Conversely, the supplied reconstruction’s later completion still needs the original report and constraint receipts for direct validation. [C_INV VOL-CONTROLS, lines 412–420; C_INDEX VOL-CONTROLS rows.]

The scientifically useful comparison depends on calibration. Codex reports that raw HAR could beat raw neural MSE, whereas matched calibrated HAR trailed S2-C; ROLL60 was the strongest classical ranking control in that comparison. R_CONT §7 confirms the later strict-GARCH completion and gives **MATCH-S2C-IO MSE 0.000106488179**, **MATCH-HAR-RV-A-IO 0.000109066473**, and approximately **0.0001109115** for MATCH-GARCH11-STRICT999-IO. The first is a *matched IO recalibration package*, distinct from native S2C-C3's **0.000106548168**. Thus the two neural MSEs are not an unexplained arithmetic contradiction. It would overstate the evidence to say “LSTM architecture defeated volatility models” without identifying the target, calibration, same-key support, and complete package being compared. No architecture-isolation study is established by comparing differently parameterized calibrated forecast packages. [C_INV VOL-CONTROLS; C_DEC “Preserve the reference and its qualifications”; R_CONT §§6–7.]

Similarly, the later T0–T2 ridge repair returned near-zero signed IC under raw and risk-normalized targets. That weakens a particular proposed signed residual extension, but cannot establish impossibility of signed prediction. It was a ridge comparison, not an executed N1 recurrent model. [C_INV T0-T2, lines 423–431.]

### 4.6. Independent reconstruction: close metrics without method parity

Codex reports three phases: a behavioral specification with original results sealed; an independent rebuild of the modeling layer using inherited audited preprocessing; and a later authorized comparison with qualified provenance exceptions. Labels, role arrays, seed initialization, and selected epochs matched. Headline metric differences passed all fifteen declared numerical screens. [C_INV REPLICATION, lines 434–441.]

The same record reports that COP masking after floor estimation and an extra Q2 volume-regime guard changed all eight fitted preprocessing recipes. The comparison found 390 pair-order changes. The adjudicated result was **material methodological mismatch**, despite numerical similarity. The reconstruction was therefore not an independent raw-data pipeline and not a method-identical replay. Original F24 remained the downstream authority. [C_INV REPLICATION; C_CONFLICT “Was S2-C decisively best or exactly replicated?” and “Replication evidence.”]

The correct accomplishment is that the project attempted and documented an independent modeling reconstruction, quantified differences, and retained a qualified negative parity verdict. It is not accurate to claim exact replication or to allocate a specific fraction of prediction drift to each preprocessing deviation: Codex explicitly says the phase comparisons do not identify that causal allocation. Direct validation requires the original `PHASE3_FINAL_REVIEW.md`, recipes, issue register, and original-versus-independent metric tables, which are references rather than payloads in the supplied ZIP. [C_CONFLICT, same sections.]

R_CONT §8 is headed “Clean-room replication work (2 November)” and preserves an INCOMPLETE_SPEC / Phase 2 not-authorized account, although the continuation document was compiled November 12. Codex places Phase 2 and Phase 3 completion on November 3. These can describe successive milestones, but the later compilation date alone must not be treated as proof that its November 2 status was updated. Preserve the dated status distinction and keep the final completion/mismatch verdict at Codex-reported grade until the original November 3 adjudication is supplied.


## 5. Research history: trading, repair and final selection

### 5.1. The research question became sign, size and execution

The trading branch asked whether an existing forecast of **unsigned absolute endpoint movement** could improve the size of trades whose direction came from separate rules. This is a different question from whether an LSTM predicts positive versus negative returns. The recorded sizing rule was an inverse, bounded ratio of a stock/slot reference magnitude to the current predicted magnitude: `q = clip(b / max(magnitude, floor), 0.5, 1.5)`. A greater predicted movement can reduce proposed exposure. The rule's final economic effect also depends on integer shares, cash, short collateral, commissions, liquidity limits and later inventory. [C_INV §TRADE-ENGINE, §How the five obtained direction and size; C_DEC “Separate sign, size, and execution.”]

The original trading engine required repeated data and accounting work before its funded results were released. Codex reports forecast/source matching, dividend and split processing, an MRK/OGN spin-off obstacle, an AVGO exact-bar failure, and a later next-valid-bar execution policy. Its V5 baseline and sensitivity study produced very large losses under each of EQUAL, rolling-risk, EWMA-risk and S2-C sizing. This supports recording that changing the risk input failed to rescue that particular engine. The stronger explanation that friction and repeated trading “dominated” is a reported diagnosis whose detailed cost bridge is not in this archive. It should not be converted into a demonstrated universal cause of trading failure. [C_INV §TRADE-ENGINE, lines 448–454; original path `trading/track2/stage35/final_backtest_v5/STAGE35_V5_FINAL_HANDOFF.md` is indexed, not supplied.]

The next stage developed signed rules independently: nine micro M01–M09 and nine retail R01–R09 algorithms. Codex reports that all 18 original fixed-exit accounts lost after modeled costs in 2021–2024. Follow-ups investigated whether holding periods, headroom, dynamic exits and risk budgets could reduce uneconomic trading. V2 comprised 108 comparison cells with 90 new funded cases; V3 comprised 54 dynamic-rule/risk-budget accounts. Only a small number of specified variants became positive. These are multiple related exploratory tests on shared historical paths, not 108 or 54 independent replications. [C_INV §§RAPID-V1, RAPID-V2V3, lines 459–478.]

Diagnostics then examined R01's concentrated long profits, post-exit price movement and selected confirmation/exit changes. Codex distinguishes 13 independent **funding paths**—six treatments and seven exact controls—from reference-price event studies. That distinction matters: an ex-post gain after an exit does not imply that a portfolio could have realized that gain while paying costs, financing other positions and respecting capital constraints. R01 reserve and M05 confirmation reportedly passed selected economic criteria, while several other candidates did not. [C_INV §EXIT-AUDIT, lines 481–489.]

An early five-candidate slate led to the first three directional finalists: **R01-A, R07-PERSIST and M04-T480**. These are not either later set of five. Their sizing overlays were mixed: S2-C helped sparse R07, modestly reduced R01's loss and hurt M04. Arithmetic removal of the top two contributing names made the selected parent results negative; later exposure scaling removed the apparent R07 drawdown advantage. These observations support concentration and exposure qualifications, but an arithmetic subtraction is not a newly funded “without those stocks” counterfactual. [C_INV §FINAL3, lines 492–500; C_CONFLICT “Which five or three?”]

### 5.2. Participation, options, literature mechanisms and larger screens

The history includes a separate options pilot. It reportedly found observed trades/bars but no historical bid/ask tape sufficient to price all required packages. Its observed-data branch was partial; modeled-price packages lost money. Neither branch establishes executable options returns or implied-volatility arbitrage. The larger count of 341 observed series and a narrower count of 339 refer to different extraction populations, according to the conflict register. They should not be silently reconciled as an error or substituted for each other. [C_INV §OPTIONS; C_CONFLICT “Unavailable trading facts.”]

The high-exposure work asked why strategies deployed much less capital than intended. Source-scale gaps blocked many classical-control candidates; extra waiting did not supply missing historical inputs. The revised 60% design increased admissions and exposure but all eight accounts still lost. The supported inference is limited and useful: recovering the ability to participate did not, on its own, create a favorable signed signal in those replays. [C_INV §HIGH-EXPOSURE; C_DEC “Measure opportunity support before interpreting a quiet book.”]

A 20-rule, four-sizing-arm screen followed, producing 80 books. The first run reconciled its finances but mishandled afternoon slots around early closes. The corrected `is2c-20261112-r2` is the stated authority. Financial reconciliation alone therefore did not certify a correct calendar or strategy specification. In the corrected study, S2-C reportedly improved net profit in 19 of 60 comparisons against the three alternatives. Some “wins” were merely smaller losses. The superseded first run belongs in the engineering history; it should not count as another independent profitable discovery. [C_INV §SCREEN80; C_CONFLICT “Was the first 80-book result superseded by economics?”]

The literature-driven screen then tested no-trade/retention rules, conditional-sign and four-class mechanisms, volatility overlays, downside-risk controls and an options-spread idea. Codex reports 15 newly funded treatments, 12 reused frozen controls and nine CPU classifier fits. All 15 new funded accounts lost; the options treatment was held for legitimate-input limitations. A loss reduction by SIGN+MAG or FOUR-CLASS is not evidence that the final S2-C model predicts direction, and the four-class study changed both objective and action rule. [C_INV §LIT-T1-T6; C_DEC “Measure opportunity support…”]

The later hybrid registry contained 40 candidate native IDs. Four were held: M09/R08 for time support, and T2/T3 for missing verified model-signal support. The initial G0 stop funded none of the proposed 240 combinations. The amended screen actually executed **36 eligible IDs × three cadences × two exit designs = 216 S2-C accounts**. Counting the original scorecard directly confirms 216 complete books and 24 held rows, 48 profitable complete books, and C beating B on net in 54 of 108 matched exit pairs—exactly half. [T216: `status`, `net_USD`, and matched `(algorithm_id,cadence)` rows.] “B” is not a non-LSTM sizing control: both B and C used neural sizing; C additionally modified the stop with forecast rank. [C_INV §HYBRID216; C_CONFLICT count reconciliation.]

The subsequent sizing study added **648** accounts: 36 IDs × three cadences × two exits × three classical sizing controls. The 216 S2-C books were reused and reconciled, not rerun as 216 new model fits. S2-C reportedly beat EQUAL on net in 128/216 cases, rolling risk in 126/216 and EWMA in 64/216. Of 28 groups beating all three on net, only six were profitable. No group dominated every alternative on the full set of return and risk metrics. These comparisons motivated stronger controls and separate attention to exposure, rather than a blanket claim of LSTM superiority. [C_INV §SIZING648; C_DEC “Demand stronger sizing controls.”]

The retrieved 648-book run summary corroborates these aggregate counts, while preserving an important source limitation: EQUAL shared the original S2-C admission mask exactly, but rolling/EWMA lacked sufficient scale history at three AVGO reviews on May 20–22, 2024. Those comparisons are explicitly `NOT_FULLY_MATCHED_INPUTS`. In addition, the C-exit controls retained S2-C forecast ranks in their exits even when sizing was classical. Thus the study isolated sizing conditional on a shared exit, and C-control results should not be described as fully non-neural trading algorithms. [T648, “Source and comparison qualification,” “Final incremental-sizing interpretation”; `HF20_LSTM_Trading_CV_Accomplishments_and_Baseline_Handoff_2026-11-13.md`, lines 48, 83–92.]

### 5.3. The original five and their limitations

Weak short results motivated the bounded intervention design. In the original 216 accounts, 195 had nonpositive short **price** P&L, independently confirmed from T216 (`SHORT_price <= 0`, complete rows). This is a specific attribution component and should not be renamed total net short P&L. The six changes were H1 short confirmation, H2 one short ATR intercept, L1 applicable long confirmation, L2 a wider long ATR intercept, S1 larger long base sizing, and J1 the prescribed combination. Ten selected native/cadence parents, two exits and six interventions produced 120 new books, compared with 20 BASE references. [C_INV §OLD-FREEZE; C_DEC “Bound the interventions…”]

An earlier November 19 optimization attempt stopped when a mixed-year action annotation exposed a prohibited qualitative 2025 result. The later v1.2 recovery used an amended access agreement. The stopped attempt and its successor cannot be collapsed into a single untouched-holdout experiment. The original selected five were:

| Original frozen policy | Status in the final course history |
|---|---|
| BN-D04_W1-C_S1 | Original five; later repaired in place and subsequently superseded for final reporting |
| M05_F4-B_J1 | Same label later reused, but repaired input treatment changes the effective policy |
| MICRO-CROSS-60_W2-B_L2 | Original five; not in new final five |
| M04_F4-B (BASE) | Original five; not in new final five |
| BN-D05_F4-B_H1 | Original five; not in new final five |

[C_INV §OLD-FREEZE; C_CONFLICT “Which five or three?”]

The original 120 variants had **114 positive accounts**, before the later data repair. This count is independently reproduced by counting `net_USD > 0` in T120; all 120 rows are `COMPLETE_EXPLORATORY`. Their short-stop diagnostic reportedly selected the 1.55 intercept using 308 favorable observations out of 1,318 supported follow-throughs. The source does not establish that 114 variants all improved on their BASE or passed promotion criteria. Positive terminal P&L, incremental improvement, and selection eligibility are three different counts. [T120; C_INV §OLD-FREEZE, line 573.]

The original five were then replayed on 2025 through March 2026, with fresh-Q1 comparators. MICRO-CROSS alone was positive in 2025; BN-D04 remained in cash. All five continuous 15-month paths ended negative, and all five lost in Q1 under both carried and fresh conventions. “All five lost” must specify the 15-month or quarter window, because it is false for 2025 alone. [C_INV §OLD-LATER; corroborating annual and quarterly figures in U_REPAIR.]

The recovered old diagnostic archive documents continuing magnitude forecast skill alongside poor trading outcomes, extreme-move underprediction, long holding periods relative to the model's 240-minute target, and BN-D04 dormancy despite high forecast availability. The distinction between prediction and trading explains why a useful magnitude ranking could coexist with losing signed trades; it does not identify which single mechanism caused each loss. [D_FORECAST; C_INV §OLD-DIAG; C_DEC final interpretation.]

### 5.4. What the feature repair did—and did not establish

The concrete missingness explanation was a chain of program requirements: an incomplete minute session could invalidate daily highs/lows, which could invalidate 14-day ATR and a 20-session channel, which could then prevent a ten-name cross-section from being ranked. Codex cites a WFC session missing 09:31 while retaining 389 minutes and both anchors. This is a reported execution mechanism; the original minute witness and code predicate are not inside the reconstruction archive. [C_DEC “The failure had a concrete causal path…”, line 42; original `ROOT_CAUSE_EXAMPLES.md` path.]

The four treatments must remain separate:

| Arm | Meaning supported by the supplied record |
|---|---|
| R0 | Original archived strict behavior |
| R1 | Exact-source reconstruction; found no additional admissible same-vintage observation and reproduced R0 |
| R2 | Prior physically observed minute highs/lows on ordinary 390-minute sessions with valid first/last anchors, no more than five missing minutes and no more than two consecutive missing minutes |
| R3 | R2 first, then restricted past-only statistical ATR when still needed, plus neutral momentum only for eligible protective exit reviews; genuine entry momentum and six-hour confirmation remain required |

[C_INV §PIT-R0-R3; U_REPAIR “Accuracy and interpretation of the repair.”]

R3 therefore includes the R2 fallback where available; it is not an instruction to replace every observation with a statistical estimate. Nor was this repair a new LSTM training exercise. The repaired strategy-feature store and the original issued magnitude forecasts are separate inputs. “Repaired data” should not imply that unknown historical prices were recovered: R2 extrema remain censored observations, R3 ATR is a proxy, and the exit-neutral convention deliberately changes the stop-update policy. [C_INV §§PIT-R0-R3, R3-LATER; C_CHRON November 25 entries; U_REPAIR.]

The supplied repair report describes masked complete-session tests and statistical scale comparisons. Those establish error behavior on their supported test populations, not exact knowledge of real missing extrema. The worst reported masked ATR error was a 9.29% understatement; about 23.5% of the statistical estimates were more than 10% low. Multiple partial days could compound errors. Complete early closes remained usable in the original 20-session channel but excluded from ATR samples. These qualifications should remain beside any assertion that the repair improved coverage. [U_REPAIR “Accuracy and interpretation of the repair.”]

The first funded repair preserved the **old five**. It increased entry and stop activity and recovered most missing BN-D04 weekly rankability, but did not consistently improve net economics. Only BN-D04 had positive combined later net under either approximate arm in the reported comparison; all five continuous drawdowns increased. Newly eligible closed episodes had negative execution-cash contributions, and matched episodes could change size and exit. These observations directly oppose the claim that recovered opportunities necessarily represented missed profit. They cannot uniquely attribute account P&L to one stop change because paths, inventory and capital interact. [C_INV §PIT-R0-R3; U_REPAIR entries, matched exits, recovered closures and full-account reconciliation.]

#### Checked old-five rejection funnel

The separately recovered first-rejection table permits a direct check of the old five on the continuous 2025–Q1 2026 path:

| Feature treatment on old five | Entry-attempt events | First rejection for a missing source | Fraction |
|---|---:|---:|---:|
| R0 | 1,224 | 669 | 54.66% |
| R2 | 1,313 | 245 | 18.66% |
| R3 | 1,251 | 29 | 2.32% |

Filter `design=CONTINUOUS`, `kind=ENTRY`, years 2025/2026, and the named treatment. Missing-source reasons are `ATR_OR_MOMENTUM_MISSING`, `MISSING_Q_OR_FRESH_PRICE`, `SHORT_CONFIRM_SOURCE_MISSING` and `LONG_CONFIRM_SOURCE_MISSING`. These are first-rejection events. `SUBMITTED` is not a verified fill count. Different treatments change inventory and subsequent attempts, so these are not one unchanged set of independent opportunities. The new-five 6.91% figure later in this section uses a different final-policy collection. [TOLD; E_OLDFUNNEL.]

### 5.5. The repaired reselection and final five

The R3 search reassessed all 36 eligible native IDs over 1,005 development sessions. Three cadences and two exits produced **216 separately funded accounts**. The primary screen now confirms 42 profitable accounts, no account without an opening, and all 216 with at least 40 openings. Ten distinct native IDs advanced at one cadence each: R07 W2, BN-D04 W2, M04 F4, BN-D05 W2, BN-M02 F4, BN-M05 F4, M06 F4, MICRO-CROSS-60 W2, R03 W2 and M05 F4. This was a new selection from the eligible 36, rather than a repaired replay of only the previous five. [N_D1; N_F1; U_DEV.]

The ten selected parents retained two exits each, supplying 20 BASE references. Six bounded interventions produced **120 variants**. The registered ten-session short diagnostic had 339 favorable observations among 1,395 supported episodes and selected a common short intercept of 1.55 for H2/J1. The supplied promotion audit records all 140 BASE/variant alternatives and their annual deltas; the selection audit lists the final five and native-family limit. The source code itself remains a separate reproduction requirement. [N_D2-N_D3; N_F1; N_SELECT.]

The primary records materially clarify the 117/120 headline:

| Population or comparison | Verified result | Meaning |
|---|---:|---|
| Entire repaired screen | 42/216 profitable (19.44%) | All eligible native/cadence/exit combinations |
| Selected BASE parents | 20/20 profitable | Parents were selected from the development screen |
| Variants finishing above funding | 117/120 (97.50%) | Profitability after modifying selected profitable parents |
| Variant net improves on matching BASE | 75/120 (62.50%) | A paired improvement, before other promotion requirements |
| Variant net worsens | 41/120 (34.17%) | Can remain profitable while becoming worse than BASE |
| SAME_RULE variant | 4/120 (3.33%) | Inapplicable L1 creates identical BN-D05/BN-M02 B/C books |
| Eligible variants under saved gates | 8/120 | A different stage from positive NAV or positive net increment |

[N_D1-N_D3; N_SAME.]

The original studies had 48/216 profitable screen accounts and 114/120 profitable interventions. Those figures are preserved as historical counts; the user did not request a new detailed paired economic comparison of every original/repaired intervention. The high conditional profitability rate predates the repair. The new table demonstrates selected-parent composition and distinguishes remaining profitable from improving; it cannot assign a causal percentage of later losses to overfitting, changed regimes or intervention design. [T216; T120; N_D1-N_D3.]

The final slate is **R07_W2-B_J1, BN-D04_W2-B_L2, M05_F4-B_J1, M06_F4-B_L2 and BN-M02_F4-B_L2**. The actual freeze records 2026-11-25T16:45:10.213726+00:00 and binds the selection documents, rules, source code identities and feature-store manifest. The five were then replayed on 2025-March 2026 with a separate fresh-Q1 comparison. Their authoritative identities, parameters and checked metrics are consolidated in §6. [N_F1-N_F5; N_SELECT.]

### 5.6. The project moved from optimization to diagnostics

The user explicitly froze the repaired five for the final course submission and made subsequent work diagnostic. Standard performance analysis covers both 2021-2024 and 2025-March 2026. Deeper explanations based on entry/exit horizons, adverse/favorable excursions, stops, market states and failure patterns apply only to the later period. Existing development reports were brought into the same diagnostics folder for comparison. [U_DIAG; TDIAG; N_Q1.]

The later extensions asked two additional questions: whether the frozen policies gained from LSTM sizing relative to equal/rolling/EWMA controls, and where long and short performance differed by earlier-observable market state. The supplied ZIP contains the completed outputs, so these are now established as executed diagnostic studies. This reference checks their saved results; it does not rerun or optimize them. [TSIZING; TSTATE; B/SESSION_REPORT.md; M/SESSION_REPORT.md.]

For the final five, later first rejections due to unavailable inputs were **71/1,028 = 6.91%**. The recovered older **29/1,251 = 2.32%** funnel applies to the previous five under R3 and cannot be relabeled as the new final-five rate. The final rate, tier use and development comparison are set out in §6. [N_C1; TOLD; E_OLDFUNNEL.]

## 6. Authoritative final five and standard performance

### 6.1. Freeze identity and verification

Freeze recorded at **2026-11-25T16:45:10.213726+00:00**. Development ends 2024-12-31; later access is recorded as conditional on verifying the freeze. The timestamp and lock document establish the archived study protocol, not an independently timestamped untouched holdout: the project had previously inspected later data. [N_F1]

Freeze SHA-256: `474961935cd26035840f76a388e451cf7b208ed189681af8342a785731a65b20`. [N_F1,N_F3]

| Frozen account | Cadence / exit / arm | Long / short ATR intercept | Long / short base NAV fraction | Native identity in lock |
|---|---|---|---|---|
| R07_W2-B_J1 | W2 / B / J1 | 2.85 / 1.55 | 0.075 / 0.060 | R03 breakout only when latest completed RV10 below prior60RV10 20th percentile |
| BN-D04_W2-B_L2 | W2 / B / L2 | 2.85 / 1.80 | 0.060 / 0.060 | executed daily_scores output[4] |
| M05_F4-B_J1 | F4 / B / J1 | 2.85 / 1.55 | 0.075 / 0.060 | received price outside completed0930-1000 range by5bp |
| M06_F4-B_L2 | F4 / B / L2 | 2.85 / 1.80 | 0.060 / 0.060 | r60 minus current leave-one-out mean,abs(past20same-slot residual_z)>=1;top/bottom2 raw residual,12peers |
| BN-M02_F4-B_L2 | F4 / B / L2 | 2.85 / 1.80 | 0.060 / 0.060 | executed micro_scores output[2] |

All five use B exits and unsigned S2-C sizing. J1 accounts R07 and M05 have the six-hour peer-relative confirmations, 1.55 short intercept and 7.5% long base size. The three L2 accounts modify the long intercept to 2.85 and retain the 1.80 short intercept and 6% base size on each side. Stop slopes, clip limits and other frozen engine rules remain in force. [N_F1,N_F2,N_F4]

The actual primary freeze binds the kernels by path and hash. `rapid_v1/strategies.py` and `incremental_s2c_screen_v1/signals.py` are not supplied as executable source bytes in this diagnostics archive. BN-D04 and BN-M02 remain kernel references in the controlling specification, even though the presentation rule summary describes channel location and the normalized equal-weight gap/opening-return blend. Do not equate a readable summary with complete standalone executable replication. [N_F1,N_F2,N_F4]

| Bound item | Result |
|---|---|
| MASTER_SEARCH_CONTRACT.json | Present; SHA-256 matches |
| INPUT_AND_CODE_MANIFEST.json | Present; SHA-256 matches |
| SELECTED_TEN_LOCK.json | Present; SHA-256 matches |
| SHORT_H2_DIRECTION_LOCK.json | Present; SHA-256 matches |
| VARIANT_LOCK.json | Present; SHA-256 matches |
| VARIANT_PROMOTION_AUDIT.csv | Present; SHA-256 matches |
| VARIANT_120_ACCOUNT_SCORES.csv | Present; SHA-256 matches |
| VARIANT_DAILY_NAV.parquet | Not in archive; blank verification |
| NEW_FIVE_REPLICATION_SPEC.md | Present; SHA-256 matches |
| FEATURE_STORE_MANIFEST.json | Present; SHA-256 matches |

`FEATURE_STORE_MANIFEST.json` has its own SHA-256 `298cd2…cd68f` matching the freeze; its internal store version is `fdba5e…0b000`. These are different identifiers for different objects, not conflicting versions. [N_F1,N_F5]

#### Common trading and repair contract

Selection occurs at 10:35 Eastern on the retained cadence: F4 is every fourth XNYS session and W2 the first session of every second ISO week under the original anchor. Holdings survive a subsequent selection disappearance or sign reversal until the funded engine exits them. Daily resizing requires both a greater-than-20% and greater-than-$1,000 change. Proposed dollars are current NAV × min(0.10, base × q), where q = clip(b / max(predicted magnitude, floor), 0.5, 1.5). [N_F2; N_F4.]

R07 is an R03 channel breakout gated by RV10 below the prior 60 RV10 values' twentieth percentile. M05 requires price beyond the completed 09:30-10:00 range by five basis points. M06 uses the current one-hour return minus the leave-one-out peer mean, a same-slot past-20 residual-z absolute value of at least one, top/bottom-two raw residual ranking and twelve peers. BN-D04's presentation meaning is close location in the prior twenty-session range; BN-M02 is an equal-weight normalized gap/opening-return blend. The freeze binds their executed `daily_scores[4]` and `micro_scores[2]` kernels instead of fully expanding them. [N_F1; N_F4; TREG.]

The B stop uses the prior fourteen qualifying ordinary-session ATR observations under R3. Favorable signed six-/twenty-four-hour momentum enters with 0.60/0.40 weights; the ATR multiplier is long_k + 0.40 × tanh(M) for longs and short_k + 0.25 × tanh(M) for shorts, using the frozen intercepts. Distance is clipped to 2.5%-20% of the favorable long watermark or 2%-15% for shorts. A 30% favorable move activates the original 10% profit lock. Locked levels only tighten in the protective direction. Valid hourly reviews run 09:35-15:35; physical filling uses the next feasible eligible minute under the engine contract. [N_F2; TMETH.]

R3 uses the first legally usable tier: exact original, admissible same-vintage exact recovery if any, qualified observed-day R2 proxy, then the statistical ATR fallback, otherwise hold. The statistical fallback uses 0.94 EWMA decay; its later pre-2025 coefficient is 1.8711293582534443 from 14,932 earlier mature pairs. Neutral missing momentum is allowed only for exit updates. Genuine entry momentum and J1 six-hour confirmation remain required. The repair is one deterministic source policy, not a retrospective choice of whichever R2/R3 trade made more money. [N_F2; N_F5; N_TREAT.]

The funded account uses whole shares, a $2,000 minimum new ticket, a modeled round-trip cost below 35 bps, the frozen 1% recorded-volume participation cap, signed actions, 150% short collateral and 2% ACT/365 borrow. Commission is $0.005/share with a cumulative $1 physical-order minimum, plus 5 bps spread and 5 bps impact per side and adverse rounding. Submission/fill limits are 100% gross, 85% long, 40% short, 10% per name and 30% per sector, with 14 total / 10 long / 6 short names. The 25% drawdown breaker pauses new risk for five sessions. Recorded marked exposure can differ from a submission cap as prices move. Exact native/physical kernels remain controlling when prose is incomplete. [N_F2; N_F4; N_M1.]

### 6.2. Period return and risk comparison

Each main development or later account starts independently at $100,000. Development is 2021-01-04 through 2024-12-31 (1,005 XNYS sessions); later continuous is 2025-01-02 through 2026-03-31 (311 sessions). Annualized return below is `(end/start)^(252/N)-1`. Annualized dollar profit is the distinct linear descriptive estimator `net × 252/N`; it is not a compounded dollar forecast. Sharpe uses sample standard deviation of daily funded returns and zero risk-free rate. Max DD is the positive magnitude of period-local peak-to-trough NAV loss. [N_M1,N_P1–N_P3]

| Account | Period | Net USD | CAGR % | USD / 252 sessions | Sharpe | Max DD % | Mean gross % |
|---|---|---:|---:|---:|---:|---:|---:|
| R07_W2-B_J1 | DEV | 4,252.55 | 1.0497 | 1,066.31 | 0.788553 | 1.6924 | 2.659 |
| R07_W2-B_J1 | LATER | 668.76 | 0.5416 | 541.89 | 0.376255 | 0.9535 | 1.784 |
| BN-D04_W2-B_L2 | DEV | 10,562.53 | 2.5497 | 2,648.51 | 0.767373 | 3.9404 | 23.307 |
| BN-D04_W2-B_L2 | LATER | -401.41 | -0.3254 | -325.26 | -0.071864 | 3.6270 | 21.855 |
| M05_F4-B_J1 | DEV | 13,400.77 | 3.2036 | 3,360.19 | 0.626240 | 6.4054 | 32.585 |
| M05_F4-B_J1 | LATER | -5,327.76 | -4.3393 | -4,317.02 | -0.971099 | 7.7964 | 30.297 |
| M06_F4-B_L2 | DEV | 8,849.78 | 2.1491 | 2,219.05 | 0.598011 | 8.0304 | 23.714 |
| M06_F4-B_L2 | LATER | 49.47 | 0.0401 | 40.08 | 0.029496 | 3.2685 | 23.598 |
| BN-M02_F4-B_L2 | DEV | 10,204.07 | 2.4663 | 2,558.63 | 0.548003 | 7.8385 | 38.981 |
| BN-M02_F4-B_L2 | LATER | 1,473.73 | 1.1925 | 1,194.15 | 0.275595 | 4.3763 | 38.726 |

For later-period summaries, net totals across the five separately funded accounts are **−$3,537.21** on **$500,000** of total initial capital, with **$10,358.55** combined modeled costs. This descriptive sum does not establish a shared-capital portfolio, combined strategy Sharpe or deployable portfolio performance. Three accounts were positive later; two were negative. [N_P1]

![Figure 1. Development equity and drawdown for the final five, each independently funded with $100,000. Curves are recomputed from the saved daily NAV; the later books restart independently rather than continuing these accounts. Source: N_P2.](figures/development_equity_drawdown.png)

![Figure 2. Later continuous equity and drawdown. The dashed line marks the start of 2026; positions and cash carry through that boundary. Source: N_P2.](figures/later_equity_drawdown.png)

#### Calendar boundary and fresh quarter

| Account | 2025 net | Q1 carried net | Q1 fresh net | 15-month net |
|---|---:|---:|---:|---:|
| R07_W2-B_J1 | 609.64 | 59.12 | 0.00 | 668.76 |
| BN-D04_W2-B_L2 | -719.56 | 318.14 | 25.89 | -401.41 |
| M05_F4-B_J1 | -4,219.90 | -1,107.86 | -1,857.70 | -5,327.76 |
| M06_F4-B_L2 | 97.28 | -47.82 | -707.12 | 49.47 |
| BN-M02_F4-B_L2 | -1,291.24 | 2,764.97 | 505.83 | 1,473.73 |

Carried Q1 starts from the December 31 NAV and inventory, whereas the fresh account starts with $100,000 and empty inventory. The two Q1 results must not be added. R07 had no fresh Q1 trades and constant NAV, so its fresh Sharpe and win rate are undefined, not zero. A carried Q1 account can earn money on an episode whose lifetime result is a loss: period P&L and exit-assigned lifetime episode P&L are different quantities. [N_M1,N_P1–N_P4]

### 6.3. Closed episode and long/short statistics

| Account | Period | Opened | Closed | Win % | Avg win USD | Avg loss USD | Long net USD | Short net USD |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| R07_W2-B_J1 | DEV | 42 | 41 | 51.220 | 327.21 | -140.43 | 4,483.44 | -230.89 |
| R07_W2-B_J1 | LATER | 8 | 8 | 37.500 | 503.42 | -168.30 | 741.65 | -72.89 |
| BN-D04_W2-B_L2 | DEV | 513 | 505 | 41.386 | 237.40 | -135.48 | 13,811.95 | -3,249.42 |
| BN-D04_W2-B_L2 | LATER | 152 | 149 | 32.886 | 236.04 | -131.75 | 2,870.85 | -3,272.26 |
| M05_F4-B_J1 | DEV | 658 | 650 | 38.000 | 304.04 | -155.61 | 20,034.82 | -6,634.05 |
| M05_F4-B_J1 | LATER | 225 | 221 | 35.294 | 199.91 | -151.92 | -49.48 | -5,278.28 |
| M06_F4-B_L2 | DEV | 559 | 551 | 37.931 | 275.94 | -143.83 | 13,472.24 | -4,622.46 |
| M06_F4-B_L2 | LATER | 183 | 179 | 33.520 | 270.75 | -137.90 | 4,979.77 | -4,930.30 |
| BN-M02_F4-B_L2 | DEV | 883 | 870 | 39.425 | 241.52 | -139.26 | 13,277.50 | -3,073.42 |
| BN-M02_F4-B_L2 | LATER | 292 | 285 | 35.439 | 226.73 | -118.21 | 7,547.38 | -6,073.64 |

The final later books have **860 openings, 842 observed closures and 18 open episodes at the frontier**. Closed net P&L includes actual recorded episode costs, borrow and signed actions; account P&L also includes open marked inventory. Resizes and partial fills remain in the original inventory episode. Win rates are not per-fill hit rates. [N_M1,N_P1,N_P4]

| Account | Later side | Closed N | Net win % | Avg win USD | Avg loss USD | Profit factor |
|---|---|---:|---:|---:|---:|---:|
| R07_W2-B_J1 | LONG | 7 | 42.857 | 503.42 | -192.16 | 1.9649 |
| R07_W2-B_J1 | SHORT | 1 | 0.000 |  | -72.89 | 0.0000 |
| BN-D04_W2-B_L2 | LONG | 86 | 37.209 | 316.94 | -157.02 | 1.1961 |
| BN-D04_W2-B_L2 | SHORT | 63 | 26.984 | 83.76 | -102.09 | 0.3032 |
| M05_F4-B_J1 | LONG | 101 | 41.584 | 245.78 | -189.42 | 0.9237 |
| M05_F4-B_J1 | SHORT | 120 | 30.000 | 146.40 | -125.58 | 0.4996 |
| M06_F4-B_L2 | LONG | 86 | 43.023 | 340.17 | -155.40 | 1.6529 |
| M06_F4-B_L2 | SHORT | 93 | 24.731 | 159.07 | -125.65 | 0.4160 |
| BN-M02_F4-B_L2 | LONG | 148 | 43.919 | 277.42 | -130.23 | 1.6682 |
| BN-M02_F4-B_L2 | SHORT | 137 | 26.277 | 135.20 | -108.32 | 0.4449 |

R07 has one short episode, with no short wins; its average short win remains blank. Its tiny sample cannot establish a reliable short-side response. Four other short win rates are 24.7%–30.0% and short profit factors are below 0.50. The performance arithmetic supports the descriptive weakness, while explanations for the weakness require the separate diagnostic evidence. [N_P4,N_P6]

#### Development long and short episode statistics

The same standard episode statistics are retained for development, so later weakness can be compared with the selection period. Deeper ex-post failure labels were not recomputed for development. [N_P6; U_DIAG.]

| Account | Side | Closed N | Win % | Avg win USD | Avg loss USD | Profit factor |
|---|---|---:|---:|---:|---:|---:|
| R07_W2-B_J1 | LONG | 27 | 59.26 | 386.55 | -171.92 | 3.2704 |
| R07_W2-B_J1 | SHORT | 14 | 35.71 | 137.34 | -101.95 | 0.7484 |
| BN-D04_W2-B_L2 | LONG | 272 | 44.49 | 285.40 | -141.13 | 1.6205 |
| BN-D04_W2-B_L2 | SHORT | 233 | 37.77 | 171.39 | -129.59 | 0.8027 |
| M05_F4-B_J1 | LONG | 339 | 43.36 | 397.86 | -203.99 | 1.4933 |
| M05_F4-B_J1 | SHORT | 311 | 32.15 | 166.14 | -111.59 | 0.7056 |
| M06_F4-B_L2 | LONG | 270 | 40.74 | 364.19 | -167.12 | 1.4983 |
| M06_F4-B_L2 | SHORT | 281 | 35.23 | 177.87 | -123.36 | 0.7844 |
| BN-M02_F4-B_L2 | LONG | 477 | 40.46 | 299.73 | -157.89 | 1.2901 |
| BN-M02_F4-B_L2 | SHORT | 393 | 38.17 | 166.63 | -117.49 | 0.8754 |

### 6.4. Availability denominator and repair use

Later 1,028 flat candidate attempts split exactly into 860 submitted/filled entries, 71 source-missing first rejections, 55 wrong-sign confirmation rejections and 42 capital/cap rejections. The source-missing count comprises 56 missing genuine momentum, 14 unavailable confirmation sources and one missing q/fresh price; zero are missing ATR. Wrong-sign confirmations are observed unfavorable evidence, not missing data. [N_C1]

| Account | Later attempts | Data first rejected | Percent | Entries |
|---|---:|---:|---:|---:|
| R07_W2-B_J1 | 8 | 0 | 0.0000% | 8 |
| BN-D04_W2-B_L2 | 156 | 3 | 1.9231% | 152 |
| M05_F4-B_J1 | 315 | 23 | 7.3016% | 225 |
| M06_F4-B_L2 | 204 | 21 | 10.2941% | 183 |
| BN-M02_F4-B_L2 | 345 | 24 | 6.9565% | 292 |

2025 alone: **61/841 = 7.2533%**; carried Q1 2026: **10/187 = 5.3476%**. These conditional operational rates are not a causal estimate of how many profitable trades were lost. [N_C1]

At entry, 365/860 (42.44%) used exact original ATR, 386/860 (44.88%) used the observed-day proxy and 109/860 (12.67%) used the statistical fallback. Neutral exit momentum was used on 8,070/64,157 eligible held-position stop reviews (12.58%). It remained disallowed as fabricated entry momentum or confirmation. [N_C1,N_F2]

Development has 3,485 attempts, 2,655 openings, 388 missing-input first rejections, 224 wrong-sign confirmations, 201 capital/cap rejections and 17 zero-delta rejections. Its source-missing mix includes 28 missing ATR cases during 2021 cold start. Therefore zero later missing-ATR rejections should not be generalized to every development session. [N_C1]

### 6.5. What this audit verifies and what remains unresolved

Verified from bytes/tables in the archive: the freeze digest; eight available named binding hashes; feature-store manifest binding; 216/120 counts; the matching-parent profitability result; all 45 period rows for seven headline/episode metrics; all 90 side-trade-statistic rows for episode counts, wins/losses, closed net sum and conditional average wins/losses; the availability totals and denominators. [N_F1–N_F5,N_P1–N_P6,N_C1,N_D1–N_D3]

Saved daily accounting identities were checked over 6,885 rows at high Decimal precision. Largest absolute residuals were $5E−23 for NAV minus cash, claims and physical/special inventory; $2.366E−21 for NAV versus cumulative long/short attribution; and $2.3625E−21 for NAV versus recorded price/actions less fees/borrow/funding. The maximum recomputed period-net versus CSV difference was $1.2733E−11, consistent with float conversion. [N_P2]

The archive's own QA reports a maximum Decimal residual rounded to $2.4E−21 across the complete 6,885-day diagnostics population, while the earlier replay report cited $1.02E−21 over 1,860 later days (1,555 continuous plus 305 fresh). These cover different populations and are compatible. [N_Q1,N_Q2]

Remaining boundaries: full 120-book daily NAV bytes, original native and physical engine source bytes, checkpoint bytes and raw market inputs are not established by this standard-performance check. A hash pointing to an absent file is an identity record, not a fresh verification. Native kernel behavior, provider arrival/revision history and raw-fill feasibility require their own controlling evidence. The report must not claim a complete independent reproduction or untouched test set. [N_F1,N_F2,N_Q1,N_Q2]


## 7. Later failure and mechanism diagnostics

The evidence here is restricted to 2025-March 2026. The continuous books contain 860 episodes, comprising 445 long and 415 short openings; 842 closed and 18 remained open at the frontier. Saved episode sums reconcile with account totals. Across five separate books, closed episodes contribute **-$6,087.75** and open-episode marks **+$2,550.54**, giving **-$3,537.21**. Closed win rates and marked account net therefore answer different questions. [N_M01; N_M04-N_M08; E_MECHANISMS.]

All five later short sides lost before costs as well as after costs. Four long sides were positive; M05's long side was slightly negative. These are contributions within shared long/short balance sheets, not separately funded long-only or short-only strategies. R07's result is especially concentrated: two AMD long episodes contribute $1,314.56, while two TSLA long episodes contribute -$669.53, in a sample of just eight openings. [N_M01; N_M04; N_M09.]

![Figure 3. Long and short marked net contributions in the later continuous books. Costs, signed actions and frontier inventory are included. These are components of each original funded account. Source: N_M04.](figures/later_long_short.png)

### 7.1. Directional evidence: weak shorts are visible beyond the realized P&L

The saved event study measures signed log price movement from first external entry fill to the exact close **h sessions after the entry session**. The ten-session label is neither the LSTM's 240-minute target nor the return from a strategy that actually held for exactly ten sessions. It ignores a counterfactual sequence of resizes, cash constraints and new entries. [N_M02; N_M08; N_M10]

| Policy | Long mature +10 | Long nonpositive | Long mean signed log move | Short mature +10 | Short nonpositive | Short mean signed log move |
|---|---:|---:|---:|---:|---:|---:|
| R07_W2-B_J1 | 7 | 2 / 7 (28.57%) | +3.98% | 1 | 1 / 1 (100%) | -9.89% |
| BN-D04_W2-B_L2 | 85 | 42 / 85 (49.41%) | -0.10% | 63 | 36 / 63 (57.14%) | -0.28% |
| M05_F4-B_J1 | 103 | 50 / 103 (48.54%) | -0.53% | 116 | 70 / 116 (60.34%) | -0.99% |
| M06_F4-B_L2 | 86 | 42 / 86 (48.84%) | +0.53% | 91 | 56 / 91 (61.54%) | -0.93% |
| BN-M02_F4-B_L2 | 148 | 68 / 148 (45.95%) | +0.46% | 137 | 87 / 137 (63.50%) | -1.13% |

These numbers reproduce `WRONG_SIGN_AND_CENSORING.csv`, rows `CONTINUOUS, h=10, dimension=all`, and agree with aggregation of the event rows. Pooled across policy rows, shorts have 250 nonpositive outcomes among 408 mature observations, versus 204 of 429 for longs. The pooled counts are descriptive because strategies share stocks and dates. [N_M01; N_M10]

M05's short loss is not confined to one name: **17 of its 20 traded short tickers have negative net contribution**. Its largest negative short ticker totals are TSLA -$1,080.30, AVGO -$1,030.65, JNJ -$652.14 and COP -$541.58. This supports a broad realized short-side problem within the tested universe. It does not establish a population-wide defect in all short signals or quantify the share attributable to a particular market regime. [N_M01, `M05_F4-B_J1, SHORT` grouped by ticker; N_M09]

#### Horizon support

| Outcome | +1 session | +5 sessions | +10 sessions | +20 sessions |
|---|---:|---:|---:|---:|
| Mature continuous entry labels | 860 | 854 | 837 | 808 |
| Frontier-censored entry labels | 0 | 6 | 23 | 52 |
| Mature continuous post-exit labels |  | 825 | 808 | 785 |
| Frontier-censored post-exit labels |  | 17 | 34 | 57 |
| Still-open episodes in post-exit labels |  | 18 | 18 | 18 |

The supplied continuous tables have no additional missing-exact-close rows at these horizons. A blank +1 post-exit cell means this horizon was not part of the saved post-exit study. [N_M02; N_M11]

### 7.2. Friction explains some losses, but is not the whole short-side explanation

M05 short price P&L is -$3,718.18 and signed corporate-action cash flow is -$220.71, giving **-$3,938.89 before its $1,339.39 recorded cost drag** and -$5,278.28 after costs. Therefore its realized loss persists if one performs only the arithmetic of adding recorded costs back to the same positions. That arithmetic is not a zero-cost alternative funded simulation. [N_M04]

M05 long price P&L plus actions is +$1,508.62, while recorded costs are $1,558.10, leaving -$49.48. Thus friction is enough to turn this particular aggregate long side slightly negative. [N_M04]

Across **842 closed episodes, 17** have positive price-plus-actions but negative net after costs: 0 in R07, 2 in BN-D04, 1 in M05, 3 in M06 and 11 in BN-M02. **M05 short has zero such sign reversals.** Costs also reduce winners and deepen existing losses, so 17 is not the count of all trades affected by costs. This matches the saved `friction_reversal` definition and direct recomputation from episode fields. [N_M01; N_M09; N_M12, `friction_reversal`]

### 7.3. Stops: evidence of both protection and subsequent recovery

All 842 closed continuous episodes end with `STOP`. Consequently their terminal reason alone cannot establish that the stop design caused the losses. There is no completed alternate-exit intervention in this diagnostic pass. [N_M01]

- **86 of 419** eligible early losing stops (20.53%) have a positive signed entry-to-+10-session endpoint afterward. Eligibility requires a stop, a negative signed exit price move, fewer than ten holding sessions, and a mature entry +10 label.
- **366 of 808** stops with a mature exit +10 label (45.30%) are followed by an adverse signed move from the exit price.
- **11 episodes satisfy both descriptions.** The two tests have different reference prices and time origins. They must not be treated as mutually exclusive good-stop/bad-stop labels or added as independent samples.
- **170 of 860** observed holding paths reach a signed log move of at most `log(0.95)`: 107 long and 63 short. These are observed minute-close excursions, not complete tick-by-tick adverse extrema.

These aggregates match the saved exit summary and row-level flags. Calling the first group “possible premature exits” and the second “possible protective exits” is an exploratory label, not an identified effect of changing the policy. [N_M01; N_M13; N_M12]

For the 842 continuous trigger records, **every first stop fill occurs exactly one elapsed minute after the recorded trigger**. The saved report gives only the median, but the table supports the stronger statement about this recorded sample. The diagnostic separates trigger-to-fill delay from movement between hourly reviews. **138/842** records already have an observed adverse entry-relative move of at least the specified threshold before the trigger; **820/842** have an observed minute close across the previously standing stop during the preceding check interval. [N_M14; N_M15]

The signed gap from stop level to first external fill is adverse in 802/842 cases. Its median is 0.448%, 90th percentile 1.718%, and 95th percentile 2.465%. These are measured stop-level-to-fill gaps, which combine movement before detection and subsequent pricing. They are **not** estimates of broker latency, an avoidable slippage amount, or executable prices under a continuously monitored alternative. [N_M14; N_M15; N_M08]

The saved excursions are signed log moves relative to entry or exit prices and use only available minute closes. Actual-held paths stop at the terminal exit or the archive frontier. Within-minute sequencing and true missing-minute extremes are unknown. Representative display paths were selected at fixed 10th/50th/90th ranks of closed-net results, separately by policy and side; sparse groups may repeat fewer unique ranks. [N_M12; N_M16]

### 7.4. The LSTM retained magnitude information; that does not establish profitable directional decisions

The model predicts unsigned absolute endpoint log return over 240 scheduled trading minutes. Native algorithms choose direction. Sizing uses inverse bounded `q = clip(b / max(predicted magnitude, floor), 0.5, 1.5)`; greater predicted magnitude can reduce size. A correct ranking of movement magnitude does not itself choose the profitable long or short side. [N_M17; N_M08]

#### Saved descriptive forecast results

| Period | Matched rows | Raw MSE | Raw MAE | Mean cross-sectional magnitude rank IC |
|---|---:|---:|---:|---:|
| Development descriptive pool | 80,260 | 0.0001119635164 | 0.00696114 | 0.33326715 |
| 2025 | 34,260 | 0.0001355610175 | 0.00723752 | 0.29156363 |
| Q1 2026 | 8,415 | 0.0001142076121 | 0.00723662 | 0.25948423 |
| Later pooled | 42,675 | 0.0001313503811 | 0.00723734 | 0.28528142 |

These copied descriptive forecasts retain the existing frozen F24 transfer. The diagnostic declares **zero new inference**. The development descriptive pool must stay separate from the project's original stock→origin→session→year equal-year scientific metric (native S2-C-C3 MSE 0.0001065481678442692), whose averaging definition differs. [N_M18; N_M06 `forecast_reference`; §4.4 of this reference]

On matched support, pooled later raw MSE improves **18.7634%** against the stock/slot reference `b` on 42,675 observations, **12.4893%** against rolling risk and **20.9325%** against EWMA on the smaller 31,026-observation support. These are **forecast-error comparisons**, separate from funded sizing-baseline account comparisons. Do not merge their percentages or claim that superior error automatically creates superior trading P&L. [N_M19, `period=Later pooled`]

At M05 short entries with mature ten-session labels, the 70 matched nonpositive-direction observations have an average magnitude forecast of 0.9272% versus 0.9982% observed over the model's 240-minute target, an average underprediction of 7.10 basis points. Their mean q is 0.5911. The 45 matched positive-direction observations have an average underprediction of 1.17 basis points and mean q of 0.6541. Weak native direction coexists with modest magnitude underprediction in the losing-direction cohort; the differences in target, horizon, realized price path, sizing and inventory prohibit a causal allocation of M05's loss to that model error. [N_M20]

### 7.5. Feature-source groups and unavailable decisions

The archive's first-rejection evidence confirms 71/1,028 (6.9066%) flat entry attempts first rejected because required inputs were unavailable: 56 genuine-momentum, 14 six-hour-confirmation-source, one q/fresh-price, and **zero ATR** first rejections. 860 attempts opened a position. These are final-five denominators; the earlier 2.3181% belonged to the previous five policies under R3. The genuine-entry momentum requirement remained in force. [N_M06; N_M21]

| Entry ATR tier | Opened | Closed | Marked net across policies | Mean q | Mean mature +10 signed log move |
|---|---:|---:|---:|---:|---:|
| EXACT_ORIGINAL | 365 | 353 | $1,519.07 | 0.6347 | -0.0377% |
| OBSERVED_DAY_PROXY | 386 | 381 | -$5,153.91 | 0.6020 | -0.4255% |
| STAT_ATR_PROXY | 109 | 108 | $97.63 | 0.5869 | -1.2056% |

This table was independently aggregated from all episode rows, including open marks. A similarly named `closed_net` column in the conditional-state CSV is **closed-only** and should not be substituted for this marked-net table. Differences between the tiers cannot be attributed to the approximation: names, dates, signals and holdings differ. Neutral momentum was used only for exit reviews: 8,070 of 64,157 source-eligible reviews (12.5785%). [N_M01; N_M21; N_M06]

### 7.6. What can and cannot be concluded

**Supported descriptive synthesis:** the repaired-data infrastructure admitted positions and maintained internally reconciled funded books; later magnitude forecast information persisted; final-five economic performance was weak because negative short-side contributions offset or exceeded long-side profits, with friction further reducing net P&L. M05 combines weak short outcomes with an approximately flat long aggregate, and is the clearest material loss. R07 is profitable on a very small sample. M06's nearly flat account hides large offsetting side contributions. [N_M01; N_M04; N_M05; N_M18]

**Hypotheses with partial evidence:** native short direction and holding-horizon mismatch, differing ticker/market mixtures, intraday movement before hourly stop review, forecast-tail underprediction, and selection among many related development trials are plausible contributors. The event and sizing diagnostics describe their association with outcomes but do not supply independent causal shares.

**Leave unresolved:** the percentage of failure caused by selection bias versus regime change versus intervention design; the economically executable outcome of an alternate exit or long-only book; provider first-publication/revision times; live quotes/fills, stock locates and borrow rates; precise extrema during unavailable minutes; and prospective uninspected-period generalization. No new experiment in this document closes those gaps.


## 8. LSTM sizing versus classical controls

The final sizing extension is a completed diagnostic comparison on the later period. In this section, **B/** denotes `sources/final_diagnostics/extensions/lstm_vs_sizing_baselines_2025_2026_v1_0/`; each cited filename is relative to that directory. Its daily books and scorecards were checked for this reference. This is distinct from the model's forecast-error comparisons in §4 and §7. [E_BASESTATE.]

### 8.1. Sizing design, denominator and scope

Four arms retain the frozen policy's native direction, cadence, genuine entry confirmation, R3 features, B stop, J1/L2 parameters, execution/cost assumptions and funding limits. Only sizing q changes. B stops do not depend on neural relative rank. Independent funding means sizing can still alter inventory, resizes, affordability and actual fills. The comparison is not a fixed-trade arithmetic rescaling. The original extension run funded 30 classical books (15 continuous and 15 fresh) and imported ten saved S2-C books. There are 40 books, 7,440 account-days and 80 reporting-window scorecards. Each account starts with $100,000; continuous has 311 dates, fresh Q1 has 61. [B/BASELINE_CONTROL_SPEC_AND_FAIRNESS.md; B/BASELINE_REPRODUCTION_AND_QA.md; B/code_or_commands/funding.py]

Target dollars equal `NAV × min(0.10, base × q)`. J1 long base is 0.075 and short base 0.06; L2 uses 0.06 on both sides. The saved F24 10:30-origin S2-C forecast is unsigned 240-scheduled-minute endpoint log-return magnitude, with q = clip(b/max(forecast,floor),0.5,1.5). Equal sets q=1 where S2-C was input-ready. Rolling uses a median of finite historical magnitudes; EWMA uses a weighted RMS with decay 0.94 and normalized observed weight mass. Both use the last 60 same-slot observations, require at least 40 finite values, preserve missing positions in historical windows, and use the same frozen b and floor. Every included endpoint receipt strictly precedes the decision. [B/BASELINE_CONTROL_SPEC_AND_FAIRNESS.md; B/code_or_commands/risk_tape.py]

The corrected finite-support estimator is recovered from the independently frozen 648-book study; the older transfer table had a stricter complete-window missingness rule. The receipt reports 40,200 historical q-value checks and 20,100 support-count matches. Those original historical raw-input fixtures were not rerun here. This reference independently recomputed the 12,440 current classical q values from the saved scale, b and floor. The readiness table has 6,212 common-ready reviews out of 6,220; no classical-only gaps, 40–60 finite historical observations, and a minimum maturity lead of 1,203 elapsed minutes. Scheduled signed candidates total 1,562, of which 1,560 are common-ready. These denominators are distinct from the primary final-five 1,028 flat-entry attempts. Optional additional common-support-funded books were NOT_RUN because no control-only gap remained. [B/SOURCE_READINESS_AND_Q_COVERAGE.csv; B/evidence/COMMON_SUPPORT_CANDIDATES.csv; B/QA_RECEIPTS.json]

### 8.2. Exact continuous results

Net includes modeled costs, signed actions, borrow and marked open inventory. CAGR is `(end/start)^(252/N)-1`; Sharpe uses all daily dates, sample standard deviation, zero risk-free rate and sqrt(252). Max drawdown is a positive loss magnitude. These six headline measures were independently recalculated from saved daily NAV for all 80 scorecards. [B/ACCOUNT_PERIOD_SCORECARD.csv; B/DAILY_NAV_ALL_ARMS.parquet; B/METHODS_AND_LIMITATIONS.md]

| Policy | Sizing | Net USD | CAGR | Sharpe | Max DD | Mean gross |
| --- | --- | --- | --- | --- | --- | --- |
| R07_W2-B_J1 | S2C_RISK | 668.76 | 0.542% | 0.376 | 0.954% | 1.78% |
| R07_W2-B_J1 | EQUAL | 872.72 | 0.707% | 0.346 | 1.305% | 2.55% |
| R07_W2-B_J1 | ROLLING_RISK | 1,621.46 | 1.312% | 0.594 | 1.310% | 2.38% |
| R07_W2-B_J1 | EWMA_RISK | 869.29 | 0.704% | 0.552 | 0.728% | 1.40% |
| BN-D04_W2-B_L2 | S2C_RISK | -401.41 | -0.325% | -0.072 | 3.627% | 21.85% |
| BN-D04_W2-B_L2 | EQUAL | -567.38 | -0.460% | -0.050 | 6.347% | 34.56% |
| BN-D04_W2-B_L2 | ROLLING_RISK | -1,019.80 | -0.827% | -0.146 | 4.372% | 29.06% |
| BN-D04_W2-B_L2 | EWMA_RISK | -180.85 | -0.147% | -0.031 | 3.078% | 18.64% |
| M05_F4-B_J1 | S2C_RISK | -5,327.76 | -4.339% | -0.971 | 7.796% | 30.30% |
| M05_F4-B_J1 | EQUAL | -10,453.02 | -8.558% | -1.201 | 14.476% | 48.06% |
| M05_F4-B_J1 | ROLLING_RISK | -6,334.28 | -5.164% | -0.815 | 10.020% | 42.12% |
| M05_F4-B_J1 | EWMA_RISK | -4,896.63 | -3.986% | -1.008 | 7.227% | 26.83% |
| M06_F4-B_L2 | S2C_RISK | 49.47 | 0.040% | 0.029 | 3.269% | 23.60% |
| M06_F4-B_L2 | EQUAL | -1,868.98 | -1.517% | -0.226 | 5.777% | 38.80% |
| M06_F4-B_L2 | ROLLING_RISK | 226.54 | 0.184% | 0.061 | 5.186% | 32.89% |
| M06_F4-B_L2 | EWMA_RISK | -54.15 | -0.044% | 0.005 | 3.078% | 21.48% |
| BN-M02_F4-B_L2 | S2C_RISK | 1,473.73 | 1.192% | 0.276 | 4.376% | 38.73% |
| BN-M02_F4-B_L2 | EQUAL | -1,417.82 | -1.150% | -0.119 | 8.726% | 63.08% |
| BN-M02_F4-B_L2 | ROLLING_RISK | 2,562.05 | 2.071% | 0.339 | 6.622% | 54.81% |
| BN-M02_F4-B_L2 | EWMA_RISK | 790.53 | 0.640% | 0.172 | 4.345% | 34.85% |


S2-C has higher net than equal/rolling/EWMA on 4/5, 2/5 and 2/5 policies; higher Sharpe on 4/5, 1/5 and 3/5. S2-C has lower max DD, ES95 and gross exposure than equal and rolling in every policy. EWMA has lower max DD, ES95 and gross than S2-C in every policy. A simple risk-sizing control therefore also reduces realized exposure and downside. The available results do not isolate incremental neural skill from exposure differences. [B/evidence/CONTINUOUS_WIN_COUNTS.csv; B/ACCOUNT_PERIOD_SCORECARD.csv]

The fifteen full-period mean daily return-difference intervals all straddle zero. They use Newey-West/Bartlett variance with nine lags, normal 1.96 multipliers and matched calendars. This is not equivalence, and the intervals do not correct for correlated policies, multiple selection, prior inspection or repeated testing. They cannot be presented as decisive positive evidence for LSTM sizing. [B/BASELINE_VS_S2C_PAIRED_DELTAS.csv; B/METHODS_AND_LIMITATIONS.md]

![Figure 4. Net dollars for the frozen policies under the four sizing arms. The accounts retain the same directional and B-exit rules, but sizing can change funded paths. Source: B/ACCOUNT_PERIOD_SCORECARD.csv, CONTINUOUS/LATER.](figures/sizing_baseline_net.png)

#### Long and short allocations

The two net columns are side contributions within a jointly funded book, not separately funded long-only/short-only counterfactuals. Costs in the cost column have already been subtracted from the net columns. [B/LONG_SHORT_COST_ATTRIBUTION.csv, period=LATER]

| Policy | Sizing | Long net USD | Short net USD | Total cost USD | Openings |
| --- | --- | --- | --- | --- | --- |
| R07_W2-B_J1 | S2C_RISK | 741.65 | -72.89 | 139.27 | 8 |
| R07_W2-B_J1 | EQUAL | 1,016.49 | -143.77 | 139.20 | 8 |
| R07_W2-B_J1 | ROLLING_RISK | 1,694.35 | -72.89 | 147.09 | 8 |
| R07_W2-B_J1 | EWMA_RISK | 942.18 | -72.89 | 90.83 | 8 |
| BN-D04_W2-B_L2 | S2C_RISK | 2,870.85 | -3,272.26 | 1,841.23 | 152 |
| BN-D04_W2-B_L2 | EQUAL | 5,446.07 | -6,013.46 | 2,394.36 | 152 |
| BN-D04_W2-B_L2 | ROLLING_RISK | 3,674.40 | -4,694.20 | 2,099.66 | 152 |
| BN-D04_W2-B_L2 | EWMA_RISK | 2,970.78 | -3,151.63 | 1,447.85 | 152 |
| M05_F4-B_J1 | S2C_RISK | -49.48 | -5,278.28 | 2,897.48 | 225 |
| M05_F4-B_J1 | EQUAL | -1,061.43 | -9,391.59 | 3,692.04 | 225 |
| M05_F4-B_J1 | ROLLING_RISK | 52.62 | -6,386.90 | 3,396.50 | 225 |
| M05_F4-B_J1 | EWMA_RISK | -107.18 | -4,789.45 | 2,338.64 | 225 |
| M06_F4-B_L2 | S2C_RISK | 4,979.77 | -4,930.30 | 2,113.11 | 183 |
| M06_F4-B_L2 | EQUAL | 6,702.15 | -8,571.14 | 2,868.68 | 183 |
| M06_F4-B_L2 | ROLLING_RISK | 7,937.04 | -7,710.50 | 2,574.09 | 182 |
| M06_F4-B_L2 | EWMA_RISK | 4,658.04 | -4,712.19 | 1,799.54 | 183 |
| BN-M02_F4-B_L2 | S2C_RISK | 7,547.38 | -6,073.64 | 3,367.46 | 292 |
| BN-M02_F4-B_L2 | EQUAL | 9,425.56 | -10,843.38 | 4,434.86 | 292 |
| BN-M02_F4-B_L2 | ROLLING_RISK | 11,095.15 | -8,533.09 | 4,035.11 | 291 |
| BN-M02_F4-B_L2 | EWMA_RISK | 6,242.09 | -5,451.56 | 2,780.54 | 292 |


M05 loses predominantly on shorts for every sizing arm. Each arm has 225 openings; S2-C's advantage over equal is a smaller loss, while EWMA still loses least in net dollars. BN-M02 provides a profitable S2-C example, but rolling earns more with larger gross and higher Sharpe. R07's comparisons rest on eight openings, including only one short. Rolling has one fewer opening than S2-C for BN-M02 and M06, demonstrating that q-only changes can change funded paths. [B/ACCOUNT_PERIOD_SCORECARD.csv, period=LATER]

Fresh Q1 is a separate account-start comparison: BN-M02 earns $505.83 under S2-C versus approximately $1,354 equal, $1,322 rolling and $731 EWMA. All four fresh R07 arms remain in cash. Fresh outcomes must not be added to continuous profit. [B/ACCOUNT_PERIOD_SCORECARD.csv, period=Q1_FRESH]

### 8.3. Independent baseline checks

Across 7,440 saved daily records, the decimal cash-plus-claims-plus-inventory bridge equals NAV exactly. The total-P&L residual peaks at 1.017e-21 USD and the side bridge at 1.018e-21 USD. All 80 rows match independently recomputed net, CAGR, Sharpe, max DD, ES95 and time-weighted gross within 1e-9. The 20 continuous policy/arm totals equal 2025 plus carried Q1 within 1.37e-12 USD. All ten delivered extension-code files match the source-code hashes in QA_RECEIPTS.json. [B/DAILY_NAV_ALL_ARMS.parquet; B/QA_RECEIPTS.json; E_BASESTATE]

Historical QA additionally reports 9,007 fill portions, 8,914 filled-order commission checks, nine new tests and 102 inherited tests. These are inspected receipts, not tests rerun here. Financial/scientific gates pass, while the repository-wide static gate remains on hold for 36 external errors; extension modules have zero errors. [B/BASELINE_REPRODUCTION_AND_QA.md; B/QA_RECEIPTS.json; B/STATIC_LOCAL.json; B/STATIC_EXTERNAL_RECHECK.json]


## 9. Market-state diagnostics

The market-state extension is a retrospective diagnosis of the five frozen policies, separately for longs and shorts, using 2025-March 2026 outcomes only. Earlier prices provide legal warm-up for state variables; they do not supply a new development failure study. In this section, **M/** denotes `sources/final_diagnostics/extensions/market_state_2025_2026_v1_0/`. State partitions describe the tested survivor panel and historical positions. They do not authorize a new state filter, optimization or strategy revision. [M/PRE_ANALYSIS_CONTRACT.json; M/MARKET_STATE_METHODS.md; U_DIAG.]

### 9.1. Market-state method and resolution of the proxy question

The full-period proxy is the fixed HF20 survivor panel because the available USA500 and SPY archives end in June 2025. The proxy is a daily-rebalanced equal-dollar price index, excludes dividend reinvestment, and uses genuine adjacent split-adjusted closes. Funded account dividends remain in the actual ledgers. The implemented index log return is `log1p(mean(expm1(component_log_return)))`. The unweighted mean component log return is saved separately, not used as the equal-dollar portfolio return. [M/MARKET_PROXY_MANIFEST.json; M/MARKET_STATE_METHODS.md; M/code/states.py]

This reference recalculated 7,500 close/return rows (375 dates including warm-up), the aggregate proxy, all continuous state statistics and all six classifications. Proxy-return disagreement is below 1e-16; there are zero label mismatches on all 311 later dates. Every later state has 60 valid preceding returns, 20 valid breadth names, and a preceding-close receipt before the recorded session open. All 20 names have nonmissing adjacent close pairs in the supplied data after the seed date; authenticity is supported by the archived source checks. This resolves the earlier proxy ambiguity (U14 / A26) as an actual implementation check. Pre-2025 observations are warm-up only; assumed close-plus-two-minute receipt still cannot establish actual vendor publication or revision timing. [M/state_tables/PANEL_CLOSES_AND_LOG_RETURNS.parquet; M/state_tables/MARKET_PROXY_DAILY.csv; M/state_tables/MARKET_STATES_ASOF_DAILY.csv; E_BASESTATE]

#### Six fixed classifications

| Axis | Earlier-information statistic | Low / middle / high | Full-period days |
|---|---|---|---|
| Direction | Sum20 log returns / (sample SD60 × sqrt20) | ≤−0.75 bearish / neutral / ≥0.75 bullish | 34 / 159 / 118 |
| Persistence | abs(sum20) / sum(abs(20 returns)) | ≤0.20 choppy / mixed / ≥0.40 persistent | 123 / 134 / 54 |
| Relative volatility | Sample SD20 / SD60 | ≤0.80 low / normal / ≥1.25 elevated | 89 / 167 / 55 |
| Serial dependence | Pearson correlation of 59 adjacent pairs in 60 returns | ≤−0.20 reversal-like / inconclusive / ≥0.20 continuation-like | 4 / 304 / 3 |
| Prior-session shock | Prior return / sample SD60 | ≤−2 down / no shock / ≥2 up | 8 / 298 / 5 |
| Breadth | Share of names with positive cumulative 20-session log return | ≤0.35 broadly negative / mixed / ≥0.65 broadly positive | 65 / 114 / 132 |

Classifications are fixed by 09:30 Eastern from the preceding received close and used unchanged at 10:35 selection. Thresholds include equality. Unknown categories retain dates rather than silently removing them. No unknown later dates occur in this archive. The original diagnostic reports no threshold search, state-model fitting, alternative proxy search or bootstrap. Choppy means low directional efficiency, and reversal-like is an autocorrelation tag; neither establishes tradable mean reversion. [M/PRE_ANALYSIS_CONTRACT.json; M/MARKET_STATE_METHODS.md; M/state_tables/MARKET_STATE_OPPORTUNITY_DAYS.csv]

### 9.2. Long/short results by state

Every following cell is **holding-day net USD**, with active side-days in parentheses. Each axis separately sums to the side's full-period net. A zero with zero active days is genuine flat exposure, not an estimated mean. Do not interpret these as returns from entering only in that state. [M/account_tables/LONG_SHORT_BY_STATE_COMPARISON.csv, period=FULL]

#### Direction

| Policy | Side | BEARISH | NEUTRAL_DIRECTION | BULLISH |
| --- | --- | --- | --- | --- |
| R07_W2-B_J1 | LONG | 0.00 (0) | -22.85 (32) | 764.50 (63) |
| R07_W2-B_J1 | SHORT | 0.00 (0) | -72.89 (4) | 0.00 (0) |
| BN-D04_W2-B_L2 | LONG | 2,244.32 (33) | 399.02 (153) | 227.50 (118) |
| BN-D04_W2-B_L2 | SHORT | -402.47 (19) | -2,491.47 (99) | -378.33 (78) |
| M05_F4-B_J1 | LONG | -623.80 (24) | 3,750.97 (150) | -3,176.65 (118) |
| M05_F4-B_J1 | SHORT | -1,349.29 (27) | -3,007.88 (138) | -921.11 (110) |
| M06_F4-B_L2 | LONG | 277.79 (34) | 1,937.45 (156) | 2,764.53 (118) |
| M06_F4-B_L2 | SHORT | -1,434.50 (34) | -3,456.82 (147) | -38.99 (102) |
| BN-M02_F4-B_L2 | LONG | -613.83 (34) | 7,325.34 (156) | 835.87 (118) |
| BN-M02_F4-B_L2 | SHORT | -2,078.37 (34) | -3,664.00 (152) | -331.28 (108) |


#### Relative volatility

| Policy | Side | LOW_RELATIVE_VOL | NORMAL_RELATIVE_VOL | ELEVATED_RELATIVE_VOL |
| --- | --- | --- | --- | --- |
| R07_W2-B_J1 | LONG | 633.83 (53) | 508.15 (30) | -400.33 (12) |
| R07_W2-B_J1 | SHORT | 0.00 (0) | -72.89 (4) | 0.00 (0) |
| BN-D04_W2-B_L2 | LONG | 904.50 (89) | 685.48 (161) | 1,280.86 (54) |
| BN-D04_W2-B_L2 | SHORT | -559.93 (55) | -1,456.23 (103) | -1,256.10 (38) |
| M05_F4-B_J1 | LONG | 755.56 (89) | 516.57 (164) | -1,321.61 (39) |
| M05_F4-B_J1 | SHORT | -2,396.91 (76) | -1,007.69 (145) | -1,873.68 (54) |
| M06_F4-B_L2 | LONG | 1,905.60 (89) | 3,296.82 (164) | -222.64 (55) |
| M06_F4-B_L2 | SHORT | -1,895.52 (68) | -1,954.87 (162) | -1,079.92 (53) |
| BN-M02_F4-B_L2 | LONG | 5,444.40 (89) | 2,805.27 (164) | -702.30 (55) |
| BN-M02_F4-B_L2 | SHORT | -640.54 (76) | -2,838.63 (163) | -2,594.48 (55) |


#### Persistence

| Policy | Side | CHOPPY_RANGE_LIKE | MIXED_PERSISTENCE | PERSISTENT_TREND |
| --- | --- | --- | --- | --- |
| R07_W2-B_J1 | LONG | -178.56 (19) | 175.47 (41) | 744.74 (35) |
| R07_W2-B_J1 | SHORT | -72.89 (4) | 0.00 (0) | 0.00 (0) |
| BN-D04_W2-B_L2 | LONG | -45.34 (117) | 2,438.19 (133) | 478.00 (54) |
| BN-D04_W2-B_L2 | SHORT | -2,232.67 (83) | -1,145.25 (76) | 105.66 (37) |
| M05_F4-B_J1 | LONG | 2,391.85 (112) | -551.77 (129) | -1,889.56 (51) |
| M05_F4-B_J1 | SHORT | -1,957.31 (108) | -2,487.04 (116) | -833.92 (51) |
| M06_F4-B_L2 | LONG | 2,165.39 (120) | 2,022.87 (134) | 791.50 (54) |
| M06_F4-B_L2 | SHORT | -3,215.26 (117) | -934.45 (127) | -780.59 (39) |
| BN-M02_F4-B_L2 | LONG | 4,289.71 (120) | 1,881.29 (134) | 1,376.37 (54) |
| BN-M02_F4-B_L2 | SHORT | -3,691.85 (119) | -1,755.65 (133) | -626.14 (42) |


Short allocations are negative in every direction state where that side was active. For BN-D04, M05, M06 and BN-M02, neutral-state dollar losses are greatest, rather than losses being confined to bullish states. Neutral also has 159 of 311 opportunities, so duration and capital at risk matter. This locates loss; it does not identify neutrality as its cause. [M/account_tables/LONG_SHORT_BY_STATE_COMPARISON.csv, period=FULL, axis=direction]

Long patterns differ: BN-D04 earns about $2,244 on 33 bearish holding-days; M06 earns about $2,765 on 118 bullish days; M05 earns $3,750.97 on neutral days but loses $3,176.65 on bullish days; BN-M02 earns $7,325.34 on neutral days. No common directional entry prescription follows. R07 is especially sparse. [M/account_tables/LONG_SHORT_BY_STATE_COMPARISON.csv, period=FULL, axis=direction]

Exposure normalization can reverse dollar-loss impressions. M06 short losses are about $781 in persistent and $3,215 in choppy conditions, but net per beginning-exposure-dollar-year is roughly −96.8% and −80.7%, respectively. These ratios are `252 × net / sum(beginning absolute USD exposure)`, not funded side CAGR. Below $20,000 USD-days the ratio is undefined; highlighting also requires 20 active dates. [M/MARKET_STATE_METHODS.md; M/account_tables/LONG_SHORT_BY_STATE_COMPARISON.csv, M06 short persistence rows]

### 9.3. Cohorts, state transitions and support

Entry-state cohorts are distinct from held-day accounting. BN-M02 neutral-entry longs win 37/72 resolved episodes (51.4%), while neutral-entry shorts win 15/60 (25.0%). BN-D04's strong bearish holding contribution has only 16 resolved bearish-entry longs, below the episode minimum. None of the BN-D04 direction-entry cells meets the distinct-date support threshold even when an episode count exceeds 20. [M/account_tables/ENTRY_STATE_EPISODE_SCORECARD.csv, full-period direction rows]

Continuous accounts have 860 openings, 842 closures and 18 terminal open episodes; fresh Q1 has 175 openings, 157 closures and 18 open. Directly checking episode/session paths confirms 624/860 (72.6%) continuous episodes encounter at least one held direction different from the entry state. Of those, 611 incur at least one negative gross daily mark in a different state. This does not mean all 611 lose overall, that switching states causes the loss, or that a state-change exit would improve profit. [M/account_tables/PHYSICAL_EPISODE_SESSION_PATHS.parquet; M/account_tables/ENTRY_EPISODES_WITH_ENTRY_STATES.parquet]

The episode support minimum is 20 resolved openings, 20 distinct resolved entry dates and three names. Of 960 displayed policy/side/axis/state/period cells, 859 (89.5%) lack support in at least one view, including explicit zero-opportunity unknown categories. This total includes separate reporting windows and secondary axes; it is not 960 independent trials. Four reversal-like and three continuation-like sessions are insufficient for a mean-reversion claim. Shock states are also sparse. [M/account_tables/LOW_SUPPORT_AND_UNOBSERVABLE_CELLS.csv; M/QA_AND_RECONCILIATION.md]

The continuous-feature sensitivity report has small active-day Spearman correlations across sides with at least 20 dates: ER20 approximately −0.08 to +0.06; relative volatility −0.10 to +0.06; Z20 −0.09 to +0.15; lag-one correlation −0.13 to +0.12. Extreme-looking selected cells should be read alongside this context. Entry-fixed beta adjustments describe complete stock holding days without fills; panel self-inclusion, overlapping observations, selected complete holds and exclusion of partial days prevent calling them strategy alpha. [M/state_tables/CONTINUOUS_FEATURE_CONDITIONALS.csv; M/WHEN_WE_WON_WHEN_WE_LOST.md; M/MARKET_STATE_METHODS.md]

### 9.4. Provenance and remaining limits

Both archived pre-analysis modules match PRE_ANALYSIS_CONTRACT hashes exactly. Final code bytes differ but match the release OUTPUT_MANIFEST. REPRODUCE explicitly explains that `provenance/inputs_pre_analysis.py.txt` and `states_pre_analysis.py.txt` preserve originals and later type-compatibility edits preserve computed states. Diff inspection confirms changes to datetime/index handling and explicit NumPy/Pandas conversions; no threshold, proxy formula or classification change. This is a resolved provenance check. It must not be reported as an unaccounted code-lock mismatch or inferred tuning. [M/REPRODUCE.md; M/PRE_ANALYSIS_CONTRACT.json; M/provenance/*_pre_analysis.py.txt; M/code/inputs.py; M/code/states.py; M/OUTPUT_MANIFEST.json]

This reference independently checked all 480 state bridge rows: full-axis partitions sum to account net within 7e-13 USD, and long+short+residual equals each row's NAV delta within 2.2e-12 USD. The delivery separately reports exact equality across 1,860 original account-days, quote checks on 2,572 fill portions, independent reproduction of 37 tables and 15 PNGs, and seven new plus 102 inherited tests. These full replay/test claims are historical receipts, not rerun in the current audit. [M/account_tables/ACCOUNT_TOTAL_STATE_BRIDGES.csv; M/provenance/verification.json; M/QA_AND_RECONCILIATION.md]

The prior missing-completion question U15 is now resolved for artifact availability and audited core results. The evidence does not establish live tradability, a previously untouched test window, independent significance across correlated policies, an optimal regime filter, or a unique causal decomposition of development-versus-later failure. Those questions remain unresolved. No new strategy changes are warranted by this documentation pass.

## 10. Evidence audit findings

The following register includes resolved differences, genuine documentary errors, methodological ambiguities and remaining evidence gaps. A flagged ambiguity is not an allegation that the executed implementation was wrong. Details that the available sources cannot establish remain blank in §12.

| ID | Issue | Evidence found | Disposition for the history | Sources |
|---|---|---|---|---|
| A01 | Evidence scope | The source index points beyond the attached archive. | 3,659 entries and 3,582 distinct paths are pointers, not supplied execution records. Do not certify the whole repository from this ZIP. | C_INDEX; C_INV opening |
| A02 | Metadata classification | Some source-status labels disagree with the source role. | A completion handoff is labeled planned/contextual, while diagnostic prompts are labeled documented accounts. Read content and associated receipts. | C_INDEX rows 3292, 3602, 3632; C_CONFLICT |
| A03 | Version and chronology | Document date, compilation date, run date and source availability differ. | Preserve the date of each actual milestone. Present copies and filenames do not prove historical byte-level approval. | R_CONT §8; C_CHRON; source manifest |
| A04 | Original objective | Signed ranking/USA500 and final unsigned magnitude are different research questions. | The original objective was not demonstrated fulfilled merely by the later magnitude result. Formal team reframing remains blank. | P01; P06; P14; P15; H_REC |
| A05 | Architecture counts | Nine named A-arms have reported screens. | A1–A8 and A12 were tested; A9–A11 and N1–N6 must not be counted as completed models. | P11 §3.3; P14 §3; C_INV DEFERRED |
| A06 | Superseded explanation | A7/A12 did not improve common-level error as initially conjectured. | Preserve the rejected hypothesis: later analysis found worse common-level error, with gains concentrated in centered extreme targets. | P11 §5.6; P13 §1.2; P14 §D.3 |
| A07 | Information matching | Additional market/peer channels complicate architecture attribution. | No documented plain eighteen-input comparator isolates the P028 architecture from its extra information. Package comparisons cannot prove architecture causality. | P14 §3; C_DEC controlled alternatives |
| A08 | Missing model outcomes | Failed LP and F21 PW have no valid score. | Leave unavailable results blank. Do not fabricate a four-year PW mean or replace undefined IC with zero. | P14 §§E.1–E.2; C_INV S1-S2 |
| A09 | Minor documentary label | A recent36 summary row says 2025 while the detailed account says annual F21–F24. | Use the detailed annual-fold account and retain the source-label discrepancy. | P14 §I.1 versus §E.3; P13 §1.1; C_INV RECENT36 |
| A10 | Metric identity | Several S2-C MSEs refer to different calibration packages or weighting. | Native S2C-C3 0.0001065481678442692; MATCH-S2C-IO 0.000106488179; pooled diagnostic 0.00011196351637481664. Resolved, not one conflicting measurement. | R_CONT §§6–7; D_WEIGHTED; D_PERIOD |
| A11 | Rank metric identity | The older approximately 0.408 association is not final contemporaneous magnitude IC. | Retain model, population and aggregation. Final reported equal-year IC is approximately 0.331236. | P15; C_INV MAG-D0 and final predictor tables |
| A12 | Scientific versus operational choice | S2-C was a near tie with CLOCK-C3. | The reported 0.1104% raw-MSE edge is not decisive architecture superiority. The personal choice rationale is not recovered. | R_CONT §6; C_INV S2C-CA |
| A13 | GARCH chronology | An earlier untested/blocked status was superseded. | Later strict999 GARCH completion is corroborated by the continuation document; preserve the failed/partial predecessors. | R_CONT §7; C_INV VOL-CONTROLS |
| A14 | Replication verdict | Similar summary metrics did not imply identical preprocessing. | Codex reports material methodological mismatch despite fifteen passing screens. Original Phase 3 records remain absent. | C_INV REPLICATION; C_CONFLICT |
| A15 | Freeze identity | Early three, old five, repaired old five and final repaired five are distinct. | Use full policy IDs and feature treatment. M05 retaining its label does not imply identical paths after repair. | C_INV FINAL3, OLD-FREEZE, PIT-R0-R3, R3-FREEZE; U_R3 |
| A16 | Experiment denominators | 240, 216, 648 and 120 count different things. | 240 potential rows included held cases; 216 original funded accounts and 648 additional sizing accounts are not model fits. The 120 are related interventions on selected parents. | T216; T120; T648; C_INV |
| A17 | Development-profit interpretation | The high intervention profitability predates repair; all 20 selected repaired BASE parents are already profitable. | Original 114/120 and repaired 117/120 are verified. Only 75/120 repaired variants improve net; 41 worsen and four are SAME_RULE. | T120; N_D1-N_D3 |
| A18 | Sizing controls | B is not a non-LSTM sizing baseline; C-controls can retain neural exit information. | Both original B/C use neural sizing. Historical 648-control C comparisons replace sizing while retaining neural ranks in C exits; disclose source-support differences. | TMETH; T648 |
| A19 | Repair semantics | The treatment did not recover unknown true prices or retrain the LSTM. | R2 uses observed extrema under bounded gaps; R3 uses statistical ATR and exit-only neutral momentum. Keep approximation error and genuine-entry requirements. | TREPAIR; U_REPAIR; TRESELECT |
| A20 | Data-veto denominator | The final repaired five do not have the old 2.3% rate. | TCOV directly verifies 71/1,028=6.91%. The separately recovered TOLD funnel verifies 29/1,251=2.32% for CONTINUOUS ENTRY R3 rows of the old five. | TCOV; TOLD; E_OLDFUNNEL; C_INV R3-ATTR |
| A21 | Availability-field semantics | A development coverage column cannot be read as admissibility. | M01_F4-B/SCREEN/2021/short has repaired_atr_valid=137 of137 while 12 attempts first fail ATR. Use first-reason counts and leave the column definition unresolved. | TCOV exact row; trading verification receipt |
| A22 | Rounded exposure | R07 rounded average short exposure is not zero short activity. | TCOV confirms one short opening among eight total. Do not label it long-only. | TCOV; U_R3 |
| A23 | Final financial precision | New final-five saved NAV and episode records are now supplied. | Resolved for saved-ledger arithmetic: all 45 net/CAGR/Sharpe/DD and episode rows reproduce. Raw market inputs and original engine were not independently replayed. | N_P1-N_P6; E_FINAL |
| A24 | Boundary accounting | Carried and fresh quarters are different paths. | Include carried Q1 once in the 15-month result. Do not append fresh-Q1 profit or average Sharpes/DDs into a combined portfolio. | U_R3; C_INV R3-LATER |
| A25 | Formula wording | BN-M02 crosswalk uses a misleading multiplication symbol. | The available registry specifies a half-weight normalized sum, corroborating Codex blend prose. An executed-code defect is not established. | TREG line78; C_INV line743/native crosswalk |
| A26 | Market-state proxy | Delivered code distinguishes mean log return from equal-dollar portfolio return. | Resolved: implemented log1p(mean(expm1(stock log returns))) and all six state labels reproduce. Original code locks and documented type-only changes are traceable. | M/MARKET_STATE_METHODS.md; M/REPRODUCE.md; E_BASESTATE |
| A27 | Diagnostic completion | Completed final-five base diagnostics and both extensions are now supplied. | Artifact availability and core results verified from tables/receipts; historical full replay/test claims remain receipt-based. | N_Q1; B/QA_RECEIPTS.json; M/QA_AND_RECONCILIATION.md |
| A28 | Causal explanations | Attribution and associations do not apportion why later results deteriorated. | Leave causal percentages for selection bias, changed regimes, repair approximation and intervention design blank. | C_DEC; C_CONFLICT; U_REPAIR; U_R3 |
| A29 | Historical availability | Earlier-only arithmetic is conditional on a retrospective archive and assumed receipts. | Bar-end plus two minutes is an assumption. Provider first-publication/revision times, live quotes, locates and actual borrow are absent. | P15; R_FT16; U_REPAIR; U_R3; C_CONFLICT |
| A30 | Inference after reuse | Freeze-before-replay does not mean the later period had never been seen. | Both development and later periods were inspected in prior research. Use the exploratory retrospective description. | C_CONFLICT; D_FORECAST chronology; U_R3 |
| A31 | Financial versus scientific QA | Accounting can reconcile a technically wrong experiment. | The initial 80-book result required a calendar correction despite financial reconciliation. A tiny later bridge residual is not scientific validation. | C_INV SCREEN80; C_CONFLICT; U_R3 |
| A32 | Bibliographic status | The inherited bibliography is not wholly publisher-verified. | Core identity checks and a targeted newer-paper check found no confirmed fabricated reference among those checked. Preserve partial/unverified metadata; publication identity does not prove HF20 implementation. | C_LIT; literature verification note; §14.2 |


### 10.1. Additional checks enabled by the final archive

| ID | Issue | Checked disposition | Evidence |
|---|---|---|---|
| A33 | Freeze and specification availability | Separately supplied files equal archived copies byte-for-byte; eight available named bindings and the store-manifest digest match. Complete 120-book NAV and native kernel bytes remain absent. | N_F1-N_F5; E_FINAL |
| A34 | Different QA population sizes | The original 1,860 later account-days and 6,885 full diagnostic account-days cover different designs. Their $1.02E-21 and $2.4E-21 reported residuals are compatible. | N_Q1-N_Q2; E_FINAL |
| A35 | Closed versus marked P&L | 842 closed episodes sum to -$6,087.75; open marks add $2,550.54. Closed win statistics cannot replace marked account results. | N_M01; N_M05 |
| A36 | Forecast controls versus funded sizing controls | Model error skill on matched forecasts and net P&L under q alternatives use different objects, populations and denominators. Preserve both. | N_M18-N_M19; B/ACCOUNT_PERIOD_SCORECARD.csv |
| A37 | State code version | Original modules preserved under provenance match pre-analysis locks; final modules match release hashes, with documented type/index compatibility edits. | M/REPRODUCE.md; M/PRE_ANALYSIS_CONTRACT.json |
| A38 | Static QA status | Local diagnostic modules pass their archived checks; broader repository static checks retain external errors. Financial PASS is not a clean-repository claim. | N_STATUS; B/STATIC_EXTERNAL_RECHECK.json |
| A39 | State support | 859/960 displayed cells lack support in at least one view; four reversal-like and three continuation-like days do not establish a stable reversal effect. | M/account_tables/LOW_SUPPORT_AND_UNOBSERVABLE_CELLS.csv |
| A40 | Diagnostic checks are not newly executed trials | Recomputed summaries, integrity checks and rendered figures introduce no new funded accounts or model fits. Historical counts retain their original meaning. | E_FINAL; E_MECHANISMS; E_BASESTATE |

## 11. Reconstructed logical conclusions

### 11.1 What the research established at each level

**Information and engineering.** The project developed explicit clocks, label maturity, field-level feature rules, source holds and physical accounting. It learned that a model can be available while the trading signal is not: missing daily extrema can propagate through a multiweek feature and a cross-sectional quorum. The exact missing-minute mechanism is documented by Codex; the new final-five rejection arithmetic is directly checkable in TCOV. These are concrete findings about the recorded system, subject to the distinction between archived data and authenticated historical provider arrivals. [R_FT16; P09; C_INV PIT-R0-R3; TCOV.]

**Signed forecasting.** Controlled targets, optimization and nine architecture packages did not establish a robust ranking improvement. This supports retaining negative results and avoiding an architecture-success claim. It does not prove that all short-horizon direction is unforecastable or identify whether sample selection, missingness, nonstationarity, features or architecture was chiefly responsible. [P11–P14; C_DEC controlled alternatives.]

**Magnitude forecasting.** S9-MAG provided evidence that the size task was worth pursuing. Subsequent calibration and schedule work made the estimand and evaluation more precise. Final S2-C retained benchmark-relative magnitude evidence, while its marginal gain over CLOCK-C3 was small. Calibration, input information and recurrent architecture were not separately identified as causes of the whole package advantage. [P15–P16; R_CONT §§3–7; D_WEIGHTED; D_BENCH.]

**Trading.** The trading tests measured whether independent direction, forecast-driven size, stop rules and modeled execution produced net profit. The results were often negative even when a sizing comparison reduced loss. Stronger classical controls narrowed favorable interpretations. The final accounts had mixed later net results and negative short-side contributions in every final policy. The final magnitude score alone does not explain the economics of those trades. [T648; C_INV R3-LATER/R3-SIZING; D_FORECAST; U_R3.]

### 11.2 Why the development intervention hit rate is not the later success rate

The directly checked original result is 114 profitable interventions out of 120; the checked repaired result is 117 out of 120. All 20 repaired BASE parents were already profitable. Only 75 repaired variants improve net against their parent, while 41 worsen and four L1 accounts make no effective rule change. Each study starts from selected parents and tests related changes on common market histories. A positive final NAV is also a weaker condition than beating the matching BASE, passing every promotion gate, or succeeding later. Therefore neither 95.0% nor 97.5% measures the chance that an independently chosen strategy will work. [T120; N_D1-N_D3; N_SAME.]

Selection dependence is a demonstrated feature of the research design. The size of any selection-induced optimism is not measured by these counts. Research on model-selection bias and data snooping provides a reason to qualify inference after repeated search; it does not supply the causal percentage of this project's later loss. [Cawley and Talbot, 2010, https://www.jmlr.org/papers/v11/cawley10a.html; White, 2000, https://doi.org/10.1111/1468-0262.00152.]

### 11.3 How far the existing failure explanations go

| Proposed explanation | What the record supports | What remains unestablished |
|---|---|---|
| Missing strategy inputs suppressed trades | Old strict features could invalidate channels/ATR and ranking. Final repaired five still had 71 data-source first vetoes in 1,028 attempts. | Profit that would have been earned from rejected opportunities; the same counterfactual inventory and capital path cannot simply be assumed. |
| Shorts hurt results | Every final short-side net contribution is negative in the checked attribution. | The outcome of a newly funded long-only strategy. Removing shorts changes cash, collateral and later feasible decisions. |
| Costs matter | Final recorded drag is material relative to small net outcomes; earlier studies documented high-turnover losses. | A general claim that costs alone caused failure or that the same fills would exist under a costless policy. |
| Forecast and holding horizons differ | The model targets 240 scheduled minutes; older diagnostics explicitly report much longer realized holds. | That a new holding rule would improve the final policies; no such optimization was performed in this audit. |
| Market conditions changed | Checked later state partitions locate outcomes, with many sparse cells. | An identified causal regime effect, stable state-conditional edge, or justified future switching rule. |
| Many trials encouraged overfitting | Numerous related models, screens and interventions reused data; both periods had prior inspection. | A numerical attribution of losses to overfitting or a selection-corrected final p-value. |
| Approximate repair changed stop behavior | R2/R3 altered feature availability and eligible updates with measured approximation errors on supported comparisons. | The true missing extrema, or a unique decomposition of P&L into the separate repairs. |

[Sources: U_REPAIR; U_R3; TCOV; D_FORECAST; C_INV PIT-R0-R3/R3-ATTR/R3-STATE; C_CONFLICT.]

### 11.4 What can be claimed for the course and interviews

A defensible account is that the project **tested a broad set of recurrent-model and trading hypotheses, discovered a more promising unsigned forecasting target, improved and audited its calibration and timing, built and checked funded account mechanics, compared neural sizing with strong controls, diagnosed availability-induced inactivity, and retained negative later economic results instead of presenting development performance as a proven edge**. [P11–P16; R_CONT; R_CV; T216; T120; T648; TCOV; C_INV.]

The final repaired five are the course submission algorithms because the user explicitly chose to freeze them and make subsequent work diagnostic. That is a documented project decision, not a statement that they became profitable or statistically superior. The collaborator's use of the methodology with different data is a separate transfer exercise; matching names and formulas would not make different-data outcomes an exact reproduction of this project's numbers. [U_DIAG; visible collaborator-transfer instructions.]

This reference now contains the report-level distinction between intention, executed exploratory evidence, corrections, final freezes and unresolved explanations. The final records support a course and interview account of disciplined empirical research, including negative findings. They do not support presenting the five policies as validated profitable products or the magnitude model as a directional alpha predictor.

### 11.5. What the final diagnosis explains, and where it stops

The strongest explanation available is an accounting and conditional-outcome explanation. Selected development parents were already profitable; the high variant hit rate largely answers whether their modifications remained above initial funding. Every final short side was negative in development, and later short losses became more severe relative to the shorter window. Four later long sides earned money, but shorts offset much of it; M05 also lost its development long-side profitability. Magnitude forecasting remained useful on its own target, yet alternative sizing did not produce a consistent neural advantage. [N_D1-N_D3; N_P5; N_M18-N_M19; B/ACCOUNT_PERIOD_SCORECARD.csv.]

Costs further reduced results, but cannot by themselves explain later short weakness: each short side was already negative before recorded costs. Stop studies show both subsequent recovery and adverse continuation after exit, with overlapping labels. State studies show different long-side patterns and broad short losses, with substantial support limitations. These facts narrow the story. They do not identify a unique counterfactual or quantify how much of the later failure was caused by selection bias, a changed regime, signal construction, repair approximation or stop design. [N_M01; N_M04; N_M13-N_M15; M/account_tables/LONG_SHORT_BY_STATE_COMPARISON.csv.]

The defensible final conclusion is that the project produced an auditable forecasting-and-trading research pipeline and a qualified unsigned forecasting result, while the frozen trading implementation did not demonstrate a robust later economic edge. That conclusion preserves the project's work and its negative evidence without treating an unmeasured explanation as fact.

## 12. Resolved gaps and remaining blanks

The newly supplied files resolve several previously missing items. The remaining-unknown answer column below is intentionally empty: a blank is not zero. Stable U-identifiers preserve continuity with the earlier audit.

| Prior item | New evidence and disposition |
|---|---|
| U10 - final freeze | Archived timestamp and identities supplied. Eight of nine named bindings plus the store-manifest hash match; the absent complete 120-book NAV, original code and raw store still prevent full executable verification. |
| U11 - final-five metrics | Resolved for saved-ledger/table arithmetic: all 45 scorecards and 90 side-statistic rows reproduce from supplied daily NAV and episode records. A raw-input replay was not performed. |
| U14 - proxy implementation | Resolved: the equal-dollar return formula, preceding-close timing and all six state classifications reproduce; preserved code versions explain hash differences. |
| U15 - final diagnostics | Resolved for availability and checked core results: completed main diagnostics and both extensions are present, with methods, receipts and underlying saved tables. |

[N_F1-N_F5; N_P1-N_P6; E_FINAL; E_BASESTATE.]

### 12.1. Remaining unanswered questions

| ID | Question or missing field | Recovered/verified answer | Evidence needed or reason unresolved | Type |
|---|---|---|---|---|
| U01 | Formal team decision retiring or reframing the original signed/USA500 course hypothesis |  | Dated joint decision or original chat excerpt. The history documents the change in work, not a formal resolution. | Course framing |
| U02 | Specific personal or team rationale for choosing S2-C C-A over near-tied CLOCK-C3 |  | Original decision message or freeze rationale. Latest eligible F24 is an operational vintage rule, not a complete model-choice explanation. | Motivation |
| U03 | Whether N1–N6 were permanently abandoned rather than deferred |  | Dated decision. No completed N-family experiment was located. | Research disposition |
| U04 | Complete individual-start ledger across the entire adaptive program |  | Original training registry including failed/aborted starts, retry identities and superseded runs. The 58 families are not this ledger. | Trial accounting |
| U05 | Valid F21 pairwise-LSTM score |  | A valid completed original result, if one exists. The available account says failed; it must not be invented. | Unavailable result |
| U06 | Direct validation of the collaborator Track B pilot |  | Original partner-branch Git objects and result files named in C_INDEX. | Separate branch |
| U07 | Fresh hash verification of the final F24 checkpoint |  | Checkpoint bytes and binding manifest. The digest is corroborated by receipts only. | Reproducibility |
| U08 | Final scientific metrics recomputed from forecast rows |  | Original forecast/label/eligibility/weight records and metric implementation. This audit checked saved summaries only. | Reproducibility |
| U09 | Direct verification of the final replica mismatch adjudication |  | PHASE3_FINAL_REVIEW.md, compared preprocessing recipes, metric-difference table and issue register. | Replication |
| U12 | Complete runnable final-five specification confirmed against executed kernels |  | The freeze and specification are now supplied; complete original native and physical-engine source bytes and their verification remain necessary. Exact reproduction is not established by summaries or absent-file hashes. | Implementation |
| U13 | Meaning of repaired_atr_valid versus cold-start/first-rejection fields |  | Coverage-generation code or dictionary explaining the M01 development row with 137/137 validity and 12 ATR first vetoes. | Coverage semantics |
| U16 | Causal share of later deterioration attributable to selection bias |  | Not identified by the available comparisons. A claim that this share equals a particular percentage is unsupported. | Unidentified cause |
| U17 | Causal share attributable to market conditions or intervention design |  | Not identified by retrospective regime and attribution summaries. | Unidentified cause |
| U18 | Incremental contribution of recurrence isolated from information and calibration |  | A matching ablation that identifies this contribution; the supplied package comparisons do not. | Unidentified model contribution |
| U19 | Causal allocation of replica forecast drift among preprocessing differences |  | Not identified by the reported aggregate phase comparison. | Unidentified cause |
| U20 | Provider first-publication and revision timestamps for each historical input |  | Provider arrival and revision evidence. Historical bars and an assumed delay do not recover it. | Unavailable market evidence |
| U21 | Actual executable live equity or options results |  | Actual orders/fills, contemporaneous quotes, short locates and financing records. None supplied. | Unavailable live evidence |
| U22 | Selection-aware significance for the full final search |  | Completed procedure accounting for the searched models, strategies and interventions. The original null protocol is a design goal. | Inference |
| U23 | A genuinely untouched prospective full-pipeline result |  | A dated reserved-period record and subsequent result. Reusing an inspected period does not supply one. | Inference |


### 12.2. Remaining practical evidence limits

The most useful missing materials for any future reproducibility check are the original final F24 checkpoint and training/calibration files, original executable native/physical kernels, full raw input provenance, the complete 120-book daily NAV binding, and the independent-rebuild Phase 3 adjudication. Provider first-publication and revision evidence, an untouched prospective result, and causal allocations of later failure cannot be manufactured from the current archive. Their answers remain blank. No additional work on these items was launched for this reference.

## 13. Complete family register

This register preserves all **58 reconstruction families**. Its status column is Codex's family-level description. The audit narrative and findings specify which claims have additional documentary or tabular support; final-five diagnostics are now directly available and checked in §§6-9. A family can include proposals, failed starts, synthetic work, successive corrections and multiple completed accounts. The table is deliberately not a total count of experiments, model fits or independent trials. [C_INV; C_INDEX.]

| Family key | Research date in 2026, as recorded | Question or activity | Codex family status |
|---|---|---|---|
| DESIGN | Oct 6–10 | Shared course question and Track A architecture roadmap | proposal |
| CELL-MENU | early design, revised Oct 24–27 | Recurrent literature, information access and custom-cell proposals | proposal |
| DATA-01 | Oct 10 | Course alignment, SIP pilot and acquisition | source audit |
| P0-P1 | Oct 10–11 | Source authority, freshness, formation and action evidence | source audit |
| P2-CLOCK | Oct 10–11 | Clock, target, maturity and execution-price proxy | engineering |
| P2-MARKET | Oct 11 | SPY source amendment and market-data feasibility | source audit |
| P2-FT0 | Oct 11 | Sixteen-channel stock inputs and source remediation | engineering with holds |
| P3-P4 | Oct 11–14 | Baseline and neural engines, peer, regime and lag fixtures | synthetic only |
| UNIVERSE | Oct 12–14 | Universe retention, candle gaps and the conditional core five | source audit |
| TRACK-B | by Oct 12 | Collaborator five-tech-stock market-context pilots | exploratory, separate branch |
| TA005-009 | Oct 14–15 | Real five-stock baseline, market and peer comparisons | executed exploratory |
| TA010-012 | Oct 15–16 | Controlled loss, transform, optimizer and feature-scaling checks | executed exploratory |
| HF-HOURLY | Oct 16–22 | Short native HF hourly panel and two-seed replication | executed exploratory |
| HF1M-SOURCE | Oct 22 | Long minute history, conflicting observations and adjustment gates | source audit with qualified release |
| P021 | Oct 22–23 | Long-history two-seed signed controls and tail attribution | executed plus diagnostics |
| P022-023 | Oct 23 | Huber, weighting, rank, event, quantile and sign/magnitude alternatives | executed exploratory |
| P024-025 | Oct 23 | Capacity/optimization search and second seed | executed exploratory |
| P026 | Oct 23 | Temporal attention, multiscale and GRU | executed exploratory |
| P027 | Oct 23–24 | Cross-stock summaries, mixer and attention | executed exploratory |
| P028 | Oct 24–25 | Endogenous market-state modulation and its audit | executed exploratory |
| S1-S2 | Oct 25–26 | Four annual folds of signed ranking | partial, executed exploratory |
| RECENT36 | Oct 25 | Monthly stability and finite-memory ridge | executed exploratory |
| S3-HORIZON | Oct 26 | One/two/four-hour horizons and aligned historical M2 | executed exploratory |
| S4-CLOCK | Oct 26 | Seven origins and overnight-inclusive endpoint geometry | executed exploratory |
| S5-S9 | Oct 26–27 | Clock metadata and three different forecast targets | executed exploratory |
| DEFERRED | Oct design and later menus | Untested architecture and trading branches | proposal or deferred |
| MAG-D0 | Oct 27 | Diagnosing underprediction after inverse transformation | saved forecast diagnostic |
| MAG-C1 | Oct 27–28 | Independent calibration split, global corrections and O1 raw mean | executed exploratory |
| MAG-C3 | Oct 28 | Intraday/overnight residual smearing and specialist routing | executed exploratory |
| CLOCK-C3 | Oct 28 | Explicit schedule and missing component/gap support | executed plus blocked original designs |
| S2C-CA | Oct 28; F24 later deployed in simulation | Frozen magnitude predictor, masked training-only supervision | frozen original, exploratory comparison |
| S2D-GAP | Oct 28 | Separate masked overnight-gap magnitude task | executed exploratory |
| MINUTE-B-C | Oct 28 | Minute summaries and price-only amendment | executed and partial |
| MAG-RANK | Oct 29 | Direct magnitude ranking and hybrid losses | executed exploratory |
| VOL-CONTROLS | Oct 29 | Rolling, EWMA, HAR and strict GARCH benchmarks | executed with prior blocked attempts |
| T0-T2 | Oct 29 | Raw-return ranking versus ex-ante risk-normalized targets | executed with initial partial |
| REPLICATION | Nov 2–3 | Clean-room extraction, independent modeling and adjudication | completed; material methodological mismatch |
| TRADE-ENGINE | Nov 8–10 | Original signal, physical accounts, sources and next-valid execution | engineering holds then executed exploratory |
| RAPID-V1 | Nov 10 | Eighteen independent directional signals | executed exploratory |
| RAPID-V2V3 | Nov 10 | Holding periods, dynamic exits and risk budgets | executed exploratory |
| EXIT-AUDIT | Nov 10 | R01 deep dive, all-18 exit audit and targeted variants | saved diagnostics and executed comparisons |
| FINAL3 | Nov 10–11 | First five-candidate slate, three selected directional policies and risk attribution | earlier freeze and saved diagnostics |
| OPTIONS | Nov 11 | Track 3 free observed and model-priced options pilot | partial observed; completed scenario study |
| HIGH-EXPOSURE | Nov 11 | Two high-exposure books, source veto diagnosis and 60% redesign | executed and diagnosed |
| SCREEN80 | Nov 11–12 | Twenty 60%-focused rules, calendar correction and incremental sizing | executed; corrected r2 |
| LIT-T1-T6 | Nov 12 | Magnitude-conditioned trading mechanisms from literature | executed with T6 data hold |
| HYBRID216 | Nov 12–13 | Forty-ID hybrid roster, amended source registry and B/C exit screen | initial hold then executed exploratory |
| SIZING648 | Nov 13 | Equal, rolling and EWMA controls on the original hybrid screen | executed exploratory |
| OLD-FREEZE | Nov 19 | Original bounded shortlist, integrity stop and five-policy freeze | earlier frozen results |
| OLD-LATER | Nov 19 | Evaluation of the original five and transferred F24 forecasts | executed retrospective |
| OLD-DIAG | Nov 19 | Forecast accuracy versus original policy outcomes | saved diagnostics |
| PIT-R0-R3 | Nov 25 | Source-gap forensics and first funded repair replay | executed on original five |
| R3-SCREEN | Nov 25 | Repaired development screen and mechanical shortlist | executed exploratory development |
| R3-FREEZE | Nov 25 | Bounded interventions and final five | final frozen policies |
| R3-LATER | Nov 25 | Funded evaluation of the repaired five | frozen-policy retrospective replay |
| R3-ATTR | Nov 25 | Final-five accounting, trade paths and failure mechanisms | completed retrospective diagnostics |
| R3-SIZING | Nov 25 | Repaired five versus classical sizing in the later period | completed retrospective controlled replays |
| R3-STATE | Nov 25 | Market-state dependence, long versus short | completed retrospective attribution |

## 14. Source register and literature

### 14.1 Internal sources

The file links below resolve within the accompanying evidence bundle. The main Markdown remains readable by itself because every source's exact filename and role are retained. `evidence/SOURCE_MANIFEST.csv` retains the first audit's sources; `evidence/MASTER_SOURCE_MANIFEST.csv` inventories the current source files, byte counts and SHA-256 digests. Hashing a supplied document identifies the bytes reviewed; it does not authenticate the historical events it describes.

#### Course-project sources

| Key | File | Role and limitation |
|---|---|---|
| P01 | [01-LST_Proposal.pdf](sources/course_project/01-LST_Proposal.pdf) | Supplied course-project document; status depends on its dated section. |
| P02 | [02-Modern_Quant_DL_Papers_2023_2026.md](sources/course_project/02-Modern_Quant_DL_Papers_2023_2026.md) | Supplied course-project document; status depends on its dated section. |
| P03 | [03-Consolidated_Architecture_Design_Menu.md](sources/course_project/03-Consolidated_Architecture_Design_Menu.md) | Supplied course-project document; status depends on its dated section. |
| P04 | [04-Recurrent_Architecture_Research.md](sources/course_project/04-Recurrent_Architecture_Research.md) | Supplied course-project document; status depends on its dated section. |
| P05 | [05-State_Dependent_Signed_Recurrent_Interactions.md](sources/course_project/05-State_Dependent_Signed_Recurrent_Interactions.md) | Supplied course-project document; status depends on its dated section. |
| P06 | [06-Shared_Project_Specification.md](sources/course_project/06-Shared_Project_Specification.md) | Supplied course-project document; status depends on its dated section. |
| P07 | [07-Track_A_Architecture_Experiment_Roadmap_First_Pass_FROZEN_v1.0.md](sources/course_project/07-Track_A_Architecture_Experiment_Roadmap_First_Pass_FROZEN_v1.0.md) | Supplied course-project document; status depends on its dated section. |
| P08 | [08-Track_A_Codex_Incremental_Implementation_and_Human_Review_Plan_v1_2026-10-10.md](sources/course_project/08-Track_A_Codex_Incremental_Implementation_and_Human_Review_Plan_v1_2026-10-10.md) | Supplied course-project document; status depends on its dated section. |
| P09 | [09-Track_A_Consolidated_Implementation_Design_Record_v1.2_2026-10-10.md](sources/course_project/09-Track_A_Consolidated_Implementation_Design_Record_v1.2_2026-10-10.md) | Supplied course-project document; status depends on its dated section. |
| P10 | [10-Track_A_Stage_Gated_Audit_and_Failure_Traceability_Plan_v1.1_2026-10-10.md](sources/course_project/10-Track_A_Stage_Gated_Audit_and_Failure_Traceability_Plan_v1.1_2026-10-10.md) | Supplied course-project document; status depends on its dated section. |
| P11 | [11-HF20_LSTM_Comprehensive_Review_and_Expansion_Plan_2026-10-24.md](sources/course_project/11-HF20_LSTM_Comprehensive_Review_and_Expansion_Plan_2026-10-24.md) | Supplied course-project document; status depends on its dated section. |
| P12 | [12-HF20_Focused_Second_Pass_Ranking_Inputs_Minute_Data_and_Horizons_2026-10-24.md](sources/course_project/12-HF20_Focused_Second_Pass_Ranking_Inputs_Minute_Data_and_Horizons_2026-10-24.md) | Supplied course-project document; status depends on its dated section. |
| P13 | [13-HF20_LSTM_Architecture_Literature_Review_and_Research_Proposals_2026-10-26.md](sources/course_project/13-HF20_LSTM_Architecture_Literature_Review_and_Research_Proposals_2026-10-26.md) | Supplied course-project document; status depends on its dated section. |
| P14 | [14-HF20_Complete_Experiment_Consolidation_and_Novel_Architecture_Handoff_v3_2026-10-27.md](sources/course_project/14-HF20_Complete_Experiment_Consolidation_and_Novel_Architecture_Handoff_v3_2026-10-27.md) | Supplied course-project document; status depends on its dated section. |
| P15 | [15-HF20_S9_MAG_Methodological_Replication_and_Options_Research_Handoff_v2_2026-10-27.md](sources/course_project/15-HF20_S9_MAG_Methodological_Replication_and_Options_Research_Handoff_v2_2026-10-27.md) | Supplied course-project document; status depends on its dated section. |
| P16 | [16-HF20_S9_MAG_Stage1_Calibration_and_Prediction_Objectives_Research_Menu_v0.1_2026-10-27.md](sources/course_project/16-HF20_S9_MAG_Stage1_Calibration_and_Prediction_Objectives_Research_Menu_v0.1_2026-10-27.md) | Supplied course-project document; status depends on its dated section. |

#### Codex reconstruction

| Key | File | Role and limitation |
|---|---|---|
| C_INV | [MASTER_EXPERIMENT_INVENTORY.md](sources/codex_reconstruction/MASTER_EXPERIMENT_INVENTORY.md) | Codex reconstruction; original repository links are not automatically available. |
| C_CHRON | [RESEARCH_CHRONOLOGY.md](sources/codex_reconstruction/RESEARCH_CHRONOLOGY.md) | Codex reconstruction; original repository links are not automatically available. |
| C_DEC | [RESEARCH_DECISIONS_AND_CONCLUSIONS.md](sources/codex_reconstruction/RESEARCH_DECISIONS_AND_CONCLUSIONS.md) | Codex reconstruction; original repository links are not automatically available. |
| C_CONFLICT | [MISSING_EVIDENCE_AND_CONFLICTS.md](sources/codex_reconstruction/MISSING_EVIDENCE_AND_CONFLICTS.md) | Codex reconstruction; original repository links are not automatically available. |
| C_INDEX | [EXPERIMENT_SOURCE_INDEX.csv](sources/codex_reconstruction/EXPERIMENT_SOURCE_INDEX.csv) | Codex reconstruction; original repository links are not automatically available. |
| C_LIT | [LITERATURE_AND_CITATIONS.md](sources/codex_reconstruction/LITERATURE_AND_CITATIONS.md) | Codex reconstruction; original repository links are not automatically available. |
| C_HANDOFF | [HANDOFF_FOR_CHATGPT.md](sources/codex_reconstruction/HANDOFF_FOR_CHATGPT.md) | Codex reconstruction; original repository links are not automatically available. |

#### Recovered methods, scorecards and coverage

| Key | File | Role and limitation |
|---|---|---|
| R_CONT | [HF20_Research_Continuation_Context_Through_2026-11-12.md](sources/R_CONT_HF20_Research_Continuation_Context_Through_2026-11-12.md) | Continuation synthesis; preserves multiple dated stages. |
| R_CV | [HF20_LSTM_Trading_CV_Accomplishments_and_Baseline_Handoff_2026-11-13.md](sources/R_CV_HF20_LSTM_Trading_CV_Accomplishments_and_Baseline_Handoff_2026-11-13.md) | Research and baseline handoff. |
| R_FT16 | [HF20_FT16_Complete_Feature_Specification.md](sources/R_FT16_HF20_FT16_Complete_Feature_Specification.md) | Feature contract, source fallbacks and fitting conventions. |
| R_PROXY | [Track_A_Codex_P2.2A_REVISED_Hourly_Close_Proxy_Labels_and_Causal_Eligibility_2026-10-11.md](sources/R_PROXY_Track_A_Codex_P2.2A_REVISED_Hourly_Close_Proxy_Labels_and_Causal_Eligibility_2026-10-11.md) | Historical proxy-label amendment prompt; intent and explicit holds. |
| T216 | [Pasted text(20261113-051417).txt](sources/T216_Pasted_text_20261113-051417_.txt) | Original 240-row scorecard; 216 completed accounts and 24 held rows. |
| T120 | [Pasted text (2)(7).txt](sources/T120_Pasted_text_2_7_.txt) | Original 120-variant scorecard; 127199-byte source selected among duplicate names. |
| TOLD | [Pasted text(20261125-153508).txt](sources/TOLD_Pasted_text_20261125-153508_.txt) | Old-five FIRST_REJECT_FUNNEL CSV; filter treatment/design/kind/year explicitly. |
| TCOV | [Pasted text(20261125-172243).txt](sources/TCOV_Pasted_text_20261125-172243_.txt) | Repaired coverage CSV; 2718 rows and 51 columns, multiple designs. |
| T648 | [Pasted text(20261113-135807).txt](sources/T648_Pasted_text_20261113-135807_.txt) | Original classical sizing summary; qualifications on support and exit information. |
| TREG | [HF20_Hybrid_40_Signal_Source_Registry_v0.2_2026-11-12.md](sources/TREG_HF20_Hybrid_40_Signal_Source_Registry_v0.2_2026-11-12.md) | Native rule registry; specification is not proof of execution. |
| TMETH | [HF20_Hybrid_Trading_Methodology_and_Frozen_Parameters_v0.2_2026-11-12.md](sources/TMETH_HF20_Hybrid_Trading_Methodology_and_Frozen_Parameters_v0.2_2026-11-12.md) | Trading methodology and intended frozen parameters. |
| TSCREEN | [HF20_Hybrid_240_Account_Rapid_Screen_Codex_Prompt_v1.0_2026-11-12.md](sources/TSCREEN_HF20_Hybrid_240_Account_Rapid_Screen_Codex_Prompt_v1.0_2026-11-12.md) | Initial proposed 240-book screen. |
| TBASE | [HF20_Hybrid_36_Algorithms_Three_Sizing_Baselines_BC_Codex_Prompt_v1.0_2026-11-13.md](sources/TBASE_HF20_Hybrid_36_Algorithms_Three_Sizing_Baselines_BC_Codex_Prompt_v1.0_2026-11-13.md) | Original 648-sizing-control design. |
| TOPT | [HF20_Final_Phase_Prompt1_Comprehensive_Bounded_LongShort_Optimization_v1.1_2026-11-19.md](sources/TOPT_HF20_Final_Phase_Prompt1_Comprehensive_Bounded_LongShort_Optimization_v1.1_2026-11-19.md) | Original bounded optimization prompt; recovered preserved version. |
| TRECOVER | [HF20_Final_Phase_Prompt1_Quick_Recovery_Bounded_Optimization_v1.2_2026-11-19.md](sources/TRECOVER_HF20_Final_Phase_Prompt1_Quick_Recovery_Bounded_Optimization_v1.2_2026-11-19.md) | Recovery scope and bounded optimization prompt. |
| TOLDTEST | [HF20_Final_Phase_Prompt2_Frozen_Five_2025_2026_Independent_Evaluation_v1.0_2026-11-19.md](sources/TOLDTEST_HF20_Final_Phase_Prompt2_Frozen_Five_2025_2026_Independent_Evaluation_v1.0_2026-11-19.md) | Original five later evaluation design. |
| TREPAIR | [HF20_Point_in_Time_Feature_Repair_2021_2026_and_First_Funded_Replay_Codex_Prompt_v2.0_2026-11-25.md](sources/TREPAIR_HF20_Point_in_Time_Feature_Repair_2021_2026_and_First_Funded_Replay_Codex_Prompt_v2.0_2026-11-25.md) | Repair design and first funded old-five replay scope. |
| TRESELECT | [HF20_Repaired_Data_36_to_10_to_120_to_Five_Freeze_and_2025_2026_Codex_Master_Prompt_v1.0_2026-11-25.md](sources/TRESELECT_HF20_Repaired_Data_36_to_10_to_120_to_Five_Freeze_and_2025_2026_Codex_Master_Prompt_v1.0_2026-11-25.md) | Repaired-data reselection and freeze design. |
| TDIAG | [HF20_R3_Frozen_Five_Final_Course_Diagnostics_Master_Codex_Prompt_v1.0_2026-11-25.md](sources/TDIAG_HF20_R3_Frozen_Five_Final_Course_Diagnostics_Master_Codex_Prompt_v1.0_2026-11-25.md) | Final diagnostics requested scope; not itself a completion receipt. |
| TSIZING | [HF20_R3_Frozen_Five_2025_2026_LSTM_vs_Sizing_Baselines_Diagnostics_Codex_Addendum_v1.0_2026-11-25.md](sources/TSIZING_HF20_R3_Frozen_Five_2025_2026_LSTM_vs_Sizing_Baselines_Diagnostics_Codex_Addendum_v1.0_2026-11-25.md) | Final later sizing-controls requested scope. |
| TSTATE | [HF20_R3_Frozen_Five_Market_State_2025_2026_Diagnostics_Codex_Addendum_v1.0_2026-11-25.md](sources/TSTATE_HF20_R3_Frozen_Five_Market_State_2025_2026_Diagnostics_Codex_Addendum_v1.0_2026-11-25.md) | Final later state diagnostics requested scope; original proxy wording ambiguity resolved by delivered implementation. |

#### Completed old-five diagnostic evidence

| Key | File | Role and limitation |
|---|---|---|
| D_FORECAST | [LSTM_FORECAST_EVALUATION.md](sources/old_diagnostics/LSTM_FORECAST_EVALUATION.md) | Saved output from completed OLD-five diagnostics, not the new final-five account ledger. |
| D_WEIGHTED | [ORIGINAL_WEIGHTED_LOSS.csv](sources/old_diagnostics/tables/ORIGINAL_WEIGHTED_LOSS.csv) | Saved output from completed OLD-five diagnostics, not the new final-five account ledger. |
| D_PERIOD | [LSTM_FORECAST_METRICS_BY_PERIOD.csv](sources/old_diagnostics/tables/LSTM_FORECAST_METRICS_BY_PERIOD.csv) | Saved output from completed OLD-five diagnostics, not the new final-five account ledger. |
| D_BENCH | [LSTM_MATCHED_MAGNITUDE_BASELINES.csv](sources/old_diagnostics/tables/LSTM_MATCHED_MAGNITUDE_BASELINES.csv) | Saved output from completed OLD-five diagnostics, not the new final-five account ledger. |
| D_QA | [forecast_qa.json](sources/old_diagnostics/data/forecast_qa.json) | Saved output from completed OLD-five diagnostics, not the new final-five account ledger. |
| D_DICT | [METRIC_DICTIONARY.md](sources/old_diagnostics/METRIC_DICTIONARY.md) | Saved output from completed OLD-five diagnostics, not the new final-five account ledger. |
| D_COVER | [SOURCE_COVERAGE_AND_CENSORING.md](sources/old_diagnostics/SOURCE_COVERAGE_AND_CENSORING.md) | Saved output from completed OLD-five diagnostics, not the new final-five account ledger. |
| D_FINDINGS | [EXECUTIVE_FINDINGS.md](sources/old_diagnostics/EXECUTIVE_FINDINGS.md) | Saved output from completed OLD-five diagnostics, not the new final-five account ledger. |
| D_FAILURE | [FAILURE_DIAGNOSTIC_MATRIX.md](sources/old_diagnostics/FAILURE_DIAGNOSTIC_MATRIX.md) | Saved output from completed OLD-five diagnostics, not the new final-five account ledger. |
| D_OLD_ACCOUNTS | [PERIOD_SCORECARD.csv](sources/old_diagnostics/tables/PERIOD_SCORECARD.csv) | Saved output from completed OLD-five diagnostics, not the new final-five account ledger. |
| D_README | [README_START_HERE.md](sources/old_diagnostics/README_START_HERE.md) | Saved output from completed OLD-five diagnostics, not the new final-five account ledger. |

#### Audit checks and retrieved history

| Key | File | Role and limitation |
|---|---|---|
| H_REC | [history_retrieval_summary.md](evidence/HISTORY_RETRIEVAL_SUMMARY.md) | Retrieval-generated history summary; not a complete original chat transcript. |
| E_MODEL | [model_verification_receipt.json](evidence/MODEL_TABLE_CHECKS.json) | This audit: arithmetic consistency checks of saved tables. |
| E_TRADING | [trading_counts_verified.json](evidence/TRADING_TABLE_CHECKS.json) | This audit: original scorecard and new coverage arithmetic. |
| E_OLDFUNNEL | [old_funnel_verification.json](evidence/OLD_FIVE_FUNNEL_CHECKS.json) | This audit: direct check of old-five R0/R2/R3 entry first-rejection funnels. |
| E_LIT | [literature_spotcheck.md](evidence/LITERATURE_SPOTCHECK.md) | This audit: targeted primary-source bibliographic identity checks with limitations. |

#### Visible conversation sources

| Key | Locator | Role |
|---|---|---|
| U_REPAIR | User-pasted “Funded results and limitations” | Reported old-five repair outcomes and limitations |
| U_R3 | User-pasted “HF20 repaired-feature reselection” / “HF20 R3 funded reselection” | Rounded new-final-five results and conventions |
| U_DEV | User-pasted “Development results” | Repaired native ranking and screen/variant counts |
| U_DIAG | User's explicit course freeze and subsequent diagnostics-only instructions | Direct evidence of user decisions and scope |

See [the conversation source note](evidence/VISIBLE_CONVERSATION_SOURCE_NOTE.md). The note identifies the material without inventing original message IDs, dates or a complete transcript.

#### Completed final diagnostics: source-root convention

For **N_** keys below, every path is relative to `sources/final_diagnostics/`, the copied contents of `hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0.zip`. These files are retained in the reference bundle. **B/** and **M/** cite full filenames relative to the following two extension directories; they do not denote unseen papers or new experiments:

| Namespace | Directory |
|---|---|
| B/ | `sources/final_diagnostics/extensions/lstm_vs_sizing_baselines_2025_2026_v1_0/` |
| M/ | `sources/final_diagnostics/extensions/market_state_2025_2026_v1_0/` |

| Additional key | Archive-relative path / role |
|---|---|
| N_SELECT | `source_snapshots/original_freeze_and_receipts/NEW_FIVE_SELECTION_AUDIT.md` and `SHORT_H2_DIRECTION_LOCK.json` |
| N_SAME | `source_snapshots/original_freeze_and_receipts/SAME_RULE_PARITY.json` |
| N_TREAT | `source_snapshots/repaired_feature_provenance/FEATURE_TREATMENTS_LOCK.json` |
| N_STATUS | `STAGE_STATUS.json`, `STATIC_LOCAL.json`, `STATIC_QA.json`, `SESSION_REPORT.md` |
| E_FINAL | `evidence/FINAL_PERFORMANCE_AUDIT.md`, `.json` and `check_final_performance.py`; read-only verification for this reference |
| E_MECHANISMS | `evidence/FINAL_MECHANISMS_AUDIT.md`, `.json` and `audit_mechanisms.py`; read-only verification for this reference |
| E_BASESTATE | `evidence/BASELINE_STATE_AUDIT.md`, `.json` and `verify_baseline_state.py`; read-only verification for this reference |
| E_MANIFEST | `evidence/DIAGNOSTICS_MANIFEST_CHECKS.json`; source integrity check, with archive metadata excluded |

The E_ workpapers are supporting calculations made while preparing this reference. They are not independent market experiments. Historical run/test receipts are explicitly identified as such in their text.

#### New final-five reference keys

- [N_F1] `source_snapshots/original_freeze_and_receipts/NEW_FIVE_FREEZE.json`: `five`, `utc`, `bindings`, `store`, `code`, `development_end`.
- [N_F2] `source_snapshots/original_freeze_and_receipts/NEW_FIVE_REPLICATION_SPEC.md`: complete specification and five effective parameter dictionaries.
- [N_F3] `source_snapshots/original_freeze_and_receipts/NEW_FIVE_FREEZE_SHA256.txt`.
- [N_F4] `FINAL_FIVE_STRATEGY_RULES.md`: presentation descriptions of the five native signals and common rules.
- [N_F5] `source_snapshots/repaired_feature_provenance/FEATURE_STORE_MANIFEST.json`: internal `version`, calendar, `calibration`; file hash matches F1 `store`.
- [N_P1] `standard_analytics/tables/FUNDED_ACCOUNT_PERIOD_SCORECARD.csv`: keys `account_id`, `design`, `period` (45 rows).
- [N_P2] `standard_analytics/tables/NAV_DAILY.parquet`: keys `account_id`, `design`, `date` (6,885 rows).
- [N_P3] `code/standard.py`: saved calculation convention, no source script executed in this audit.
- [N_P4] `standard_analytics/tables/CLOSED_EPISODES.parquet`: 3,616 saved closed episodes; key `design`, `account_id`, `entry_order`.
- [N_P5] `standard_analytics/tables/LONG_SHORT_SIDE_ATTRIBUTION.csv`: keys `account_id`, `design`, `period`, `side`.
- [N_P6] `standard_analytics/tables/LONG_SHORT_TRADE_STATS.csv`: same keys, 90 rows.
- [N_C1] `standard_analytics/tables/ENTRY_EXIT_COVERAGE.csv`: keys `account_id`, `design`, `year`, `side`; 70 rows. Original unaugmented source is `source_snapshots/original_freeze_and_receipts/FEATURE_AND_ENTRY_COVERAGE.csv`.
- [N_D1] `source_snapshots/development_2021_2024/SCREEN_216_ACCOUNT_SCORES.csv`: all 216 rows; selected BASE parents identified by D3 `paired_base`.
- [N_D2] `source_snapshots/development_2021_2024/VARIANT_120_ACCOUNT_SCORES.csv`: all 120 rows.
- [N_D3] `source_snapshots/development_2021_2024/VARIANT_PROMOTION_AUDIT.csv`: 140 rows, exclude 20 BASE rows for variant counts; `net_delta`, `status`, `eligible`, `representative`.
- [N_M1] `METRIC_DICTIONARY.md`: calendar/P&L, risk, closed inventory episode, attribution, eligibility definitions.
- [N_Q1] `QA_AND_RECONCILIATION.json`: recorded diagnostics parity and 6,885-day reconciliation; reports inspected, original backtests not rerun.
- [N_Q2] `source_snapshots/original_freeze_and_receipts/QA_AND_CAUSALITY.md`: original replay QA and physical/source assumptions.


#### New later-mechanism reference keys

| ID | Archive-relative source and relevant keys |
|---|---|
| N_M01 | `later_mechanism_diagnostics/tables/LATER_EPISODE_EVENTS.parquet`; filter `design=CONTINUOUS`, group by account_id/side/closed/quality/ticker as stated |
| N_M02 | `later_mechanism_diagnostics/tables/ENTRY_RETURNS_1_5_10_20_SESSIONS.csv`; CONTINUOUS, h/status |
| N_M03 | `later_mechanism_diagnostics/README_SCOPE.md` |
| N_M04 | `standard_analytics/tables/LONG_SHORT_SIDE_ATTRIBUTION.csv`; CONTINUOUS, LATER |
| N_M05 | `standard_analytics/tables/FUNDED_ACCOUNT_PERIOD_SCORECARD.csv`; CONTINUOUS, LATER |
| N_M06 | `QA_AND_RECONCILIATION.json`; parity, forecast_reference, actual_later_coverage |
| N_M07 | `standard_analytics/tables/LONG_SHORT_TRADE_STATS.csv`; CONTINUOUS, LATER |
| N_M08 | `METRIC_DICTIONARY.md` |
| N_M09 | `later_mechanism_diagnostics/tables/LATER_LOSS_CONTRIBUTOR_MATRIX.csv`; CONTINUOUS, dimension=ticker (do not sum ticker and entry_date dimensions together) |
| N_M10 | `later_mechanism_diagnostics/tables/WRONG_SIGN_AND_CENSORING.csv`; CONTINUOUS, h=10, dimension=all |
| N_M11 | `later_mechanism_diagnostics/tables/POST_EXIT_RETURNS_5_10_20_SESSIONS.csv`; CONTINUOUS, h/status |
| N_M12 | `code/mechanisms.py`; definitions of excursions, horizons, possible_premature, possible_protective, friction_reversal, and fixed representative path ranks |
| N_M13 | `later_mechanism_diagnostics/tables/PREMATURE_VS_PROTECTIVE_EXITS.csv`; CONTINUOUS |
| N_M14 | `later_mechanism_diagnostics/tables/STOP_SUBMISSION_AND_FILL.csv`; CONTINUOUS |
| N_M15 | `later_mechanism_diagnostics/tables/BETWEEN_CHECK_AND_FILL_PATH.csv`; CONTINUOUS; definitions in `code/supplement.py` |
| N_M16 | `later_mechanism_diagnostics/tables/MINUTE_CLOSE_MAE_MFE.csv`; CONTINUOUS, actual_held and horizon/status |
| N_M17 | `LSTM_MODEL_VS_TRADING.md` |
| N_M18 | `standard_analytics/tables/FORECAST_MAGNITUDE_SKILL.csv`; Development,2025,2026,Later pooled |
| N_M19 | `standard_analytics/tables/FORECAST_CALIBRATION_AND_BASELINES.csv`; benchmark nonmissing, period=Later pooled |
| N_M20 | `later_mechanism_diagnostics/tables/MATCHED_FORECAST_AND_NATIVE_SIGN.csv`; CONTINUOUS, M05_F4-B_J1, SHORT |
| N_M21 | `later_mechanism_diagnostics/tables/LATER_MISSING_FIRST_REJECTIONS.csv`; CONTINUOUS, sum counts before computing ratios |


### 14.2 Selected external references and verification limits

The Codex [literature register](sources/codex_reconstruction/LITERATURE_AND_CITATIONS.md) preserves the wider historical bibliography and each documented research use. Its entries were explicitly transcribed without an independent publisher audit. The selected checks below establish bibliographic identity or accessible abstract-level method context. They do not verify every paper's results, prove that the project implemented a complete published method, or establish transferability to this twenty-stock setting. Some publishers blocked full-page access; a primary publisher search extract is identified where relevant.

| Reference | Role in this history | Primary source and check |
|---|---|---|
| Hochreiter & Schmidhuber (1997), *Long Short-Term Memory* | Recurrent-model foundation cited in the architecture genealogy | [DOI](https://doi.org/10.1162/neco.1997.9.8.1735); publisher-index identity and author-hosted paper checked; no new claim about HF20 performance |
| Fischer & Krauss (2018), *Deep learning with long short-term memory networks for financial market predictions* | Financial LSTM precedent, not a matched intraday replication | [Publisher](https://www.sciencedirect.com/science/article/pii/S0377221717310652); primary publisher metadata/abstract extract checked |
| Li et al. (2024), *MASTER: Market-Guided Stock Transformer for Stock Price Forecasting* | Motivated market-guided feature weighting | [Publisher paper](https://ojs.aaai.org/index.php/AAAI/article/download/27767/27575); publisher search extract checked, direct access blocked |
| Fan & Shen (2024), *StockMixer* | Motivated economical cross-stock information exchange | [Publisher paper](https://ojs.aaai.org/index.php/AAAI/article/download/28681/29322); title/authors/method abstract checked via publisher extract |
| Cawley & Talbot (2010), *On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation* | Supports the qualification on repeated selection, without measuring HF20's causal bias | [JMLR](https://www.jmlr.org/papers/v11/cawley10a.html); page and abstract read |
| White (2000), *A Reality Check for Data Snooping* | Distinguishes searching reused data from selection-aware inference | [Publisher](https://doi.org/10.1111/1468-0262.00152); page/abstract read; issue year 2000 retained despite later online-posting date |
| Moreira & Muir (2017), *Volatility-Managed Portfolios* | Historical motivation for risk scaling; does not justify substituting endpoint magnitude for every volatility object | [Publisher](https://doi.org/10.1111/jofi.12513); metadata/abstract read |
| Bollerslev (1986), *Generalized autoregressive conditional heteroskedasticity* | GARCH benchmark genealogy | [Publisher](https://www.sciencedirect.com/science/article/pii/0304407686900631); primary metadata checked; full access blocked |
| Corsi (2009), *A Simple Approximate Long-Memory Model of Realized Volatility* | HAR benchmark genealogy | [Publisher](https://doi.org/10.1093/jjfinec/nbp001); primary metadata checked; full access blocked |
| Moskowitz, Ooi & Pedersen (2012), *Time series momentum* | Signed momentum and inverse-risk sizing context in the historical trading literature | [Publisher](https://www.sciencedirect.com/science/article/pii/S0304405X11002613); primary identity checked; horizon and asset-class differences retained |
| Duan (1983), *Smearing Estimate: A Nonparametric Retransformation Method* | Additional explanatory reference for retransformation; not evidence that the historical team explicitly cited this paper | [Publisher](https://doi.org/10.1080/01621459.1983.10478017); primary metadata/abstract extract checked |

The targeted newer-reference check in [E_LIT](evidence/LITERATURE_SPOTCHECK.md) examined FinPFN, FactorGCL, PRISM-VQ, FAN and CI-STHPAN. It found no confirmed fabricated title/author combination or wrong-paper DOI among those five. Several bibliographic fields remain only partially verified. No claim is made that the entire inherited bibliography was validated. Reference identity, historical influence, local implementation and empirical reproduction are four separate questions.

## 15. Primary-reference handoff

This version is the project's primary narrative reference as of **28 November 2026**. It integrates the logical experiment sequence, the final original S2-C model, the two historical five-policy generations, the repaired final freeze, development/later comparisons and completed diagnostics. The later data frontier remains **31 March 2026**; the report date does not extend the tested market sample.

For future discussions, use the final five IDs and metrics in §6, the model definition and metric distinctions in §4, and the explanatory limits in §§7-12. Preserve the explicit separation of original five, repaired-old-five replays, and newly selected final five. Standard comparisons include development; deeper failure and market-state evidence is later-period only. The frozen policies remain unchanged.

The Markdown is the editable primary text; the PDF is its typeset reading copy. Their supporting reference bundle contains the source trail, figures and saved-table verification workpapers. Any future correction should identify the affected claim and new source, then increment the document version. A missing answer should remain blank until evidence supports it.

