# HF20 Hybrid Long/Short — Forty Signal Families and Source Adapters

**Version:** v0.2, 12 November 2026  
**Status:** Frozen *candidate-ID and source-contract* design for a proposed retrospective rapid screen; **not** an assertion that every signal is executable at 10:35 or has verified historical predictions.  
**Role:** Companion 1 of 3. The numerical portfolio/exit methodology lives in `HF20_Hybrid_Trading_Methodology_and_Frozen_Parameters_v0.2_2026-11-12.md`; the actual Codex task lives in `HF20_Hybrid_240_Account_Rapid_Screen_Codex_Prompt_v1.0_2026-11-12.md`.

## 0. Authority and non-negotiable source discipline

This document enumerates **40 intended directional entry identities**, not 40 new fitted models and not 40 guaranteed viable 10:35 streams. Reuse exact *previously executed* source/strategy code, saved configurations, source availability, and model artifacts when present. Consult, in this order:

1. Original executed strategy registries/configs/implementations and immutable run receipts, where available (authoritative for actual historical behavior).
2. `HF20_Track2_Directional_Strategy_Research_Menu_Micro_and_Retail_2026-11-10.md` for M01–M09 / R01–R09. **Research menu:** in places it gives alternatives rather than executed parameters; do not invent a historically executed parameter.
3. `HF20_Track2_Twenty_LongShort_Strategy_Design_60pct_Lull_Focused_v3_2026-11-11.md` for the twenty MICRO/LONG/BN/LULL directional scores and their original source constraints. Its **old fixed 5/5 exposure, original 60% target, overnight micro flattening, 5/10-session minimum holds, and original rank-based *exits*** are superseded for *the new hybrid* by v0.2 methodology. **Signal formulas, historical lookbacks, and data-maturity logic remain relevant.**
4. `HF20_Track2_Three_Final_Trading_Strategies_Partner_Replication_Spec_2026-11-11.md` as an additional identity check for R01-A, M04-T480, R07-PERSIST; where it says SOURCE-CHECK REQUIRED, do not present its portable description as a proven executed rule.
5. Completed 12 Nov literature-derived rapid-screen **execution records** for `SIGN+MAG` and `FOUR-CLASS`; the 12 Nov literature-audit memo itself is research inspiration, not evidence of a trained classifier.

For each proposed algorithm, Codex must produce an append-only `SIGNAL_SOURCE_AUDIT.csv` row containing: `algorithm_id`, family, root source filename/hash, actual code/config/run hash, native formula, native direction/score, exact thresholds, feature end time, `available_at`, eligible 10:35 clock status, true trained-model availability, years supported, number of eligible names/peers, distinctness from another ID, and any `HOLD_*` reason. An ambiguous **material** trigger, clock or model provenance is a `HOLD_SPEC`/`HOLD_TIME`/`HOLD_MODEL`, **not a substitute generic signal**. Keep all 40 rows even when blocked. Fix all identity decisions before reading the new screen's P&L.

**Shared portfolio overlay:** All *admitted* native entry signals feed the same v0.2 hybrid risk/sizing/exit engine. They do not retain their previous mandatory 240-minute closing, intraday flat-by-close, 5/10-day tenure, historical H85 funding, forced 5-long/5-short replacement, or original `R07-PERSIST` double-confirmation as an additional exit. Otherwise the B/C and 4-day/weekly/biweekly comparison would not isolate the newly proposed methodology.

## 1. Exactly 40 core algorithms

| IDs | Group | Count | Historical supported OOS years* |
|---|---|---:|---|
| M01–M09 | Original intraday directional hypotheses | 9 | 2021–2024 if native 10:35 support passes |
| R01–R09 | Original retail/weekly directional hypotheses | 9 | 2021–2024 if native 10:35 support passes |
| MICRO-CROSS-60, LONG-HORIZON-CROSS-60, BN-M01–M05, BN-D01–D05, LULL-M01–M04, LULL-D01–D04 | Twenty 60%-design directional signals | 20 | 2021–2024 if native 10:35 support passes |
| T2-LITE-SIGN+MAG, T3-LITE-FOUR-CLASS | Fitted literature-derived classification signals | 2 | **2022–2024 only**; 2021 was training/context |
| **Total** | | **40** | |

*An ID's historical experiment dates do **not** prove a valid 10:35 candidate stream. The hybrid tester must check 10:35 input maturity independently. No 2025 stock price/label and no protected 2026 material may be opened. All periods are exploratory after extensive repeated study.

### 1.1 Original intraday family: 9 source-native adapters

These descriptions are **source-menu synopsis**, not a claim that all missing numeric thresholds are known from the menu. Consult exact executed code/config or `HOLD_SPEC`.

| ID | Native signal and direction | 10:35 eligibility checks / restrictions |
|---|---|---|
| **M01** | Past completed 60-scheduled-minute log-return continuation: buy positive moves, short negative moves only when native past-only move-strength threshold passes. | Need a truly completed first-hour 60m return, native same-clock scale/threshold. |
| **M02** | Short-horizon return reversal: invert the sign of a sufficiently large historical **30m or 60m** received return. | Original source allowed alternatives; use exact historically frozen window/threshold, not a P&L-selected choice. |
| **M03** | Opening-gap fade: \(g=\log(O_d/C_{d-1})\); trade \(-\mathrm{sign}(g)\) if native prior-history gap threshold holds. | Opening bar and previous close must be received and on compatible split units by 10:35. |
| **M04** | Gap continuation **after first-hour price agreement and observed volume confirmation**: \(\mathrm{sign}(g)=\mathrm{sign}(r_{open})\); follow the gap. | 10:30 first-hour data received; native confirmed volume baseline, magnitude and ranking must be verified. |
| **M05** | Opening-range breakout: buy above already completed opening-range high, short below opening-range low, each with native noise buffer. | Completed 09:30–10:00 range can be eligible; original option of 09:30–10:30 and threshold must be resolved from actual executed version. |
| **M06** | 60m stock-specific residual continuation: \(a_i=r_{i,60}-\bar r_{-i,60}\), where peer mean excludes \(i\); long strongest positive, short strongest negative **native** qualified signals. | Use contemporaneously eligible peers only; original menu top two each side and minimum peer support; do not coerce five each side. |
| **M07** | Historical same-clock half-hour return persistence: use mean of the prior 20 completed sessions' *next* 30m returns after that clock, never current day's future next half hour. | At 10:35 only past completed session observations may enter; source-native threshold required. |
| **M08** | High-volume 60m reversal: reverse recent return only if a prior-normalized activity shock and return-magnitude gate both pass. | Last-hour observed volume, previous-20 same-clock reference, native cutoffs; no current full-day volume. |
| **M09** | Late-day (14:30/15:30) observed intraday move reversal across overnight boundary. | **Default `HOLD_TIME`: the source-native trigger is late-day.** Do not fabricate a 10:35 replacement; permit only if real executed 10:35 variant exists with authenticated provenance. |

For M01–M09, the previous *micro-mode* costs, intra-hour selection cadence, original 240-minute exits and maximum six-new-orders-per-day defaults are **historical**, not part of new common 10:35 / v0.2 retail-cost hybrid. Do not replace source-native event activation with an all-20 rank just to fill positions.

### 1.2 Original retail/weekly family: 9 source-native adapters

| ID | Native signal and direction | Important source guard |
|---|---|---|
| **R01** | Six-minus-one-month momentum, \(J_i=\log(C_{i,d-22}/C_{i,d-126})\); source menu prefers up to two positive strongest longs and two negative weakest shorts. | Last completed session only; do not require five names if native source has two. |
| **R02** | 20/60-completed-session moving-average trend, signed by short-versus-long trend with source-frozen threshold. | A daily score computed from **previous** session is valid at 10:35; native threshold must be evidenced. |
| **R03** | Break of preceding 20-session high/low channel by a genuinely observed and received current price plus native buffer. | Do not fill at the breakout price/bar or use today's future high/low. |
| **R04** | Prior five-session contrarian ranking \(J_i=\log(C_{i,d-1}/C_{i,d-6})\); long prior losers / short prior winners (native source top/bottom two). | Last completed session only. |
| **R05** | Historical related-stock pairs (`KO/PEP`, `XOM/CVX`, `BAC/WFC`), past-only hedge beta and residual \(z\); trade opposite legs based on spread deviation. | **Atomic two-leg admission** and two-leg funding. When either leg exits by stop/forced action, prospectively close companion leg (`PAIR_INTEGRITY_EXIT`) without fictional simultaneous fills. No later unilateral residual directional exposure masquerading as a pair. |
| **R06** | Five-session residual reversal after a past-only 60-session market beta estimate; long most negative and short most positive qualified residuals. | Historical beta estimation must not include future daily observations; use genuine leave-one-out reference where appropriate. |
| **R07** | Volatility-compression then past-20-session price-channel breakout: historically quiet state, followed by genuinely received channel crossing; enter in breakout direction. | **Sparse event**, preserve native threshold; never require nonzero cross-sectional MAD; original R07-PERSIST altered exits, which v0.2 replaces. |
| **R08** | Overnight–intraday divergence, a prior-10-session comparison; original retail strategy specified a **late-day** entry scan. | **Default `HOLD_TIME`** until a verified 10:35 version with identical native information and documented clock exists. Do not move a late-day signal backward in time. |
| **R09** | Prior-five-session abnormal high-volume relative strength based on prior-60-session volume baseline. | Source-native volume unit adjustments / score sign / thresholds; previous completed session only. |

R05 cannot be allowed to keep an unhedged, surviving opposite leg merely to improve returns; implement pair stop/exit integrity as described above. Its separate financial short-source assumptions remain conditional.

### 1.3 Twenty MICRO/LONG/BN/LULL directional scores: native definitions

The equations below are **an aid to source checking**; use the complete November 11 v3 design for exact historical support, floors, clipping, feature windows, missingness and rescaling. Only the directional signal survives into the new hybrid. The previous v3 portfolio timing/exit rules are superseded.

Notation: \(r_{i,k}(t)\) = completed last \(k\) scheduled-minute log return; \(a^k_i=r_{i,k}-\mathrm{median}_{j\ne i} r_{j,k}\); \(C_{i,d-1}\) = previous completed daily signal close; \(O,H,L,V\) = split-consistent prices/volumes; \(\sigma\) = source-specific *past-only* variability; \(\mathrm{clip}(x,l,u)=\min(u,\max(l,x))\). High score means more desirable long versus short, **not necessarily an estimate of positive signed return**.

| ID | Original directional score or essential definition | Stock selection meaning / time support |
|---|---|---|
| **MICRO-CROSS-60** | \(S_i=a^{60}_i\). | 60m leave-one-out residual continuation; 10:30 data received by 10:35 if source permits. |
| **LONG-HORIZON-CROSS-60** | \(S_i=\log(C_{i,d-22}/C_{i,d-126})\). | 6–1-month momentum. The `-60` suffix is historical *gross-budget version*, not a new holding age. |
| **BN-M01** | \(S_i=-a_i^{30}/\max(\sigma_{i,h,30},10^{-4})\). | Short-term market-relative reversal. |
| **BN-M02** | \(S_i=\tfrac12 g_i/\max(\sigma_i^g,10^{-4})+\tfrac12 u_i/\max(\sigma_i^u,10^{-4})\), \(g_i=\log(O_{i,d}/C_{i,d-1})\), \(u_i=\log(P_{i,10:30}/O_{i,d})\). | Opening gap + confirmed first-hour follow-through; first-hour score can be available by 10:35. |
| **BN-M03** | \(S_i=-\log(P_{i,t}/VWAP_{i,t})/\max(\sigma^{VWAP}_{i,h},10^{-4})\). | Past-observed volume-weighted-price deviation fade; no future full-session VWAP. |
| **BN-M04** | \(S_i=\mathrm{mean}_{20\ prior\ sessions}(r_{i,30,h})/\max(\mathrm{sd}_{20\ prior\ sessions}(r_{i,30,h}),10^{-4})\). | Same-clock historical drift. |
| **BN-M05** | \(S_i=\frac{a_i^{60}}{\max(\sigma_{i,h,60},10^{-4})}\mathrm{clip}(\sqrt{V_i^{60}/\max(V^{ref}_{i,h},\varepsilon_V)},0.5,2)\). | Relative movement amplified by observed activity. |
| **BN-D01** | \(S_i=-\log(C_{i,d-1}/C_{i,d-6})\). | Five-session reversal. |
| **BN-D02** | \(S_i=-\sum_{k=1}^5[r_{i,d-k}-\widehat\beta_{i,d}r^{(-i)}_{m,d-k}]\), \(\hat\beta\) from prior d−65..d−6. | Historical market-residual reversal; exclude scored five-day interval from beta fit. |
| **BN-D03** | \(S_i=\log(SMA20_{i,d-1}/SMA60_{i,d-1})/\max(\sigma^{daily}_{i,60},10^{-4})\). | 20/60-session trend. |
| **BN-D04** | \(S_i=2\mathrm{clip}((C_{i,d-1}-L^{20}_i)/(H^{20}_i-L^{20}_i),0,1)-1\). | Price location within prior-20-session channel. Reject zero width. |
| **BN-D05** | \(S_i=\sum_{k=d-10}^{d-1}(ON_{i,k}-ID_{i,k})\). | Historical overnight–intraday divergence. |
| **LULL-M01** | \(S_i=\mathrm{clip}[(.5a_i^{30}+.5a_i^{60})/\max(.5\sigma_{i,30}+.5\sigma_{i,60},10^{-4}),-10,10]\). | Two-window relative momentum scaled by same-clock history. |
| **LULL-M02** | \(S_i=-[\log(P_{i,t}/VWAP_{i,t})/\max(\sigma_{i,60},10^{-4})]\mathrm{clip}(1/\sqrt{\max(U_i,.25)},.5,2)\). | Low-activity VWAP fade. |
| **LULL-M03** | \(S_i=\mathrm{clip}[\log(P_i^{end}/P_i^{start})/\max(range_i,10^{-4}),-2,2]\cdot\mathrm{clip}[\sqrt{range_i^{ref}/\max(range_i,10^{-4})},.5,2]\). | Compression-weighted channel slope. **At 10:35 use the design's 60-minute first-hour variant, not its unavailable 90-minute 13:35 variant.** |
| **LULL-M04** | \(S_i=-[g_i-\mathrm{median}_{j\ne i}g_j]/\max(g^{ref}_i,10^{-4})\times\mathrm{clip}[1/(1+RV_i^{60}/\max(\sigma_{i,60},10^{-4})),.25,1]\). | Quiet opening-gap fade, current first-hour realized-range support. |
| **LULL-D01** | \(S_i=\mathrm{clip}[\log(C_{i,d-22}/C_{i,d-126})/\max(\sigma_{i,60},10^{-4}),-20,20]\). | Historical-vol-normalized 6–1-month momentum. |
| **LULL-D02** | \(S_i=-\mathrm{clip}[E_i^{(5)}/\max(\sqrt5\sigma_i^e,10^{-4}),-10,10]\). | Quiet 5-session residual reversal using prior beta-fit residual scale. |
| **LULL-D03** | \(S_i=\sum_{k=1}^{20}r_{i,k}/\sum_{k=1}^{20}|r_{i,k}|\) if denominator \(>10^{-6}\), else 0. | Smooth historical 20-session trend / efficiency ratio. |
| **LULL-D04** | \(S_i=\mathrm{clip}[trend20_i/\max(R20_i,10^{-4}),-2,2]\cdot\mathrm{clip}[\sqrt{\max(Rref_i,10^{-4})/\max(R20_i,10^{-4})},.5,2]\). | 20-session compressed range drift; `Rref` is median of five nonoverlapping 20-session ranges from prior 100 completed sessions. |

**Original broad-net convention:** top five score ranks long and bottom five short when ≥10 eligible. In the **new hybrid**, this is only the native *candidate-generation* convention; existing open positions can exceed ten, no forced opposite-side reversal, and candidates must additionally pass the source-appropriate entry and funding filters. If an algorithm's actual executed native signal differs from its v3 design synopsis, record the difference and treat the executed entry identity as authoritative rather than silently pretending the two are equivalent.

### 1.4 Literature-derived classifiers: 2 fixed saved signals

| ID | Verified history from 12 Nov completed screen | Required restrictions |
|---|---|---|
| **T2-LITE-SIGN+MAG** | Fitted supervised binary sign model using frozen S2-C magnitude and other causal features; prior rapid report: 9/9 total lightweight fits **across T2/T3**, no new LSTM fit; sign-plus-magnitude funded arm (2022–24). | Use **saved T2 signed predictions, fitted coefficients, feature/readiness manifests and original direction/action map**, never unverified formula re-creation or S2-C auxiliary signed heads. No new fitting. |
| **T3-LITE-FOUR-CLASS** | Fitted four-outcome direction/strength classifier, 2022–24; published Lohrmann four exact strategies were not verified, so this is an **HF20 adaptation**. | Use **saved T3 four-class probabilities, original fixed long/short action map, fitted coefficients and chronology**, never manufacture model scores from the 2021 training labels. No new fitting. |

The completed literature-derived screen recorded 697 admitted reviews out of 753 scheduled for each trained-model economic lane, with 50 causal/source holds and six known half-day exclusions, and 17,906 genuine executable-unit labels from 18,039 feature keys (4,643 from F21 training/context, 13,263 scorable in 2022–24). These are **prior-run reference checks**, not guarantees that the new three-frequency selection streams share those counts. If original saved T2/T3 predictions or a legal 10:35 map are missing, mark the corresponding six planned lanes `HOLD_MODEL`/`HOLD_TIME`. No T2/T3 results may be pooled into 2021–2024 trading totals.

## 2. Historical named variants: explicit identity audit, **not three extra automatic accounts**

| Named historical policy | Retained native *entry* information | What must NOT be inherited into new hybrid | Count decision |
|---|---|---|---|
| **R01-A (H85)** | Six-minus-one-month historical positive/negative winner/loser ranking; audit any native ranking restrictions or exact observed entry strength distinct from R01. | H85 new-funding reserve, discretionary old trailing stops, ten-session maximum holding age. | Fold into R01 entry identity if the native signal is identical; otherwise report `VARIANT_DISTINCT_ENTRY` and request a separate pre-outcome version before adding accounts. |
| **M04-T480** | First-hour-confirmed opening-gap continuation, including verified original sign/gap/volume evidence; check if the entry predicate differs from the basic M04. | The `T480` fixed **480-minute** exit, the old micro schedule and any V3 M04 exit logic. | Fold into M04 if same actual entry; otherwise `VARIANT_DISTINCT_ENTRY` and do not silently exceed core 40. |
| **R07-PERSIST (H85)** | Volatility contraction + channel breakout; audit native breakout definition. | H85 budget, two-day channel-failure confirmation **as exit**, ten-session holding maximum and old native stop. | Fold into R07 if same entry; otherwise `VARIANT_DISTINCT_ENTRY` under separate user review. |

A historically profitable *exit rule* cannot appear as a new *entry strategy* after that exit rule is explicitly replaced. Preserve the historical outcomes as background only; don't carry their historical profits into the new hybrid scorecard.

## 3. Deterministic entry-adapter contract (pre-P&L)

- **Continuous, cross-sectional ranks (e.g. BN/LULL):** first form the *source-native* eligible score distribution, with the source's native top-five/bottom-five candidate interpretation. For a continuous family **only**, apply the additional v0.2 asymmetric robust score filter if the source has ≥10 valid peers and positive, finite MAD: \(Z=(S-\operatorname{median}S)/(1.4826\operatorname{MAD}(S))\); admit long if \(Z\ge 0.50\), short if \(Z\le-0.85\). If MAD is zero/undefined, no new entry from that particular scheduled source selection (`FLAT_CONTINUOUS_SCORE`), **but old holdings stay managed**. Do not recode binary events as continuous ranks.
- **Sparse/event/signed threshold source (e.g. opening breakouts, pairs, T2/T3 classifiers):** preserve genuine native thresholds, signs and native candidate count. Do **not** impose MAD-Z or force 5/5. If a separate meaningful short-confirmation/strictness rule is not source-supported, do not invent one; the asymmetry still exists through exit distance, long/short caps and portfolio admission rules.
- **Source-native score sign remains decisive for M/R and trained classifiers:** an all-positive signed forecast panel cannot be arbitrarily turned into shorts by a center-ranked Z. Retain native positive/negative eligibility. A source label `NO_ACTION`, `NEUTRAL`, or zero means no trade.
- **No automatic replacement:** original existing holding on the same sign goes to the daily cost-aware resize decision, not a new entry. Opposite sign while held is ignored as a new order; existing position stays until a hybrid stop or hard financial exit. Old holdings removed from the latest selection remain open and monitored. If full cash/position/sector caps are reached, omit the new candidate; do not liquidate a profitable survivor just to restore native 5/5 counts.
- **Paired signals:** both legs must pass a common atomic entry feasibility test. If either leg triggers a hybrid stop, the other leg is instructed to close prospectively as well, at genuine later fills; partial/missing exits remain liabilities and do not create a phantom simultaneous hedge.

**Critical experiment fact:** Filtering continuous native candidates by the new robust-Z strength test is a *new, frozen entry overlay* and may reduce activity greatly. It is not an executed historical signal identity; report `native_candidates`, `Z_gate_pass`, `cost_gate_pass`, `funded` per ID, year, cadence and side. No P&L-based relaxation.

## 4. Quick validity checklist before launching the 240 maximum accounts

- [ ] Exactly 40 unique core IDs, 9+9+20+2, and six status rows per ID (3 cadences × B/C); **up to 240 executed**, never claim 240 if some HOLD.
- [ ] All 40 source hashes/config/thresholds are bound, no silent substitutions.
- [ ] 10:35 is genuinely legal for each native candidate; M09/R08 need special scrutiny.
- [ ] T2/T3 2022–24 only; no new model fitting and no 2021 scores presented as OOS.
- [ ] Existing prior variants identity-checked, neither dropped silently nor counted in addition without permission.
- [ ] No new-model direction inferred from S2-C magnitude ranking or training-only auxiliary heads.
- [ ] Shared B/C historical source, observed-price, account capital, cost and new entry eligibility until their exit states lawfully diverge.
- [ ] No forced liquidation at 4-/5-/10-day cadence, nor original M/R nominal 240-minute or M04-T480 age.
- [ ] All missingness/failures and negative/zero-trade accounts remain in the results.
