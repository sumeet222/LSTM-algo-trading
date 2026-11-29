# MODEL_PRICED_OPTIONS_SCENARIO_ONLY

NOT A HISTORICAL OPTIONS PROFIT RESULT. Base accounting completes8 noncash virtual
books plus2 cash controls, using observed2024 stock paths and original calibrated F24
magnitudes. All assumptions are in PILOT_REGISTRY plus the pre-return clarification.
ATM strike is nearest synthetic$1 (half-up); strangle calls/puts round outward at±1%;
virtual multiplier100,expiry14calendar days16:00ET,European,r=q=0. These contracts are
not asserted listed. Twenty fully prior daily returns, sample SD×sqrt252, multiplied
by1.25 and clipped[.20,.90] supply ASSUMED IV, not an observed implied forecast.

Model A/S2C:32 closed,−$4700.535353 net; model B/S2C:17,−$2185.911987 net. Costs on
A are$3957.304527 concession+$791.460905 impact+$83.20 fees; B$1799.888758+
$359.977752+$44.20. The exact raw-price-minus-components cash bridge is checked.
Every book begins$100000, whole single packages, no short options, entry debit<=2000,
concurrent debit<=5000 and no cash recycling before same-time entries are reserved.
Missing source stock exits would HOLD; none of the funded M positions is unpriced.

`MODEL_PNL_AND_STRESSES.csv` reprices the SAME base quantities/opportunities for
entry-vol multipliers1/1.25/1.5 and exit-vol shocks−.05/0/+.05, plus friction2.5/5/10%.
These are arithmetic fixed-holdings scenarios, not new funded paths; any stress debit
or concurrent-cap breach is flagged and never called feasible. The base selection
never observes an exit-IV shock. Raw/no-extra-concession marks are separate from
post-fee and friction scenarios. No favorable IV/concession setting is chosen.

`MOVEMENT_VS_OPTION_PNL.csv` uses postrun a_hat quartiles over the full causal-ready
population, with all missing outcome denominators. Original nominal cached movement
and stock reference entry/exit movement differ. Sparse T leg times need not equal
those stock proxy times. This is a mechanism check, not an entry filter or an oracle
portfolio; no return-complete subset authorizes trading. No market-implied control
can be fabricated from these model values. Even positive stress results would reflect
an assumed IV repricing, not evidence of S2C options mispricing or an untouched alpha.
