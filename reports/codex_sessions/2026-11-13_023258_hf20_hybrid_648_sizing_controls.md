# Codex Session Report

## 1. Session metadata

Date13November2026 EST, Codex HYBRID-SIZE-36-v1.0. Requested complete source verification, q-only implementation and648new funded controls versus216archived S2-C accounts. Branch `feat/track-a-data-intake`, starting/ending HEAD `95e8e5a62b4a7e04c1f1fd69d00536adf5b73c8a`. Remote fetched successfully,0ahead/0behind. Many owner-created untracked prompts, earlier code/tests/results/explorer existed at start and remain protected. Tracked diff empty. No commit/push, pull, merge, stash, reset or PR. Final run `reports/experiments/hf20_hybrid_36x6_3classical_weight_controls_20261113_r4/`; original reference `reports/experiments/hf20_hybrid_40x3x2_v02_g0amend_20261113_r3/`.

## 2. Executive summary

Completed648new independent continuous$100kbooks:36verified algorithms×F4/W1/W2×B/C×EQUAL/ROLLING_RISK/EWMA_RISK, all1005XNYSsessions2021–2024.216original S2C books/217080days independently reconciled and reused, never overwritten/full-screen rerun. New651240days reconcile with maxDecimalresidual5.200e-21USD.960nominalstatusrows:648complete,216archived,48HOLD_TIME,48HOLD_MODEL;0valid-no-trade. G0/G1/G2/G3pass;G4complete exploratory with sparse classical-input qualifications. Source hashes/mtime2263files pass.

S2C netwins128/216versusEQUAL,126/216rolling,64/216EWMA.28groups beat allthree net;6remain profitable,22still lose money. No group improves net/Sharpe/Sortino/DD/ES95over allthree. EWMA has lower ES95in all216cases and lower DD209/216. Original48positiveS2Ccases remain unchanged;11beatEQUAL,11rolling,37EWMA. Newcontrols positive182/negative466. The leading prior BN-D04W1C remains+$11960but trails EQUAL+$16658/rolling+$14096net, beatingEWMA+$9339. No broad incremental sizing superiority or financingapproval.

## 3. Research/protocol impact

Only q changes at the existing hybrid target NAV*min(.10,.06*q). EQUAL1; rolling/EWMA authentic finite40-of-latest60same-clock matured endpoints, original fold/stock/slot b/floor, inverse-risk clip.5–1.5; RMSlambda.94 elapsed-slot seed/mass normalization. No side normalization, fixed60%/5+5restoration, altered direction, extra model, clock/stop/cost/cap/tenure change, P&L-dependent tuning or fourth baseline. Original input-only receivedS2Cmask remains mandatory in allarms. B has no neural exit rank; C uses the identical original current neural rank in every sizing arm. Old fixed-hold/flat/tenure rules remain superseded by persistent v0.2stops.

Classical inputs unavailable on three AVGOreviews May20–22,2024(39/60).18804/18807original-model-ready stock reviews are classical-ready. No older-window expansion/PIT_HOLDpromotion/imputation. EQUAL216contrasts exactly source matched; classical432full-period contrasts conservatively NOT_FULLY_MATCHED_INPUTS, no causal superiority claim. Strict whole-calendar four-wayinput groups0;216groups have four funded accounts. Annual2021–2023source complete;2024qualified. No additional funded common-support replays or retrospective masking of oldNAV. All findings repeated-look fixed-survivor exploratory; no protected2026/freshOOS/Stage6closure. P2deferred register16entries validated, unchanged; no TrackA activation.

## 4. Files created

New additive `src/lstm_data/trading/track2/hybrid_sizing_v01/`:
- `__init__.py`: namespace.
- `common.py`: exclusive contract/960roster, original artifact+source+control derivative SHA verification, archived217080day financial proof, original params and new q/source/budget choices.
- `risk.py`: authentic control provider, exact all1005morning rows/20100stock-window reconstruction, source availability/age/ESS/readiness shared panels.
- `engine.py`: thin subclass with restored q context, independent book IDs and source-hole diagnostic counters; native physical engine untouched. Restart harness uses original serializer/restore and full typed value equality.
- `storage.py`: shared streaming exact-money/float-bit codec and saved financial verifier, cumulative95MBwatermark before100MBhardcap.
- `state.py`: canonical complete typed value-state hash independent of pickle memo aliases; rejects unknown types.
- `report.py`: same original metric formulas, allfour account/year/cost/source/pair/status/ending-inventory diagnostics, no per-lot/bin fiction.
- `cli.py`: G0→unit/source/control/S2Cparity→36pathpilot→three216bookarms on one shared raw pass→streamed reconciliation→G4/readonlyverify.
- `README.md`: setup/commands/meaning/decoder and source qualifications.

`tests/hybrid_sizing_v01/test_controls.py`:21new control/maturity/clipping/codec/state tests; original110inherited=131pre-full tests. `test_partial_checkpoint.py`:6post-run explicitly synthetic baseline/exit partial ENTRY+STOP checkpoint/year-boundary continuations; no historical results generated. Final combined suite137. Report-only `POSTPROCESS_ANALYSIS.py` in finalrun adds allpopulation/annual/ranked/concentration/year/calendar/prefix checks; exact-money source strings preserved. Four new run foldersr1/r2/r3/r4retain technical history. This mandatory report. Existing owner root prompt was read, not authored/modified here.

## 5. Files modified

No preexisting project source, price/model/control archive, configuration, account ledger or report was modified. Only this task's new namespace/tests were refined before successful freeze; after full run, only own report code/type normalization and additional regression tests/reporting were added. Successful financial kernel/q/source inputs unchanged. Two raw-pickle identity assertions replaced by stronger typed full-value+daily/order comparison in the new harness; original serializer/financial kernel unchanged. Before-patch snapshots/receipts preserved.

Own interrupted r3partial ledger re-encoded losslessly with original hashes and all keyed monetary/float values proved equal; no preexisting archive touched. Own new combined scorecard's archived exact-money string column restored from immutable original CSV without changing any funded ledger. All original/current artifact hashes and report-only changes are distinguished in final HANDOFF_QA, not falsely claimed original-byte equivalence.

## 6. Files deleted, renamed or moved

No unknown/preexisting files removed or renamed. Four own temporary raw mmap directories removed by cleanup. Own redundant partial ledger encodings atomically replaced after complete value equality, original byte hashes retained in PARTIAL_LOSSLESS_REPACK/PARTIAL_CODEC_V2_REPACK. Report-only script originally drafted as .py.txt was renamed .py and fully typechecked, then group-key types normalized without numerical changes. No raw price corpus cloned, no per-account caches or model bundles.

## 7. Important interfaces

`Provider(data)`: original q mask plus3controlled arrays. `verify_original_math()` reuses original estimate/history_window/factor and compares every cached morning q/count/rolling/RMS exactly;no fitting. `readiness()` persists shared stock-review and algorithm/cadence/source panels, not per-arm duplicates.

`Engine.q_context()` substitutes only `data.q` during an arm then restores it, leaving forecasts/rank/ATR/candidates immutable. `run_days` uses the inherited physical event loop; arm-specific Book.arm makes unique account/order identities. Separate cash/shares/claims/stops/orders perbook. New diagnostic observer does not change selection or capital.

`money_pack/money_unpack` and `pack`: precision100LOCAL reversible residuals for exact recorded money; encoded__names cannot be mistaken for actual cash/NAV. Float XOR stores exact IEEEbits, not recomputed approximations. Every original monetary value and nonmoney column checked; per-account chronology unchanged by monthly storage sort. Trading Decimalcontext unchanged. `Sink` streams one shared compressed daily file, bounded summaries and rigorous cash/claim/position/price/action/cost checks; no annual reset/row discard. `verify_file` independently decodes and reconciles allsaved rows.

`state.digest(payload)`: trusted own/in-process state only, dataclasses/arrays/dtypes/floatbits/Decimal/dicts/sets preserved; pickle memo identity excluded, not state values. Originalrestorehash guard intact.

`Reports`: full/annual metrics reuse old metrics function, actual stock/side cost components, ending positions and source-qualified contrasts; old control portfolio P&L never reused. `POSTPROCESS_ANALYSIS`: pure saved-results analysis, all216ranking rows/48original-positive cases,2592annual contrasts, exact calendar/year chain, stock/side bridge and108648row interrupted replay equality. No additional trading or outcome-selected thresholds.

## 8. Data/schema/provenance

Original C-AFT16/CLOCK/C3 unsigned240scheduled-XNYS-minute endpoint magnitude archive, b/floor/actualissued/sourcefrontier, RawMarket/action tapes/calendar/native featurecache allunchanged. Same131111authentic forecasts, no Phase2 replica or signed heads. Control derivative SHA `a425e90b52c7957f9074d9895cb48632eec1959d8e29c69137a79729853c76df` verified against its executed B0receipt; old hybrid contract SHA `0656aad4dfc86bc91d67b0df5b1508ec5b91e45b0f9c6a7de9566f14b6eea9a4`. Exactnew contract/code hashes in FROZEN_BASELINE_CONTRACT/RESOURCE/HANDOFF.

New daily651240rows only; old217080rows referenced/not copied. encoded__money and encoded_f64__float fields are explicitly documented in DAILY_SCHEMA_AND_REPRODUCTION with portable decoder; all original financial columns retained exactly, including tiny source rounding residuals. Original prices/fills raw-share compatible; verified splits transform episode units, signed dividends/short-in-lieu/OGN claims remain separatecash actions. Stops unchanged; no retrospective total-return price rewrite. End2024inventory genuinely marked/censored, no fictitious2025 liquidation. UTCorder/source times and ETsessionlabels/DST/half-days preserved.

Input source gap readiness and actual funding failures remain separate. Observed20potential native-candidate holes per classical arm,0held-reviewholes; not20certified missing fills. Allfull-period classical contrasts remain conservatively source-qualified. No nearest-slot joins, label-completeness entry filter, future reference statistics or syntheticbars. Per-lot/bin net and allocation-bound fresh240m exposure UNOBSERVABLE; current-hour forecast-context field has its real narrower meaning. Local unverified C hypothetical locked-level counter suppressed.

## 9. Dependency/environment changes

None. Existing `.venv`/Python3.14/NumPy/pandas/PyArrow/pytest/exchange_calendars/Pyright used, no install/upgrade/cloud/GPU/service. Exact current versions recorded in ENVIRONMENT_AND_STATIC_QA at handoff, explicitly not a retroactive prelock claim. No neural/classifier fitting/inference. Committed-code paths project-relative/derived with pathlib; generated provenance appropriately records actual local paths. No clean-clone financial rehearsal claimed; original manifest-bound source bundle/local predecessor infrastructure required.

## 10. Commands/tests

Start gitstatus/branch/HEAD/remote/fetch/ahead-behind0/0, read AGENTS and latest relevant session reports, currentpromptcompletely and prior full root reads reused after exactsixhash confirmation. Actual amended text bound by successful prior contract resolves the new prompt's alternate missing amendment basename; no forged file/globalclericalhold. Original StageBmethod/inputs/factor/history and correctedr2QA inspected.

Full exact successful command:
`env PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python -m lstm_data.trading.track2.hybrid_sizing_v01.cli all --run-id hf20_hybrid_36x6_3classical_weight_controls_20261113_r4`
Exit0.131tests pass6.32s before full. SourcefixturesPASS, all1005morning/20100stock controlscalar rows exact,240oldS2Cdaily amounts zero difference, saved69orderpilotdigest exact, original-kernel state parityPASS.36baseline pilot paths×20sessions plus cross-year EQUAL/EWMA B/C fixtures pass full typed state/daily/order equivalence. Finalpostrun synthetic partial-entry/mandatory-exit/year checkpoint tests6pass; combined137suite run at completion (exact result in final seal). No syntheticfixture is reported as an actual historical portfolio.

r1/r2 sameallcommand with theirIDs: early serialization-memo assertions failed before any full books. Their daily financial and order results agreed; full typed canonical state tests prove memo identity is irrelevant. r3passedG0–G2then resource growth exceeded pilot estimate: ownPID22348 located and SIGINTsent beforehardcap (exit130); stored216×503=108648partial rows through2022-12-30. Allpartial records preserved losslessly, not fullbookresults. r4replay matches every decoded partial field. No q/fee/signal/stop/financial parameter changed. Allfour source preparations disclosed; successfulrunonepass.

Read-only `.venv/bin/python -m lstm_data.trading.track2.hybrid_sizing_v01.cli verify --run-id hf20_hybrid_36x6_3classical_weight_controls_20261113_r4` exit0:2263immutable source hashes,648books/651240days,960unique statuses,max5.200e-21USDresidual. Report-onlyPOSTPROCESS script executed; exact calendar/yearchain0, stockbridge1.3643e-11USD/side1.0914e-11USD, prefix108648identical. Sourceqdistribution summaries read original archives, no market/model computation.

Staticcommand `.venv/bin/python scripts/check_python_types.py --pylance-dist /Users/pradeepgupta/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist`. Initial860files32inheritederrors/0new; finalincludesreport/regression files and exact count appended. Firstnicepriority request denied butcheckerran; no auto-review rejection/block. Newsource/test/report focusedprofile basic/.venv/installedstubs zeroerrors after genuine fixture/type corrections; no ignore/cast/severity/exclusion. Editorselect`.venv/bin/python`, retainbasic, restartPylance/refreshProblems; finalhumanconfirmationpending. Globalrelease/editorHOLD remains.

`git diff --check` pass trackedtreeempty; newnamespace/tests/manualsource reviewed for machinepaths/secrets/largefiles. Exact executed commands/failed receipts in RUN_COMMANDS. No stages skipped or source holds bypassed.

## 11. Actual experiment/results

648new/216archived/864funded/960nominal;693202finishedneworders, feweractuallyfilledorders reported separately in handoff. Newpositive61EQUAL/60rolling/61EWMA, negatives466total. S2C48positive. Full netwin B/C:vsEQUAL64/108and64/108;rolling62/108and64/108;EWMA31/108and33/108. Sourcequalifiers apply. Original48positiveS2C cases beatingcontrols11/11/37. Triple-netwins28(6positive,22loss);jointnet+Sharpe+Sortino+DD+ES950.

Leadingrelative LULL-M04F4C net−$651.36 improvesminimum+$1719.68 overcontrols but remainslosing. Profitable triple-net cases M04W1B+$941.89/W1C+$515.10,R03W2B+$2439.29/W2C+$2152.17,M08W2C+$56.76,MICRO-CROSSF4C+$1432.12. AlllackuniversalDD/ESimprovement; M04casesLOW_EVIDENCE/TSLAcontribution>net, R03W2CTSLA87%net. No superiority/promotion.

Priorhighlighted BN-D04W1C netS2C11960/Equal16658/rolling14096/EWMA9339; SharpeS2C.795vs.715/.741/.732 butDD3.98%vsEWMA2.99%. MICRO W2Bnet10914vsEqual17787/rolling15939/EWMA9735;W2C9698vs14626/13991/8311. Full24rowstable and allold48positive cases retained. WorstnewR02F4CEQUAL−$31687.66/DD32.68%; 25%EODbreaker is prospective, no guaranteedlossbound.

Arithmetic mean grossacrossindependentbooks(notpooledportfolio):EQUAL30.86%,rolling25.80%,S2C19.62%,EWMA17.50%. S2C lowercost/tailriskthanEqual/rollingpartlylowergross; EWMAhaslowerES95all216/lowerDD209. OriginalRMSqmeans.51–.60vsS2C.55–.69byyear. No leverage-scaled earnedprofit or funded grossmatch is fabricated. Annualfulltables/2592pairs/sourceflagsretainallunfavorableyears.

Successfulpipeline2229.006s;fullarmtimes801.387/695.346/607.945s(sum2104.679s). Thisexcludesimplementation/static/handoffandfailedattempts, recordedseparately. PeakRSS1062223872bytes. Rawmmapscratch312552000removed;concurrentownpartialrepack11118826keptcombinedunder350MB. Newdaily68574259bytes;finalresult/cumulativenewbytessealedafterhandoff,preferred30MBexceededwithoutdroppingexactevidence,hard100MBpassed.2263originalhashes/mtimeunchanged;no copiedmarketcorpus.

## 12. Reproduction

Useexistingdocumentedrepoenvironmentandoriginalmanifest-boundinputs. Runallsuiteabove;allentrypointwithNEW_UNIQUE_ID,neverexistingID. Itrefusesoverwrite. Readonlyverifydoesnotrerunportfolios. POSTPROCESS_ANALYSIS.py regeneratescompactcomparisonsfromactualsavedresults; decode dailywithmoney_unpack per DAILY_SCHEMA. Anothermachine mustmountsupportedoriginalsourcesandkeepdependencies/model/recipe/controlidentities;nocleanclonefullrehearsalclaimed. No paidproviders/secrets/newinstall needed for this adapter.

## 13. Git/collaboration

Branch/SHAunchanged,remote0/0atstart,nointegration/commit/push. Newhybrid_sizing_v01 source/tests,fournewrunfoldersandthisreportuntracked. Allpreexistingowneruntrackedworkprotected. Trackedgitdiffempty. Do notblindpull,resetorstageall. Reviewexplicitnewpathsandretentionpolicy; largegeneratedresultsnormallylocal/ignored,notaccidentalGitHubpush. PriorfrozenS2C/rootdocs/controlfiles/experimentsbyte-identical.

## 14. Known issues/limits

GlobalstaticerrorsinunchangedPhase2/3/rapid-v2/v3/oldplotsrequireeditor/releaseHOLD;finalexactcountbelow,noneinnewcode. ThreeclassicalAVGO39-supportholes preventstrictfull-calendarfourwaymatching;do notequatefundedgroupswithcausalmatchedpopulation. No sourceimputation or additional common-supportbooks. Actualfilledpaths differ with size/cash/caps/fees, legitimate mediators measured.

Per-lot/binNETandallocation-boundfresh240m coverageunavailable;localCcounterwithheld. Unsigned240mendpointmodeldoesnotpredictdirection/fullmultidayvariance. Survivor/repeatedlooks,concentratedTSLA/AMDcontributions/staticsector,retrospectiveactionvintage,conditionalshorts/locates,assumedreceiptandraw-printcostsremain. No2025marketoutcomes/protected2026source/stat/schema/hash,neuralfit/inference,optionsP&L,NBBO/realbrokerfillorStage6claim. Independentoutcomeconfirmationnotperformed. No extrastrategy/grid, long-onlyfundedrerunorpost-shortlookaheadstudy.

Preferred30MBtargetexceeded;allnecessaryexactaccountingretainedunder100MBcumulative. Twofixtureharnessfailuresandresourceinterruptionpreserved,nothiddenaszeroreturnsorfulloutcomes. Ownpartialencodingchangedwithrecoveryproof;allpreexistingoriginalartifactsunchanged. Actualserializedrestarttestisownin-processsnapshot/restore equivalence; no newfresh-processproductionresumeCLI is claimed. FinaleditorProblemsrefreshhuman-pending.

## 15. Human/teammate review

No furtherpermissionneededforthecompleted648scope. Beforefuturecausalclaims, reviewrare-sourcecommon-supportdesign,exposureleveldifferencesandindependentStage6/untouchedpopulationprotocol underseparateauthorization. Do notextendhistory/fillPIT_HOLD/retrainclassifiers/widenclockstocureholes. Reviewglobalstatic/editorissuesinaseparatescopedtask. No nextfinancialexperimentauthorizedbythisleaderboard.

## 16. Next recommended steps

Reviewfullnegative/annual/concentration/sourcequalifiedtables, especiallystrongEWMAcomparison andlower-grossmechanicaleffects. Treatsixpositiveand22loss-makingrelativecandidatesasexploratory,ratherthanselectingthebestfrozenparameteronrecycledyears. Preserveallsource/failed/finalreceipts. No automaticfollowup,long-onlyrun,post-shortstudy,leveragematch,neuralfit,extraqarm orStage6launch.

## 17. Artifact inventory

Finalfoldercontainsallrequestedstableoutputs:FROZEN_BASELINE_CONTRACT,SOURCE_AND_CONTROL_READINESSCSVplussharedCONTROL_SOURCE_READINESS/SOURCE_REVIEW_READINESSParquets,GATES_AND_PARITY,SIZING_LANE_STATUS960,ALL_FOUR_ARM_ACCOUNT_SCORES864,PAIRED_S2C_VS_3_CONTROLS648,ANNUAL_SIZING_COMPARISONS3456,EXPOSURE_COST_SIZING.csv.gz(losslessstableequivalent),DAILY_BASELINE_ACCOUNTS651240,END_2024_BASELINE_OPEN_BOOKS,TECHNICAL_PARITY_TRACES,LOSSLESS_STORAGE_REPACK,RESOURCE_AND_INTEGRITY,BASELINE_SCREEN_SUMMARY,RUN_COMMANDS.

Additionalcompactproof:SOURCE_CONTRACT_BRIDGE,DAILY_SCHEMA_AND_REPRODUCTION,CONTROL_SOURCE_QA,C_OWN_STATE_DIAGNOSTICS,SIZING_WIN_COUNTS,ANNUAL_PAIRED_SIZING2592,ANNUAL_WIN_COUNTS,RANKED_INCREMENTAL_FINDINGS216,PRIOR_48_POSITIVE_DIAGNOSTICS48,STOCK_YEAR_SIZING_ATTRIBUTION,SOURCE_Q_DISTRIBUTIONS,POSTPROCESS_ANALYSIS/QA,ENVIRONMENT_AND_STATIC_QA,HANDOFF_QA. No dashboard/images/PDFs/fullminutejournals/648directories/newmodelbundles. Allnewartifactslocal/uncommitted;exactbyte/hashinventoryfinalHANDOFF. Thisreportappearsingitstatus.

## Final validation seal

Authoritative final whole-project installed-Pylance basic check:862projectPythonfiles,32inheritederrors,0newdiagnostics,264.459analyzerseconds. The intermediate861file pass emitted36messages including four old rapid-v2/v3 NumPy.pad diagnostics; those sourcefiles are unchanged, and no old error fix is claimed. Final owned11Pythonfiles0errors/0warnings5.678s. Full final137tests passed12.35s; before full financial execution131passed6.32s. Six additional post-run partial ENTRY/mandatory EXIT/year-boundary tests are explicitly synthetic and do not create historical accounts. No financial/q/stop/source code changed after the successful freeze. HumaneditorProblemsrefreshpending;globalrelease/editorHOLD32.

Read-only final stored verifier exit0:648newbooks/651240days,960unique statuses,2263immutable source/resultfiles unchanged, maxDecimalresidual5.200e-21USD. Postprocess exactcalendar/yearchain/stock/side/prefix checks pass. Newactualfilledphysicalorders692872,finishedorders693202including330zerofilled;96partlyfilledexpired/canceledorders,12809multiportionorders,1172latefirstfills. No pendingphysicalexits/orders at2024end.4220newaggregateopenstockpositionsmarked/censored. Rolling records2680marked-name-cap-breachbookminutes with prospective compulsory reduction, not fictitious instantaneous repair;grosscapbreachminutes0. No 50%-DD/$50k-cost safety flag is a financingapproval.

Final exact persistent byteinventory/current artifact hashes, source contract hashes, failedattempt histories, measured successfulruntime/RSS and bounded scratch cleanup are in HANDOFF_QA. All prior preexisting archives/source data remainbyte-identical; only own new derived partial encoding was changed with full value recovery proof. No commit/push or followup experiment.
