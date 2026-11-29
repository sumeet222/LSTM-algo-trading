# HF20 literature-derived rapid screen — actual results

**15 new independent funded books completed;12 frozen controls reused by hash pointer.** T1/T5/T4 use2021–2024/1,005sessions; T2/T3 use2022–2024/753sessions, with2021only training/context.9/9 annual CPU classifiers fitted;0neural fits/inferences. G_SOURCE/G_CAUSAL/G_ECON/G_POLICY/G_RESOURCE pass at the native research-engine level. T6 DATA_HOLD_NO_OPTIONS_PNL, bin-net HOLD and independent Stage6 HOLD remain. All15 new trading books lost money. These are HF20 adaptations, never exact paper replications.

## Verdicts

- **T1: no material S2-C retention benefit at the locked Q<1 rule.** BN-M02 has0suppressed reviews and exactly matches all13money fields of ALWAYS-S2C across1,005days. LULL-M01 suppresses2reviews and gains only$0.25, with$33.75less costs offset by worse raw-price PnL. Classical-state HOLD suppresses1,600–1,630reviews and has much smaller losses, but only6.83–9.74%mean gross versus~44%for S2-C. Different reference epochs/statistics produce very different state frequencies: original S2-C2019risk median versus separately fitted2020classical-estimator references. This is not matched turnover or evidence of superior classical/neural forecasting. No threshold was retuned.
- **T5: mixed stronger-control result.** Side-adverse sizing loses$1,960.10more than S2-C on BN-M02 and$1,143.81more on LULL-M01. It loses$1,975.07less than S2-C on BN-D03, beats EQUAL/ROLLING by$3,739.48/$262.21, but trails EWMA by$133.75. BN-D03 retains HORIZON_MISMATCH:58.12%gross versus32.22%fresh240-minute-covered gross.
- **T4: no clean neural portfolio-risk advantage.** Fixed pre2021 checks pass:88reference baskets,61calibration risk pairs, ratio E(realized portfolio endpoint squared)/E(proxy variance)=0.922. This is an in-C3-calibration scale sanity check, not independent conditional-variance validation. Pure S2-C-proxy gross timing with equal side weights loses$224.36more than historical-covariance gross timing. Adding S2-C relative weights to that proxy gains$285.76, a different mechanism. Versus fixed60S2-C, variable proxy sizing loses$1,162.36less but Sharpe worsens0.323; lower exposure/cost is not alpha. Requested targets and actual gross are distinct.
- **T2-lite: small net gain, weak probability evidence.** SIGN+MAG gains$1,200.82versus SIGN-ONLY, but Sharpe worsens0.165and Sortino worsens0.058. Binary log loss worsens in2022/2023 and improves slightly in2024; net gains are$965.43/$236.00/−$0.62byyear. mu_ind remains explicitly approximate/forecast-only.
- **T3-lite: lower loss, not isolated S2-C benefit.** FOUR-CLASS gains$2,640.72versus SIGN-ONLY and$1,439.90versus SIGN+MAG. Its latter comparison is −$110.52/+$1,989.10/−$438.67byyear: concentrated in2023. Four-class Brier/log-loss cannot be numerically compared with binary scores. Its target/action-map change is confounded with classifier specification; no four-class-without-magnitude arm was authorized. Original Lohrmann Strategies1–4 remain unverified.
- **T6: data HOLD.** Existing2024receipt has0historical bid/ask quotes; no options PnL, new options data or theoretical prices were generated.

## All new financial arms

Amounts USD; costs include borrow/commission/modeled spread/impact. Positive delta means smaller loss. Main control IDs are exact account keys; all28primary comparator patterns and adverse metrics remain in PAIRED_DELTAS.

|Anchor/arm|Net|Main control net|Delta|Sharpe|MaxDD|Costs|Gross|
|---|---:|---:|---:|---:|---:|---:|---:|
|BN-M02 / T1-S2C-HOLD|-49842.99|-49842.99|+0.00|-5.014|49.96%|50100.61|44.11%|
|BN-M02 / T1-ROLL-HOLD|-16824.11|-49842.99|+33018.88|-2.946|16.96%|13198.44|6.83%|
|BN-M02 / T1-EWMA-HOLD|-15754.28|-49842.99|+34088.71|-2.286|15.89%|13625.75|9.23%|
|LULL-M01 / T1-S2C-HOLD|-63645.99|-63646.24|+0.25|-7.120|63.65%|70142.65|43.90%|
|LULL-M01 / T1-ROLL-HOLD|-19569.16|-63645.99|+44076.83|-2.672|21.27%|17116.60|7.16%|
|LULL-M01 / T1-EWMA-HOLD|-16510.33|-63645.99|+47135.66|-2.021|17.53%|16830.37|9.74%|
|BN-M02 / T5-SIDE-ADVERSE-EWMA|-51803.09|-49842.99|-1960.10|-5.242|51.90%|50712.18|44.08%|
|LULL-M01 / T5-SIDE-ADVERSE-EWMA|-64790.04|-63646.24|-1143.81|-7.368|64.79%|68882.60|43.85%|
|BN-D03 / T5-SIDE-ADVERSE-EWMA|-11367.40|-13342.47|+1975.07|-0.400|18.26%|8119.59|58.12%|
|BN-M02 / T4-CLASSICAL-GROSS|-48742.03|-50398.00|+1655.97|-5.434|49.01%|49095.28|38.61%|
|BN-M02 / T4-S2C-PROXY-GROSS|-48680.63|-49842.99|+1162.36|-5.337|48.85%|49273.64|39.56%|
|BN-M02 / T4-S2C-PROXY-EQUAL|-48966.39|-48742.03|-224.36|-5.467|49.23%|48888.83|39.62%|
|BN-M02 / SIGN-ONLY|-39123.00|REFERENCE|NA|-4.947|39.59%|40027.13|32.72%|
|BN-M02 / SIGN+MAG|-37922.18|-39123.00|+1200.82|-5.112|38.29%|40603.85|32.78%|
|BN-M02 / FOUR-CLASS|-36482.28|-37922.18|+1439.90|-4.836|37.50%|41204.80|32.79%|

Controls: T1-S2C→ALWAYS-S2C; T1-ROLL/EWMA→T1-S2C-HOLD; T5→fixed60S2-C; T4-CLASSICAL→fixed60EQUAL; T4-S2C-GROSS→fixed60S2-C; T4-PROXY-EQUAL→T4-CLASSICAL; SIGN+MAG→SIGN-ONLY; FOUR-CLASS→SIGN+MAG. SIGN-ONLY is the supervised economic reference. Models are2022–2024only and are not pooled into a four-year leaderboard.

## Coverage, validation and reproducibility

Archived common intent gates: BN-M02 1,901/2,003; LULL-M01 1,900/2,003; BN-D03 921/998. Own in-flight/retention/covariance states further change actual reviews. T4 has52current-covariance holds. Each model has697permitted/753scheduled reviews,50causal-feature/source holds and6known halfday exclusions; all697admissions fund inventory. Full calendars, zeros, partial/failed physical orders, claims and signed actions remain. Feature keys18,039; genuine executable-unit labels17,906, including4,643F21training pairs and13,263scorable2022–24pairs.5missing nominal unit endpoints and128halfday keys are not filled; unscorable future targets never filter entries.

T2 labels use a canonical simulated one-share first causally eligible raw open at/after10:36 within expiry to exact14:30rawopen. This differs from original C3 nominal10:30-to14:29close target and size-dependent partial-fill VWAP. Funded economic books use the actual native portions/late exits/costs, not these unit markouts. Training and scalers use only original F21..Fprev forecasts/strictly prior-year mature labels; no later-checkpoint backfill, neural head, CV or new model calibration. All classifier cards/coefficients and risk support are retained.

Native first2/15-session control replay has0cash/NAV/order/cost/action differences, plus genuine-price/synthetic-state close-over-HOLD witness.93tests pass. One first-day JSON-null parsing defect and one after-core Decimal-claim checkpoint defect were repaired without changing economic rules; failed hashes/endbalances are preserved and all12,060replayed core money rows match exactly. No duplicate backupParquet or extra empirical classifier fits. Corrected core181.04s, model books94.17s,9fits1.14s, successful pipeline302.49s; peak experiment Python RSS792,674,304bytes. Those figures exclude development, static checks and the documented failed technical attempts. Raw2022–24arrays are reused in RAM; no price corpus copied to disk. Final bytes/static/source receipts are in QA_AND_RESOURCE.

All1,118sealed source hashes/mtimes are unchanged. Target/actual/binding/received-horizon notions are separate; covered240-minute exposure is not full-hold variance. PER_YEAR includes all account/side/stock/year rows, complete paired month-block descriptive variation and annual pair metrics, not IID tests or selection-adjusted significance. Raw-price/action/cost deltas distinguish alpha from lower activity. Constant-gross scaling is ARITHMETIC_NONEXECUTED, not another funded portfolio or a turnover-matched placebo. Shadow requested shares are saved, but no shadow PnL is manufactured. Exact funded-stock endpoint adverse rates, actual nominal-deadline-miss counts and peak single-short-name fractions are UNOBSERVABLE at reduced saved grain; prospective-source rates/5unit endpoint gaps are not relabeled physical outcomes. Market/side beta is UNAVAILABLE without a certified scoped benchmark. Native chronology, expiry, aggregate shares/costs and all cash/NAV checks pass; exact bin-net association remains HOLD.

These anchors/years/survivors were selected after prior results. Historical-source delivery and action vintage, assumed raw-print concessions, unverified conditional short locates, 150%collateral/borrow and censored2024positions are not independently audited. HIGH_LOSS_OR_FRICTION forbids automatic financed promotion. No2025price/label, protected2026data, vendor/options download, live/paper order or next-stage activation occurred.

**One future hypothesis, NOT RUN:** on separately authorized untouched data, compare this fixed four-class action map with versus without the frozen magnitude input, keeping every other feature, source and cost rule fixed. That would isolate magnitude's contribution; current four-class gains do not. Do not tune these repeatedly inspected2021–24years or open protected data to pursue it automatically.

Final metric-basis note: new model books retain the inherited active-window statistic10:36–close-minus14, labeled explicitly; it is not falsely presented as exact10:36–14:30exposure. Exact model-specific active-window, actual nominal-deadline-miss counts and filled-stock endpoint rates are unavailable from reduced saved grain. Received-mark RTHgross is exact on its stated measured denominator; unmeasurable intervals stay flagged. Funded NAV/cost/risk, target rules and chronology checks are valid. Foregone shadow-trade PnL is not manufactured. A portability-only final CLI edit uses the OSdefaultTemporaryDirectory; no accounting, prediction or rule changed. Full type check rerun after it.
