# HF20 options pilot — final verdict

**MODEL_PRICED_OPTIONS_SCENARIO_ONLY completed. Actual historical options diagnostic
also ran, but both primary S2C empirical accounts are HOLD for unpriced exits.**

Real data were downloaded from Alpaca on existing credentials, without a new purchase:
6,483 bar rows and8,864 trade rows including overlapping probes, covering341 distinct
price-observed series, July2–November12,2024. Main TT selected metadata verifies353
standard100-share identities; zero historical bid/ask quotes. There were276 HTTP
attempts and268 successes (2,588,503 response bytes). Access is not proof of a billing
plan or redistribution rights. Actual prices were never replaced with model values.

The fixed six-month calendar contains153 stock/date candidates per strategy,99
causal-ready after history/action requirements. Only84 A/B references have complete
paired source records;24 entry-ready pairs still lack a bounded exit after querying
both bar and trade endpoints. Both S2C empirical books hit an unresolved holding:
straddle4 entries/3 closed/1 unknown; strangle3/2/1. **No certified full-period T P&L.**
The frozen research record stays unpriced; it does not assert a July contract remained
live after expiry. No exercise, cancellation, zero payoff or favorable late mark is
invented. Later entries stop. The complete T count-matched strangle control has only
13 roundtrips and loses$2,492.84; it is not the LSTM strategy or validation.

| Separate virtual $100k book | Closed packages | Gross model P&L | Net after assumed costs |
| --- | ---: | ---: | ---: |
| ATM straddle, S2C selection | 32 | +$131.43 | −$4,700.54 |
| OTM strangle, S2C selection | 17 | +$18.15 | −$2,185.91 |
| ATM, native historical control | 62 | +$189.74 | −$9,845.60 |
| OTM, native historical control | 52 | +$63.22 | −$7,151.74 |
| Cash baseline | 0 | $0 | $0 |

M uses genuine observed stock paths and331 exactly matched original F24 cached
forecast keys, but **synthetic European options**:14-calendar-day expiry, $1 grid,
r=q=0, assumed IV from strictly prior20-day stock volatility. Both whole-package
books and all controls reconcile; max residual$1.45e-12. Smaller loss than the native
control accompanies fewer packages and does not establish better prediction.

Assumed5% concession plus1% impact per leg/side dominates gross movement. At2.5%/10%
concession, model S2C A loses$2,722/$8,658; B loses$1,286/$3,986. All9 predeclared IV
scenarios are published; favorable artificial exit-IV shocks can create gains and
are not forecasts. Raw/no-extra-concession A net after fees is+$48.23, not executable
profit. Market-IV control is unavailable; endpoint magnitude is not option IV/variance.

No LSTM fit/forward/calibration, post2024 price access, option writing/leverage,
live/paper orders, strategy optimization or Stage6 audit. Frozen inputs remain hash-
bound and unchanged. Next useful evidence is rights-permitted historical paired
quotes/complete trade windows, potentially from a separately arranged QuantConnect
Cloud export, before any real-market long-volatility claim. No baseline is selected.
