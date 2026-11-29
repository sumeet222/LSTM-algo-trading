# Replication specification for the five frozen policies

The machine-readable FINAL_FIVE_FREEZE.json binds native source and code, fold bundles, model inputs, original risk references, all common execution rules and per-policy overrides. Construct Lane(native_id, cadence, exit_method) and call PolicyEngine with its registered arm and the globally locked H2 coefficient. For an archived BASE policy use arm BASE. The full replay uses the development-only source adapter and the original 2021–2024 financial calendar.

## BN-D04 · W1-C · S1

executed daily_scores output[4].
Long / short confirmation: False / False. Long / short ATR intercepts: 2.5 / 1.8. Tentative long / short NAV coefficients: 0.075 / 0.06. Source: src/lstm_data/trading/track2/incremental_s2c_screen_v1/signals.py (10326812aa4115aad2a499098d6a44d82d962167cb8c43ca4241a4371eece49e).

## M05 · F4-B · J1

received price outside completed0930-1000 range by5bp.
Long / short confirmation: True / True. Long / short ATR intercepts: 2.85 / 1.55. Tentative long / short NAV coefficients: 0.075 / 0.06. Source: src/lstm_data/trading/track2/rapid_v1/strategies.py (eb17466b06d9219fd9105b87b8a41ed47fe15b63f523f64659cf3e3f511fbf79).

## MICRO-CROSS-60 · W2-B · L2

executed micro_scores output[0].
Long / short confirmation: False / False. Long / short ATR intercepts: 2.85 / 1.8. Tentative long / short NAV coefficients: 0.06 / 0.06. Source: src/lstm_data/trading/track2/incremental_s2c_screen_v1/signals.py (10326812aa4115aad2a499098d6a44d82d962167cb8c43ca4241a4371eece49e).

## M04 · F4-B · BASE

gap sign, abs(gap_z)>=1, first-hour same sign and received volume above past20same-slot mean.
Long / short confirmation: False / False. Long / short ATR intercepts: 2.5 / 1.8. Tentative long / short NAV coefficients: 0.06 / 0.06. Source: src/lstm_data/trading/track2/rapid_v1/strategies.py (eb17466b06d9219fd9105b87b8a41ed47fe15b63f523f64659cf3e3f511fbf79).

## BN-D05 · F4-B · H1

executed daily_scores output[5].
Long / short confirmation: False / True. Long / short ATR intercepts: 2.5 / 1.8. Tentative long / short NAV coefficients: 0.06 / 0.06. Source: src/lstm_data/trading/track2/incremental_s2c_screen_v1/signals.py (10326812aa4115aad2a499098d6a44d82d962167cb8c43ca4241a4371eece49e).

## Native direction and admission

BN-D04 uses twenty prior completed sessions on the split-consistent signal basis. Its score is twice the clipped location of the prior close between the window low and high, minus one. All twenty daily highs/lows and a positive window width are required. BN-D05 sums ten completed sessions of log(open / preceding close) minus log(close / open), with all ten pairs present. MICRO-CROSS-60 uses the first sixty complete minute bars, computes log(last close / session open), and subtracts the median of at least eight other valid names.

For these three continuous scores require at least ten finite names and positive median absolute deviation. Among the five highest raw scores admit longs with robust z ≥ 0.50. Among the five lowest admit shorts with z ≤ −0.85. The denominator is 1.4826 times the cross-sectional MAD. Candidate priority is absolute z with the original ticker tie-break. Funding and source checks still apply.

M05 uses the 09:30–10:00 opening range and a finite positive native v20 scale. Long requires the received price strictly above 1.0005 times the high; short requires it strictly below 0.9995 times the low. Relative breakout strength is the corresponding positive log price-to-range ratio divided by v20. M04 requires absolute native gap z ≥ 1, strictly positive gap × first-hour return, finite first-hour z, and cumulative volume ratio strictly above one. Its direction is the gap sign and its strength is min(abs(gap z), abs(first-hour z)). Both use the original source-eligible feature frame, finite controls and original strength ordering.
## Shared contract

F4 selects every fourth XNYS session from the 2021-01-04 anchor. W1 selects the first session of each exchange week. W2 selects the first session of alternating weeks from that anchor. At 10:35 ET the native sign and eligibility are evaluated first. When enabled, strict relative-six-hour confirmation vetoes a new long at or below the leave-one-out median, or a new short at or above it. Require ten valid received eligible peers. Existing positions survive reselection.

At the daily review, target absolute notional equals NAV times min(0.10, side coefficient × q), with q = clip(b / max(received magnitude, fold/stock/slot floor), 0.5, 1.5). Require a strictly greater than 20% and $1,000 notional difference for discretionary resizing and a strictly sub-35 bp estimated round trip. New entries need $2,000. Additions require remaining stop distance at least max(0.5 × ATR, 2 × estimated cost ratio × reference price). Preserve the episode stop after resizing.

B uses the side ATR intercept plus 0.40 × tanh(M) for longs or 0.25 × tanh(M) for shorts. M is the signed, clipped original 60/40 scaled six/24-hour momentum. Use the 14 prior complete-session ATR, the original 10% maximum profit lock at 30% favorable gain, and distance caps of 2.5–20% long / 2–15% short. C multiplies the uncapped distance by 1 + 0.15 × current relative magnitude rank × tanh(M), with B fallback when the current legal rank is absent. The hourly mark is checked against the locked stop before a one-way update. A triggered exit remains pending until physical closure.

Initial capital is $100,000. Gross/long/short/name/sector caps are 100/85/40/10/30% of NAV. At most 14 names, 10 longs and six shorts. Retain 150% short collateral, 2% ACT/365 borrow, signed dividends/splits/spinoff mechanics and the 25% EOD drawdown breaker with five-session pause. Submit before the executable raw-minute open, use at most 1% of previously observed volume, expire a discretionary entry after ten minutes, and keep mandatory orders alive. Retail commission is $0.005/share with a cumulative $1/order minimum. Apply 5 bp each of modeled spread and impact per side with adverse cent rounding. Preserve unused cash, partials and terminal marked inventory. Original contract and code specify rounding, exact ordering and fallback behavior.
