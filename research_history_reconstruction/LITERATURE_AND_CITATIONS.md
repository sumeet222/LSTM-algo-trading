# Literature and external sources

The entries below identify sources actually named in project documents. Their uses describe the project authors’ documented rationale. An HF20 comparison inspired by a method is a local adaptation. Bibliographic metadata, publication years, access level and links are transcribed from the repository. No new literature search or independent publisher verification was used to infer influence. Repeated citations appear under different decisions when the historical sources used them differently.

## Course design, inference and execution

Project source, §18. [Track_A_Research_Design_Mathematical_Appendix_2026-10-10.md](../docs/track_a/Track_A_Research_Design_Mathematical_Appendix_2026-10-10.md)

| Work or original reference ID | Documented research use | External source |
|---|---|---|
| Fischer & Krauss (2018), Deep Learning with Long Short-Term Memory Networks for Financial Market Predictions, European Journal of Operational Research | Small shared cross-sectional LSTM and ranked stock predictions; precedent not proof of optimal depth or 4h edge | [DOI](https://doi.org/10.1016/j.ejor.2017.11.054) |
| MASTER (AAAI 2024), Market-Guided Stock Transformer for Stock Price Forecasting | Market-dependent feature weighting and explicitly observed market context; motivates MC1/MC2 hypothesis | [github.com](https://github.com/SJTU-DMTai/MASTER) |
| Fan & Shen (AAAI 2024), StockMixer: A Simple Yet Strong MLP-Based Architecture for Stock Price Forecasting | Economical learned cross-stock exchange; motivates conditional SP3 | [DOI](https://doi.org/10.1609/aaai.v38i8.28681) |
| Gu, Kelly & Xiu (2020), Empirical Asset Pricing via Machine Learning, Review of Financial Studies | Nonlinear interactions between predictors and cross-sectional equity outcomes | [DOI](https://doi.org/10.1093/rfs/hhaa009) |
| Daniel & Moskowitz (2016), Momentum Crashes, Journal of Financial Economics | Market declines, volatility and changing momentum behavior; motivation for U2/U5 state diagnostics | [DOI](https://doi.org/10.1016/j.jfineco.2015.12.002) |
| Moreira & Muir (2017), Volatility-Managed Portfolios, Journal of Finance | Absolute volatility level can be economically relevant; motivates retaining U2 instead of normalizing it away | [DOI](https://doi.org/10.1111/jofi.12513) |
| Chordia & Swaminathan (2000), Trading Volume and Cross-Autocorrelations in Stock Returns | Motivates volume-frozen directional H→L peer test, but at different horizons |  |
| Hou (2007), Industry Information Diffusion and the Lead-lag Effect in Stock Returns | Information-diffusion lead–lag and important within-industry limitation of our across-sector five-stock sample | [DOI](https://doi.org/10.1093/revfin/hhm003) |
| Loshchilov & Hutter (ICLR 2019), Decoupled Weight Decay Regularization | AdamW and explicit decoupling of decay from adaptive gradients | [arxiv.org](https://arxiv.org/abs/1711.05101) |
| Pascanu, Mikolov & Bengio (ICML 2013), On the Difficulty of Training Recurrent Neural Networks | Gradient explosion and global-norm clipping | [proceedings.mlr.press](https://proceedings.mlr.press/v28/pascanu13.html) |
| Sutskever, Vinyals & Le (2014), Sequence to Sequence Learning with Neural Networks | Influential LSTM training with gradient clipping, demonstrates threshold need not be universal | [arxiv.org](https://arxiv.org/abs/1409.3215) |
| Goodfellow, Bengio & Courville (2016), Deep Learning, especially early stopping (§7.8) | Best inner-validation checkpoint then full-history refit; methodological justification | [deeplearningbook.org](https://www.deeplearningbook.org/) |
| Prechelt (1998), Automatic Early Stopping Using Cross Validation | Stopping patience versus generalization/compute trade-off | [DOI](https://doi.org/10.1016/S0893-6080%2898%2900010-0) |
| López de Prado (2018), Advances in Financial Machine Learning | Overlapping-label dependence, chronological leakage and purging |  |
| Cawley & Talbot (2010), On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation | Architecture, hyperparameter and lucky-seed selection bias | [jmlr.org](https://www.jmlr.org/papers/v11/cawley10a.html) |
| White (2000), A Reality Check for Data Snooping | Why backtest selection affects inferential claims | [DOI](https://doi.org/10.1111/1468-0262.00152) |
| Künsch (1989), The Jackknife and the Bootstrap for General Stationary Observations | Resampling dependent time series in contiguous blocks | [DOI](https://doi.org/10.1214/aos/1176347265) |
| Almgren & Chriss (2001), Optimal Execution of Portfolio Transactions | Execution price, implementation shortfall and the distinction between intended and executed trades | [DOI](https://doi.org/10.21314/JOR.2001.041) |
| Gârleanu & Pedersen (2013), Dynamic Trading with Predictable Returns and Transaction Costs | Desired holdings versus costly trading adjustments; trading-friction motivation |  |
| Novy-Marx & Velikov (2016), A Taxonomy of Anomalies and Their Trading Costs | Trading costs and turnover can absorb paper alpha; motivates Policy B comparison |  |
| Jain & Wallace (2019), Attention is not Explanation | Learned attention weights require care as explanatory evidence | [aclanthology.org](https://aclanthology.org/N19-1357/) |
| Kendall, Gal & Cipolla (CVPR 2018), Multi-Task Learning Using Uncertainty to Weigh Losses for Scene Geometry and Semantics | Auxiliary loss weights and negative transfer as a design consideration | [openaccess.thecvf.com](https://openaccess.thecvf.com/content_cvpr_2018/html/Kendall_Multi-Task_Learning_Using_CVPR_2018_paper.html) |
| FinPFN (discussed in project 2023–2026 paper notes) | Adaptation using recent matured feature–return relations; conceptual motivation for much simpler AD3 | [DOI](https://doi.org/10.1016/j.finmar.2025.101042) |
| FactorGCL (discussed in project papers) | Factor/residual-factor interaction as a deferred, richer alternative | [DOI](https://doi.org/10.1609/aaai.v39i1.31993) |

## Information access and recurrent architecture genealogy

Project source, §§4–5, 12 and 15. [Recurrent_Architecture_Research.md](../docs/track_a/Recurrent_Architecture_Research.md)

| Work or original reference ID | Documented research use | External source |
|---|---|---|
| Li et al., MASTER · AAAI 2024 | External market-conditioned gating and temporal/spatial exchange | [DOI](https://doi.org/10.1609/aaai.v38i1.27767) · [github.com](https://github.com/SJTU-DMTai/MASTER) |
| Duan, Wang, Li, FactorGCL · AAAI 2025 | Latent factor and sector decomposition | [DOI](https://doi.org/10.1609/aaai.v39i1.31993) |
| Fan and Shen, StockMixer · AAAI 2024 | Learned cross-stock exchange and simple controls | [DOI](https://doi.org/10.1609/aaai.v38i8.28681) · [github.com](https://github.com/SJTU-DMTai/StockMixer) |
| Wang and Lera, FinPFN · Journal of Financial Markets 79, 101042, 2026 | Label-mature in-context adaptation | [DOI](https://doi.org/10.1016/j.finmar.2025.101042) · [github.com](https://github.com/wangy8989/FinPFN) |
| Kim and Song, PRISM-VQ · IJCAI 2026 | Discrete cross-sectional market structure | [DOI](https://doi.org/10.24963/ijcai.2026/492) · [github.com](https://github.com/finxlab/PRISM-VQ) |
| Hochreiter and Schmidhuber, Long Short-Term Memory · Neural Computation, 1997 | Recurrent mechanism or training comparator in the architecture genealogy | [DOI](https://doi.org/10.1162/neco.1997.9.8.1735) |
| Gers, Schmidhuber, Cummins, Learning to Forget · Neural Computation, 2000 | Recurrent mechanism or training comparator in the architecture genealogy | [DOI](https://doi.org/10.1162/089976600300015015) |
| Greff et al., LSTM: A Search Space Odyssey · IEEE TNNLS, 2017 | Recurrent mechanism or training comparator in the architecture genealogy | [arxiv.org](https://arxiv.org/abs/1503.04069) |
| Pascanu, Mikolov, Bengio, On the Difficulty of Training RNNs · ICML 2013 | Recurrent mechanism or training comparator in the architecture genealogy | [proceedings.mlr.press](https://proceedings.mlr.press/v28/pascanu13.html) |
| Kalchbrenner, Danihelka, Graves, Grid LSTM · ICLR 2016 | Recurrent mechanism or training comparator in the architecture genealogy | [arxiv.org](https://arxiv.org/abs/1507.01526) |
| Koutník et al., A Clockwork RNN · ICML 2014 | Recurrent mechanism or training comparator in the architecture genealogy | [proceedings.mlr.press](https://proceedings.mlr.press/v32/koutnik14.html) |
| Neil, Pfeiffer, Liu, Phased LSTM · NeurIPS 2016 | Recurrent mechanism or training comparator in the architecture genealogy | [proceedings.neurips.cc](https://proceedings.neurips.cc/paper/2016/hash/5bce843dd76db8c939d5323dd3e54ec9-Abstract.html) |
| Chung, Ahn, Bengio, Hierarchical Multiscale RNNs · ICLR 2017 | Recurrent mechanism or training comparator in the architecture genealogy | [arxiv.org](https://arxiv.org/abs/1609.01704) |
| Shi et al., ConvLSTM · NeurIPS 2015 | Recurrent mechanism or training comparator in the architecture genealogy | [arxiv.org](https://arxiv.org/abs/1506.04214) |
| Li et al., DCRNN · ICLR 2018 | Recurrent mechanism or training comparator in the architecture genealogy | [arxiv.org](https://arxiv.org/abs/1707.01926) |
| Santoro et al., Relational Recurrent Neural Networks · NeurIPS 2018 | Recurrent mechanism or training comparator in the architecture genealogy | [arxiv.org](https://arxiv.org/abs/1806.01822) |
| Goyal et al., Recurrent Independent Mechanisms · ICLR 2021 | Recurrent mechanism or training comparator in the architecture genealogy | [arxiv.org](https://arxiv.org/abs/1909.10893) |
| Ha, Dai, Le, HyperNetworks · ICLR 2017 | Recurrent mechanism or training comparator in the architecture genealogy | [arxiv.org](https://arxiv.org/abs/1609.09106) |
| Perez et al., FiLM · AAAI 2018 | Recurrent mechanism or training comparator in the architecture genealogy | [DOI](https://doi.org/10.1609/aaai.v32i1.11671) |
| Wu et al., Multiplicative Integration with RNNs · NeurIPS 2016 | Recurrent mechanism or training comparator in the architecture genealogy | [arxiv.org](https://arxiv.org/abs/1606.06630) |
| Tallec and Ollivier, Can RNNs Warp Time? · ICLR 2018 | Recurrent mechanism or training comparator in the architecture genealogy | [arxiv.org](https://arxiv.org/abs/1804.11188) |
| Beck et al., xLSTM · NeurIPS 2024 | Recurrent mechanism or training comparator in the architecture genealogy | [arxiv.org](https://arxiv.org/abs/2405.04517) · [github.com](https://github.com/NX-AI/xlstm) |
| Gu and Dao, Mamba · COLM 2024 | Recurrent mechanism or training comparator in the architecture genealogy | [arxiv.org](https://arxiv.org/abs/2312.00752) |
| Feng et al., Were RNNs All We Needed? · 2024 preprint | Recurrent mechanism or training comparator in the architecture genealogy | [arxiv.org](https://arxiv.org/abs/2410.01201) |
| Becker et al., Recurrent Kalman Networks, ICML 2019 | Methodological comparator for filtering, adaptation, representation or evaluation in §§5–9 | [proceedings.mlr.press](https://proceedings.mlr.press/v97/becker19a.html) |
| Rangapuram et al., Deep State Space Models for Time Series Forecasting, NeurIPS 2018 | Methodological comparator for filtering, adaptation, representation or evaluation in §§5–9 | [papers.nips.cc](https://papers.nips.cc/paper_files/paper/2018/hash/5cf68969fb67aa6082363a6d4e6468e2-Abstract.html) |
| Dangl and Halling, Predictive Regressions with Time-Varying Coefficients, JFE 2012 | Methodological comparator for filtering, adaptation, representation or evaluation in §§5–9 | [DOI](https://doi.org/10.1016/j.jfineco.2012.04.003) |
| Gu, Kelly, Xiu, Autoencoder Asset Pricing Models, Journal of Econometrics, 2021 | Methodological comparator for filtering, adaptation, representation or evaluation in §§5–9 | [DOI](https://doi.org/10.1016/j.jeconom.2020.07.009) |
| Zhao, Kong, Shen, DoubleAdapt, KDD 2023 | Methodological comparator for filtering, adaptation, representation or evaluation in §§5–9 | [DOI](https://doi.org/10.1145/3580305.3599315) · [github.com](https://github.com/SJTU-DMTai/DoubleAdapt) |
| Andrychowicz et al., Learning to Learn by Gradient Descent by Gradient Descent, NeurIPS 2016 | Methodological comparator for filtering, adaptation, representation or evaluation in §§5–9 | [arxiv.org](https://arxiv.org/abs/1606.04474) |
| Chen, Chang, Mehta, Differentiable Filtering for Learning HMMs, L4DC 2026 | Methodological comparator for filtering, adaptation, representation or evaluation in §§5–9 | [proceedings.mlr.press](https://proceedings.mlr.press/v331/chen26c.html) |
| Wagstaff et al., On the Limitations of Representing Functions on Sets, ICML 2019 | Methodological comparator for filtering, adaptation, representation or evaluation in §§5–9 | [proceedings.mlr.press](https://proceedings.mlr.press/v97/wagstaff19a.html) |
| Wagstaff et al., Universal Approximation of Functions on Sets, JMLR 2022 | Methodological comparator for filtering, adaptation, representation or evaluation in §§5–9 | [jmlr.org](https://jmlr.org/beta/papers/v23/21-0730.html) |
| Sirignano and Cont, Universal Features of Price Formation, Quantitative Finance, 2019 | Methodological comparator for filtering, adaptation, representation or evaluation in §§5–9 | [arxiv.org](https://arxiv.org/abs/1803.06917) |
| Zeng et al., Are Transformers Effective for Time Series Forecasting?, AAAI 2023 | Methodological comparator for filtering, adaptation, representation or evaluation in §§5–9 | [DOI](https://doi.org/10.1609/aaai.v37i9.26317) |
| White, A Reality Check for Data Snooping, Econometrica, 2000 | Methodological comparator for filtering, adaptation, representation or evaluation in §§5–9 | [DOI](https://doi.org/10.1111/1468-0262.00152) |
| Hansen, A Test for Superior Predictive Ability, JBES 2005 | Methodological comparator for filtering, adaptation, representation or evaluation in §§5–9 | [DOI](https://doi.org/10.1198/073500105000000063) |
| Lo, The Statistics of Sharpe Ratios, FAJ 2002 | Methodological comparator for filtering, adaptation, representation or evaluation in §§5–9 | [DOI](https://doi.org/10.2469/faj.v58.n4.2453) |

## Review of the 2025 development screens

Project source, §15, R01–R25. [HF20_LSTM_Comprehensive_Review_and_Expansion_Plan_2026-10-24.md](../docs/track_a/brainstorm/HF20_LSTM_Comprehensive_Review_and_Expansion_Plan_2026-10-24.md)

| Work or original reference ID | Documented research use | External source |
|---|---|---|
| R01 · Fischer, T., and Krauss, C. (2018). Deep learning with long short-term memory networks for financial market predictions. European Journal of Operational Research, 270(2), 654–669. | Fischer and Krauss: broad equity LSTM evidence and its limits | [DOI](https://doi.org/10.1016/j.ejor.2017.11.054) |
| R02 · Zhang, Z., Zohren, S., and Roberts, S. (2019). DeepLOB: Deep Convolutional Neural Networks for Limit Order Books. IEEE Transactions on Signal Processing, 67(11), 3001–3012. | DeepLOB: why stock count is not a universal adequacy measure | [arxiv.org](https://arxiv.org/abs/1808.03668) · [arxiv.org](https://arxiv.org/html/1808.03668) |
| R03 · Sirignano, J., and Cont, R. (2019). Universal features of price formation in financial markets: perspectives from deep learning. Quantitative Finance, 19(9), 1449–1459. | Sirignano and Cont: shared representations across stocks | [DOI](https://doi.org/10.1080/14697688.2019.1622295) · [arxiv.org](https://arxiv.org/abs/1803.06917) · [arxiv.org](https://arxiv.org/html/1803.06917) |
| R04 · Montero-Manso, P., and Hyndman, R. J. (2021). Principles and algorithms for forecasting groups of time series: locality and globality. International Journal of Forecasting, 37(4), 1632–1653. | Montero-Manso and Hyndman: global versus local forecasting | [DOI](https://doi.org/10.1016/j.ijforecast.2021.03.004) · [arxiv.org](https://arxiv.org/abs/2008.00444) |
| R05 · Lim, B., Zohren, S., and Roberts, S. (2019). Enhancing Time-Series Momentum Strategies Using Deep Neural Networks. The Journal of Financial Data Science, 1(4), 19–38. | Lim, Zohren, and Roberts: trading-objective alignment | [DOI](https://doi.org/10.3905/jfds.2019.1.015) · [arxiv.org](https://arxiv.org/abs/1904.04912) · [arxiv.org](https://arxiv.org/html/1904.04912v3) |
| R06 · Li, T., Liu, Z., Shen, Y., Wang, X., Chen, H., and Huang, S. (2024). MASTER: Market-Guided Stock Transformer for Stock Price Forecasting. Proceedings of AAAI, 38(1), 162–170. | MASTER | [ojs.aaai.org](https://ojs.aaai.org/index.php/AAAI/article/view/27767) |
| R07 · Fan, J., and Shen, Y. (2024). StockMixer: A Simple Yet Strong MLP-Based Architecture for Stock Price Forecasting. Proceedings of AAAI, 38(8), 8389–8397. | StockMixer | [ojs.aaai.org](https://ojs.aaai.org/index.php/AAAI/article/view/28681) |
| R08 · Salinas, D., Flunkert, V., Gasthaus, J., and Januschowski, T. (2020). DeepAR: Probabilistic forecasting with autoregressive recurrent networks. International Journal of Forecasting, 36(3), 1181–1191. | DeepAR | [DOI](https://doi.org/10.1016/j.ijforecast.2019.07.001) |
| R09 · Gneiting, T. (2011). Making and Evaluating Point Forecasts. Journal of the American Statistical Association, 106(494), 746–762. | Point forecasts, statistical functionals, and losses | [DOI](https://doi.org/10.1198/jasa.2011.r10138) |
| R10 · Gneiting, T., and Raftery, A. E. (2007). Strictly Proper Scoring Rules, Prediction, and Estimation. Journal of the American Statistical Association, 102(477), 359–378. | Proper probability and distribution scoring | [DOI](https://doi.org/10.1198/016214506000001437) |
| R11 · Duan, N. (1983). Smearing Estimate: A Nonparametric Retransformation Method. Journal of the American Statistical Association, 78(383), 605–610. | Retransformation | [DOI](https://doi.org/10.1080/01621459.1983.10478017) |
| R12 · Gârleanu, N., and Pedersen, L. H. (2013). Dynamic Trading with Predictable Returns and Transaction Costs. The Journal of Finance, 68(6), 2309–2340. | Forecasts, turnover, and costs | [DOI](https://doi.org/10.1111/jofi.12080) · [nber.org](https://www.nber.org/papers/w15205) |
| R13 · Che, Z., Purushotham, S., Cho, K., Sontag, D., and Liu, Y. (2018). Recurrent Neural Networks for Multivariate Time Series with Missing Values. Scientific Reports, 8, 6085. | Missingness and elapsed-time information | [DOI](https://doi.org/10.1038/s41598-018-24271-9) |
| R14 · Jiang, J., Kelly, B., and Xiu, D. (2023). (Re-)Imag(in)ing Price Trends. The Journal of Finance, 78(6), 3193–3249. | Learned price representations | [DOI](https://doi.org/10.1111/jofi.13268) · [economics.yale.edu](https://economics.yale.edu/research/re-imagining-price-trends) |
| R15 · Pesaran, M. H., and Timmermann, A. (2007). Selection of estimation window in the presence of breaks. Journal of Econometrics, 137(1), 134–161. | Estimation windows under structural breaks | [DOI](https://doi.org/10.1016/j.jeconom.2006.03.010) |
| R16 · Heston, S. L., Korajczyk, R. A., and Sadka, R. (2010). Intraday Patterns in the Cross-section of Stock Returns. The Journal of Finance, 65(4), 1369–1407. | Intraday timing | [DOI](https://doi.org/10.1111/j.1540-6261.2010.01573.x) |
| R17 · Huddleston, D., Liu, F., and Stentoft, L. (2023; online 2021). Intraday Market Predictability: A Machine Learning Approach. Journal of Financial Econometrics, 21(2), 485–527. | Intraday predictive information at a different horizon | [DOI](https://doi.org/10.1093/jjfinec/nbab007) |
| R18 · Avellaneda, M., and Lee, J.-H. (2010). Statistical arbitrage in the US equities market. Quantitative Finance, 10(7), 761–782. | Factor-residual statistical arbitrage | [DOI](https://doi.org/10.1080/14697680903124632) |
| R19 · Hamilton, J. D. (2018). Why You Should Never Use the Hodrick-Prescott Filter. The Review of Economics and Statistics, 100(5), 831–843. | Filtering can create misleading dynamics | [DOI](https://doi.org/10.1162/rest_a_00706) · [nber.org](https://www.nber.org/papers/w23429) |
| R20 · White, H. (2000). A Reality Check for Data Snooping. Econometrica, 68(5), 1097–1126. | Data snooping | [DOI](https://doi.org/10.1111/1468-0262.00152) |
| R21 · Bailey, D. H., Borwein, J. M., López de Prado, M., and Zhu, Q. J. (2017). The probability of backtest overfitting. The Journal of Computational Finance, 20(4), 39–69. | Backtest overfitting | [DOI](https://doi.org/10.21314/JCF.2016.322) |
| R22 · Gu, S., Kelly, B., and Xiu, D. (2020). Empirical Asset Pricing via Machine Learning. The Review of Financial Studies, 33(5), 2223–2273. | Strong simple/nonlinear financial prediction controls | [DOI](https://doi.org/10.1093/rfs/hhaa009) |
| R23 · S&P Dow Jones Indices. S&P U.S. Indices Methodology. | Universe definition | [spglobal.com](https://www.spglobal.com/spdji/en/methodology/article/sp-us-indices-methodology/) |
| R24 · Beck, M., et al. (2024). xLSTM: Extended Long Short-Term Memory. Advances in Neural Information Processing Systems, 37. | Modern recurrent architecture, retained but deferred | [proceedings.neurips.cc](https://proceedings.neurips.cc/paper_files/paper/2024/hash/c2ce2f2701c10a2b2f2ea0bfa43cfaa3-Abstract-Conference.html) · [arxiv.org](https://arxiv.org/abs/2405.04517) |
| R25 · Moura, A. (2024). Why You Should Never Use the Hodrick-Prescott Filter. A Comment on Hamilton (The Review of Economics and Statistics, 2018). Journal of Comments and Replications in Economics, 3(1). | Qualification to the filtering discussion | [ojs.jcr-econ.org](https://www.ojs.jcr-econ.org/index.php/jcre/article/view/16) · [bcl.lu](https://www.bcl.lu/en/publications/Working-papers/162/index.html) |

## Ranking, horizons and stronger baselines

Project source, §15, S01–S22. [HF20_Focused_Second_Pass_Ranking_Inputs_Minute_Data_and_Horizons_2026-10-24.md](../docs/track_a/brainstorm/HF20_Focused_Second_Pass_Ranking_Inputs_Minute_Data_and_Horizons_2026-10-24.md)

| Work or original reference ID | Documented research use | External source |
|---|---|---|
| S01 — Gneiting, T. (2011). Making and Evaluating Point Forecasts. Journal of the American Statistical Association, 106(494), 746–762. | match the loss to the statistical functional | [DOI](https://doi.org/10.1198/jasa.2011.r10138) |
| S02 — Burges, C. J. C., et al. (2005). Learning to Rank Using Gradient Descent. ICML, 89–96. | RankNet's probabilistic pairwise loss | [microsoft.com](https://www.microsoft.com/en-us/research/publication/learning-to-rank-using-gradient-descent/) · [DOI](https://doi.org/10.1145/1102351.1102363) |
| S03 — Cao, Z., Qin, T., Liu, T.-Y., Tsai, M.-F., and Li, H. (2007). Learning to Rank: From Pairwise Approach to Listwise Approach. ICML, 129–136. | ListNet/listwise construction | [microsoft.com](https://www.microsoft.com/en-us/research/publication/learning-to-rank-from-pairwise-approach-to-listwise-approach/) · [DOI](https://doi.org/10.1145/1273496.1273513) |
| S04 — Xia, F., Liu, T.-Y., Wang, J., Zhang, W., and Li, H. (2008). Listwise Approach to Learning to Rank: Theory and Algorithm. ICML, 1192–1199. | ListMLE as a permutation-likelihood alternative | [DOI](https://doi.org/10.1145/1390156.1390306) |
| S05 — Blondel, M., Teboul, O., Berthet, Q., and Djolonga, J. (2020). Fast Differentiable Sorting and Ranking. ICML, PMLR 119, 950–959. | differentiable ranking and a Spearman application | [proceedings.mlr.press](https://proceedings.mlr.press/v119/blondel20a.html) |
| S06 — Poh, D., Lim, B., Zohren, S., and Roberts, S. (2020 manuscript). Building Cross-Sectional Systematic Strategies by Learning to Rank. | a finance-specific comparison of pairwise/listwise and regress-then-rank approaches | [arxiv.org](https://arxiv.org/abs/2012.07149) · [arxiv.org](https://arxiv.org/html/2012.07149) · [ora.ox.ac.uk](https://ora.ox.ac.uk/objects/uuid:08cdf48f-dd90-473b-a529-b4fdb5ff4717) |
| S07 — Feng, F., He, X., Wang, X., Luo, C., Liu, Y., and Chua, T.-S. (2019). Temporal Relational Ranking for Stock Prediction. ACM Transactions on Information Systems, 37(2), Article 27. | temporal stock representations with a ranking-oriented objective and relational information | [arxiv.org](https://arxiv.org/abs/1809.09441) · [arxiv.org](https://arxiv.org/html/1809.09441) · [DOI](https://doi.org/10.1145/3309547) |
| S08 — Che, Z., Purushotham, S., Cho, K., Sontag, D., and Liu, Y. (2018). Recurrent Neural Networks for Multivariate Time Series with Missing Values. Scientific Reports, 8, 6085. | distinguish values, masks, and time since observation | [nature.com](https://www.nature.com/articles/s41598-018-24271-9) |
| S09 — Jiang, J., Kelly, B., and Xiu, D. (2023). (Re-)Imag(in)ing Price Trends. Journal of Finance, 78(6), 3193–3249. | investigate representation of price paths rather than assume traditional indicator summaries are sufficient | [DOI](https://doi.org/10.1111/jofi.13268) · [economics.yale.edu](https://economics.yale.edu/research/re-imagining-price-trends) |
| S10 — Heston, S. L., Korajczyk, R. A., and Sadka, R. (2010). Intraday Patterns in the Cross-section of Stock Returns. Journal of Finance, 65(4), 1369–1407. | session-specific patterns warrant a timing audit | [DOI](https://doi.org/10.1111/j.1540-6261.2010.01573.x) · [kellogg.northwestern.edu](https://www.kellogg.northwestern.edu/academics-research/research/detail/2010/intraday-patterns-in-the-cross-section-of-stock-returns/) |
| S11 — Huddleston, D., Liu, F., and Stentoft, L. (2023; online 2021). Intraday Market Predictability: A Machine Learning Approach. Journal of Financial Econometrics, 21(2), 485–527. | five-minute constituent histories can contain information not summarized by an aggregate series in their study | [academic.oup.com](https://academic.oup.com/jfec/article-abstract/21/2/485/6400345) · [DOI](https://doi.org/10.1093/jjfinec/nbab007) |
| S12 — Lou, D., Polk, C., and Skouras, S. (2019). A Tug of War: Overnight versus Intraday Expected Returns. Journal of Financial Economics, 134(1), 192–213. | overnight and intraday outcomes may have different structure | [DOI](https://doi.org/10.1016/j.jfineco.2019.03.011) · [personal.lse.ac.uk](https://personal.lse.ac.uk/polk/research/work.htm) |
| S13 — Hendershott, T., Livdan, D., and Rösch, D. (2020). Asset Pricing: A Tale of Night and Day. Journal of Financial Economics, 138(3), 635–662. | economic exposure can relate differently to day/night outcomes | [DOI](https://doi.org/10.1016/j.jfineco.2020.06.006) · [researchconnect.buffalo.edu](https://researchconnect.buffalo.edu/en/publications/asset-pricing-a-tale-of-night-and-day/) |
| S14 — Srivastava, N., Hinton, G., Krizhevsky, A., Sutskever, I., and Salakhutdinov, R. (2014). Dropout: A Simple Way to Prevent Neural Networks from Overfitting. JMLR, 15, 1929–1958. | regularization through dropout | [jmlr.org](https://jmlr.org/papers/v15/srivastava14a.html) |
| S15 — Gal, Y., and Ghahramani, Z. (2016). A Theoretically Grounded Application of Dropout in Recurrent Neural Networks. NeurIPS 29. | recurrent dropout placement/mask structure matters | [papers.nips.cc](https://papers.nips.cc/paper_files/paper/2016/hash/076a0c97d09cf1a0ec3e19c7f2529f2b-Abstract.html) · [arxiv.org](https://arxiv.org/abs/1512.05287) |
| S16 — Pascanu, R., Mikolov, T., and Bengio, Y. (2013). On the Difficulty of Training Recurrent Neural Networks. ICML, PMLR 28(3), 1310–1318. | exploding/vanishing gradients and norm clipping | [proceedings.mlr.press](https://proceedings.mlr.press/v28/pascanu13.html) |
| S17 — Moreira, A., and Muir, T. (2017). Volatility-Managed Portfolios. Journal of Finance, 72(4), 1611–1644. | volatility forecasts may have later economic value without being standalone directional alpha | [nber.org](https://www.nber.org/papers/w22208) |
| S18 — Corsi, F. (2009). A Simple Approximate Long-Memory Model of Realized Volatility. Journal of Financial Econometrics, 7(2), 174–196. | a strong simple realized-volatility comparator when that is genuinely the outcome | [DOI](https://doi.org/10.1093/jjfinec/nbp001) |
| S19 — Gneiting, T., and Raftery, A. E. (2007). Strictly Proper Scoring Rules, Prediction, and Estimation. JASA, 102(477), 359–378. | evaluate probability/distribution predictions using appropriate scores, not event-threshold calls from a mean score. | [DOI](https://doi.org/10.1198/016214506000001437) |
| S20 — Zhang, Z., Zohren, S., and Roberts, S. (2019). DeepLOB: Deep Convolutional Neural Networks for Limit Order Books. IEEE Transactions on Signal Processing, 67(11), 3001–3012. | learned high-frequency representation plus recurrence is a serious research direction | [arxiv.org](https://arxiv.org/abs/1808.03668) · [arxiv.org](https://arxiv.org/html/1808.03668) |
| S21 — Gu, S., Kelly, B., and Xiu, D. (2020). Empirical Asset Pricing via Machine Learning. Review of Financial Studies, 33(5), 2223–2273. | strong simple/nonlinear controls and predictor interactions | [DOI](https://doi.org/10.1093/rfs/hhaa009) |
| S22 — White, H. (2000). A Reality Check for Data Snooping. Econometrica, 68(5), 1097–1126. | repeated specification search changes inference | [DOI](https://doi.org/10.1111/1468-0262.00152) |

## Native micro and retail directional mechanisms

Project source, §8, original R numbering. [HF20_Track2_Directional_Strategy_Research_Menu_Micro_and_Retail_2026-11-10.md](../HF20_Track2_Directional_Strategy_Research_Menu_Micro_and_Retail_2026-11-10.md)

| Work or original reference ID | Documented research use | External source |
|---|---|---|
| [R1] Gao, L., Han, Y., Li, S. Z., Zhou, G. (2018), Market intraday momentum, Journal of Financial Economics 129, 394–414 | first half-hour market ETF signal predicts last half-hour ETF return, not 4h single-stock alpha. | [DOI](https://doi.org/10.1016/j.jfineco.2018.05.009) |
| [R2] Heston, S., Korajczyk, R., Sadka, R. (2010), Intraday Patterns in the Cross-section of Stock Returns, Journal of Finance 65, 1369–1407 | same half-hour return patterns across days and subhour liquidity-driven reversals; the current-signal→4h translation is a hypothesis. | [DOI](https://doi.org/10.1111/j.1540-6261.2010.01573.x) |
| [R3] Lou, D., Polk, C., Skouras, S. (2019), A Tug of War: Overnight versus Intraday Expected Returns, Journal of Financial Economics 134, 192–213 | overnight/intraday returns and offsetting cross-period tendencies, not our exact hold. | [DOI](https://doi.org/10.1016/j.jfineco.2019.03.011) |
| [R4] Jegadeesh, N., Titman, S. (1993), Returns to Buying Winners and Selling Losers: Implications for Stock Market Efficiency, Journal of Finance 48, 65–91 | 3–12-month relative-strength formation/holding, not intraday. | [DOI](https://doi.org/10.1111/j.1540-6261.1993.tb04702.x) |
| [R5] Moskowitz, T., Ooi, Y. H., Pedersen, L. (2012), Time Series Momentum, Journal of Financial Economics 104, 228–250 | 58 liquid index/currency/commodity/bond futures, 1–12-month return persistence; not 4h single-stock evidence. | [DOI](https://doi.org/10.1016/j.jfineco.2011.11.003) |
| [R6] Campbell, J., Grossman, S., Wang, J. (1993), Trading Volume and Serial Correlation in Stock Returns, Quarterly Journal of Economics 108, 905–939 | daily return autocorrelation and volume/liquidity-demand theory. | [DOI](https://doi.org/10.2307/2118454) |
| [R7] Lehmann, B. (1990), Fads, Martingales, and Market Efficiency, Quarterly Journal of Economics 105, 1–28 | short-horizon week-to-week contrarian returns, not a four-hour holding. | [DOI](https://doi.org/10.2307/2937816) |
| [R8] Lo, A., Mamaysky, H., Wang, J. (2000), Foundations of Technical Analysis: Computational Algorithms, Statistical Inference, and Empirical Implementation, Journal of Finance 55, 1705–1765 | formal, objective evaluation of daily technical patterns; not direct evidence for specific M06 returns. | [DOI](https://doi.org/10.1111/0022-1082.00265) |
| [R9] Brock, W., Lakonishok, J., LeBaron, B. (1992), Simple Technical Trading Rules and the Stochastic Properties of Stock Returns, Journal of Finance 47, 1731–1764 | moving-average and trading-range rules on long historical Dow index sample. | [DOI](https://doi.org/10.1111/j.1540-6261.1992.tb04681.x) |
| [R10] Gatev, E., Goetzmann, W., Rouwenhorst, K. G. (2006), Pairs Trading: Performance of a Relative-Value Arbitrage Rule, Review of Financial Studies 19, 797–827 | historical multi-month U.S. equity pairs study; two-leg trading and stability matter. | [DOI](https://doi.org/10.1093/rfs/hhj020) |
| [R11] Avellaneda, M., Lee, J.-H. (2010), Statistical Arbitrage in the U.S. Equities Market, Quantitative Finance 10, 761–782 | PCA/ETF residual mean reversion in broad equity universes, not a two-leg hourly strategy on twenty survivors. | [ideas.repec.org](https://ideas.repec.org/a/taf/quantf/v10y2010i7p761-782.html) |
| [R12] Corwin, S., Schultz, P. (2012), A Simple Way to Estimate Bid-Ask Spreads from Daily High and Low Prices, Journal of Finance 67, 719–760 | daily H/L historical spread estimator, not direct contemporaneous intraday quote evidence. | [DOI](https://doi.org/10.1111/j.1540-6261.2012.01729.x) |
| [R13] Frazzini, A., Israel, R., Moskowitz, T. (working-paper draft), Trading Costs of Asset Pricing Anomalies | institution-level empirical execution/capacity; not a guarantee of $0.002 per-share access for us. | [pages.stern.nyu.edu](https://pages.stern.nyu.edu/~afrazzin/pdf/Trading%20Cost%20of%20Asset%20Pricing%20Anomalies%20-%20Frazzini%2C%20Israel%20and%20Moskowitz.pdf) |
| [R14] Gervais, S., Kaniel, R., Mingelgrin, D. (2001), The High-Volume Return Premium, Journal of Finance 56, 877–919 | abnormal volume predicts subsequent month returns, not four-hour alpha. | [DOI](https://doi.org/10.1111/0022-1082.00349) |
| [R15] Sullivan, R., Timmermann, A., White, H. (1999), Data-Snooping, Technical Trading Rule Performance, and the Bootstrap, Journal of Finance 54, 1647–1691 | multiple-testing/data-snooping and technical trading evaluation; relevant to pre-registration and falsification, not a directional edge by itself. | [DOI](https://doi.org/10.1111/0022-1082.00163) |

## Magnitude, conditional sign and portfolio risk

Project source, §§II–III and §VI, with the original full/partial verification labels. [HF20_Absolute_Magnitude_Trading_Literature_Strategy_Audit_2026-11-12.md](../HF20_Absolute_Magnitude_Trading_Literature_Strategy_Audit_2026-11-12.md)

| Work or original reference ID | Documented research use | External source |
|---|---|---|
| Anatolyev, Gospodinov, Jamali & Liu (2017) · Foreign exchange predictability and the carry trade: A decomposition approach, Journal of Empirical Finance 42 (2017), pp. 199–211, DOI 10.1016/j.jempfin.2017.03.005 | T2 joint conditional sign/magnitude (F) | [scholarworks.aub.edu.lb](https://scholarworks.aub.edu.lb/server/api/core/bitstreams/3126a2e8-780e-4115-8741-1cf0f5015db8/content) |
| Brou & Luger (2026) · A new decomposition approach to modeling financial returns: Conditioning sign on magnitude, Journal of Banking & Finance 189 (2026), 107716, DOI 10.1016/j.jbankfin.2026.107716 | T2 magnitude-conditioned sign (F) | [arxiv.org](https://arxiv.org/pdf/2606.04153) · [sciencedirect.com](https://www.sciencedirect.com/science/article/abs/pii/S0378426626000907) |
| Arain & Snudden (2026) · When Are Statistical Forecast Gains Economically Relevant? Evidence From Bitcoin Returns, Journal of Forecasting, online Dec 2025 / 2026 publication, DOI 10.1002/for.70077 | T1 threshold on a signed forecast (F) | [onlinelibrary.wiley.com](https://onlinelibrary.wiley.com/doi/full/10.1002/for.70077) |
| Nevasalmi (2020) · Forecasting multinomial stock returns using machine learning methods, Journal of Finance and Data Science 6 (2020), pp. 86–106, DOI 10.1016/j.jfds.2020.09.001 | T1 retention / state-dependent actions (F) | [utupub.fi](https://www.utupub.fi/server/api/core/bitstreams/11f01149-0bfe-49d7-8ccb-39d919b65775/content) |
| Lohrmann & Luukka (2019) · Classification of intraday S&P500 returns with a Random Forest, International Journal of Forecasting 35(1) (2019), pp. 390–407, DOI 10.1016/j.ijforecast.2018.08.004 | T3 four-class inspiration; exact original strategies unverified (P/U) | [sciencedirect.com](https://www.sciencedirect.com/science/article/pii/S0169207018301481) · [research.lut.fi](https://research.lut.fi/converis/portal/detail/Publication/11649150) |
| Goyal & Saretto (2009) · Cross-section of option returns and volatility, Journal of Financial Economics 94 (2009), pp. 310–326, DOI 10.1016/j.jfineco.2009.01.001 | T6 options relative-value concept, held for quotes (F) | [ruf.rice.edu](https://www.ruf.rice.edu/~jgsfss/goyal_041808.pdf) |
| Granger & Sin (2000) · Modelling the absolute returns of different stock indices: Exploring the forecastability of an alternative measure of risk, Journal of Forecasting 19 (2000), pp. 277–298, DOI 10.1002/1099-131X(200007)19:4<277::AID-FOR774>3.0.CO;2-5 | Forecastability of unsigned movement (P) | [onlinelibrary.wiley.com](https://onlinelibrary.wiley.com/doi/abs/10.1002/1099-131X%28200007%2919%3A4%3C277%3A%3AAID-FOR774%3E3.0.CO%3B2-5) · [escholarship.org](https://escholarship.org/uc/item/48r4781r) |
| Anatolyev & Gospodinov (2010) · Modeling Financial Return Dynamics via Decomposition, Journal of Business & Economic Statistics 28 (2010), pp. 232–245, DOI 10.1198/jbes.2010.07017 | Theoretical sign/magnitude decomposition (P) | [pages.nes.ru](https://pages.nes.ru/sanatoly/Papers/Decomp.pdf) · [DOI](https://doi.org/10.1198/jbes.2010.07017) |
| Moskowitz, Ooi & Pedersen (2012) · Time Series Momentum, Journal of Financial Economics 104 (2012), pp. 228–250, DOI 10.1016/j.jfineco.2011.11.003 | Signed momentum and inverse-risk sizing control (F) | [fairmodel.econ.yale.edu](https://fairmodel.econ.yale.edu/ec439/mosk.pdf) |
| Moreira & Muir (2017) · Volatility-Managed Portfolios, Journal of Finance (2017), DOI 10.1111/jofi.12513 | T4 portfolio-level risk timing (F) | [law.yale.edu](https://law.yale.edu/sites/default/files/area/workshop/leo/leo17_moreira.pdf) |
| Barroso & Santa-Clara (2015) · Momentum Has Its Moments, Journal of Financial Economics 116 (2015), pp. 111–120, DOI 10.1016/j.jfineco.2014.11.010 | Momentum portfolio risk targeting (P) | [sciencedirect.com](https://www.sciencedirect.com/science/article/pii/S0304405X14002566) · [papers.ssrn.com](https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID2536226_code1607404.pdf?abstractid=2041429&mirid=1) |
| Daniel & Moskowitz (2016) · Momentum Crashes, Journal of Financial Economics 122 (2016), pp. 221–247, DOI 10.1016/j.jfineco.2015.12.002 | Market-panic diagnostic (P/sections) | [DOI](https://doi.org/10.1016/j.jfineco.2015.12.002) · [nber.org](https://www.nber.org/papers/w20439) |
| Harvey et al. (2018) · Harvey, Hoyle, Korgaonkar, Rattray, Sargaison & Van Hemert, The Impact of Volatility Targeting, Journal of Portfolio Management 45(1) (2018), pp. 14–33, DOI 10.3905/jpm.2018.45.1.014 | T4 target risk and tail behavior (F) | [people.duke.edu](https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf) |
| Wang & Yan (2021) · Feifei Wang & Xuemin (Sterling) Yan, Downside Risk and the Performance of Volatility-Managed Portfolios, Journal of Banking & Finance 131 (2021), 106198, DOI 10.1016/j.jbankfin.2021.106198 | T5 downside-volatility control (P/sections) | [sciencedirect.com](https://www.sciencedirect.com/science/article/pii/S0378426621001576) |
| Maillard, Roncalli & Teïletche (2010) · On the Properties of Equally-Weighted Risk Contributions Portfolios, Journal of Portfolio Management 36(4) (2010), DOI 10.3905/jpm.2010.36.4.060 | Covariance-aware allocation comparator proposed (P/full available) | [thierry-roncalli.com](https://www.thierry-roncalli.com/download/erc.pdf) · [papers.ssrn.com](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1271972) |
| Cederburg, O'Doherty, Wang & Yan (2020) · On the Performance of Volatility-Managed Portfolios, Journal of Financial Economics 138 (2020), pp. 95–117, DOI 10.1016/j.jfineco.2020.04.015 | Implementation/real-time performance caution (P/full available) | [lehigh.edu](https://www.lehigh.edu/~xuy219/research/COWY.pdf) · [sciencedirect.com](https://www.sciencedirect.com/science/article/abs/pii/S0304405X2030132X) |
| Barroso & Detzel (2021) · Do Limits to Arbitrage Explain the Benefits of Volatility-Managed Portfolios?, Journal of Financial Economics 140 (2021), pp. 744–767, DOI 10.1016/j.jfineco.2021.02.009 | Turnover and trading-cost caution (P/sections) | [sciencedirect.com](https://www.sciencedirect.com/science/article/pii/S0304405X21000775) · [papers.ssrn.com](https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID3789166_code1536992.pdf?abstractid=3088828) |
| Kim, Tse & Wald (2016) · Time Series Momentum and Volatility Scaling, Journal of Financial Markets 30 (2016), pp. 103–124, DOI 10.1016/j.finmar.2016.05.003 | Separate sizing from directional performance (P) | [sciencedirect.com](https://www.sciencedirect.com/science/article/abs/pii/S1386418116301379) |

## Additional links in the research discussion

These include alternate paper records or implementation references mentioned outside the bibliographies. Their section locators preserve the context without assigning a new empirical claim.

- Modern gated alternatives deserve consideration · [Recurrent_Architecture_Research.md](../docs/track_a/Recurrent_Architecture_Research.md) · [cited record](https://arxiv.org/html/2410.01201v3)

- 4.3 FactorGCL: recurrent encoding already exists inside the model · [Recurrent_Architecture_Research.md](../docs/track_a/Recurrent_Architecture_Research.md) · [cited record](https://arxiv.org/html/2502.05218v1)

- Two particularly important corrections to the earlier menu · [Recurrent_Architecture_Research.md](../docs/track_a/Recurrent_Architecture_Research.md) · [cited record](https://arxiv.org/html/2605.13407v1)

- What survives scrutiny · [Recurrent_Architecture_Research.md](../docs/track_a/Recurrent_Architecture_Research.md) · [cited record](https://arxiv.org/pdf/1507.01526)

- What survives scrutiny · [Recurrent_Architecture_Research.md](../docs/track_a/Recurrent_Architecture_Research.md) · [cited record](https://arxiv.org/pdf/1609.09106)

- Mechanism → Expected consequence → Failure mode → Falsification test · [Recurrent_Architecture_Research.md](../docs/track_a/Recurrent_Architecture_Research.md) · [cited record](https://arxiv.org/pdf/1610.09513)

- Modern gated alternatives deserve consideration · [Recurrent_Architecture_Research.md](../docs/track_a/Recurrent_Architecture_Research.md) · [cited record](https://arxiv.org/pdf/2405.04517)

- 2.1 Correct equations and terminology · [Recurrent_Architecture_Research.md](../docs/track_a/Recurrent_Architecture_Research.md) · [cited record](https://direct.mit.edu/neco/article/9/8/1735/6109/Long-Short-Term-Memory)

- 2.6 What additional gates do—and do not—provide · [Recurrent_Architecture_Research.md](../docs/track_a/Recurrent_Architecture_Research.md) · [cited record](https://doi.org/10.48550/arXiv.1503.04069)

- 5. Broader literature: what transfers and what does not · [Recurrent_Architecture_Research.md](../docs/track_a/Recurrent_Architecture_Research.md) · [cited record](https://proceedings.mlr.press/v32/koutnik14)

- 5. Broader literature: what transfers and what does not · [Recurrent_Architecture_Research.md](../docs/track_a/Recurrent_Architecture_Research.md) · [cited record](https://www.sciencedirect.com/science/article/pii/S0304405X12000633)

- What does not survive scrutiny · [Recurrent_Architecture_Research.md](../docs/track_a/Recurrent_Architecture_Research.md) · [cited record](https://www.sciencedirect.com/science/article/pii/S1386418125000825)

## Data, market conventions and corporate-action sources

The project also cites vendor documentation, dataset cards, terms, exchange calendars, issuer notices, filings, and secondary news corroboration. The table identifies the original repository citation and a representative external record per publisher. Authority varies: an issuer action notice can establish an effective-date fact, while a vendor product page cannot prove the historical first arrival of a bar. For individual events use the signed action or quarantine ledger.

| Publisher / provider | Repository witness | Example record |
|---|---|---|
| alpaca.markets | [package_report.md](../reports/data_audit/p1_1_2026-10-10_195340/package_report.md) | [record](https://alpaca.markets/learn/stock-minute-bars) |
| alphavantage.co | [ACTION_SOURCE_ACQUISITION_AND_RECONCILIATION.md](../trading/track2/stage35/completion_v3/ACTION_SOURCE_ACQUISITION_AND_RECONCILIATION.md) | [record](https://www.alphavantage.co/documentation/) |
| apple.com | [HISTORICAL_RAW_ACTION_SOURCE_AUDIT.md](../trading/track2/stage35/completion_v2/HISTORICAL_RAW_ACTION_SOURCE_AUDIT.md) | [record](https://www.apple.com/newsroom/2024/05/apple-reports-second-quarter-results/) |
| broadcom.com | [UNRESOLVED_MARKET_DATA_ANOMALIES.md](../UNRESOLVED_MARKET_DATA_ANOMALIES.md) | [record](https://www.broadcom.com/company/news/financial-releases/62226) |
| cboe.com | [HF20_S9_MAG_Methodological_Replication_and_Options_Research_Handoff_v2_2026-10-27.md](../docs/track_a/Consolidation/HF20_S9_MAG_Methodological_Replication_and_Options_Research_Handoff_v2_2026-10-27.md) | [record](https://www.cboe.com/solutions/options-analytics/historical-data/) |
| conocophillips.com | [UNRESOLVED_MARKET_DATA_ANOMALIES.md](../UNRESOLVED_MARKET_DATA_ANOMALIES.md) | [record](https://www.conocophillips.com/news-media/story/conocophillips-responds-to-recent-oil-market-downturn/) |
| d1io3yog0oux5.cloudfront.net | [UNRESOLVED_MARKET_DATA_ANOMALIES.md](../UNRESOLVED_MARKET_DATA_ANOMALIES.md) | [record](https://d1io3yog0oux5.cloudfront.net/_ac518be7668b3338f9024b2d46821dd2/amd/news/2018-10-24_AMD_Reports_Third_Quarter_2018_Financial_854.pdf) |
| data.alpaca.markets | [package_report.md](../reports/data_audit/p1_3b_2026-10-10_204558/package_report.md) | [record](https://data.alpaca.markets/v2/stocks/bars) |
| data.nasdaq.com | [HF20_S9_MAG_Methodological_Replication_and_Options_Research_Handoff_v2_2026-10-27.md](../docs/track_a/Consolidation/HF20_S9_MAG_Methodological_Replication_and_Options_Research_Handoff_v2_2026-10-27.md) | [record](https://data.nasdaq.com/databases/OSMV) |
| datashop.cboe.com | [HF20_S9_MAG_Methodological_Replication_and_Options_Research_Handoff_v2_2026-10-27.md](../docs/track_a/Consolidation/HF20_S9_MAG_Methodological_Replication_and_Options_Research_Handoff_v2_2026-10-27.md) | [record](https://datashop.cboe.com/option-quote-intervals) |
| docs.alpaca.markets | [README.md](../data/README.md) | [record](https://docs.alpaca.markets/us/reference/stockbars) |
| dukascopy.com | [dukascopy_contract_delta.md](../reports/data_audit/p1_2d_2026-10-10_210500/dukascopy_contract_delta.md) | [record](https://www.dukascopy.com/swiss/english/cfd/range-of-markets/) |
| eurex.com | [UNRESOLVED_MARKET_DATA_ANOMALIES.md](../UNRESOLVED_MARKET_DATA_ANOMALIES.md) | [record](https://www.eurex.com/ex-en/find/circulars/The-Coca-Cola-Company-Stock-Split-210318) |
| finnhub.io | [coverage_preflight.md](../reports/data_audit/ta018_hf20_1m_2026-10-22_134833/coverage_preflight.md) | [record](https://finnhub.io/terms-of-service) |
| honeywell.com | [candidate_comparison.md](../reports/data_audit/ta_universe_screen_2026-10-12_092402/candidate_comparison.md) | [record](https://www.honeywell.com/us/en/news/press-releases/2026/07/honeywell-technologies-updates-2026-financial-guidance-following-reverse-stock-split) |
| huggingface.co | [HF20_Complete_Experiment_Consolidation_and_Novel_Architecture_Handoff_v3_2026-10-27.md](../docs/track_a/Consolidation/HF20_Complete_Experiment_Consolidation_and_Novel_Architecture_Handoff_v3_2026-10-27.md) | [record](https://huggingface.co/datasets/mito0o852/OHLCV-1m) |
| independent.com.mt | [UNRESOLVED_MARKET_DATA_ANOMALIES.md](../UNRESOLVED_MARKET_DATA_ANOMALIES.md) | [record](https://www.independent.com.mt/articles/2015-08-25/financial/US-Stock-market-the-plunge-the-rebound-and-the-fear-of-a-new-correction-6736141050) |
| infomemo.theocc.com | [UNRESOLVED_MARKET_DATA_ANOMALIES.md](../UNRESOLVED_MARKET_DATA_ANOMALIES.md) | [record](https://infomemo.theocc.com/infomemos?number=47370) |
| investor.apple.com | [README.md](../data/README.md) | [record](https://investor.apple.com/dividend-history/default.aspx) |
| investor.gov | [DIVIDEND_FALLBACK_POLICY_V3.md](../trading/track2/stage35/completion_v3/DIVIDEND_FALLBACK_POLICY_V3.md) | [record](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/new-t1-settlement-cycle-what-investors-need-know-investor-bulletin) |
| investor.jnj.com | [ACTION_SOURCE_ACQUISITION_AND_RECONCILIATION.md](../trading/track2/stage35/completion_v3/ACTION_SOURCE_ACQUISITION_AND_RECONCILIATION.md) | [record](https://www.investor.jnj.com/investor-news/news-details/2023/Johnson--Johnson-Launches-Exchange-Offer-for-Separation-of-Kenvue-Inc/default.aspx) |
| investor.mastercard.com | [UNRESOLVED_MARKET_DATA_ANOMALIES.md](../UNRESOLVED_MARKET_DATA_ANOMALIES.md) | [record](https://investor.mastercard.com/stock-information/stock-splits/default.aspx) |
| investor.phillips66.com | [P019_PRICE_JUMP_VERIFICATION_REPORT.md](../reports/data_audit/ta019_hf1m_actions_2026-10-22_193000_v3/P019_PRICE_JUMP_VERIFICATION_REPORT.md) | [record](https://investor.phillips66.com/financial-information/news-releases/news-release-details/2012/ConocoPhillips-Board-of-Directors-Approves-Spin-off-of-Phillips-66/default.aspx) |
| investors.coca-colacompany.com | [UNRESOLVED_MARKET_DATA_ANOMALIES.md](../UNRESOLVED_MARKET_DATA_ANOMALIES.md) | [record](https://investors.coca-colacompany.com/filings-reports/all-sec-filings/content/0001104659-12-048265/a12-16159_1ex99d1.htm) |
| ir.amd.com | [UNRESOLVED_MARKET_DATA_ANOMALIES.md](../UNRESOLVED_MARKET_DATA_ANOMALIES.md) | [record](https://ir.amd.com/financial-information/sec-filings/content/0000002488-16-000118/q116991.htm) |
| ir.tesla.com | [UNRESOLVED_MARKET_DATA_ANOMALIES.md](../UNRESOLVED_MARKET_DATA_ANOMALIES.md) | [record](https://ir.tesla.com/press-release/tesla-announces-five-one-stock-split) |
| kiplinger.com | [UNRESOLVED_MARKET_DATA_ANOMALIES.md](../UNRESOLVED_MARKET_DATA_ANOMALIES.md) | [record](https://www.kiplinger.com/investing/stocks/amd-stock-surges-on-openai-deal) |
| massive.com | [REMEDIATION_API.md](../docs/track_a/REMEDIATION_API.md) | [record](https://www.massive.com/docs/rest/stocks/aggregates/custom-bars) |
| merck.com | [RUN_COMMANDS.md](../runs/hf20_final_p2_frozen_five_v1_0/RUN_COMMANDS.md) | [record](https://www.merck.com/news/merck-announces-first-quarter-2026-dividend/) |
| mrt.com | [UNRESOLVED_MARKET_DATA_ANOMALIES.md](../UNRESOLVED_MARKET_DATA_ANOMALIES.md) | [record](https://www.mrt.com/business/oil/article/Plunge-in-oil-price-prompts-swift-response-15118187.php) |
| msci.com | [CLASSICAL_VOLATILITY_BENCHMARK_REPORT.md](../reports/experiments/hf20_s9_mag_classical_volatility_benchmarks_2026-10-29/CLASSICAL_VOLATILITY_BENCHMARK_REPORT.md) | [record](https://www.msci.com/documents/10199/5915b101-4206-4ba0-aee2-3449d5c7e95a) |
| nasdaqtrader.com | [UNRESOLVED_MARKET_DATA_ANOMALIES.md](../UNRESOLVED_MARKET_DATA_ANOMALIES.md) | [record](https://www.nasdaqtrader.com/TraderNews.aspx?id=dtn2014-16) |
| nyse.com | [data_quality_issue_register.md](../reports/data_audit/ta018d_hf1m_long_2026-10-22_155547/data_quality_issue_register.md) | [record](https://www.nyse.com/publicdocs/nyse/markets/nyse/Report_of_the_Market-Wide_Circuit_Breaker_Working_Group.pdf) |
| ojs.aaai.org | [Recurrent_Architecture_Research.md](../docs/track_a/Recurrent_Architecture_Research.md) | [record](https://ojs.aaai.org/index.php/AAAI/article/download/27767/27575) |
| onlinelibrary.wiley.com | [Recurrent_Architecture_Research.md](../docs/track_a/Recurrent_Architecture_Research.md) | [record](https://onlinelibrary.wiley.com/doi/abs/10.1111/1468-0262.00152) |
| papers.nips.cc | [Recurrent_Architecture_Research.md](../docs/track_a/Recurrent_Architecture_Research.md) | [record](https://papers.nips.cc/paper/2015/hash/07563a3fe3bbe7e3ba84431ad9d055af-Abstract.html) |
| prd-web.optionseducation.org | [HF20_S9_MAG_Methodological_Replication_and_Options_Research_Handoff_v2_2026-10-27.md](../docs/track_a/Consolidation/HF20_S9_MAG_Methodological_Replication_and_Options_Research_Handoff_v2_2026-10-27.md) | [record](https://prd-web.optionseducation.org/strategies/all-strategies/long-straddle) |
| quantconnect.com | [PROVENANCE_AND_REUSE.md](../trading/track3/options_s2c_free_pilot_v1/PROVENANCE_AND_REUSE.md) | [record](https://www.quantconnect.com/docs/v2/writing-algorithms/datasets/algoseek/us-equity-options) |
| rpc.cfainstitute.org | [Recurrent_Architecture_Research.md](../docs/track_a/Recurrent_Architecture_Research.md) | [record](https://rpc.cfainstitute.org/research/financial-analysts-journal/2002/the-statistics-of-sharpe-ratios) |
| s203.q4cdn.com | [UNRESOLVED_MARKET_DATA_ANOMALIES.md](../UNRESOLVED_MARKET_DATA_ANOMALIES.md) | [record](https://s203.q4cdn.com/326826266/files/doc_downloads/stock-documents/2-for-1-split_Press-Release_FINAL.pdf) |
| s22.q4cdn.com | [P019_PRICE_JUMP_VERIFICATION_REPORT.md](../reports/data_audit/ta019_hf1m_actions_2026-10-22_193000_v3/P019_PRICE_JUMP_VERIFICATION_REPORT.md) | [record](https://s22.q4cdn.com/128149789/files/doc_downloads/Form-Tax.pdf) |
| sec.gov | [UNRESOLVED_MARKET_DATA_ANOMALIES.md](../UNRESOLVED_MARKET_DATA_ANOMALIES.md) | [record](https://www.sec.gov/Archives/edgar/data/1730168/000114036124033072/ny20032136x6_8k.htm) |
| sfgate.com | [UNRESOLVED_MARKET_DATA_ANOMALIES.md](../UNRESOLVED_MARKET_DATA_ANOMALIES.md) | [record](https://www.sfgate.com/business/article/tesla-shares-close-at-record-high-69-40-4503904.php) |
| spglobal.com | [index_weight_or_size_notes.md](../reports/data_audit/ta_broad_universe_2026-10-13_000736/index_weight_or_size_notes.md) | [record](https://www.spglobal.com/spdji/en/indices/equity/sp-500/) |
| ssga.com | [source_qa.md](../reports/data_audit/ta_mkt_spy_002_2026-10-11/source_qa.md) | [record](https://www.ssga.com/library-content/announcements/etfs/au/20200320-SPY-Distribution-Announcement.pdf) |
| stock.walmart.com | [README.md](../data/README.md) | [record](https://stock.walmart.com/sec-filings/all-sec-filings/content/0000104169-24-000033/wmt-20240223.htm) |
| support.twelvedata.com | [corporate_action_and_volume_basis.md](../reports/data_audit/ta_hf20_pretraining_2026-10-16_160248/corporate_action_and_volume_basis.md) | [record](https://support.twelvedata.com/en/articles/5179064-are-the-prices-adjusted) |
| techspot.com | [UNRESOLVED_MARKET_DATA_ANOMALIES.md](../UNRESOLVED_MARKET_DATA_ANOMALIES.md) | [record](https://www.techspot.com/news/77096-amd-stock-falls-22-back-missed-q3-targets.html) |
| theocc.com | [HF20_S9_MAG_Methodological_Replication_and_Options_Research_Handoff_v2_2026-10-27.md](../docs/track_a/Consolidation/HF20_S9_MAG_Methodological_Replication_and_Options_Research_Handoff_v2_2026-10-27.md) | [record](https://www.theocc.com/company-information/documents-and-archives/options-disclosure-document) |
| thestreet.com | [UNRESOLVED_MARKET_DATA_ANOMALIES.md](../UNRESOLVED_MARKET_DATA_ANOMALIES.md) | [record](https://www.thestreet.com/markets/advanced-micro-devices-amd-stock-soars-strikes-deal-to-license-chip-technology-to-china-13541237) |
| twelvedata.com | [hf_hourly_source_suitability.md](../docs/track_a/templates/hf_hourly_source_suitability.md) | [record](https://twelvedata.com/terms) |

## Methods named by the classical volatility benchmark

The October 29 report names three references supplied for its benchmark definitions. It records a local comparison of GARCH, HAR-style and exponentially weighted forecasts with S2-C. Attribution here describes those definitions. [Classical volatility benchmark report, final provenance paragraph](../reports/experiments/hf20_s9_mag_classical_volatility_benchmarks_2026-10-29/CLASSICAL_VOLATILITY_BENCHMARK_REPORT.md)

| Reference as cited | Benchmark context | Original cited link |
|---|---|---|
| Bollerslev (1986) | Conditional variance and the GARCH comparator | [DOI](https://doi.org/10.1016/0304-4076%2886%2990063-1) |
| Corsi (2009) | Heterogeneous autoregressive realized-volatility comparator | [DOI](https://doi.org/10.1093/jjfinec/nbp001) |
| RiskMetrics (1996) | Exponentially weighted historical volatility | [Technical document](https://www.msci.com/documents/10199/5915b101-4206-4ba0-aee2-3449d5c7e95a) |

## Citation qualifications

The design appendix explicitly asks for further bibliographic checks on some references, including historical editions and sections. The original November 12 audit distinguishes full texts from abstracts or accessible sections. Lohrmann–Luukka’s precise strategy rules were unavailable. Goyal–Saretto used real options observations, and neither the model-priced pilot nor the quote-blocked T6 provides a paper replication. Use the cited project source when describing why a test was proposed; use the experiment register and result tables when describing what happened.
