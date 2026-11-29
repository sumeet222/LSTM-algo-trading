# Frozen course trading rules

**R07_W2-B_J1**. Low-volatility channel breakout. R03 breakout requires latest completed RV10 below the prior 60 RV10 observations’ 20th percentile. Cadence W2, B stop, J1. Long/short ATR intercepts 2.85/1.55. Long/short base notionals 7.5%/6.0% of current NAV before q and caps.

**BN-D04_W2-B_L2**. Channel location. Map the latest completed close within the prior 20-session high–low range to [−1,1]. Cadence W2, B stop, L2. Long/short ATR intercepts 2.85/1.80. Long/short base notionals 6.0%/6.0% of current NAV before q and caps.

**M05_F4-B_J1**. Opening-range breakout. The received price crosses the completed 09:30–10:00 range by five basis points. Cadence F4, B stop, J1. Long/short ATR intercepts 2.85/1.55. Long/short base notionals 7.5%/6.0% of current NAV before q and caps.

**M06_F4-B_L2**. Residual continuation. Rank the stock’s latest 60-minute return minus the contemporaneous leave-one-out peer mean, with the native same-slot residual-z and peer-support gates. Cadence F4, B stop, L2. Long/short ATR intercepts 2.85/1.80. Long/short base notionals 6.0%/6.0% of current NAV before q and caps.

**BN-M02_F4-B_L2**. Gap and opening-return blend. Equally weight the normalized current gap and opening return using their separate historical scales. Cadence F4, B stop, L2. Long/short ATR intercepts 2.85/1.80. Long/short base notionals 6.0%/6.0% of current NAV before q and caps.

R07 and M05 use J1 and require genuine six-hour peer-relative confirmation above zero on new longs and below zero on new shorts. The other three use L2, modifying only the long stop intercept. The two J1 accounts also use the frozen 1.55 short intercept and 7.5% base long size.

F4 selects every fourth XNYS session. W2 selects the first session of every second ISO week using the original 2021 anchor. Entry decisions occur at 10:35 ET. Existing holdings continue until the physical engine exits them. Daily resizes use the existing forecast and capacity tests. A normal resize needs both a greater-than-20% and greater-than-$1,000 change.

B ratchets from the favorable watermark using prior 14 qualifying days of ATR and favorable 6/24-hour momentum. Long distance lies between 2.5% and 20%, short between 2% and 15%. Hourly checks run from 09:35 to 15:35 when valid. The original 30% favorable move activates its 10% profit lock. Integer shares, the 1% recorded volume participation cap, $2,000 new ticket minimum, signed actions and collateral are retained.

At submission the gross, long, short, single-name and sector limits are 100%, 85%, 40%, 10% and 30% of NAV. The original 25% drawdown breaker has a five-session pause. The full replicated settings, native kernels and SHA-256 lock identify the controlling behavior.

[Authoritative replication specification](source_snapshots/original_freeze_and_receipts/NEW_FIVE_REPLICATION_SPEC.md) · [Freeze](source_snapshots/original_freeze_and_receipts/NEW_FIVE_FREEZE.json)
