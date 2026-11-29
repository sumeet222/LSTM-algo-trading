# Validation and limitations

| Gate | Result | Evidence/limit |
| --- | --- | --- |
| Original F24 | PASS | Four original bundle files match sealed hashes; 331 cached 10:30 forecasts compare exactly to original F24 daily rows. No inference/calibration. |
| Stock source | PASS | Eight May–December2024 raw-share partitions match frozen hashes; prior20 close returns and strictly matured40 same-slot references. No2025 market read. |
| Q quotes | UNAVAILABLE | No documented historical quote endpoint; latest/chain snapshot never used as 2024 data. No quote-executable P&L. |
| T source | PARTIAL | Actual dated contracts, positive-tradecount bars and trades downloaded; 84 complete reference pairs, but24 entry-ready pairs unpriced at fixed exit bound. |
| Causal selection | PASS | Forecast issued before order; prior stock/option prices received before budget; two future legs strictly after decision, bounded10min; no exit-completeness eligibility filter. |
| Cash/price bridge | PASS | Independent full saved-ledger checks, max USD1.45e-12 residual versus1e-8 tolerance. Known cash is not NAV when an exit is unpriced. |
| T financial cases | PARTIAL/HOLD | Seven of8 noncash books have unresolved exits; both primary S2C accounts HOLD. One count-matched B control closes13 packages, insufficient standalone evidence. Two cash controls unchanged. |
| M financial cases | COMPLETE_MODEL_ONLY | Eight noncash virtual accounts reconcile, two cash baselines; S2C A32/B17 closed packages. Not listed option prices/profits. |
| Protection | PASS relevant scope | Original model/recipe/C3, caches, source/action anchors SHA/mtime unchanged; original signal partition hashes verified after use. No frozen Track2 edit. |

`INDEPENDENT_AUDIT_RECEIPT.json`, ACCOUNT_RECONCILIATION.csv and
KNOWN_COSTS_INCLUDING_UNPRICED_ENTRIES.csv contain detailed arithmetic. Missing exits
retain known entry debit, commission and concession/impact, and unknown NAV/P&L.
The first concrete straddle witness is AAPL July9 (July26 expiry,227.5 call/put);
strangle S2C witness is AMD August1 (August16 expiry,141 call/137 put). Search stops
at the fixed ten-minute bound; no expiry payoff, zero or next-day mark is invented.
The source-only84-complete-pair table is never used to decide entry. Continuing on a
future-complete subset would be a biased new study and was not performed.

21 automated tests pass, including synthetic stale/crossed quote, options timing,
unknown exit, no future selection, cash/premium cap, option multiplier, virtual BS
parity/strike symmetry, action announcement, corrected/complex trade filtering,
401/429/cache behavior, calendar/DST/year cutoff and mixed closed/unpriced export.
Every synthetic fixture is labeled; no historical row is generated or relabeled as
an observed market quote. One-week July1–5 AAPL source smoke was executed separately
before full books; July4 is closed, so its Tuesday/Thursday schedule has one origin.
Half-day behavior is verified with calendar fixtures and excluded by source schedule.

A T export initially failed because `entry_debit` mixed Decimal strings for open
positions and floats for closed positions. The initial t-full-01 remains explicitly
INCOMPLETE_EXPORT, not a completed financial run. A homogeneous float plus separate
exact string corrected serialization; t-full-02 reproduces all initial summary
values and paths. The already valid m-full-01 was reused. No financial parameter or
threshold changed to make results favorable. The initial registry's generic largest-
package wording was clarified BEFORE returns to the user's literal one-package-per-
stock/day limit. All threshold/receipt/expiry/vol/friction assumptions remain sealed.

Ruff E/F/I and final owned basic Pyright/Pylance receipts are in validation/. Initial
global installed-Pylance scan reported32 inherited errors plus12 errors in a new
calendar test's pandas Scalar typing; the new errors were fixed with timestamp guards,
not ignores/severity reductions. Final full and owned receipts identify the remaining
scope precisely; never claim repository-wide type cleanliness from an owned check.
Use `.venv/bin/python`, reload Pylance and refresh editor Problems on the new paths;
final UI refresh is human-confirmed. Frozen replication/Plotly/R01 diagnostics remain
unmodified as required. Arrow sysctl warnings were nonfatal sandbox diagnostics.

M assumptions: Europeanized virtual contracts, synthetic strikes, r=q=0, assumed
realized-vol multiplier and fixed base IV. IV shocks and premium concession scenarios
reprice identical base packages, with stressed capital violations flagged; these are
NOT reoptimized funded runs. `MODEL_PNL_AND_STRESSES.csv` includes every declared case.
Favorable artificial exit-IV shocks can create positive numbers; no forecast of that
shock or real market-IV edge was tested. Optional overnight origins were NOT_RUN.

T assumptions: raw prints are not midpoint/NBBO; charging a5%+1% adverse concession
may overstate true costs if the print already reflects a spread. This economic
uncertainty is distinct from arithmetic double charging (none found). Raw-price/
zero-extra-concession and2.5/10% sensitivities are separate, not executable fills.
Aggregate bars do not expose every original trade condition; secondary ticks retain
only AUTO/ISO codes I/S using the provider's fetched condition dictionary. Known
provider metadata proves standard100-share deliverables but is not a historical
as-of chain/OI/liquidity archive; predecision actual prices corroborate listing.
Source absence after November12 in sampled observations is not evidence that the
market stopped trading. Current credential access is not a billing-plan audit or
redistribution license. No new account, purchase or subscription occurred.

`MOVEMENT_VS_OPTION_PNL_V2.csv` adds nominal-label and stock-proxy valid denominators
to the initial diagnostic; it is the authoritative movement table. Quartiles are
postrun descriptive over ALL input-ready keys. Missing outcomes remain censored.
Original nominal240-minute moves differ from the actual sparse option-leg holding
interval and from14/17-day expiry risk. No labels, future P&L or implied shocks enter
selection. All performance uses repeatedly explored2024 survivors; there is no
independent confirmation, naive significance claim, live fill/locate statement,
S2C predictive-improvement claim or Stage6 audit.
