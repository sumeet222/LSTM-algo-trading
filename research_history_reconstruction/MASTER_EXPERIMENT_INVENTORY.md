# HF20 experimental inventory

The project began as a test of **four-hour relative-return ranking** and ended with a frozen model of **absolute four-hour price movement** used to size independently signed equity policies. The four-fold magnitude result, the later F24 forecast diagnostic and the funded accounts use different populations, units and weights. Their exact results appear in the three tables at the end.

## How to read the register

This register contains **58 experiment and research families**. It groups related trials with their preflights, failed starts, corrections and downstream diagnostics. A family is one research question or closely related comparison, not one fit, fold, seed, saved file or account. The IDs in the headings are reconstruction keys. Original identifiers are preserved in the text and linked records. Research dates are in **2026** and refer to the documented work, not the market sample. Some overnight sessions have different local and UTC dates. A completed fit or financial gate establishes execution. Exploratory evidence remains exploratory after the model or rules are frozen.

Primary evidence links below open the original repository files. The [source index](EXPERIMENT_SOURCE_INDEX.csv) gives their exact repository-relative paths, record locators and additional sources. Its family status describes the research question. The evidence status, source role, revision and availability columns describe each source. Prompts specify intended behavior. When a receipt or result qualifies a prompt, use the executed version. The original course objectives, synthetic proofs and collaborator branch are included to explain the history. They should not be counted as HF20 model starts.



The recursive file survey found 1,704 Markdown paths, including historical copies. The index maps 3,659 evidence entries to 3,582 distinct revision/path pairs. Every one of the 59 directories directly under `reports/experiments/` and all six directories under `runs/` has indexed evidence. Of the 165 pre-existing dated session reports, the two dedicated solely to Pylance setup fall outside the scientific register. Repeated copies, daily partitions and per-account ledgers are represented by their experiment family and aggregate evidence. The Track B pilot cites nine objects at its separate Git revision. Some working-tree sources require a local archive in addition to the Git checkout.

## Market samples and shared methods

| Research line | Data and protocol inherited by its families |
|---|---|
| Initial Track A | Five liquid U.S. equities, approximately five years of SIP stock coverage and course USA500. Historical universe formation, regular-session timing, dividends/splits, complete bars and retained origins were audited. Real pilot WF1 covered July–December 2023, WF2 January–June 2024 on the conditional five-stock/price-proxy/SPY setup. The originally designated confirmation window had a different status. |
| Short native-hour HF20 | TwelveData-source HF file revision `ad48edaf3828ec855ab4a5bb1b8336fa0b68cdec`. Fixed training December 2022–March 2025 and development March 2025–January 2026; 20 names at an admitted origin. This was a different dataset from the minute-derived historical panel. |
| Long HF1M, P021–P028 | HF `mito0o852/OHLCV-1m`, revision `776328445b7ac6e7815ef3a483e9c8ded1eb6d56`. July 2010–March 2011 warm-up, April 2011–June 2025 nominal training prefix, July–December 2025 development. Inner chronological selection, 48-complete-hour embargo, fresh refit; exact admitted dates and indices differ from nominal dates. Common candidates usually compare with T2/42 on 109 development days. |
| Annual signed and magnitude families | Expanding prefixes beginning in 2011, four following-year folds F21–F24 on 2021–24. Exchange-local XNYS sessions, UTC storage. Fixed ordered symbols VZ, COP, BAC, BA, AAPL, PEP, MRK, SBUX, CVX, MS, AMD, KO, JNJ, AMZN, XOM, WFC, AVGO, TSLA, MA, CSCO. S1/S2 use two morning decisions; S4 and descendant magnitude models use up to seven slots. Original scientific scoring needs genuine endpoint prices and all twenty names. |
| Physical equities and repair | Generally 1,005 sessions from Jan 4 2021 to Dec 31 2024. Original fold-specific forecasts/risk baselines for development; the frozen F24 bundle for later transfer. Unless separately specified, one independently funded $100,000 account per policy and treatment. The later continuous 311 sessions and fresh 61-session Q1 have different initial holdings. R3 changes strategy feature support, not model weights. |

The long-panel FT16 vector comprises four momentum channels (including matured, same-slot historical M2), three volatility measures, bar range and close location, two volume measures, moving-average distance, daily sign trend, two EMA spreads and normalized RSI. Floors and volume pseudocounts use the fitting prefix. Fallback, scaling, relative-volume and action-unit rules operate at field level. Exact scheduled gaps remain in sequence geometry. Capped short-gap input proxies never supply the genuine label endpoint. Eligible scientific cross-sections can be fewer than forecasts available before outcomes. [HF20_FT16_Complete_Feature_Specification.md](../HF20_FT16_Complete_Feature_Specification.md) · [P020_IDENTITY_AND_FROZEN_SPLITS.md](../reports/data_audit/ta020_hf1m_long_ft16_tg20_2026-10-22_211122/P020_IDENTITY_AND_FROZEN_SPLITS.md) · [EXPERIMENT_SPEC.md](../replication/EXPERIMENT_SPEC.md)

## Origins, source verification and engineering


<a id="design"></a>

### DESIGN · Shared course question and Track A architecture roadmap

*Oct 6–10, 2026 · proposal*

Could one shared stock model rank the next four trading hours, and could course USA500 improve that ranking and an after-cost dollar-neutral portfolio? The five-name prototype in AGENTS.md was AAPL/JPM/JNJ/WMT/CAT, with a planned larger liquid universe. Compare momentum, matched ridge, stock-only LSTM and stock-plus-market LSTM on chronological purged splits. Cross-sectionally center the future log return by its median and scale by MAD plus epsilon. The top/bottom fifths, staggered exposure, costs, walk-forward and timing-destroying nulls were course objectives. The frozen A-E0–A-E9 ladder and D13 decisions specify conditional tests. This design establishes intent, not evidence for the original USA500 comparison.

[Shared_Project_Specification.md](../docs/track_a/Shared_Project_Specification.md)


<a id="cell-menu"></a>

### CELL-MENU · Recurrent literature, information access and custom-cell proposals

*early design, revised Oct 24–27, 2026 · proposal*

Could a recurrent cell replace separate modules? The menu distinguishes own-history compression from access to peer, market or matured error data. A common additive signal can cancel in a ranking. The review proposed separate write paths (C1), coupled memories (C2), shared global/local memory (C3), and filtered low-rank conditional recurrence (C4), with matched information and capacity controls and toy falsifications. Its market gating, StockMixer, factor and regime adaptations were hypotheses, not reproductions of the five papers. Later empirical A1–A8/A12 test restricted mechanisms. A9–A11 and novel N1–N6 are recorded below.

[Recurrent_Architecture_Research.md](../docs/track_a/Recurrent_Architecture_Research.md)


<a id="data-01"></a>

### DATA-01 · Course alignment, SIP pilot and acquisition

*Oct 10, 2026 · source audit*

Could complete regular-session stock bars be aligned to the course file? Native hourly SIP bars had an incompatible grid. The team compared clocks, acquired split-adjusted 30-minute stock data and combined them into session-anchored bars. Full coverage and source QA exposed missing candles, including JPM. Start/end interpretations of the course timestamp remained hypotheses. No trading fill or alpha follows from matching timestamps.

[task01_final_handoff.md](../reports/data_audit/task01_final_handoff.md) · [2026-10-10_053128_feat-track-a-data-intake_task01-complete.md](../reports/codex_sessions/2026-10-10_053128_feat-track-a-data-intake_task01-complete.md)


<a id="p0-p1"></a>

### P0-P1 · Source authority, freshness, formation and action evidence

*Oct 10–11, 2026 · source audit*

The audit separated source entitlement, clock and historical universe formation. Sample SIP tests saw 24/24 requested minute opens. A 60-session five-stock daily probe supplied 300 records above the formation liquidity threshold under a retrospective interpretation. Records alone did not establish first publication, investable membership or an executable five-year panel. Dukascopy export provenance was partly attested. F01 separated period-end freshness from publication age. An action ledger reconciled 116 events and highlighted incomplete dividend fields.

[human_review_card.md](../reports/data_audit/p0_p1_close_2026-10-10_230214/human_review_card.md) · [source_storage_manifest.json](../reports/data_audit/p0_p1_close_2026-10-10_230214/source_storage_manifest.json) · [2026-10-11_011815_feat-track-a-data-intake_p1-ca-accounting.md](../reports/codex_sessions/2026-10-11_011815_feat-track-a-data-intake_p1-ca-accounting.md)


<a id="p2-clock"></a>

### P2-CLOCK · Clock, target, maturity and execution-price proxy

*Oct 10–11, 2026 · engineering*

How should four trading hours, entry eligibility and future label availability interact? Separate decision, issue, entry, endpoint and maturity clocks, genuine minute references, corporate actions and missingness. A later signed amendment allowed a distinct hourly-close proxy under assumptions. Synthetic label/M2 tests and hand checks passed. This was a proxy and deterministic engineering gate, prior to any scientific fit.

[human_review_card.md](../reports/data_audit/p2_2a_r1_2026-10-11_014652/human_review_card.md) · [checks.json](../reports/data_audit/p2_2a_r1_2026-10-11_014652/checks.json) · [2026-10-11_021237_feat-track-a-data-intake_r1-verify-p2-3a-m2.md](../reports/codex_sessions/2026-10-11_021237_feat-track-a-data-intake_r1-verify-p2-3a-m2.md)


<a id="p2-market"></a>

### P2-MARKET · SPY source amendment and market-data feasibility

*Oct 11, 2026 · source audit*

Unresolved USA500 clock/availability motivated a separate researcher-selected SPY candidate. Source access initially failed, partial pages were diagnosed, and the third packet verified eleven immutable partitions. Engineering readiness preceded conditional use of SPY U1–U5. SPY and later endogenous panel proxies answer different questions from adding the original course series.

[Track_A_SPY_Market_Source_Amendment_v1.0_2026-10-11.md](../docs/track_a/decisions/Track_A_SPY_Market_Source_Amendment_v1.0_2026-10-11.md) · [archive_manifest.json](../reports/data_audit/ta_mkt_spy_002_2026-10-11/archive_manifest.json) · [2026-10-11_181202_feat-track-a-data-intake_spy-003-complete.md](../reports/codex_sessions/2026-10-11_181202_feat-track-a-data-intake_spy-003-complete.md)


<a id="p2-ft0"></a>

### P2-FT0 · Sixteen-channel stock inputs and source remediation

*Oct 11, 2026 · engineering with holds*

Could causal features and warm-up be supplied over the required five-name history? Sixteen FT0 channels, train-prefix transforms and eligibility were assembled. Alpaca/Massive source remediation and its request budget could not resolve all lineage/coverage questions. P2 closed engineering with named scientific holds. Distinguish FT0 here from the later HF1M FT16.

[P2_DEFERRED_WORK_REGISTER_v1.md](../docs/track_a/P2_DEFERRED_WORK_REGISTER_v1.md) · [p2_deferred_work_register.json](../reports/data_audit/ta_p2_final_close_2026-10-11_221229/p2_deferred_work_register.json) · [2026-10-11_221229_ta-p2-final-close-001.md](../reports/codex_sessions/2026-10-11_221229_ta-p2-final-close-001.md)


<a id="p3-p4"></a>

### P3-P4 · Baseline and neural engines, peer, regime and lag fixtures

*Oct 11–14, 2026 · synthetic only*

Does the implementation respect clocks and deliver comparable baselines and checkpoints? Synthetic P3 covered splits, transforms, scoring and baselines. P4 exercised neural lifecycle, MC0/MC1, regime MC2, strict peer panels, E5/E5L and lag/sham, FullPeer and rank-two SP3. Early E5 health proofs failed, with corrective work and a later deep synthetic closure. FullPeer 85-input and SP3 fixtures establish mechanism/readiness only. Real five-stock fits had separate IDs.

[P4_FULLPEER_SP3_SYNTHETIC_API_v1.md](../docs/track_a/P4_FULLPEER_SP3_SYNTHETIC_API_v1.md) · [frozen_protocol_refs_verification.json](../reports/data_audit/ta_p4_e5_e5l_2026-10-13_225047/frozen_protocol_refs_verification.json) · [2026-10-14_123129_ta-p4-11-fullpeer-sp3-synthetic-readiness.md](../reports/codex_sessions/2026-10-14_123129_ta-p4-11-fullpeer-sp3-synthetic-readiness.md)


<a id="universe"></a>

### UNIVERSE · Universe retention, candle gaps and the conditional core five

*Oct 12–14, 2026 · source audit*

A missing stock invalidated complete cross-sections and long rolling windows. JPM minute/as-of/trade probes, broad/greedy historical universe and formation/source screens assessed supply without selecting winners on performance. A frozen 49-name exercise led to a provisional HON, a 15-candidate fifth-name search failed, and the subsequent 20-candidate source QA admitted CME. AAPL/COST/CMCSA/SBUX/CME became the explicitly conditional real pilot with source/vintage/clock caveats. Verified source grids alone were insufficient for model readiness.

[human_review_card.md](../reports/data_audit/ta_broad_universe_2026-10-13_000736/human_review_card.md) · [fifth_stock_annual_qa.csv](../reports/data_audit/ta_fifth_new20_2026-10-13_140651/fifth_stock_annual_qa.csv) · [TA_D1_CORE5_CONDITIONAL_2026-10-14_v1.json](../docs/track_a/decisions/TA_D1_CORE5_CONDITIONAL_2026-10-14_v1.json) · [2026-10-14_224736_ta005-approval-confirmation.md](../reports/codex_sessions/2026-10-14_224736_ta005-approval-confirmation.md)


<a id="track-b"></a>

### TRACK-B · Collaborator five-tech-stock market-context pilots

*by Oct 12, 2026 · exploratory, separate branch*

The partner audited Alpaca and both course indices and saved three ridge and three shared H32 LSTM variants on AAPL/MSFT/NVDA/INTC/CSCO. The target is same-session four-hour return minus the five-stock mean. The LSTM used 48 steps, seed 42 and an inner epoch selector. In 2023 validation on 496 origins, stock-only / +USA500 / +USA500+USATECH mean rank IC was −0.01411 / 0.08790 / 0.02964 for LSTM and 0.01048 / 0.04375 / 0.05423 for ridge. Start-of-bar course semantics assumed. One validation window, no execution or after-cost comparison. This separate branch supplies direct course-index pilot evidence.

Git object `1faa33fcf275f94f8c84483eb52278dbf5907c3e`, paths `track_b_lstm_pilot_Results/validation_summary.csv` and `track_b_ridge_pilot_Results/validation_summary.csv`, three model rows each.


## Five-stock pilot and HF20 signed forecasts


<a id="ta005-009"></a>

### TA005-009 · Real five-stock baseline, market and peer comparisons

*Oct 14–15, 2026 · executed exploratory*

Same-mask stock-only TM0 versus MC0 market concatenation, MC1 conditioning and E5 peer information, with ZERO, M1, own-feature ridge and market ridge. WF1 was Jul–Dec 2023, 232 origins/116 days, seed 42. No neural MSE beat ZERO (5.42753). TM0 IC +0.03491, MC0/MC1 −0.01207, E5 +0.03879. WF2 Jan–Jun 2024 reproduced weaker market ranking (TM0 +0.05086 vs MC0 −0.02241). TA008 linked losses to heavy tails and diagnosed cancellation. Two-pass clipping WARN corrected an incomplete refit-only PASS. Large E5 loss/gradient tails were not causal proof.

[human_review_card.md](../reports/data_audit/ta007_multimodel_firstpass_2026-10-15_010008/human_review_card.md) · [paired_delta_summary.csv](../reports/data_audit/ta007_multimodel_firstpass_2026-10-15_010008/paired_delta_summary.csv) · [checkpoint_inference_verification.json](../reports/data_audit/ta007_multimodel_firstpass_2026-10-15_010008/checkpoint_inference_verification.json) · [2026-10-15_104745_ta009_wf2_replication.md](../reports/codex_sessions/2026-10-15_104745_ta009_wf2_replication.md)


<a id="ta010-012"></a>

### TA010-012 · Controlled loss, transform, optimizer and feature-scaling checks

*Oct 15–16, 2026 · executed exploratory*

The research explorer, target-range audit and four controlled H1/T1/T2/O1 interventions asked whether heavy errors and clipping explained poor predictions. Eighteen new pairs across WF1/WF2 and seeds 42/123. T2 improved original-scale MSE in all four comparisons and IC in three, but IC intervals included zero. H1 reduced sustained clipping without consistent gain. Raising the clipping cap in O1 worsened both metrics in all four. P012A audited 16 channels. The four N-B1 normalized variants won MSE twice and IC once with one tie. Reduced numerical tails alone did not solve prediction.

[Controlled_Interventions_011_API.md](../docs/track_a/Controlled_Interventions_011_API.md) · [model_metrics.csv](../reports/data_audit/ta011_controlled_interventions_2026-10-15_124546/model_metrics.csv) · [results_summary.json](../reports/data_audit/ta012b_nb1_2026-10-16_001256_v2/results_summary.json) · [2026-10-16_003656_ta012b_nb1.md](../reports/codex_sessions/2026-10-16_003656_ta012b_nb1.md)


<a id="hf-hourly"></a>

### HF-HOURLY · Short native HF hourly panel and two-seed replication

*Oct 16–22, 2026 · executed exploratory*

Could a wider, more complete panel improve ranking? A three-file TwelveData/HF audit of 51 symbols failed the old continuity requirement, motivating a revised chronology and fixed twenty. The 48×16 project-ready panel had 998 training and 366 development origins, train Dec 2022–Mar 2025 and dev Mar 2025–Jan 2026. C0 versus asinh T2 at seeds 42/123 selected epoch one each. T2 improved C0 at both seeds but both trailed ZERO MSE. P016 separated bias from weak alignment and found nonconstant small forecasts. This early use of later dates matters for independence.

[human_review_card.md](../reports/data_audit/ta_hf20_deep_diagnostics_2026-10-16_185302/human_review_card.md) · [diagnostic_paired_groups.csv](../reports/data_audit/ta_hf20_seed123_replication_2026-10-22_124338_v2/diagnostic_paired_groups.csv) · [training_ready_input_contract.json](../reports/data_audit/ta_hf20_pretraining_2026-10-16_160248/training_ready_input_contract.json) · [2026-10-22_130846_p017_hf20_seed123_replication.md](../reports/codex_sessions/2026-10-22_130846_p017_hf20_seed123_replication.md)


<a id="hf1m-source"></a>

### HF1M-SOURCE · Long minute history, conflicting observations and adjustment gates

*Oct 22, 2026 · source audit with qualified release*

A longer history was sought after short-panel failures. Rights preflight stopped first, then March 2026 failed strict QA (25 conflicting timestamp keys, missing opening prints). Under a revised research-only scope 189 months, Jul 2010–Mar 2026, retained 36,462,461 selected source rows. Genuine observations, short price proxies and quality flags remained distinct. P019 stopped on 46 handling blockers. P019B applied effective split handling and field/return quarantines, including COP; it did not silently fix raw prices or delete stocks. P020 built FT16/TG20 from source-valid inputs, with prefix-only fallbacks. Complete strict volume across every name/step was unavailable. Longer history changed data and support, precluding a causal “more years” comparison.

[HF20_FT16_Complete_Feature_Specification.md](../HF20_FT16_Complete_Feature_Specification.md) · [monthly_file_manifest.csv](../reports/data_audit/ta018_hf20_1m_2026-10-22_134833/monthly_file_manifest.csv) · [ticker_session_hour_coverage_manifest.json](../reports/data_audit/ta018d_hf1m_long_2026-10-22_155547/ticker_session_hour_coverage_manifest.json) · [2026-10-22_214605_ta020_hf1m_long_ft16_tg20.md](../reports/codex_sessions/2026-10-22_214605_ta020_hf1m_long_ft16_tg20.md)


<a id="p021"></a>

### P021 · Long-history two-seed signed controls and tail attribution

*Oct 22–23, 2026 · executed plus diagnostics*

Compared original-target C0 and asinh T2 at seeds 42/123, 48×16 shared H32, 2025 development (183 origins/109 days). Recovered a failed prediction export from its saved calibration checkpoint. T2/42 MSE 3.106560 and IC .075559 versus C0/42 3.112566/.040318 and ZERO 3.116560. At seed 123 T2 IC fell to .025493. P021A/B/C separated original and transformed losses: the top 1% of absolute targets contributed 32.09% of weighted raw loss but 7.16% of transformed loss on the refit sample. Near-maximum magnitude and percentile tails select different populations. Narrow predictions and genuine large numerators motivated objective comparisons.

[P021_FINAL_HUMAN_REVIEW.md](../reports/experiments/ta021_hf1m_long_four_lstm_2026-10-22_232248_recovery_v1/P021_FINAL_HUMAN_REVIEW.md) · [metrics.csv](../reports/experiments/ta021_hf1m_long_four_lstm_2026-10-22_232248_recovery_v1/metrics.csv) · [2026-10-23_021955_p021b_transformed_objective_tail.md](../reports/codex_sessions/2026-10-23_021955_p021b_transformed_objective_tail.md)


<a id="p022-023"></a>

### P022-023 · Huber, weighting, rank, event, quantile and sign/magnitude alternatives

*Oct 23, 2026 · executed exploratory*

H2 Huber, W1 tail weighting, R1 auxiliary ranking and E1 event classification followed the T2/42 protocol. H2 originally stopped, then four authorized starts completed. H2/W1 regressed, R1 was near T2, E1 ranked rare events above a pooled prior but worsened probability calibration. DM1 direction/magnitude had near-zero signed IC, SS1 importance-corrected sampling did not improve ranking. QR1 outer quantiles modestly improved pooled-control pinball; its median provided weak direction. These scores pertain to different objectives.

[P023_FINAL_HUMAN_REVIEW.md](../reports/experiments/ta023_hf1m_long_dm1_qr1_ss1_2026-10-23_preparation/P023_FINAL_HUMAN_REVIEW.md) · [paired_daily_differences.csv](../reports/experiments/ta022_hf1m_long_objective_screen_2026-10-23_repair_preparation/collective_diagnostics_v2/paired_daily_differences.csv) · [experiment_design.json](../reports/experiments/ta022_hf1m_long_objective_screen_2026-10-23_preparation/experiment_design.json) · [2026-10-23_131107_p023_three_models_complete.md](../reports/codex_sessions/2026-10-23_131107_p023_three_models_complete.md)


<a id="p024-025"></a>

### P024-025 · Capacity/optimization search and second seed

*Oct 23, 2026 · executed exploratory*

Six bounded changes tested lower learning rate, dropout off, weight decay off, earlier stop rule, H64 and two H32 layers. STOP_DROP0 and parser/restart records survive. Lower rate/weight decay/width/depth did not improve joint MSE and IC. DROP0 traded MSE for weaker IC; ES025 had a small uncertain matched-seed gain. P025 repeated E1/QR1 at seed 123. Prior correction improved event probability diagnostics without changing ranks, and quantile improvement was modest with conservative coverage.

[P024_FINAL_HUMAN_REVIEW.md](../reports/experiments/ta024_hf1m_long_optimization_2026-10-23_recovery_preparation_v1/P024_FINAL_HUMAN_REVIEW.md) · [P025_FINAL_HUMAN_REVIEW.md](../reports/experiments/ta025_e1_qr1_seed123_2026-10-23_171546_preparation_v3/P025_FINAL_HUMAN_REVIEW.md) · [2026-10-23_145619_p024_stop46_parser_and_workflow_verification.md](../reports/codex_sessions/2026-10-23_145619_p024_stop46_parser_and_workflow_verification.md)


<a id="p026"></a>

### P026 · Temporal attention, multiscale and GRU

*Oct 23, 2026 · executed exploratory*

A1 attention readout, A2 multiscale processing and A3 GRU32 were compared with T2/42 on the reused long-panel 2025 development set. MSE/IC were 3.106302/.075801, 3.108656/.059596 and 3.114740/.012118. The attention gain was minute. GRU was worse across block sensitivities. No temporal replacement was promoted.

[P026_FINAL_HUMAN_REVIEW.md](../reports/experiments/ta026_temporal_architectures_2026-10-23_preparation_v3/P026_FINAL_HUMAN_REVIEW.md) · [postfit_metrics.csv](../reports/experiments/ta026_temporal_architectures_2026-10-23_preparation_v3/postfit_metrics.csv) · [experiment_design.json](../reports/experiments/ta026_temporal_architectures_2026-10-23_preparation_v3/experiment_design.json) · [2026-10-23_210326_p026_three_temporal_architectures_completed.md](../reports/codex_sessions/2026-10-23_210326_p026_three_temporal_architectures_completed.md)


<a id="p027"></a>

### P027 · Cross-stock summaries, mixer and attention

*Oct 23–24, 2026 · executed exploratory*

A4 added peer M1 mean/dispersion, A5 used a rank-four mixer after temporal compression, A6 attended over final peer states. All three executed. IC .063840/.049569/.048202 versus T2/42 .075559. A6 attention was near uniform. None improved the signed-ranking reference; this does not identify the effect of access to directed pre-compression peer histories.

[P027_FINAL_HUMAN_REVIEW.md](../reports/experiments/ta027_cross_stock_2026-10-23_214637_preparation_v1/P027_FINAL_HUMAN_REVIEW.md) · [four_role_metrics.csv](../reports/experiments/ta027_cross_stock_2026-10-23_214637_preparation_v1/scientific_closeout_v2/four_role_metrics.csv) · [approved_execution_entry_verification.json](../reports/experiments/ta027_cross_stock_2026-10-23_214637_preparation_v1/approved_execution_entry_verification.json) · [2026-10-24_000634_ta027_three_cross_stock_final.md](../reports/codex_sessions/2026-10-24_000634_ta027_three_cross_stock_final.md)


<a id="p028"></a>

### P028 · Endogenous market-state modulation and its audit

*Oct 24–25, 2026 · executed exploratory*

An unavailable external market-state contract blocked preflight. A later bounded study used two endogenous mean/median panel summaries. A7 gated features, A8 used a one-way global/local recurrence, A12 softly routed two learned prediction heads. All ranked worse than T2/42. A7/A12 slightly improved raw MSE; the read-only dossier attributed it to centered errors/extreme rows with worse common-level/ordinary behavior. This is distinct from an external USA500 ablation.

[P028_FINAL_HUMAN_REVIEW.md](../reports/experiments/ta028_market_state_2026-10-24_064442_execution_v1/checkpoint_completion_v2/P028_FINAL_HUMAN_REVIEW.md) · [four_role_metrics.csv](../reports/diagnostics/hf20_ranking_readonly_dossier_2026-10-25_202831/four_role_metrics.csv) · [proposed_layer_parameter_verification.json](../reports/experiments/ta028_market_state_2026-10-24_014518_preparation_v2/proposed_layer_parameter_verification.json) · [2026-10-25_204922_hf20_ranking_readonly_diagnostics.md](../reports/codex_sessions/2026-10-25_204922_hf20_ranking_readonly_diagnostics.md)


<a id="s1-s2"></a>

### S1-S2 · Four annual folds of signed ranking

*Oct 25–26, 2026 · partial, executed exploratory*

Address repeated reliance on one 2025 development sample and mismatch between regression loss and portfolio rank. F21–F24 used two morning origins, matched inputs, seed 42 and ranking-oriented selection. Momentum, reversal, fixed stock profile, ridge and attempted linear-pairwise (LP) versus T2R, normalized rank (NR), pairwise LSTM (PW). Of 12 neural starts 11 finished. LP solver failed; F21 PW failed a detached float32 conservation assertion and has no OOS substitute. Mean annual IC M1 .011726, T2R .007673, ridge .006042, NR .002370. No stable recurrent advantage. Constant IC undefined here.

[PRIMARY_RESULTS.md](../reports/experiments/hf20_s1_s2_continuation_2026-10-25_204117/PRIMARY_RESULTS.md) · [equal_year_summary.csv](../reports/experiments/hf20_s1_s2_continuation_2026-10-25_204117/equal_year_summary.csv) · [COLLECTIVE_INDEPENDENT_VERIFICATION.json](../reports/experiments/hf20_s1_s2_continuation_2026-10-25_204117/COLLECTIVE_INDEPENDENT_VERIFICATION.json) · [2026-10-26_000223_hf20_s1_s2_preparation.md](../reports/codex_sessions/2026-10-26_000223_hf20_s1_s2_preparation.md)


<a id="recent36"></a>

### RECENT36 · Monthly stability and finite-memory ridge

*Oct 25, 2026 · executed exploratory*

Was a long expanding prefix diluting recent signed relationships? Saved monthly results for 31 model-folds reproduced annual IC; 24 inner ridge candidates plus four refits tested a fixed recent 36 months. Equal-year IC .009884 versus expanding .006042, improved two years, mostly 2024. Uncertainty spans zero. No neural retraining for this study.

[FINAL_NONSTATIONARITY_DECISION.md](../reports/experiments/hf20_monthly_recent36_2026-10-25_225630/FINAL_NONSTATIONARITY_DECISION.md) · [COMBINED_EQUAL_YEAR_IC.csv](../reports/experiments/hf20_monthly_recent36_2026-10-25_225630/COMBINED_EQUAL_YEAR_IC.csv) · [FINAL_INDEPENDENT_VERIFICATION.json](../reports/experiments/hf20_monthly_recent36_2026-10-25_225630/FINAL_INDEPENDENT_VERIFICATION.json) · [2026-10-25_231735_hf20_monthly_recent36.md](../reports/codex_sessions/2026-10-25_231735_hf20_monthly_recent36.md)


<a id="s3-horizon"></a>

### S3-HORIZON · One/two/four-hour horizons and aligned historical M2

*Oct 26, 2026 · executed exploratory*

Shorter labels offered more usable origins; a strict common training population failed sufficiency. The accepted design fit on each natural population and also reported matched common keys. S3-A changed only horizon, B matched historical M2 to h1/h2. 72 baseline attempts and 32 NR/T2R lifecycles; h4 was an archived comparator. Shorter alone was inconclusive. B−A h2 T2R IC +.015958 (common +.011140), with month-block interval crossing zero. M2 alignment remained a follow-up hypothesis.

[S3_FINAL_RESEARCH_DECISION.md](../reports/experiments/hf20_s3_live_2026-10-26_010204/S3_FINAL_RESEARCH_DECISION.md) · [S3B_MINUS_A_PAIRED.csv](../reports/experiments/hf20_s3_live_2026-10-26_010204/S3B_MINUS_A_PAIRED.csv) · [2026-10-26_033648_hf20_s3_campaign_complete.md](../reports/codex_sessions/2026-10-26_033648_hf20_s3_campaign_complete.md)


<a id="s4-clock"></a>

### S4-CLOCK · Seven origins and overnight-inclusive endpoint geometry

*Oct 26, 2026 · executed exploratory*

Two morning origins provided little diversity. S4-A added seven clock slots, including opening cases with genuine anchors, and allowed a 240-XNYS-minute endpoint to cross a session. NR/T2R on four folds plus stock-profile baselines, 4,013 eligible OOS origins/793 sessions. Mean annual IC .003818/.005921 versus M1 .003383. More origins increased support but gave no convincing signed-ranking edge. Longer multiday S4-B was dropped.

[S4_FINAL_RESEARCH_DECISION.md](../reports/experiments/hf20_s1s2_visual_s4a_2026-10-26_110310_preparation/S4_FINAL_RESEARCH_DECISION.md) · [S4_EQUAL_YEAR_METRICS.csv](../reports/experiments/hf20_s1s2_visual_s4a_2026-10-26_110310_preparation/S4_EQUAL_YEAR_METRICS.csv) · [S4_LIVE_FINAL_VERIFICATION.json](../reports/experiments/hf20_s1s2_visual_s4a_2026-10-26_110310_preparation/S4_LIVE_FINAL_VERIFICATION.json)


<a id="s5-s9"></a>

### S5-S9 · Clock metadata and three different forecast targets

*Oct 26–27, 2026 · executed exploratory*

S5 added six clock fields to the signed T2R task; the IC increment .002983 was inconclusive. S9 ran three separate four-fold seed-42 tasks on S4 FT16. MAG predicted log1p-scaled absolute endpoint log movement. Equal-year transformed MSE .232454 improved 13.7% vs stock constants and 13.3% vs volatility controls in the reported comparisons. EVENT three-class CE .202028 lost to the stock prior .196030; QUANTILE 5/50/95% pinball .230705 lost to stock quantiles .230242. Sixteen lifecycles total including S5. MAG provided the reason to examine unsigned risk and level calibration.

[S5_S9_FINAL_RESEARCH_DECISION.md](../reports/experiments/hf20_s5_s9_2026-10-26_164825_preparation/S5_S9_FINAL_RESEARCH_DECISION.md) · [S5_S9_MODEL_METRICS.csv](../reports/experiments/hf20_s5_s9_2026-10-26_164825_preparation/S5_S9_MODEL_METRICS.csv) · [LIVE_START_VERIFICATION.json](../reports/experiments/hf20_s5_s9_2026-10-26_164825_preparation/LIVE_START_VERIFICATION.json) · [2026-10-27_005216_hf20_s5_s9_live_final.md](../reports/codex_sessions/2026-10-27_005216_hf20_s5_s9_live_final.md)


<a id="deferred"></a>

### DEFERRED · Untested architecture and trading branches

*Oct design and later menus, 2026 · proposal or deferred*

A9 coupled memories, A10 state-dependent signed interactions and A11 xLSTM were paused. The S6/S7/S8/S10 annual smoothing, minute encoder, peer/factor and robust-training roadmap lacked completion receipts under those definitions. Later minute-summary experiments have their own IDs. S11 novel N1–N6 remained a menu. Stage-1 calibration alternatives outside the admitted arms, learned allocation and the complete original confirmation/permutation program have no verified end-to-end HF20 result here. The yearly return target check below explicitly deprioritized N1.

[HF20_Complete_Experiment_Consolidation_and_Novel_Architecture_Handoff_v3_2026-10-27.md](../docs/track_a/Consolidation/HF20_Complete_Experiment_Consolidation_and_Novel_Architecture_Handoff_v3_2026-10-27.md)


## Absolute endpoint movement, calibration and replication


<a id="mag-d0"></a>

### MAG-D0 · Diagnosing underprediction after inverse transformation

*Oct 27, 2026 · saved forecast diagnostic*

What did the original magnitude loss measure? D0 replayed 80,260 scientific rows across four annual folds and diagnosed level compression, tail and intraday/overnight differences. Squared loss on log1p magnitude and raw squared loss target different functionals. Inverse transformation alone need not recover the raw conditional mean. Missing earlier calibration bank/menu/threshold limited parts of D0. This led to honest calibration-tail splits instead of fitting residuals on OOS outcomes.

[S9_MAG_STAGE1_SESSION1_D0_READONLY_REPORT.md](../reports/experiments/hf20_s9_mag_stage1_session1_d0_2026-10-27/S9_MAG_STAGE1_SESSION1_D0_READONLY_REPORT.md) · [D0_AGGREGATED_DIAGNOSTICS.csv](../reports/experiments/hf20_s9_mag_stage1_session1_d0_2026-10-27/D0_AGGREGATED_DIAGNOSTICS.csv) · [2026-10-27_184041_hf20_s9_mag_d0_readonly.md](../reports/codex_sessions/2026-10-27_184041_hf20_s9_mag_d0_readonly.md)


<a id="mag-c1"></a>

### MAG-C1 · Independent calibration split, global corrections and O1 raw mean

*Oct 27–28, 2026 · executed exploratory*

Separate epoch selection, restricted refit and independent prior Oct–Dec calibration before each next-year fold. Original Design A admitted F21 alone. An amended earlier selector made the other folds feasible without rerunning F21. C1a and M1 global corrections reduced raw MSE 5.72%/5.68% versus C0, while MAE worsened 4.90%/5.95% and ordinary observations lost accuracy. Direct raw-A objective O1 lost on primary MSE to both corrected references. Level bias was partly correctable but calibration did not resolve tail and ordinary performance together.

[S9_MAG_STAGE1_SESSION2_B0_C1_DESIGNA_REPORT.md](../reports/experiments/hf20_s9_mag_stage1_session2_designa_2026-10-27/S9_MAG_STAGE1_SESSION2_B0_C1_DESIGNA_REPORT.md) · [session2_metrics.csv](../reports/experiments/hf20_s9_mag_stage1_session2_designa_2026-10-27/session2_metrics.csv) · [session2_protocol.json](../reports/experiments/hf20_s9_mag_stage1_session2_designa_2026-10-27/session2_protocol.json) · [2026-10-28_004000_hf20_s9_mag_session3_o1.md](../reports/codex_sessions/2026-10-28_004000_hf20_s9_mag_session3_o1.md)


<a id="mag-c3"></a>

### MAG-C3 · Intraday/overnight residual smearing and specialist routing

*Oct 28, 2026 · executed exploratory*

The same 240-minute label can include an overnight gap. C3 shrank category-specific residual moments toward a pooled correction (κ=25). On the fixed four folds raw MSE .000107226942123 improved versus global corrections in each year, ranks unchanged, ordinary-tail trade-off remained. S2-A/E tested a separately trained overnight specialist/router against like-for-like old scores: routed MSE .000107517993606 lost to C3 in all years. Selecting the better-looking raw variant after inspection was rejected.

[C3_IO_CALIBRATION_REPORT.md](../reports/experiments/hf20_s9_mag_stage1_session4_c3_io_2026-10-28/C3_IO_CALIBRATION_REPORT.md) · [annual_and_equal_year_metrics.csv](../reports/experiments/hf20_s9_mag_stage2_session1_overnight_specialist_2026-10-28/annual_and_equal_year_metrics.csv) · [protocol.json](../reports/experiments/hf20_s9_mag_stage1_session4_c3_io_2026-10-28/protocol.json) · [2026-10-28_114629_hf20_stage2_s2a_s2e_overnight.md](../reports/codex_sessions/2026-10-28_114629_hf20_stage2_s2a_s2e_overnight.md)


<a id="clock-c3"></a>

### CLOCK-C3 · Explicit schedule and missing component/gap support

*Oct 28, 2026 · executed plus blocked original designs*

S2-B added ten known clock fields to the H32 readout. Own calibrated CLOCK-C3 reduced raw MSE .5232% vs C3 and raised magnitude IC .324668→.330254, with worse tail MSE. The original S2-C all-name overnight component requirement lost genuine observations; S2-D selector counts failed in two folds. Neither blocked design produced fitted evidence. Read-only coverage audit motivated stock-cell masks and a separately scoped gap study.

[S2C_S2D_READONLY_AUDIT_REPORT.md](../reports/experiments/hf20_s9_mag_stage2_s2c_s2d_readonly_coverage_audit_2026-10-28/S2C_S2D_READONLY_AUDIT_REPORT.md) · [metrics.csv](../reports/experiments/hf20_s9_mag_stage2_bcd_2026-10-28/s2b_clock/metrics.csv) · [verification.json](../reports/experiments/hf20_s9_mag_stage2_bcd_2026-10-28/verification.json) · [2026-10-28_132355_hf20_stage2_bcd_clock_components_gap.md](../reports/codex_sessions/2026-10-28_132355_hf20_stage2_bcd_clock_components_gap.md)


<a id="s2c-ca"></a>

### S2C-CA · Frozen magnitude predictor, masked training-only supervision

*Oct 28; F24 later deployed in simulation, 2026 · frozen original, exploratory comparison*

Is there incremental information in decomposing an overnight-crossing target? Use the full S4 magnitude population, but train three signed auxiliary heads only where the pre-close, close-to-open and post-open components all exist. Full primary loss plus .10 times mean auxiliary loss, shared seed-42 LSTM, same clock readout and own C3 calibration. Four folds, no retries. MSE .1104% below CLOCK-C3, losing F21; about 68.5% of the mean gain came from F24. MAE essentially tied, intraday performance slightly worse, signed-head correlations weak. Original report explicitly retained C-A as a provisional near tie. Trading later fixed this original model as its unsigned risk source. See the exact score tables below.

[S2C_CA_REPORT.md](../reports/experiments/hf20_s9_mag_stage2_s2c_ca_2026-10-28/S2C_CA_REPORT.md) · [metrics.csv](../reports/experiments/hf20_s9_mag_stage2_s2c_ca_2026-10-28/metrics.csv) · [verification.json](../reports/experiments/hf20_s9_mag_stage2_s2c_ca_2026-10-28/verification.json)


<a id="s2d-gap"></a>

### S2D-GAP · Separate masked overnight-gap magnitude task

*Oct 28, 2026 · executed exploratory*

At normal 15:30 origins, require complete input panel but at least ten genuine stock gap targets. Compare predicted close-to-next-open magnitude to a frozen historical gap mean, recent-20 and live reference. Four-fold study retained 15,325 stock-days/776 dates. S2D-SMEAR raw MSE .000080683492553, 4.99% below primary gap mean across years; ordinary-period errors and MAE deteriorated. Result applies to this masked gap target, distinct from C-A's full 240-minute task.

[S2D_MASKED_GAP_REPORT.md](../reports/experiments/hf20_s9_mag_stage2_s2d_masked_gap_2026-10-28/S2D_MASKED_GAP_REPORT.md) · [metrics.csv](../reports/experiments/hf20_s9_mag_stage2_s2d_masked_gap_2026-10-28/metrics.csv) · [protocol.json](../reports/experiments/hf20_s9_mag_stage2_s2d_masked_gap_2026-10-28/protocol.json) · [2026-10-28_172337_hf20_s2d_masked_gap.md](../reports/codex_sessions/2026-10-28_172337_hf20_s2d_masked_gap.md)


<a id="minute-b-c"></a>

### MINUTE-B-C · Minute summaries and price-only amendment

*Oct 28, 2026 · executed and partial*

Would genuine pre-origin minute summaries add to CLOCK-C3? A source-only audit preceded four S3-B folds. Calibrated MSE +.00081935% versus CLOCK-C3 and lower IC. S3-C's original volume normalizer lacked admissible post-split prefix support. A separately approved price-only version completed four folds; MSE +.069329%, IC .327834 versus .330254. No evidence for replacing the reference; strict volume specification remained unexecuted.

[SOURCE_AND_READINESS_REPORT.md](../reports/experiments/hf20_s9_mag_stage3_s3c_priceonly_2026-10-28/SOURCE_AND_READINESS_REPORT.md) · [metrics.csv](../reports/experiments/hf20_s9_mag_stage3_s3c_priceonly_2026-10-28/metrics.csv) · [frozen_protocol.json](../reports/experiments/hf20_s9_mag_stage3_session2_minute_BC_2026-10-28/frozen_protocol.json) · [2026-10-28_232241_hf20_s3c_priceonly_completion.md](../reports/codex_sessions/2026-10-28_232241_hf20_s3c_priceonly_completion.md)


<a id="mag-rank"></a>

### MAG-RANK · Direct magnitude ranking and hybrid losses

*Oct 29, 2026 · executed exploratory*

Does a dedicated rank objective improve magnitude ordering? S5-A normalized ranks and S5-B pairwise, eight neural pairs and four ridge controls, versus CLOCK/S2-C. IC .309462/.329547 versus .330254 CLOCK. S5-C hybrid, four further folds: IC .332046, weaker top-four retrieval and .2824% worse calibrated MSE vs S2-C. Small uncertain IC improvement over S2-C did not justify changing the reference.

[SOURCE_AND_READINESS_REPORT.md](../reports/experiments/hf20_s9_mag_stage5_session1_rank_AB_2026-10-29/SOURCE_AND_READINESS_REPORT.md) · [paired_ranking.csv](../reports/experiments/hf20_s9_mag_stage5_session1_rank_AB_2026-10-29/paired_ranking.csv) · [protocol.json](../reports/experiments/hf20_s9_mag_stage5_session1_rank_AB_2026-10-29/protocol.json) · [2026-10-29_101604_hf20_s5c_hybrid.md](../reports/codex_sessions/2026-10-29_101604_hf20_s5c_hybrid.md)


<a id="vol-controls"></a>

### VOL-CONTROLS · Rolling, EWMA, HAR and strict GARCH benchmarks

*Oct 29, 2026 · executed with prior blocked attempts*

Could simple volatility estimates explain magnitude skill? Matched 80,260 observations, four yearly folds and global vs intra/overnight calibration. Rolling20/60/expanding, EWMA squared/folded normal, EWMA absolute and HAR compared first. Raw HAR beat raw neural MSE, whereas calibrated HAR trailed S2-C. ROLL60 was strongest classical IC (.318690). GARCH initially lacked a dependency; after resolution 557/560 admissible, three COP unit-root boundaries. A separate uniform constrained α+β≤.999 specification completed 560/560; calibrated GARCH MSE trailed S2-C 3.7736% global/4.1538% IO, IC .307433. Calibration family and target matter to the comparison.

[FINAL_REPORT.md](../reports/experiments/hf20_s9_mag_garch_strict999_2026-10-29/FINAL_REPORT.md) · [annual_metrics.csv](../reports/experiments/hf20_s9_mag_garch_strict999_2026-10-29/annual_metrics.csv) · [garch_constraints_verification.json](../reports/experiments/hf20_s9_mag_garch_strict999_2026-10-29/garch_constraints_verification.json) · [2026-10-29_205941_hf20_garch_strict999_completion.md](../reports/codex_sessions/2026-10-29_205941_hf20_garch_strict999_completion.md)


<a id="t0-t2"></a>

### T0-T2 · Raw-return ranking versus ex-ante risk-normalized targets

*Oct 29, 2026 · executed with initial partial*

Was weak signed ranking a target choice? Original native M2 risk left 83/4,013 full origins and none in F24. T1 indicators were available on the full panel, but sparse T0/T2 could not answer the four-year question. A repaired, predefined HIST4-SHRINK20-252 proxy covered all roles. Eight final ridge fits and 24 inner solves gave raw IC −.003835, direct normalized IC −.001422 and raw prediction divided by risk −.003660. Keep raw ordering primary; proposed N1 residual neural fit deprioritized. Distinct from the November trading T1–T6.

[REPORT.md](../reports/experiments/hf20_t0_t2_repair_2026-10-29_v2/REPORT.md) · [METRICS.csv](../reports/experiments/hf20_t0_t2_repair_2026-10-29_v2/METRICS.csv) · [CHECKS.json](../reports/experiments/hf20_t0_t2_repair_2026-10-29_v2/CHECKS.json) · [2026-10-29_hf20_t0_t2_repair.md](../reports/codex_sessions/2026-10-29_hf20_t0_t2_repair.md)


<a id="replication"></a>

### REPLICATION · Clean-room extraction, independent modeling and adjudication

*Nov 2–3, 2026 · completed; material methodological mismatch*

Phase 1 sealed the original results and extracted a behavioral spec. Phase 2 independently rebuilt the modeling layer on audited inherited preprocessing, froze forecasts, and recovered report exports. Phase 3 accepted qualified metadata/access exceptions before comparison. Labels, role arrays, seed initialization and selected epochs 8/13/22/17 matched. COP masking after floor estimation and an extra Q2 volume-regime guard changed all eight fitted recipes. There were 390 pair-order changes; all 15 headline numeric screens passed. Near-equal MSE/MAE/IC does not establish method parity, an independent raw-data pipeline, or live-causal validity.

[PHASE3_FINAL_REVIEW.md](../replication/phase3/authorized_historical_comparison_v1/PHASE3_FINAL_REVIEW.md) · [ORIGINAL_VS_INDEPENDENT_METRICS.csv](../replication/phase3/authorized_historical_comparison_v1/ORIGINAL_VS_INDEPENDENT_METRICS.csv) · [PHASE2_FROZEN_MANIFEST.json](../replication/phase2/PHASE2_FROZEN_MANIFEST.json)


## Directional trading, sizing and original freezes


<a id="trade-engine"></a>

### TRADE-ENGINE · Original signal, physical accounts, sources and next-valid execution

*Nov 8–10, 2026 · engineering holds then executed exploratory*

Could an unsigned magnitude forecast size separately signed trades after actual modeled frictions? Stage 0–2 built signal clocks, forecasts and prefix risk references. V2 found 131,111 original forecasts/140,280 opportunities and 87,557 matched control keys. V3 handled dividends/splits but MRK/OGN and unknown payer-years blocked release. V4 failed the June AVGO exact-bar execution check. V5 waited for a bounded valid subsequent bar and fixed a Decimal spin-off assertion. Baseline plus 23 sensitivities, eight books per scenario and 1,005 sessions. From $100k, matched baseline EQUAL/ROLLING/EWMA/S2C terminal NAV was $2,222.13/$1,840.62/$2,008.24/$1,926.90. Friction and repeated trading dominated; changing risk input did not rescue the engine.

[STAGE35_V5_FINAL_HANDOFF.md](../trading/track2/stage35/final_backtest_v5/STAGE35_V5_FINAL_HANDOFF.md) · [BACKTEST_SCENARIO_GRID_V5.json](../trading/track2/stage35/final_backtest_v5/BACKTEST_SCENARIO_GRID_V5.json) · [2026-11-09_204000_track2_final_backtest_v4_hold.md](../reports/codex_sessions/2026-11-09_204000_track2_final_backtest_v4_hold.md)


<a id="rapid-v1"></a>

### RAPID-V1 · Eighteen independent directional signals

*Nov 10, 2026 · executed exploratory*

Develop direction independently of predicted magnitude. Nine micro M01–M09 and nine retail R01–R09 signals were evaluated on 2021–24 at their native fixed exits and funding rules. 18/18 lost after modeled costs: least-negative micro M01 −$5,843, retail R07 −$1,439. Source pilots and accounting passed. This drove holding/friction and exit tests rather than a claim of signed LSTM alpha.

[RAPID_V1_SCREEN_HANDOFF.md](../trading/track2/rapid_v1/RAPID_V1_SCREEN_HANDOFF.md) · [SUMMARY_18_STRATEGIES.csv](../trading/track2/rapid_v1/runs/rapid-v1-defaults-20261110-r1/results/SUMMARY_18_STRATEGIES.csv) · [RUN_COMPLETION_20261110T220903192401Z.json](../trading/track2/rapid_v1/runs/rapid-v1-defaults-20261110-r1/RUN_COMPLETION_20261110T220903192401Z.json)


<a id="rapid-v2v3"></a>

### RAPID-V2V3 · Holding periods, dynamic exits and risk budgets

*Nov 10, 2026 · executed exploratory*

V2 reconciled H100 to V1 and completed 108 comparison cells including 90 new funded cases. H85/H70 improved net for 13/18 and 14/18. Three positive fixed cases: M04/T480, R07/D3 and R07/D5. V3 ran one dynamic rule per signal and three risk budgets, 54 funded books. Only R01 conservative (+$10,488.39) and R07 conservative (about +$117) were positive. Later reference-price marks were conditional ex-post diagnostics, not reinvested portfolios.

[V3_SCREENING_ASSESSMENT.md](../trading/track2/rapid_v3_dynamic/V3_SCREENING_ASSESSMENT.md) · [HEADROOM_PAIRED_CONTRASTS.csv](../trading/track2/rapid_v2_diagnostics/runs/rapid-v2-20261110-r1/analysis/HEADROOM_PAIRED_CONTRASTS.csv) · [RAPID_V2_CONTENT_MANIFEST.json](../trading/track2/rapid_v2_diagnostics/RAPID_V2_CONTENT_MANIFEST.json) · [2026-11-10_track2_rapid_v3_dynamic.md](../reports/codex_sessions/2026-11-10_track2_rapid_v3_dynamic.md)


<a id="exit-audit"></a>

### EXIT-AUDIT · R01 deep dive, all-18 exit audit and targeted variants

*Nov 10, 2026 · saved diagnostics and executed comparisons*

R01 profit was concentrated in a subset of long outcomes. For 54 V3 books the exit audit found 474,109/474,354 post-exit price marks on 158,118 signed portions. Selected exit/confirmation ideas then received 13 independent funded paths (six treatments, seven exact controls). R01 reserve and M05 confirmation improved both primary endpoints, R07 weak with low support, M04/M03 failed criteria, M01 was an explicit identity. Ex-post price paths omit funding and displacement.

[FINAL_DIAGNOSTICS_HANDOFF.md](../trading/track2/rapid_final_diag_v1/FINAL_DIAGNOSTICS_HANDOFF.md) · [PAIRED_OPPORTUNITY_AND_EXIT_DIVERGENCE.csv](../trading/track2/rapid_final_diag_v1/analysis_01/PAIRED_OPPORTUNITY_AND_EXIT_DIVERGENCE.csv) · [FINAL_DIAGNOSTIC_CONTENT_MANIFEST.json](../trading/track2/rapid_final_diag_v1/FINAL_DIAGNOSTIC_CONTENT_MANIFEST.json) · [2026-11-10_track2_rapid_r01_deep_dive.md](../reports/codex_sessions/2026-11-10_track2_rapid_r01_deep_dive.md)


<a id="final3"></a>

### FINAL3 · First five-candidate slate, three selected directional policies and risk attribution

*Nov 10–11, 2026 · earlier freeze and saved diagnostics*

From five archived directional books a fixed rubric picked F1/R01-A, F4/R07-PERSIST and F3/M04-T480. Removing the top two contributing names arithmetically made all selected parents negative. Twelve MATCHED and twelve ATTAINABLE views (three reused parents) compared EQUAL, rolling, EWMA and S2-C. Helpful for sparse R07, modest loss reduction for R01, harmful to M04. Later attribution found no general risk advantage, and R07 drawdown advantage vanished under mean exposure scaling. Visualization of the matched trades added no new experiment.

[FINAL_DIRECTIONAL_AND_SIZING_HANDOFF.md](../trading/track2/final_directional_slate_v1/FINAL_DIRECTIONAL_AND_SIZING_HANDOFF.md) · [FOUR_ARM_S2C_SIZING_RESULTS.csv](../trading/track2/final_directional_slate_v1/FOUR_ARM_S2C_SIZING_RESULTS.csv) · [RUN_RECEIPT.json](../trading/track2/final_directional_slate_v1/runs/sizing-attainable-20261110-r1/RUN_RECEIPT.json) · [2026-11-11_track2_final3_risk_attribution.md](../reports/codex_sessions/2026-11-11_track2_final3_risk_attribution.md)


<a id="options"></a>

### OPTIONS · Track 3 free observed and model-priced options pilot

*Nov 11, 2026 · partial observed; completed scenario study*

Can forecast movement support a long-option package after premiums and trading costs? The free observed branch had trades/bars on 341 series over Jul–Nov 2024 and no historical bid/ask. Unpriced witnesses and seven held noncash T books prevent a full historical P&L verdict. Eight noncash M books plus cash controls used modeled prices: primary A 32 packages net −$4,700.54, B 17 net −$2,185.91. Model pricing cannot establish executable option returns or IV edge.

[VALIDATION_AND_LIMITATIONS.md](../trading/track3/options_s2c_free_pilot_v1/VALIDATION_AND_LIMITATIONS.md) · [DATA_COVERAGE_BY_STOCK_MONTH.csv](../trading/track3/options_s2c_free_pilot_v1/DATA_COVERAGE_BY_STOCK_MONTH.csv) · [RUN_RECEIPT.json](../trading/track3/options_s2c_free_pilot_v1/runs/m-full-01/RUN_RECEIPT.json) · [2026-11-11_track3_s2c_free_options_pilot.md](../reports/codex_sessions/2026-11-11_track3_s2c_free_options_pilot.md)


<a id="high-exposure"></a>

### HIGH-EXPOSURE · Two high-exposure books, source veto diagnosis and 60% redesign

*Nov 11, 2026 · executed and diagnosed*

Test more persistent micro and multi-day exposure. Original corrected he-r4 ran two strategies × four sizing controls; gross averaged about 9% against 80/90% aspirations. Stage A found classical source-scale gaps blocked 1,799/2,003 micro and 995/998 long events; extra wait alone admitted none. Stage B's revised source/60% design ran eight books: 1,900 micro and 901 long admissions, long mean gross ~58%, micro ~44% missed 45% floor. All eight lost money. More deployable capital did not supply direction.

[README.md](../trading/track2/stage_b_60pct_source_repair_v1/sb60-20261111-r1/README.md) · [LULL_PAIRED_DIFFERENCES.csv](../trading/track2/stage_b_60pct_source_repair_v1/sb60-20261111-r1/LULL_PAIRED_DIFFERENCES.csv) · [RUN_RECEIPT.json](../trading/track2/stage_b_60pct_source_repair_v1/sb60-20261111-r1/RUN_RECEIPT.json) · [2026-11-11_221411_stage_b_60pct_source_repair_eight_books.md](../reports/codex_sessions/2026-11-11_221411_stage_b_60pct_source_repair_eight_books.md)


<a id="screen80"></a>

### SCREEN80 · Twenty 60%-focused rules, calendar correction and incremental sizing

*Nov 11–12, 2026 · executed; corrected r2*

Twenty micro/multiday rules × EQUAL/rolling/EWMA/S2-C. r1 reconciled financials but mishandled unsupported afternoon slots near early closes; is2c-20261112-r2 is the corrected 80-book result. Across 60 pairings, S2-C improved net 19 times (7/20 vs equal, 7/20 vs rolling, 5/20 vs EWMA). Six multi-control, three single-control, eleven no-benefit tiers. Incremental wins can be loss reductions. Bin-net and Stage 6 remained held; fixed-cost/top-name sensitivities unexecuted.

[ACTUAL_FINDINGS.md](../trading/track2/incremental_s2c_screen_v1/runs/is2c-20261112-r2/ACTUAL_FINDINGS.md) · [ANNUAL_PAIRED_DELTAS.csv](../trading/track2/incremental_s2c_screen_v1/runs/is2c-20261112-r2/ANNUAL_PAIRED_DELTAS.csv) · [2026-11-12_034556_incremental_s2c_screen_calendar_correction_final.md](../reports/codex_sessions/2026-11-12_034556_incremental_s2c_screen_calendar_correction_final.md)


<a id="lit-t1-t6"></a>

### LIT-T1-T6 · Magnitude-conditioned trading mechanisms from literature

*Nov 12, 2026 · executed with T6 data hold*

The audit screened 18 papers for implementable uses of unsigned movement. T1 no-trade/retention, T2 conditional sign, T3 four classes, T4 volatility overlay, T5 downside-risk benchmark and T6 options spread. Fifteen new funded accounts: six T1, three T4, three T5 on 2021–24 and three signed-model accounts on 2022–24. Twelve frozen controls reused; nine CPU classifier fits, no new LSTM. All 15 accounts lost. T6 lacked legitimate option inputs; no options P&L from this family.

[RUN_REPORT.md](../reports/experiments/hf20_literature_rapid_20261112_766912862099/RUN_REPORT.md) · [PAIRED_DELTAS.csv](../reports/experiments/hf20_literature_rapid_20261112_766912862099/PAIRED_DELTAS.csv) · [LOCKED_CONFIG.json](../reports/experiments/hf20_literature_rapid_20261112_766912862099/LOCKED_CONFIG.json) · [2026-11-12_182052_hf20_literature_rapid_t1_t6.md](../reports/codex_sessions/2026-11-12_182052_hf20_literature_rapid_t1_t6.md)


<a id="hybrid216"></a>

### HYBRID216 · Forty-ID hybrid roster, amended source registry and B/C exit screen

*Nov 12–13, 2026 · initial hold then executed exploratory*

A new screen combined existing native signals, F4/W1/W2 selection and B versus C exits. A missing mandatory partner specification stopped G0 at zero of 240. Amendment preserved missing-model and unavailable-clock lanes. 36 source-valid IDs × 3 cadences × 2 exits = 216 actual accounts. M09/R08 HOLD_TIME, T2/T3 HOLD_MODEL. B uses native trailing risk, C adds forecast rank to the stop. 48 positive and 168 negative; C won 54/108 pairs. Best BN-D04 W1-C +$11,960.32; worst R02 F4-B −$21,614.20. No unconditional C benefit.

[SCREEN_SUMMARY.md](../reports/experiments/hf20_hybrid_40x3x2_v02_g0amend_20261113_r3/SCREEN_SUMMARY.md) · [ALL_ACCOUNT_SCORES.csv](../reports/experiments/hf20_hybrid_40x3x2_v02_g0amend_20261113_r3/ALL_ACCOUNT_SCORES.csv) · [LANE_STATUS.csv](../reports/experiments/hf20_hybrid_40x3x2_v02_g0amend_20261113_r3/LANE_STATUS.csv)


<a id="sizing648"></a>

### SIZING648 · Equal, rolling and EWMA controls on the original hybrid screen

*Nov 13, 2026 · executed exploratory*

Were apparent returns explained by sign/cadence/stop or by the LSTM size? Reused and reconciled all 216 S2-C accounts; added 648 independently funded four-year control books. S2-C won net 128/216 vs equal, 126/216 vs rolling, 64/216 vs EWMA. Of 28 groups beating all three, only six were profitable. None dominated all three on net, Sharpe, Sortino, DD and ES95 together. Earlier restart/resource-stopped packets are technical history, not additional independent screens.

[BASELINE_SCREEN_SUMMARY.md](../reports/experiments/hf20_hybrid_36x6_3classical_weight_controls_20261113_r4/BASELINE_SCREEN_SUMMARY.md) · [PAIRED_S2C_VS_3_CONTROLS.csv](../reports/experiments/hf20_hybrid_36x6_3classical_weight_controls_20261113_r4/PAIRED_S2C_VS_3_CONTROLS.csv) · [FROZEN_BASELINE_CONTRACT.json](../reports/experiments/hf20_hybrid_36x6_3classical_weight_controls_20261113_r4/FROZEN_BASELINE_CONTRACT.json)


<a id="old-freeze"></a>

### OLD-FREEZE · Original bounded shortlist, integrity stop and five-policy freeze

*Nov 19, 2026 · earlier frozen results*

The earlier 864 accounts showed weak shorts (195/216 original two-sided books had nonpositive short price P&L). A mixed-year action annotation exposed a prohibited qualitative 2025 outcome. v1.1 interrupted BASE replay, zero new funded accounts/finalists. Under the v1.2 access amendment, 10 native/cadence choices × B/C × six interventions produced 120 new books versus 20 archived BASE. 114 finished positive. H2 short stop intercept 1.55 from 308/1,318 supported follow-throughs. Five chosen: BN-D04 W1-C S1, M05 F4-B J1, MICRO-CROSS-60 W2-B L2, M04 F4-B BASE, BN-D05 F4-B H1. This is the pre-repair freeze.

[FINAL_FIVE_SELECTION_AUDIT.md](../runs/hf20_final_p1_v1_2_recovery/FINAL_FIVE_SELECTION_AUDIT.md) · [NEW_VARIANT_ACCOUNT_SCORES.csv](../runs/hf20_final_p1_v1_2_recovery/NEW_VARIANT_ACCOUNT_SCORES.csv) · [FINAL_FIVE_FREEZE.json](../runs/hf20_final_p1_v1_2_recovery/FINAL_FIVE_FREEZE.json) · [2026-11-19_144000_hf20_prompt1_v12_five_frozen.md](../reports/codex_sessions/2026-11-19_144000_hf20_prompt1_v12_five_frozen.md)


<a id="old-later"></a>

### OLD-LATER · Evaluation of the original five and transferred F24 forecasts

*Nov 19, 2026 · executed retrospective*

Sealed F24 and original five were applied with frozen preprocessing and calibration. Five continuous and five fresh-Q1 S2-C accounts plus 30 registered classical paths. In 2025 only MICRO-CROSS gained (+$1,231.58); BN-D04 stayed in cash. All five lost in Q1 2026 under both conventions. Continuous 15-month results ranged −$2,809.93 to −$44.85. A 2026 Merck dividend response arrived after freeze but before the 2025 seal, in addition to the earlier annotation. The word independent in the prompt does not establish an untouched test.

[EXECUTIVE_SUMMARY.md](../runs/hf20_final_p2_frozen_five_v1_0/EXECUTIVE_SUMMARY.md) · [ANNUAL_AND_MONTHLY.csv](../runs/hf20_final_p2_frozen_five_v1_0/ANNUAL_AND_MONTHLY.csv) · [FINAL_FIVE_FREEZE.snapshot.json](../runs/hf20_final_p2_frozen_five_v1_0/FINAL_FIVE_FREEZE.snapshot.json) · [2026-11-19_153500_hf20_prompt2_frozen_five.md](../reports/codex_sessions/2026-11-19_153500_hf20_prompt2_frozen_five.md)


<a id="old-diag"></a>

### OLD-DIAG · Forecast accuracy versus original policy outcomes

*Nov 19, 2026 · saved diagnostics*

Reconciled 5,025 development account-days, original trades, model coverage, risk sizing, stops, native vetoes and period attribution. On 34,260 and 8,415 labeled later observations, frozen F24 beat the matched stock/slot b in squared error by 19.07% and 17.26%. Mean origin IC .292 then .259 vs .333 development (descriptive row-panel convention). Extreme realized moves were systematically undercalled. Of 333 continuous closes with unique clocks, 332 lasted longer than the model horizon. BN-D04 dormancy despite high forecast availability prompted the source-gap investigation. The presentation ZIP mirrors an older lineage.

[LSTM_FORECAST_EVALUATION.md](../runs/hf20_final_five_presentation_and_lstm_diagnostics_v1_1/LSTM_FORECAST_EVALUATION.md) · [PERIOD_SCORECARD.csv](../runs/hf20_final_five_presentation_and_lstm_diagnostics_v1_1/tables/PERIOD_SCORECARD.csv) · [HANDOFF_QA.json](../runs/hf20_final_five_presentation_and_lstm_diagnostics_v1_1/HANDOFF_QA.json) · [2026-11-19_234000_hf20_five_presentation_diagnostics.md](../reports/codex_sessions/2026-11-19_234000_hf20_five_presentation_diagnostics.md)


## Point-in-time repairs, final policy freeze and retrospective diagnostics


<a id="pit-r0-r3"></a>

### PIT-R0-R3 · Source-gap forensics and first funded repair replay

*Nov 25, 2026 · executed on original five*

A single missing minute could veto whole-day high/low, a 14-day ATR, a 20-session channel and then the ten-name cross-section. R0 is archived behavior; strict exact-source R1 reproduced it. R2 admitted only prior genuine extrema of 390-minute sessions with ≥385 valid minutes, both anchors and maximum missing run two. R3 added a bounded past-only EWMA close-return ATR estimate and a neutral fallback for missing protective exit momentum; genuine six-hour entry confirmation stayed mandatory. A masked-complete reference study checked approximation error. 2020 warm-up, expanding development calibration; later coefficient 1.8711293582534443 from 14,932 earlier pairs. Ten R0 verification paths and 30 modified paths (15 continuous/15 fresh). BN-D04 recovered 51/52 missing weekly quorums in 2025. Continuous long/short openings rose 242/126 → 520/371 → 601/426 (R0/R2/R3). Drawdowns increased for all five and only BN-D04 had positive combined modified net. Source coverage recovery did not establish better signals.

[FEATURE_TREATMENTS_LOCK.json](../runs/hf20_pit_feature_repair_2021_2026_v2_0/FEATURE_TREATMENTS_LOCK.json) · [RESULTS_AND_LIMITATIONS.md](../runs/hf20_pit_feature_repair_2021_2026_v2_0/RESULTS_AND_LIMITATIONS.md) · [ACCOUNT_COMPARISON.csv](../runs/hf20_pit_feature_repair_2021_2026_v2_0/ACCOUNT_COMPARISON.csv) · [FEATURE_APPROXIMATION_ERROR.csv](../runs/hf20_pit_feature_repair_2021_2026_v2_0/FEATURE_APPROXIMATION_ERROR.csv)


<a id="r3-screen"></a>

### R3-SCREEN · Repaired development screen and mechanical shortlist

*Nov 25, 2026 · executed exploratory development*

With the R3 store fixed, reassess all 36 valid native algorithms across F4/W1/W2 and B/C exits on 1,005 sessions of 2021–24. Each book began with $100k. All 216 made at least 40 openings, 42 were profitable. Mechanical shortlist in order: R07 W2, BN-D04 W2, M04 F4, BN-D05 W2, BN-M02 F4, BN-M05 F4, M06 F4, MICRO-CROSS-60 W2, R03 W2, M05 F4. Cadence was locked once per native ID. This was a new screen on modified inputs, not a carry-forward of the old five.

[DEVELOPMENT_RESULTS.md](../runs/hf20_r3_full_reselection_36_120_five_later_v1_0/DEVELOPMENT_RESULTS.md) · [SCREEN_216_ACCOUNT_SCORES.csv](../runs/hf20_r3_full_reselection_36_120_five_later_v1_0/SCREEN_216_ACCOUNT_SCORES.csv) · [MASTER_SEARCH_CONTRACT.json](../runs/hf20_r3_full_reselection_36_120_five_later_v1_0/MASTER_SEARCH_CONTRACT.json) · [2026-11-25_111000_hf20_r3_full_reselection.md](../reports/codex_sessions/2026-11-25_111000_hf20_r3_full_reselection.md)


<a id="r3-freeze"></a>

### R3-FREEZE · Bounded interventions and final five

*Nov 25, 2026 · final frozen policies*

Ten locked IDs × two exits × H1/H2/L1/L2/S1/J1, 120 funded variants and 20 matching BASE references. H2/J1 used a single short ATR intercept 1.55, set from 339/1,395 supported favorable short-stop outcomes. Four inapplicable L1 books reproduced BASE. 117 variants finished positive. Paired annual materiality, development ranking and a two-per-family cap qualified winners; R03 was family-limited. Final five in lock order: R07 W2-B J1, BN-D04 W2-B L2, M05 F4-B J1, M06 F4-B L2, BN-M02 F4-B L2. See policy definitions and the monetary record below. Freeze SHA-256 474961935cd26035840f76a388e451cf7b208ed189681af8342a785731a65b20.

[NEW_FIVE_SELECTION_AUDIT.md](../runs/hf20_r3_full_reselection_36_120_five_later_v1_0/NEW_FIVE_SELECTION_AUDIT.md) · [VARIANT_120_ACCOUNT_SCORES.csv](../runs/hf20_r3_full_reselection_36_120_five_later_v1_0/VARIANT_120_ACCOUNT_SCORES.csv) · [NEW_FIVE_FREEZE.json](../runs/hf20_r3_full_reselection_36_120_five_later_v1_0/NEW_FIVE_FREEZE.json) · [2026-11-25_111000_hf20_r3_full_reselection.md](../reports/codex_sessions/2026-11-25_111000_hf20_r3_full_reselection.md)


<a id="r3-later"></a>

### R3-LATER · Funded evaluation of the repaired five

*Nov 25, 2026 · frozen-policy retrospective replay*

Five separately funded $100k books Jan 2 2025–Mar 31 2026, plus five fresh Q1 2026 paths. Same native algorithms, budget, source treatment, physical broker and original F24 forecasts. Three continuous accounts positive; all five short-side contributions negative. R07 was sparse (eight openings, none fresh Q1), M05 lost most, BN-M02 reversed from a losing 2025 to a positive carried Q1. The five independent books together lost $3,537.21 after $10,358.55 costs on $500,000. Carried Q1 is a slice of the continuous path. See exact-by-period score table. Both periods were previously inspected.

[EXECUTIVE_SUMMARY.md](../runs/hf20_r3_full_reselection_36_120_five_later_v1_0/EXECUTIVE_SUMMARY.md) · [REPLAY_ANNUAL_QUARTER.csv](../runs/hf20_r3_full_reselection_36_120_five_later_v1_0/REPLAY_ANNUAL_QUARTER.csv) · [CONTINUOUS_2025_YEAR.json](../runs/hf20_r3_full_reselection_36_120_five_later_v1_0/CONTINUOUS_2025_YEAR.json) · [2026-11-25_111000_hf20_r3_full_reselection.md](../reports/codex_sessions/2026-11-25_111000_hf20_r3_full_reselection.md)


<a id="r3-attr"></a>

### R3-ATTR · Final-five accounting, trade paths and failure mechanisms

*Nov 25, 2026 · completed retrospective diagnostics*

Forty-five funded period scorecards, matched cost/side bridges, marked positions, entry funnels, stop/excursion and later event cohorts. There were 71 missing-input first rejections in 1,028 later attempts; none first failed on ATR. M05 shorts lost about $5,278, longs $49; 70/116 mature short openings had nonpositive signed ten-session movement. AMD supplied 94.8% of R07 positive ticker contribution. Censoring, shared exposures and outcome-conditioned cohorts limit explanations of causes.

[LATER_FAILURE_MECHANISMS.md](../runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0/LATER_FAILURE_MECHANISMS.md) · [FUNDED_ACCOUNT_PERIOD_SCORECARD.csv](../runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0/standard_analytics/tables/FUNDED_ACCOUNT_PERIOD_SCORECARD.csv) · [STAGE_STATUS.json](../runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0/STAGE_STATUS.json)


<a id="r3-sizing"></a>

### R3-SIZING · Repaired five versus classical sizing in the later period

*Nov 25, 2026 · completed retrospective controlled replays*

Fix direction, clocks, exits and costs, vary only the sizing input across EQUAL, rolling risk, EWMA risk and original S2-C. Compare independently funded continuous and fresh accounts with reconciled parent paths. S2-C beat equal on net for 4/5, rolling for 2/5, EWMA for 2/5. No policy beat all controls. EWMA had lower average gross, drawdown and ES95 on all five. E.g. BN-M02 under rolling gained $2,562 vs $1,474 under S2-C. Common candidate support can still lead to different funded openings. Gross-exposure differences confound simple risk comparisons.

[SLIDE_READY_FINDINGS.md](../runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0/extensions/lstm_vs_sizing_baselines_2025_2026_v1_0/SLIDE_READY_FINDINGS.md) · [BASELINE_VS_S2C_PAIRED_DELTAS.csv](../runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0/extensions/lstm_vs_sizing_baselines_2025_2026_v1_0/BASELINE_VS_S2C_PAIRED_DELTAS.csv) · [QA_RECEIPTS.json](../runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0/extensions/lstm_vs_sizing_baselines_2025_2026_v1_0/QA_RECEIPTS.json)


<a id="r3-state"></a>

### R3-STATE · Market-state dependence, long versus short

*Nov 25, 2026 · completed retrospective attribution*

USA500 and SPY archives end in June 2025. Use the known prior-close equal-dollar HF20 survivor price index across 311 later dates, warm-up from Oct 2024. Fixed direction, trend efficiency, relative volatility and lag-correlation states; distinguish entry cohort, daily holding state and ex-post forward returns. 624/860 continuous episodes changed direction state while held. BN-M02 earned $7,325 long on neutral holding days versus −$3,664 short. Lag-one classification gave four reversal-like, three continuation-like and 304 inconclusive sessions. Short samples and correlated stocks rule out a transferable regime switch or a new selection rule.

[WHEN_WE_WON_WHEN_WE_LOST.md](../runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0/extensions/market_state_2025_2026_v1_0/WHEN_WE_WON_WHEN_WE_LOST.md) · [ENTRY_STATE_EPISODE_SCORECARD.csv](../runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0/extensions/market_state_2025_2026_v1_0/account_tables/ENTRY_STATE_EPISODE_SCORECARD.csv) · [STAGE_STATUS.json](../runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0/extensions/market_state_2025_2026_v1_0/STAGE_STATUS.json)

## Frozen predictor and portfolio tables

### What was frozen

The original S2-C C-A consumes a per-stock sequence of 48 hourly FT16 vectors. A single H32 LSTM feeds a dropped final hidden state, followed by a clock-aware magnitude readout; the seven slot flags, remaining trading minutes, cross-session indicator and calendar gap are deterministic. The three signed linear auxiliary heads are used in training. Seed 42, 6,572 parameters, 0.10 head dropout, independent annual selector and fresh restricted refit. The selector minimizes the main transformed magnitude loss, with a 0.1% qualifying improvement, 12 minimum epochs, patience 10 and maximum 60. Each restricted encoder is calibrated on the following pre-evaluation October–December. Selected epochs F21/F22/F23/F24 were 8/13/22/17. The operational transfer chose the latest eligible F24 weights. Training ended 2023-09-29 and the last calibration label matured at 19:32 UTC on 2023-12-29. Prefix scale 0.00617444719514992; intraday/overnight C3 factors 1.116060942657516 and 1.1827459536995002. The original checkpoint SHA-256 is `ccab2dad08dabf7cb3aad9e05faed1699dbb5f95a739d6d5fc17a92426700852`. The independent replica was not substituted in trading.

[S2C_CA_PROTOCOL.json](../reports/experiments/hf20_s9_mag_stage2_s2c_ca_2026-10-28/S2C_CA_PROTOCOL.json) · [fit_summary.csv](../reports/experiments/hf20_s9_mag_stage2_s2c_ca_2026-10-28/fit_summary.csv) · [FORECAST_READYNESS_AND_VINTAGE.json](../runs/hf20_final_p2_frozen_five_v1_0/FORECAST_READYNESS_AND_VINTAGE.json)

### Original scientific results on complete twenty-stock cross-sections

Stock → origin → session → year weighting. EQ is an equal-year summary. Absolute log-return units for MAE and squared units for MSE. Top four measures cross-sectional magnitude retrieval. Values below retain the precision in the original CSV.

| Fold/year | Stock rows | Sessions | Origins | Raw MAE | Raw MSE | Magnitude IC | Top four |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2021 | 19100 | 188 | 955 | 0.006384710301760072 | 8.257578687077614e-05 | 0.32746071142796407 | 0.397938829787234 |
| 2022 | 23600 | 210 | 1180 | 0.008314501580964804 | 0.00014576497206830334 | 0.3517644970956059 | 0.43367063492063535 |
| 2023 | 17740 | 187 | 887 | 0.005981576476395204 | 8.614824508377709e-05 | 0.32630073404332477 | 0.42264769544181297 |
| 2024 | 19820 | 208 | 991 | 0.006343595656034047 | 0.00011170366735422022 | 0.3194179649200779 | 0.46430574633699645 |
| EQ | 80260 | 793 | 4013 | 0.006756096003788532 | 0.0001065481678442692 | 0.33123597687174317 | 0.4296407266216697 |


[metrics.csv](../reports/experiments/hf20_s9_mag_stage2_s2c_ca_2026-10-28/metrics.csv) · rows `scope=FULL, arm=S2C-C3`.

### Descriptive transfer and historical comparison

Here each labeled stock observation has equal weight for level errors. Rank IC averages eligible contemporaneous cross-sections. Counts and metrics are directly transcribed from the stored table. The 2025 and Q1 2026 rows are components of the later pooled row. “Development” combines the four historical scientific vintages; F24 supplied all later predictions.

| Window | Rows | Defined ICs | MAE | MSE | Bias (forecast − observed) | Mean IC | Tail-miss fraction |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2024 | 19820 | 991 | 0.0064766971880583805 | 0.00011526213950824467 | 0.00015514435590913508 | 0.31480490633865266 | 0.9582772543741588 |
| 2025 | 34260 | 1737 | 0.007237520070023608 | 0.00013556101749884693 | -0.00018558263631475685 | 0.29156363305448957 | 0.9039030159668835 |
| 2026 | 8415 | 423 | 0.007236617270942308 | 0.00011420761209240671 | -0.0003193778780585648 | 0.2594842341565219 | 0.9912087912087912 |
| Development | 80260 | 4013 | 0.006961140333745315 | 0.00011196351637481664 | 9.110947922131671e-05 | 0.33326715216600744 | 0.9163967106902566 |
| Later pooled | 42675 | 2160 | 0.007237342048833938 | 0.00013135038114277912 | -0.00021196545902768343 | 0.2852814174369709 | 0.9224137931034483 |


[LSTM_FORECAST_METRICS_BY_PERIOD.csv](../runs/hf20_final_five_presentation_and_lstm_diagnostics_v1_1/tables/LSTM_FORECAST_METRICS_BY_PERIOD.csv) · [LSTM_MATCHED_MAGNITUDE_BASELINES.csv](../runs/hf20_final_five_presentation_and_lstm_diagnostics_v1_1/tables/LSTM_MATCHED_MAGNITUDE_BASELINES.csv) · [LSTM_FORECAST_EVALUATION.md](../runs/hf20_final_five_presentation_and_lstm_diagnostics_v1_1/LSTM_FORECAST_EVALUATION.md)

### Repaired-data five, official funded dollars

Each policy started with $100,000. Development covers 1,005 sessions in 2021–24. Calendar 2025 covers 250 sessions, and Q1 2026 covers 61. Continuous spans 311 sessions. Each fresh Q1 account starts with new cash; carried Q1 inherits December inventory, claims and cash. All net dollars include modeled costs and marked open positions. Dollar values are shown to cents; the source preserves fractional-cent accruals.

| Frozen account | Development $ | 2025 $ | Q1 carried $ | Continuous $ | Q1 fresh $ |
| --- | --- | --- | --- | --- | --- |
| R07_W2-B_J1 | 4,252.55 | 609.64 | 59.12 | 668.76 | 0.00 |
| BN-D04_W2-B_L2 | 10,562.53 | -719.56 | 318.14 | -401.41 | 25.89 |
| M05_F4-B_J1 | 13,400.77 | -4,219.90 | -1,107.86 | -5,327.76 | -1,857.70 |
| M06_F4-B_L2 | 8,849.78 | 97.28 | -47.82 | 49.47 | -707.12 |
| BN-M02_F4-B_L2 | 10,204.07 | -1,291.24 | 2,764.97 | 1,473.73 | 505.83 |


| Continuous account | Openings | Long net $ | Short net $ | Costs $ | Mean gross | Sharpe | Max DD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R07_W2-B_J1 | 8 | 741.65 | -72.89 | 139.27 | 1.78% | 0.3763 | 0.95% |
| BN-D04_W2-B_L2 | 152 | 2,870.85 | -3,272.26 | 1,841.23 | 21.85% | -0.0719 | 3.63% |
| M05_F4-B_J1 | 225 | -49.48 | -5,278.28 | 2,897.48 | 30.30% | -0.9711 | 7.80% |
| M06_F4-B_L2 | 183 | 4,979.77 | -4,930.30 | 2,113.11 | 23.60% | 0.0295 | 3.27% |
| BN-M02_F4-B_L2 | 292 | 7,547.38 | -6,073.64 | 3,367.46 | 38.73% | 0.2756 | 4.38% |


[NEW_FIVE_FREEZE.json](../runs/hf20_r3_full_reselection_36_120_five_later_v1_0/NEW_FIVE_FREEZE.json) · [VARIANT_120_ACCOUNT_SCORES.csv](../runs/hf20_r3_full_reselection_36_120_five_later_v1_0/VARIANT_120_ACCOUNT_SCORES.csv) · [REPLAY_ANNUAL_QUARTER.csv](../runs/hf20_r3_full_reselection_36_120_five_later_v1_0/REPLAY_ANNUAL_QUARTER.csv) · [REPLAY_2025_Q1_2026_ACCOUNT_SCORES.csv](../runs/hf20_r3_full_reselection_36_120_five_later_v1_0/REPLAY_2025_Q1_2026_ACCOUNT_SCORES.csv)

### How the five obtained direction and size

R07 buys or shorts a low-volatility channel breakout. BN-D04 scores the last close within its prior 20-session channel. M05 trades a five-basis-point breakout of the completed opening half hour. M06 measures same-slot standardized one-hour return relative to leave-one-out peers. BN-M02 equally blends normalized gap and opening return. The 10:35 ET selection runs every fourth exchange session (F4) or first session every other ISO week (W2). All five chose the B trailing stop. J1 adds genuine six-hour peer-relative confirmation, long/short ATR intercepts 2.85/1.55 and base notionals 7.5%/6%. L2 uses 2.85/1.80 and 6%/6%. The signed rules determine entry. S2-C determines `q = clip(b / max(magnitude, floor), 0.5, 1.5)` using stock/slot/vintage-specific references. Greater expected movement can therefore reduce proposed exposure. Integer fills, collateral, liquidity and risk caps intervene.

[FINAL_FIVE_STRATEGY_RULES.md](../runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0/FINAL_FIVE_STRATEGY_RULES.md) · [LSTM_MODEL_VS_TRADING.md](../runs/hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0/LSTM_MODEL_VS_TRADING.md)

### Native algorithm crosswalk

The original 40-ID registry mixed 18 micro/retail rules, 20 exposure-oriented signals and two previously fitted classifier variants. The last three columns reproduce the development selector’s chosen BASE lane per eligible ID on R3, including rejected names and losses. These are archived choices, not a new ranking. For continuous kernels the descriptions give the directional hypothesis; the source audit identifies the executed function.

| Native ID | Signed signal or recorded kernel | R3 rank | R3 BASE lane or original hold | R3 BASE net $ |
| --- | --- | --- | --- | --- |
| M01 | sign received intraday r60 when abs(r60/sigma_past20slot)>=1 | 13 | M01_F4-B | 1,796.04 |
| M02 | negative M01 sign on the identical r60 standardized move>=1 | 12 | M02_W2-C | 2,830.58 |
| M03 | negative opening gap sign when abs(gap/past20gap_sd)>=1 | 24 | M03_W2-B | -5,039.54 |
| M04 | gap sign, abs(gap_z)>=1, first-hour same sign and received volume above past20same-slot mean | 3 | M04_F4-B | 4,539.06 |
| M05 | received price outside completed0930-1000 range by5bp | 10 | M05_F4-B | 4,175.73 |
| M06 | r60 minus current leave-one-out mean,abs(past20same-slot residual_z)>=1;top/bottom2 raw residual,12peers | 7 | M06_F4-B | 4,640.22 |
| M07 | previous20calendar-session same-clock next-half-hour mean/SE,abs(z)>=1 | 34 | M07_F4-B | -13,834.49 |
| M08 | negative identical r60 sign with abs(z)>=1 and robust prior20same-slot volume_z>=1.5 | 14 | M08_W2-C | 287.38 |
| M09 | negative received opening-to-current intraday sign,abs(past20same-slot z)>=1 | Held | HOLD_TIME | — |
| R01 | log(C[d-22]/C[d-126]);top2 positive,bottom2 negative | 23 | R01_W2-B | -4,280.84 |
| R02 | sign log(MA20/MA60), abs(log ratio/(v60 sqrt20))>=.5 | 32 | R02_W2-B | -12,383.81 |
| R03 | received price outside strict completed prior20session high/low by5bp | 9 | R03_W2-B | 2,205.60 |
| R04 | opposite log(C[d-1]/C[d-6]);long bottom2 negative,short top2 positive | 35 | R04_W1-B | -12,601.04 |
| R05 | KO/PEP,XOM/CVX,BAC/WFC;past60log-price OLS beta[.25,4],R2>=.3,residual_sd>1e-4;abs(z)>=2;beta-neutral atomic legs | 36 | R05_W1-B | -1,066.77 |
| R06 | past60stock/leave-one-out factor OLS,min50paired observations;last5residual sum/(past residual_sd sqrt5);reverse tails abs(z)>=1 | 26 | R06_W1-B | -6,083.04 |
| R07 | R03 breakout only when latest completed RV10 below prior60RV10 20th percentile | 1 | R07_W2-B | 2,848.00 |
| R08 | prior10 ON and ID sums opposite with abs(ON/(past60ON_sd sqrt10))>=1 and ID likewise;follow ON sign | Held | HOLD_TIME | — |
| R09 | last5completed robust log-volume anomalies using each day's own preceding60reference;top/bottom2 abs(mean_z)>=1 | 15 | R09_W2-B | 138.78 |
| MICRO-CROSS-60 | Last 60-minute leave-one-out residual continuation | 8 | MICRO-CROSS-60_W2-B | 4,475.16 |
| BN-M01 | 30-minute residual reversal | 28 | BN-M01_W2-B | -7,453.03 |
| BN-M02 | Opening gap × first-hour continuation | 5 | BN-M02_F4-C | 7,601.98 |
| BN-M03 | VWAP deviation fade | 30 | BN-M03_W2-B | -8,992.71 |
| BN-M04 | Same-clock 30-minute seasonality | 21 | BN-M04_W2-B | -3,815.59 |
| BN-M05 | Volume-weighted relative momentum | 6 | BN-M05_F4-C | 6,793.85 |
| LULL-M01 | Vol-normalized dual-window relative drift | 16 | LULL-M01_F4-B | -1,181.69 |
| LULL-M02 | Low-activity VWAP deviation fade | 22 | LULL-M02_W2-B | -4,125.07 |
| LULL-M03 | Compression-weighted 90-minute channel slope | 11 | LULL-M03_F4-B | 4,110.15 |
| LULL-M04 | Quiet opening-gap digestion/reversal | 27 | LULL-M04_F4-B | -8,481.44 |
| LONG-HORIZON-CROSS-60 | 6-minus-1-month momentum | 17 | LONG-HORIZON-CROSS-60_W2-B | -1,697.48 |
| BN-D01 | Five-session reversal | 20 | BN-D01_W1-B | -5,700.86 |
| BN-D02 | Five-session market-residual reversal | 18 | BN-D02_W1-B | -3,496.04 |
| BN-D03 | 20/60-session trend | 33 | BN-D03_W2-B | -11,170.01 |
| BN-D04 | Price-channel location persistence | 2 | BN-D04_W2-B | 7,513.66 |
| BN-D05 | Overnight–intraday divergence | 4 | BN-D05_W2-C | 7,423.59 |
| LULL-D01 | Vol-adjusted 6–1 momentum | 29 | LULL-D01_W2-B | -8,190.29 |
| LULL-D02 | Quiet-residual five-session reversal | 31 | LULL-D02_W1-B | -12,061.96 |
| LULL-D03 | Smooth 20-session path persistence | 25 | LULL-D03_F4-B | -7,702.22 |
| LULL-D04 | Compressed 20-session breakout drift | 19 | LULL-D04_F4-B | -2,021.71 |
| T2-LITE-SIGN+MAG | signed2p-1 | Held | HOLD_MODEL | — |
| T3-LITE-FOUR-CLASS | Pstrong+-Pstrong-+.25*(Pweak+-Pweak-) | Held | HOLD_MODEL | — |


[SIGNAL_SOURCE_AUDIT.csv](../reports/experiments/hf20_hybrid_40x3x2_v02_g0amend_20261113_r3/SIGNAL_SOURCE_AUDIT.csv) · [SCREEN_36_ID_RANKING.csv](../runs/hf20_r3_full_reselection_36_120_five_later_v1_0/SCREEN_36_ID_RANKING.csv)
