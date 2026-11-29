# Codex Session Report

## 1. Session metadata

- Date/time: 12 November 2026 EST; pipeline receipts use UTC on 13 November.
- Contributor/session: Codex, HF20 hybrid v0.2 continuation amendment v1.1.
- Requested task: repair the missing-document global gate, implement/test/pilot the new persistent B/C engine, then execute every source-valid lane without further approval.
- Branch: `feat/track-a-data-intake`.
- Starting/ending HEAD: `95e8e5a62b4a7e04c1f1fd69d00536adf5b73c8a`; no commit.
- Starting tree: many preexisting untracked owner root specifications, prior experiment code/data/reports/tests and explorer; all preserved. Tracked diff clean.
- Ending tree: same preserved work plus this additive namespace, tests, amendment transcription and three new attempt folders/report; uncommitted.
- Remote fetched successfully at start, 0 ahead/0 behind. No pull, merge, stash, reset, commit, push or PR.
- Final run: `reports/experiments/hf20_hybrid_40x3x2_v02_g0amend_20261113_r3/`.

## 2. Executive summary

Completed one full 216-account funded screen: 36 source-valid IDs × F4/W1/W2 × B/C, each 1,005 sessions in 2021–2024. G0 amended source contract, 110 G1 tests, actual-source G2 fixtures/fixed pilot/resume parity and full G3 accounting pass. G4 core economic reporting COMPLETE_EXPLORATORY, with explicitly qualified diagnostic fields. 240 total roster rows include 12 HOLD_TIME (M09/R08) and 12 HOLD_MODEL (T2/T3). Zero fake zero-return held accounts and zero VALID_NO_TRADE accounts. 48 positive and 168 negative funded books, 108 B/C pairs; C wins exactly 54. Highest net BN-D04 W1-C +$11,960.32, worst R02 F4-B −$21,614.20. No general C benefit or new S2-C-versus-classical sizing superiority is established.

Original source preservation checks pass for 2,217 files including both old zero-economics G0 receipts. The optional partner replication specification actually appeared before this task: read and separately hashed, never fabricated or falsely described as currently absent. Six required source hashes, verbatim owner amendment and historical absent/null waiver are bound in the new contract. Native code/config/receipt equivalence establishes R01/M04/R07 entries without carrying over old exits.

## 3. Research/protocol impact

- New human-specified exploratory continuous hybrid protocol only; no frozen historical strategy relabeling.
- Original S2-C remains unsigned calibrated endpoint absolute log return over 240 scheduled XNYS minutes; no direction or full-hold variance claim, no model fit/inference.
- Native entry identities preserved; late-only M09/R08 and absent saved classifier outputs remain held individually.
- New methodology v0.2 explicitly supersedes old 5+5/60% fixed gross, age/close rules and historical exit policies. Names retain their registry IDs, not their old economic meaning.
- F4 anchored 4-session / W1 weekly / W2 alternating-calendar-week selection at 10:35; daily lawful q resizing; hourly asymmetric one-way B/C stops, no maximum holding age or year/week flattening.
- Continuous $100k independent cash/stock/claim paths, original actions and borrow/collateral; no short-proceeds recycling. Per-name q target, caps, receipt/participation/expiry, costs/bands and C coefficient frozen before new outcomes.
- No threshold, schedule, cost, survivor universe, model, feature or parameter variant chosen after P&L. The old 20-strategy screen was not rerun.
- Track A P2 16-entry deferred register checked with load_deferred_work, unchanged; no Track A scientific gate or protected 2026 confirmation opened.

## 4. Files created

- `HF20_Hybrid_240_Account_Rapid_Screen_Continuation_Amendment_v1.1_2026-11-12.md`: verbatim current owner amendment, SHA bound. No fabricated historical document.
- `src/lstm_data/trading/track2/hybrid_screen_v02/__init__.py`: additive package.
- `common.py`: root/source/config hashing, 40-ID/240-lane roster, exclusive new run creation, fixed numeric parameters, resource/source integrity helpers.
- `rules.py`: deterministic cadence, original forecast rho midranks, fixed B/C distance, continuous Episode, cost/ticket/continuous-rank, prior-14-session ATR and scheduled-hour momentum.
- `data.py`: single shared monthly source pass, exact float64 temporary raw mmap, causal original-native/v3 candidate adapters, received hourly contexts/ATR/momentum, source parity.
- `engine.py`: independent physical Book states with native Decimal financial kernel, persistent mandatory orders/stops, virtual fill bases, receipt/participation/cost/collateral/cap/selection/resize/action/exposure handling and restart.
- `fixtures.py`: actual-source split/dividend/OGN/partial fill/ATR/DST/half-day tests with economic native-financial comparisons.
- `report.py`: independently reconciled stored daily financial bridge, 240 statuses, account/year/stock/side/pair/concentration/open-inventory diagnostics.
- `cli.py`: fail-closed G0→G1→G2→G3→G4 orchestration, exclusive directories, one shared source stream, checkpoint and read-only verifier.
- `README.md`: project-relative commands and explicit accounting/stop/alias/coverage limitations.
- `tests/hybrid_screen_v02/test_hybrid.py`: 43 new fixtures/properties, 110 total when inherited gates run.
- Three additive experiment folders `_r1`, `_r2`, `_r3`: two preserved technical source-fixture failures before any pilot/full book, one successful funded run. See section 10 and RUN_COMMANDS.
- This session report. All files intentionally local/uncommitted; no blanket git add.

## 5. Files modified

No preexisting project-owned source/data/model/config/report changed. Only own new namespace/tests were refined before the successful freeze. Two pre-full-run fixture repairs are preserved with before-patch bytes and receipts in r1/r2. They change no trading parameter or order/fill rule.

Within own successful result folder, SCREEN_SUMMARY was completed with readable annual/side/concentration interpretation and explicit diagnostic qualifications; the daily Parquet was re-encoded losslessly with exact schema/metadata/all-value equality. Original core hashes retained separately in the final seal. Frozen successful Python code and all financial numeric values remain unchanged. Additional handoff/qualification/resource docs are derived reporting, not new strategy execution.

## 6. Files deleted, renamed or moved

No prior source, model, dataset, experiment, report or unknown work deleted/moved. Each attempt's own 312,552,000-byte temporary raw mmap was removed by its TemporaryDirectory cleanup, recorded true. Only own redundant new Parquet encoding was atomically replaced after exact equality; old/new hashes/sizes recorded. No original raw archive clone or historical price corpus persists.

## 7. Critical interfaces and invariants

- `common.freeze(run)` creates a new contract/source audit/roster before outcomes; `verify_sources(run)` compares SHA and mtime of bound immutable inputs/old receipts. New run IDs refuse overwrite.
- `rules.Episode`: first true flat-to-nonzero fill starts the episode; entry, watermark, locked stop and distance persist across partial resizing; split transforms units; physically flat ends it. Old stop tested before lawful update; never backdate intrahour touch. `pending` persists until physical close.
- `distance(side, atr, momentum, entry, watermark, rank, method)`: exact asymmetric v0.2 k/locking/caps and C ±15% interaction, missing current C rank falls back to B. Original magnitude is never directional alpha.
- `historical_atr`/`hourly_momentum`: strict prior eligible full-session window; missing source cannot silently expand to older observations; completed full-hour slot geometry including DST/half-days, 09:35 uses prior completed hour.
- `Data.prepare()`: shared verified 2020 warmup/2021–24 raw pass; current input-only forecasts/q, source-native feature cache/evaluate and v3 signal kernels; no new model operation or market source.
- `Engine`: per-book Decimal cash/shares/claims, independent B/C fills and stops; integer orders before eligible raw bar, previous received volume cap, 10-minute discretionary expiry, mandatory persistent retries; once-only external costs; no fictional fills. R05 atomic paired admission/companion exit, not claimed beta-neutral after new per-name allocation.
- `Engine.run_days(..., restart_check=True)`: trusted own state SHA binding; resumed versus uninterrupted daily rows/order digest exact. Not safe to unpickle untrusted third-party files.
- `financial_verify(frame)`: all account-days Decimal cash+claims+marked positions=NAV and price+action−cost=NAV−100k; tolerance1e-7 USD, same 1,005 sessions, no duplicate/account reset.
- `cli verify`: read-only original-source/roster/financial verification, not another backtest or an independent Stage 6 audit.

## 8. Data/schema/provenance

Original original C-A FT16/CLOCK/C3 F21–F24 131,111-row archive, original b/floor/issuance and raw/action sources remain read-only. No Phase2 replica, signed auxiliary head, synthetic forecasts or later origin substitution. Classical finite-40 sources remain frozen, not a new prerequisite for this neural-only hybrid experiment. Original native M/R signals/thresholds from executed rapid_v1 source, v3 continuous kernels and immutable run receipts; not arbitrary menu ideas. Source contract records full paths, hashes and clocks.

DAILY_NAV is 217,080 rows × 49 columns with exact Decimal accounting strings, floats only for plotted/reported risk/exposure and explicit stale/unmeasurable counters. All eight source/model operation claims and actual source timestamps remain separately identified. SOURCE_AUDIT is the initial pre-economic snapshot; final G1/G2 execution status lives in LANE_STATUS/GATES, not stale pending labels interpreted as a global hold.

Raw execution basis stays compatible with original stock fills. Verified splits convert all episode units; cash dividends and MRK/OGN claims/settlement remain signed separate financial components, not retrospective total-return stop adjustment. An ex-action raw move can influence a stop, disclosed and frozen. Static survivor sector metadata comes from the existing publisher-sector config, not a point-in-time constituents study.

Forecast-context gross is contemporaneous hourly context, not exact daily-q allocation-bound fresh-240m coverage. The latter is UNOBSERVABLE_AT_SAVED_GRAIN. The local C_MINUS_B_LOCKED_LEVEL_CHANGED counter is HOLD_UNVERIFIED_LOCAL_COUNTER because it can count a hypothetical update after an already-breached old stop. Actual funded B/C deltas and matched closed-origin actual exits remain valid. QUALIFIED_DIAGNOSTICS documents all supported versus unsupported claims; no bin-net/per-lot net allocation is fabricated.

## 9. Dependency/environment changes

None. Existing `.venv` Python3.14/NumPy/pandas/PyArrow/pytest/Pyright and original financial code reused. Zero dependency downloads/upgrades/services/feeds, zero classifier/LSTM fits/forward passes, no options pricing. Shared exact float64 scratch with single successful source pass; no per-account cache copy. Production code has no developer-specific absolute paths or secrets; generated provenance/explicit editor command naturally records installed local paths.

## 10. Commands and tests run

Git start commands: status/branch/HEAD/remote, fetch all prune, ahead/behind0/0; no integration over dirty/untracked tree. Root exact-name/full-text source checks and six SHA comparisons against prior complete-read receipt; optional newly present 437-line partner spec read fully; original native/cache/code/action/model receipts inspected. Original-source hash and mtime postcheck2,217PASS.

Successful exact full command:
`env PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python -m lstm_data.trading.track2.hybrid_screen_v02.cli all --run-id hf20_hybrid_40x3x2_v02_g0amend_20261113_r3`
Exit0,110tests passed6.51s, all source fixtures PASS; G2 pilot12paths×20sessions,69orders,1.344s uninterrupted, exact resumed parity; G3/G4 actual results below.

G1 exact inherited/new suite:
`.venv/bin/python -m pytest tests/hybrid_screen_v02 tests/track2_high_exposure_v1 tests/stage_b_60pct_source_repair_v1 tests/incremental_s2c_screen_v1 -q`
43new+67inherited=110. Tiny synthetic source-gap/stop/partial/resize/action/collateral/commission/cap/timing/restart tests, actual split/dividend/OGN and raw partial-fill component tests. See runner receipt/sourcefixtures for exact dates/input values. R07 pilot had no native candidates; it is not advertised as twelve funded pilot books.

r1 same command with `_r1`: G0/G1 passed then fixture incorrectly compared label-bearing OGNDistribution identities with intentionally different cohort IDs; strengthened all cash/component/snapshot economic assertions, added2regression tests, preserved old fixture/receipt. No pilot/full accounts.50.122s.
r2 `_r2`: earlier source fixture economic checks passed; date-string call on canonical datetime.date failed final2024dividend fixture. Explicit str(ex_date), regression test; no strategy parameter change. No pilot/full accounts.52.767s. r3 alone completed the economic pass. All three own scratch directories removed. Thus three preparation passes, not one total historical read.

Read-only verification command:
`env PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m lstm_data.trading.track2.hybrid_screen_v02.cli verify --run-id hf20_hybrid_40x3x2_v02_g0amend_20261113_r3`
Exit0 after lossless repack;216books/217,080rows/240roster and2217originalsourcefilesPASS, maximumresidual4.141e-21USD.

Mandated static command executed:
`.venv/bin/python scripts/check_python_types.py --pylance-dist /Users/pradeepgupta/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist`
Failed JSONDecodeError after empty underlying stdout. Direct same-profile full relative-include retry captures exact stdout/stderr separately; final result appended below and in HANDOFF_QA. Intermediate invalid absolute-include run ignored paths and checked unrelated /tmp scripts, discarded as project evidence. No unrelated files edited to fix static issues.
Focused final command `.venv/bin/pyright --project /private/tmp/hf20_hybrid_amend_owned_types.json --outputjson`:9ownedfiles,0errors,0warnings,3.637s. Same basic severity/.venv/installedPylance stubs, no exclusions/ignores/Any casts. Final full-project/editor closure is separately HOLD until valid whole-project zero and human Problems refresh. Editor: select `.venv/bin/python`, keep basic, restart Pylance and refresh Problems; human final verification pending.

`git diff --check` PASS (tracked diff empty); manual new untracked namespace/test review and search found no hard-coded home/Desktop paths/secrets. Output sizes/Arrow equality/original hashes rechecked. Full commands and technical before-patch receipts in RUN_COMMANDS.

## 11. Experiment/results summary

Experiment ID final `_r3`; 216 independent continuous$100kbooks/2021–2024/1,005XNYSsessions;36authenticated nativeIDs×6. All240intendedstatusrows include24isolatedholds,0valid-no-trade. Originalunsigned240mS2Cq forbothmethods; no newmodeltrained/selected.108fundedB/Ccomparisons; Cpositive54/negative54, medianΔ+$4.22.48positive/168negativebooks.31LOW_EVIDENCE. No specified50%-DD/$50k-cost flag, no financingapproval.

Topfive net: BN-D04 W1-C+$11,960.32; MICRO-CROSS-60 W2-B+$10,914.26; MICRO W2-C+$9,697.60; BN-D04 W1-B+$9,578.24; BN-D04 W2-B+$7,776.68. WorstR02 F4-B−$21,614.20,22.53%DD. BN-D04W1 C−B+$2,382.08/Sharpe+.150; MICRO W2 C−B−$1,216.66/Sharpe−.073; BN-D04W2 C−B−$1,437.59. No favorable-only shortlist/repeatedparametertrial.

LeadingBN-D04 W1-C longnet+$17,177.80 shortnet−$5,217.48; TSLA$6,739.65 (56.3%net), gross27.21% netexposure+8.97%. Annualnet2021$5,106.97/2022$1,210.68/2023$5,310.14/2024$332.53. MICRO W2 gains largely2023, Cnegative2024. Fullannual/side/sector tablesretainunfavorableyears. Matchedclosed-originexit-timechanges: BN-D04W1 177/656; MICRO W2 140/477; BN-D04W2 133/451; excludesunmatched/censored.1,426aggregatephysicalyear-endpositionsmarked,censored,noinvented2025exit.

Fullfinancialresidual≤4.141e-21USD against1e-7tolerance, no cash reset/removeddays. Received-markexposureincludesstale flags,0unmeasurabledays' minutesreported; forecastcontextnotfullholdvariance. Allfindingsarepost-searchexploratory,repeatedlyinspectedsurvivors. IndependentOOS/Stage6notclosed.

## 12. Reproduction instructions

Use documented repo environment and original manifest-bound local source inputs; no secrets/newfeed/dependencyneeded by this new runner. From root run the exactG1 command, then all with NEW_UNIQUE_ID. ExistingIDisrefusedforoverwrite. Readonly verify finalID commandabovecheckswithoutnewbacktest. Contract/README/RUN_COMMANDS list all fixedterms/sourceprovenance. Anothermachine must supply the original supported source bundle; no clean-clone completefinancialrehearsalclaimed. Original preexisting untracked dependencies must be preserved/integrated deliberately, not blindly added/reset.

## 13. Git / collaboration status

Branch/HEAD unchanged, fetched0/0. No commit/push. New root amendment, new hybrid_screen_v02 source/tests, three run directories and this report untracked. Many owner-created earlier rootdocs/experiments/test namespaces remain untracked, intentionally protected. Tracked diff empty. Do not pull/merge blindly over this work or gitaddall. Review explicit newpaths and required original sourcecode metadata for a focused future PR; large generated results should follow repository data/artifact policy, not accidental add. No remote credential or secretprinted.

## 14. Known issues, risks and limitations

- Global editor/release static closure is not green; exact final full-project retry status appended. New9Pythonfiles0errors. No unrelated fix/suppression.
- C local locked-stop change counter unverified; exact corrected counter requires additional bounded prospective trace. Do not claimallCmechanismfieldsPASS.
- Exact original allocation-bound fresh240m exposure UNOBSERVABLE; currenthourlycontext is not a substitute. Per-lot/binNET attributionnotavailable.
- Hypotheticalraw-printconcessions/fees,conditionalshortlocates,approx+2minissuance,retrospectiveactions/staticsector/20survivors,largecontributor/yearconcentration. Multidayhold exceedsunsignedmodelhorizon. NoNBBO,actualbrokerfillorStage6audit.
- Target30MBresultbudgetexceeded (~48.7MB); hard100MBoutput/350MBscratch respected. Dominant40.4MBdailyexact49-columnfinancialtable retained; no precision/accountingrowsdiscarded.
- Successfulpipelineonehistoricalsourcepass; two earlierfixture-onlyattemptsalso readsource, preserved, nothidecost. Noeconomicrerun/parameterselection.
- r1/r2sourcehashes reflectprepatchownfixtureversions, with before-patchbytes/appendedrepairreceipts; not falselyclaimedcurrentcodeequivalent. Original historicalG0receipts and sourcefiles unchanged.
- Endingtrustedpicklelocalonly, not a portable public untrusted input contract. No automaticlive/nextstageauthorization.

## 15. Decisions requiring human or teammate review

No pendingpermissionrequiredforcompletedwork. Beforeanyfutureexperiment: independentlydefineunusedpopulation, exactallocationforecastbinding and causalstop-counterinstrumentation; clearoriginalsource/financialauditandshort/actionprovenance. Reviewglobalstaticproblems/editorrefreshseparately. No modelrefit/clockchangeinventedtofill24holds. No classifier fit/forward pass permissible under this continuation. A new hypothesis is not autoauthorized by this leaderboard.

## 16. Next recommended steps

Preserveallreceipts/results. Review fullnegative roster, annual/side/cost/concentration and QUALIFIED_DIAGNOSTICS before interpreting bestpositivebooks. If separatelyauthorized, independentlyconfirm BN-D04W1 CvsB with instrumentedbindings/stopchanges and untouchedsourcepopulation; do not optimizecoefficient/scheduleonthisscreen. Address inherited fullprojectstaticissues in separate scopedwork. Do not launch anotherstrategygrid,financedrunorStage6automatically.

## 17. Artifact inventory

Finalr3 contains FROZEN_RUN_CONTRACT (sixroots/amendment/historicalwaiver/trueinputs), G0_AMENDMENT_AND_BRIDGE, SOURCE_AND_RUNTIME_PLAN, SIGNAL_SOURCE_AUDIT(40initialidentities), GATES_AND_TEST_MATRIX, LANE_STATUS(240), ALL_ACCOUNT_SCORES(240nullable), PAIRED_B_C(108fullplus432annual), ANNUAL_RESULTS(864actual), EXPOSURE_COST_DIAGNOSTICS(stock/year/reasons), C_MECHANISM(qualified), DAILY_NAV(217080×49), END_2024_OPEN_BOOKS(1426stockrowsplusclaimsifany), SAMPLED_EVENT_TRACES(bounded), ENDING_AGGREGATE_STATE(singleowntrustedcheckpoint), SCREEN_SUMMARY, RESOURCE_AND_INTEGRITY, RESULT_QA, QUALIFIED_DIAGNOSTICS, RUN_COMMANDS, LOSSLESS_STORAGE_REPACK and HANDOFF_QA. No dashboards/PDF/plots/checkpointbundles or peraccountmarketcorpus. Allnewartifactsuncommitted/local; previousfrozenrunsunchanged. Finalexactbytes/hashes/resource/staticprofile inHANDOFF_QA afterthisreport.

## Final static and handoff seal

The complete, valid relative-include installed-Pylance basic run analyzed **851 project-owned Python files**, exit1, **32 inherited errors, zero diagnostics in the new hybrid_screen_v02 source/tests**, analyzer268.857s / subprocess269.920s. Exact diagnostics and full profile/command retained in HANDOFF_QA. Errors are in unchanged Phase2/Phase3 replication imports/typing, old rapid_r01_deep_dive and target_range_history tests. The initial mandated helper failed JSON parsing; the full direct same-profile retry is the authoritative final static result. The invalid absolute-include intermediate result is excluded. Focused9files0errors/0warnings3.637s. Global release/editor **HOLD** remains; no unrelated code or severity altered. Human editor Problems refresh pending. This does not reverse the reconciled funded experiment gates, but no global green build is claimed.

G4 core account/year/side/paired economics COMPLETE_EXPLORATORY; exact original allocation-binding fresh240m exposure UNOBSERVABLE_AT_SAVED_GRAIN and local C locked-level counter HOLD_UNVERIFIED_LOCAL_COUNTER. Read QUALIFIED_DIAGNOSTICS before interpreting raw counter columns. No additional economic rerun or new parameter tried. All contract-bound code and original source/old receipts remain unchanged. Lossless daily repack preserves all data exactly. Final bytes and current artifact hashes in HANDOFF_QA, with original core-output hashes retained separately.
