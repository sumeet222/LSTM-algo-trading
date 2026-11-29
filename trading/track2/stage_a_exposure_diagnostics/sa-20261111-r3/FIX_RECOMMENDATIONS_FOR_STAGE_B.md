# Prioritized Stage B fix specification

Stage A does not authorize or execute Stage B. Recovery counts below are
**NONEXECUTED_SOURCE_FEASIBILITY**, never improved exposure/NAV/returns. r4 remains
100%-GROSS ORIGINAL; v3 is a new60% policy. The smallest defensible sequence is:

1. **P0: make failure and source lineage explicit.** Keep all original controls,
   model outputs, accounts and results immutable. Audit the historical endpoint
   derivative against existing raw source before weakening any control. Ten of16
   bounded missing endpoint pairs are source-present now; broad recovered-event
   count is not measured. Confirm rights, exact price basis and availability first.
2. **P1: apply the proposed v3 eligibility ordering explicitly and fix the unfunded
   weekly refresh.** Test both separately. Eligible-pool selection changes the stock
   population; a weekly startup refresh alone produces only79 source events. Do not
   call daily pool capacity a tenure-respecting weekly portfolio. First require
   causal source sufficiency, then a small separately authorized funded test.
3. **P1: preserve and instrument execution.** A 60% budget can ease dollar-size
   constraints but cannot change missing q. Measure cash, locates/conditional short
   assumptions, partial fills and risk state; do not switch off safeguards to hit
   occupancy. Standalone EQUAL is allowed only as a clearly unpaired population.
4. **P2: version any new40-valid control recipe only if audits do not solve the
   source deficiency.** Original strict known-missing policy was deliberate. Define
   EWMA timing/initialization over gaps and all source identities in advance. Keep
   old complete-window controls as the frozen historical benchmark.
5. **Do not prioritize a30-minute delay or the80-account screen.** Waiting brings
   no unchanged-source admissions. Five-minute v3 clocks are a declared timing
   policy, not a remedy for years of missing historical controls. A future forecast
   origin or interpolated prediction is never substituted for the absent old one.

The following rows have the required evidence, location, causal change, matching
consequence, observed recovery or bound, execution impact, audit risk and test.
The machine-readable equivalent is FIX_SPEC.csv.

## P0 — Opaque aggregate q failure and wrong signal lineage label

- **evidence:** 3001 events reproduced; 1807/995 rejections; LONG signal age914 at admission.
- **code config location:** engine.refresh:233; risk_inputs.values:198.
- **minimal causal change:** Log per-stock EQUAL/rolling/EWMA/model/ref/availability masks, actual direction-source origin, primary plus all flags, pre-submit account state.
- **same arm comparability:** No economic change; identical arm IDs.
- **source admission recovery:** 0 new admissions; makes attribution auditable.
- **execution implications:** Capture desired/requested/submitted/filled separately.
- **audit risk:** Do not label generic current origin as old directional snapshot.
- **validation test:** Assert3001 keys, disjoint2802 primaries, true source cutoff<=decision.

## P0 — Old endpoint derivative differs from r4 raw source

- **evidence:** 10/16 stratified AVGO missing endpoint pairs now source-present;6 still incomplete.
- **code config location:** completion_v2/cache.py:232 source_movements; old bounded_raw_anchor_tape.
- **minimal causal change:** Bounded exact-anchor provenance audit; if terms/availability valid, write NEW derivative preserving original full-60 formula; keep originals immutable.
- **same arm comparability:** Keep frozen S2C; new control-data version and overlap parity.
- **source admission recovery:** Global event recovery NOT_MEASURED; bounds0–1799 MICRO/0–995 LONG; not10/16 extrapolation.
- **execution implications:** Original partial-fill and receipt rules remain.
- **audit risk:** Retrospective retrieval is not proof of timely historical receipt; action transform parity needed.
- **validation test:** All previously finite scales unchanged; exact two endpoint identities; no interpolation or post-2024 data.

## P1 — Choose fixed ten before eligible-risk pool; one-name veto

- **evidence:** Original input-pool K5 capacity1644/2003 MICRO,816/998 LONG; weekly171/209.
- **code config location:** engine.refresh + policy.basket; v3 sections2.1 and7.2.
- **minimal causal change:** For NEW60pct IDs, require causal per-name input availability BEFORE common eligible ranking; select top/bottom5 symmetrically; retain weekly/tenure policy.
- **same arm comparability:** Same eligible basket for all arms; changed population versus r4, not a paired r4 improvement.
- **source admission recovery:** Candidate-source capacity only; not weekly-state/funding guarantee; K4 sensitivity1644/821.
- **execution implications:** Recheck caps, cash, volume and forced exits; no borrowed side slots.
- **audit risk:** Availability can change membership; preregister mask and do not screen by magnitude/returns.
- **validation test:** Exact origin/fold match; >=10 eligible; disjoint5/5; no daily LONG membership drift.

## P1 — Initial pending basket outranks weekly review

- **evidence:** Frozen914sessions; pure weekly-refresh-only79/998 ready, first2021-05-27; weekly16/209.
- **code config location:** engine.refresh pending_initial branch before elif weekly.
- **minimal causal change:** While UNFUNDED, replace startup candidate only on a genuine weekly completed-signal review; retry that weekly candidate daily; after funding retain tenure rules.
- **same arm comparability:** All four arms use same future-blind weekly candidate; substantive startup-policy version.
- **source admission recovery:** 79 source-feasible events, not continuous occupancy; first ordinary weekly-ready2022-05-09.
- **execution implications:** Do not backdate fill or treat daily retry as daily ranking.
- **audit risk:** Weekly refresh alone leaves most original all-ten controls missing.
- **validation test:** Assert no intraday/future daily close; candidate changes only weekly; age<=next scheduled weekly review.

## P2 — Strict60complete versus >=40 language

- **evidence:** 9875 selected bad-control instances have40–59; only10 have<40; fixed-basket sensitivity1675 MICRO/834 LONG.
- **code config location:** risk_inputs.control:20; original signals.controls strict known-missing policy.
- **minimal causal change:** Only if needed, separately version missing-sample recipe: >=40 genuine matured observations in original60 window; define EWMA decay/index initialization through gaps; never impute.
- **same arm comparability:** Classical benchmark definition changes; original cache remains frozen; no backfill of S2C.
- **source admission recovery:** 1675/2003 and834/998 fixed-basket sample/model/market sufficient; q values NOT calculated here.
- **execution implications:** Funding and size bands untested.
- **audit risk:** Do not silently weaken a frozen control or optimize missingness to favor S2C.
- **validation test:** Past-only endpoint maturity, count39 fails40 passes; exact refs/floors; compare original fully complete windows.

## P2 — Wait windows mistaken for source repair

- **evidence:** +5,+10,+15,+30,+60 unchanged-source extra0; 14 maturity-window cases also rescue0.
- **code config location:** RiskInputs.values fixed-origin lookup; engine.ticket:120 and execute:168.
- **minimal causal change:** Use v3 declared10:35/13:35 if separately implemented; preserve10:30/13:30 origin and horizon. Do not add30min waits as a cure.
- **same arm comparability:** No stale-origin relabel; all four arms share clock/fallback.
- **source admission recovery:** 0 observed source recovery from waiting.
- **execution implications:** First fill strictly later than decision; origin+15/30 exceed original orderexpiry; explicit signal lifetime required.
- **audit risk:** Provider arrival metadata unavailable; receipt clocks are inherited assumptions.
- **validation test:** DST/halfday, decision+1<=expiry; old forecast never becomes a new origin.

## P1 — Rejected-source funding states unlogged; accepted orders can be partial

- **evidence:** 153 capital/borrow hold ATTEMPTS;31 zero-fill orders/16821,135 with unfilled shares,2008 multi-portion.
- **code config location:** engine.fits:143; execute:168; risk_and_carry:315.
- **minimal causal change:** Instrument source-admitted attempts: quantities, reserved cash/claims, vol source timestamp, remaining cap, lot rounding, expiry, actual risk reason; retain conservative guard.
- **same arm comparability:** No financing relaxation; preserve matched intent and arm-specific physical paths.
- **source admission recovery:** Funding recovery NOT_IDENTIFIABLE; initial dollar capacity not inferable from raw presence.
- **execution implications:** 60pct may need partial fills; single prior-bar6k cap only78/196 MICRO and0/3 LONG accepted events.
- **audit risk:** Print notional is not quote/borrow capacity; do not scale r4 economic results0.6.
- **validation test:** Budget0.6/side0.3/name0.09; no proceeds recycling; per-portion prior-volume cap; pending orders and end claims visible.

## P2 — Predeclared combined source-capacity sensitivity

- **evidence:** 40valid + symmetricK5 + completed weekly snapshot + wait5:1904/2003 MICRO,949/998 LONG.
- **code config location:** Diagnostic bundle in stage_a_exposure_diagnostics.py; not executed strategy.
- **minimal causal change:** Consider only after P0 audits; separate recipe and membership versions; freeze before any Stage B economics.
- **same arm comparability:** New common population; not r4 repair/performance claim.
- **source admission recovery:** Candidate-pool upper bound95.06%/95.09%; no tenure/cash-state replay; raw5 for reranked names not separately proven.
- **execution implications:** Requires new wait/lifetime, weekly lock and funded execution checks.
- **audit risk:** Not a selected profitable variant; no returns consulted.
- **validation test:** Predeclare bundle once; source parity then isolated small Stage B validation before80-account campaign.

## Probe interpretation and unsupported shortcuts

P1: EQUAL direction/market input is available at2002/2003 MICRO and998/998 LONG
original events. Classical-only availability is203/2003 and3/998; S2C-only is1682
and834. Decoupling S2C alone therefore does not repair the historical controls.
All-four comparisons must use exactly the same matched population; unpaired baseline
occupancy must never be attributed to the LSTM.

P2: K5/K4 are symmetric candidate-pool capacity checks from prior-information scores,
not a replay of membership/tenure/caps. At LONG171/209 weekly reviews there are10
jointly eligible rankable names, but that does not prove the chosen weekly basket
has complete fresh forecasts on every later daily sizing date. K4 is a sensitivity,
not an implemented fallback or license to move a missing side's allocation.

P3: P3_FIXED_WEEKLY_CANDIDATE is the independent probe, with a fixed top/bottom
candidate inside each week and original q values. The summary's explicitly named
P2_WEEKLY_SCORE_ELIGIBLE_POOL... row is a duplicate pool bound, not pure persistence.
Existing r4 already retains positions/weights through missing refreshes; the failure
is often INITIAL admission. Reusing the previous weight is not creating a forecast
for a new date. A 914-session-old direction is distinct from a current 240-minute
magnitude forecast; log both ages.

P4: No selected event failed stale-price freshness. The code already accepts last
received marks within5min. A missing bar inside the required contiguous60-minute
signal cannot be repaired by later unrelated bars. Rebuilding later features changes
the signal cut-off. A valid old daily signal may persist under an explicit weekly
rule; an old LSTM forecast may not be called today's forecast. Action/split basis
changes require a verified transform. Provider arrival and internal model-feature
missing-field causes are not available in this compact archive.

P5: cash/caps/participation are downstream of the source veto. Source readiness and
actual funding remain distinct. First conditional raw opens are ex-post observed
print candidates with a prior-volume bound, not known tradable quotes at decision.
Under the original assumption, each selected stock has a next valid bar/positive
prior cap, but a desired multi-thousand-dollar ticket can require several portions.
Do not lengthen expiry to manufacture absent historical predictions or remove costs,
short collateral, minimum tenure, split handling or genuine unknown claims.

The single diagnostic bundle was fixed in code before its source counts were
measured, not selected by profit. Its95% figures are candidate-pool/sample-sufficiency
bounds, not a complete stateful strategy or an exact future delayed-fill count.
No classical q was rebuilt and no model was inferred. A later funded evaluation
must bind its new control-data/recipe version and assess daily fixed-basket coverage.

Closing status: **PARTIAL_SOURCE_GAPS**. Global recovered source admissions from
cache repair, historical provider arrival times, exact missing model-feature cause,
rejected-event funding constraints, actual borrow/quotes and future60% execution
remain unsupported. Preserve these holds rather than filling them with estimates.

## Endpoint-source lineage refinement

ENDPOINT_SOURCE_LINEAGE.csv checks all32 sampled endpoint positions against the original requested-key plan, original anchor tape, canonical monthly rows and existing gap supplement. The16 missing points were all requested;10 now exist only in the r4 gap supplement and6 remain absent. Thus the observed discrepancy is omitted use of the later verified supplement in the old control derivative, not evidence of a source-plan timestamp bug or delayed model issuance. Do not extrapolate this sample to full-event recovery.
