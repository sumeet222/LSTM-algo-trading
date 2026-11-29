"""Present unchanged, negative and promoted outcomes using the frozen selection audit."""
import json
import pandas as pd
from .common import OUT,REF,OLD,ARMS,ROSTER


def write() -> None:
    a=pd.read_csv(OUT/'VARIANT_PROMOTION_AUDIT.csv')
    f=a[a.selected_finalist].sort_values('representative_rank')
    reps=a[a.representative].sort_values('representative_rank')
    configs=json.loads((OUT/'FINAL_FIVE_FREEZE.json').read_text())['five']
    new=a[a.arm!='BASE']
    h2=json.loads((OUT/'SHORT_H2_DIRECTION_LOCK.json').read_text())
    q=json.loads((OUT/'FINANCIAL_RECONCILIATION.json').read_text())
    lines=['# Frozen development policies','', '| Native ID | Cadence / exit | Arm | Funded net | Sharpe | Max DD | 2021–22 net | 2023–24 net | Long / short episodes |','|---|---|---|---:|---:|---:|---:|---:|---:|']
    for r in f.itertuples():
        lines.append(f'| {r.algorithm_id} | {r.lane} | {r.arm} | ${r.net_USD:,.2f} | {r.Sharpe:.3f} | {r.max_drawdown:.2%} | ${r.net_2021_2022:,.0f} | ${r.net_2023_2024:,.0f} | {r.long_entries:.0f} / {r.short_entries:.0f} |')
    lines+=['',f'All 120 new accounts completed 1,005 sessions with continuous funding and actual long/short eligibility. The 20 BASE accounts were reused. {int((new.net_USD>0).sum())} new accounts had positive net, {int((new.net_USD<0).sum())} lost money. Maximum absolute saved cash/attribution residual was {q["max_decimal_residual"]} USD. Open positions at the cutoff remain marked.','',
            f'Only {h2["positive"]} of {h2["n"]} qualifying losing short stop-outs had a favorable fixed ten-session outcome. The registered H2 branch used a 1.55 ATR intercept. Earlier allocations showed short price losses before costs in 195 of 216 original books. Stronger long allocation can change gross, costs and equity drift as well as net P&L. The following comparisons use identical native ID, cadence and BASE exit method.','',
            '| Arm | Higher net / 20 | Materiality passes / 20 | Median net change | Median long exposure change | Median cost change |','|---|---:|---:|---:|---:|---:|']
    joined=new.merge(a[a.arm=='BASE'][['algorithm_id','method','mean_RTH_long','total_cost']],on=['algorithm_id','method'],suffixes=('','_base'))
    for arm in ARMS:
        g=joined[joined.arm==arm]
        lines.append(f'| {arm} | {(g.net_delta>1e-8).sum()} | {g.materiality_pass.sum()} | ${g.net_delta.median():,.0f} | {100*(g.mean_RTH_long-g.mean_RTH_long_base).median():+.2f} pp | ${(g.total_cost-g.total_cost_base).median():+,.0f} |')
    lines+=['','All results are repeatedly inspected 2021–2024 development outcomes on 20 surviving securities. Each account began at $100,000. The model supplies unsigned 240-trading-minute magnitude for q and, in C, a current relative-risk stop adjustment. Direction comes from the native stock signal. The original 648 classical/EQUAL controls are descriptive context. Three AVGO reviews in 2024 lacked the classical 40-of-60 support, and actual gross differed across arms. No independent evaluation or new neural operation occurred. The prior incidental 2025 annotation qualifies any later-period evaluation.']
    (OUT/'EXECUTIVE_SUMMARY.md').write_text('\n'.join(lines)+'\n')
    review=['# Selection across all ten native IDs','','The BASE exit was chosen first under the signed parsimony rule. Each alternative was tested against the matching exit. Both B and C results, including every rejected arm and year delta, are in VARIANT_PROMOTION_AUDIT.csv. A single-axis challenger also needed strictly higher Sharpe than J1.','',
        '| Rank | Native / lane | Representative | Status | Top ticker and positive-profit share | Largest year share | Positive years | Evidence |','|---:|---|---|---|---|---:|---:|---|']
    for r in reps.itertuples():
        review.append(f'| {r.representative_rank:.0f} | {r.algorithm_id} {r.lane} | {r.arm} | {"frozen" if r.selected_finalist else "outside final five"} | {r.top_contributor} {r.top_stock_share:.1%} | {r.top_year_share:.1%} | {r.positive_years:.0f} | {r.evidence} |')
    review+=['','After financial and two-sided admissibility, positive net and the inherited evidence flag precede positive-contribution concentration. The larger of the top-stock and top-year shares breaks the first concentration tie, followed by their sum. Risk, annual stability, opportunity counts and trading cost follow the sealed order. At most two representatives per preclassified mechanism are allowed. Consequently rank need not follow raw P&L. Dollar returns include marked terminal inventory. There is no isolated causal interpretation of C versus B or incremental LSTM sizing skill.']
    review+=['','## Short participation and attribution','']
    attributed=f.assign(short_net=f.SHORT_price+f.SHORT_actions-f.SHORT_cost, long_net=f.LONG_price+f.LONG_actions-f.LONG_cost)
    for r in attributed.itertuples():
        sn=r.short_net
        ln=r.long_net
        review.append(f'- {r.account_id} recorded {r.short_entries:.0f} short entries. Allocated long net was ${ln:,.0f} and short net was ${sn:,.0f}. Its funded net change versus same-exit BASE was ${r.net_delta:+,.0f}, with Sharpe change {r.sharpe_delta:+.3f}.')
    (OUT/'FINAL_FIVE_SELECTION_AUDIT.md').write_text('\n'.join(review)+'\n')
    spec=['# Replication specification for the five frozen policies','','The machine-readable FINAL_FIVE_FREEZE.json binds native source and code, fold bundles, model inputs, original risk references, all common execution rules and per-policy overrides. Construct Lane(native_id, cadence, exit_method) and call PolicyEngine with its registered arm and the globally locked H2 coefficient. For an archived BASE policy use arm BASE. The full replay uses the development-only source adapter and the original 2021–2024 financial calendar.','']
    for c in configs:
        spec.extend([f'## {c["id"]} · {c["cadence"]}-{c["exit_method"]} · {c["arm"]}','',c['native_source']['native_formula_or_kernel']+'.',
             f'Long / short confirmation: {c["long_rel6"]} / {c["short_rel6"]}. Long / short ATR intercepts: {c["long_atr_intercept"]} / {c["short_atr_intercept"]}. Tentative long / short NAV coefficients: {c["long_notional_coefficient"]} / {c["short_notional_coefficient"]}. Source: {c["native_source"]["source_code"]} ({c["native_source"]["source_code_sha256"]}).',''])
    spec+=['## Native direction and admission','',
           'BN-D04 uses twenty prior completed sessions on the split-consistent signal basis. Its score is twice the clipped location of the prior close between the window low and high, minus one. All twenty daily highs/lows and a positive window width are required. BN-D05 sums ten completed sessions of log(open / preceding close) minus log(close / open), with all ten pairs present. MICRO-CROSS-60 uses the first sixty complete minute bars, computes log(last close / session open), and subtracts the median of at least eight other valid names.','',
           'For these three continuous scores require at least ten finite names and positive median absolute deviation. Among the five highest raw scores admit longs with robust z ≥ 0.50. Among the five lowest admit shorts with z ≤ −0.85. The denominator is 1.4826 times the cross-sectional MAD. Candidate priority is absolute z with the original ticker tie-break. Funding and source checks still apply.','',
           'M05 uses the 09:30–10:00 opening range and a finite positive native v20 scale. Long requires the received price strictly above 1.0005 times the high; short requires it strictly below 0.9995 times the low. Relative breakout strength is the corresponding positive log price-to-range ratio divided by v20. M04 requires absolute native gap z ≥ 1, strictly positive gap × first-hour return, finite first-hour z, and cumulative volume ratio strictly above one. Its direction is the gap sign and its strength is min(abs(gap z), abs(first-hour z)). Both use the original source-eligible feature frame, finite controls and original strength ordering.']
    spec+=['## Shared contract','','F4 selects every fourth XNYS session from the 2021-01-04 anchor. W1 selects the first session of each exchange week. W2 selects the first session of alternating weeks from that anchor. At 10:35 ET the native sign and eligibility are evaluated first. When enabled, strict relative-six-hour confirmation vetoes a new long at or below the leave-one-out median, or a new short at or above it. Require ten valid received eligible peers. Existing positions survive reselection.','',
           'At the daily review, target absolute notional equals NAV times min(0.10, side coefficient × q), with q = clip(b / max(received magnitude, fold/stock/slot floor), 0.5, 1.5). Require a strictly greater than 20% and $1,000 notional difference for discretionary resizing and a strictly sub-35 bp estimated round trip. New entries need $2,000. Additions require remaining stop distance at least max(0.5 × ATR, 2 × estimated cost ratio × reference price). Preserve the episode stop after resizing.','',
           'B uses the side ATR intercept plus 0.40 × tanh(M) for longs or 0.25 × tanh(M) for shorts. M is the signed, clipped original 60/40 scaled six/24-hour momentum. Use the 14 prior complete-session ATR, the original 10% maximum profit lock at 30% favorable gain, and distance caps of 2.5–20% long / 2–15% short. C multiplies the uncapped distance by 1 + 0.15 × current relative magnitude rank × tanh(M), with B fallback when the current legal rank is absent. The hourly mark is checked against the locked stop before a one-way update. A triggered exit remains pending until physical closure.','',
           'Initial capital is $100,000. Gross/long/short/name/sector caps are 100/85/40/10/30% of NAV. At most 14 names, 10 longs and six shorts. Retain 150% short collateral, 2% ACT/365 borrow, signed dividends/splits/spinoff mechanics and the 25% EOD drawdown breaker with five-session pause. Submit before the executable raw-minute open, use at most 1% of previously observed volume, expire a discretionary entry after ten minutes, and keep mandatory orders alive. Retail commission is $0.005/share with a cumulative $1/order minimum. Apply 5 bp each of modeled spread and impact per side with adverse cent rounding. Preserve unused cash, partials and terminal marked inventory. Original contract and code specify rounding, exact ordering and fallback behavior.']
    (OUT/'FINAL_FIVE_REPLICATION_SPEC.md').write_text('\n'.join(spec)+'\n')
    diag=pd.read_csv(REF/'EXPOSURE_COST_DIAGNOSTICS.csv')
    bids=[s+'_'+c+'-B' for s,c in ROSTER.items()]
    counters=diag[diag.account_id.isin(bids)].groupby('diagnostic')['count'].sum()
    sizing=['# Entry, exit and sizing evidence','',f'The ten archived B books recorded {counters.get("RESIZE_BAND",0):,.0f} attempts suppressed by the strict resize band, {counters.get("ROUNDTRIP_COST_35BP",0):,.0f} cost-screen rejections (entries and adjustments combined), {counters.get("INCREASE_STOP_DISTANCE",0):,.0f} blocked near-stop additions and {counters.get("SUBMITTED_RESIZE",0):,.0f} submitted resize orders. These are attempt counters; they can overlap across review passes. Side-specific counter allocation is unavailable in the original archive. The original S2-C q and admissible forecast mask are shared across arms.','']
    sizing+=lines[lines.index('| Arm | Higher net / 20 | Materiality passes / 20 | Median net change | Median long exposure change | Median cost change |'):-2]
    counts=pd.read_csv(OUT/'VARIANT_COUNTS.csv')
    for arm in ('H1','L1','J1'):
        c=counts[counts.account_id.str.endswith('_'+arm)].groupby('diagnostic')['count'].sum()
        sizing+=['',f'{arm} generated {c.get("SHORT_CONFIRM_FAIL",0):,.0f} short sign vetoes and {c.get("LONG_CONFIRM_FAIL",0):,.0f} long sign vetoes. There were {c.get("SHORT_CONFIRM_SOURCE_MISSING",0):,.0f} short and {c.get("LONG_CONFIRM_SOURCE_MISSING",0):,.0f} long source abstentions. L1 leaves BN-D05 and LULL-M04 unchanged. Counts refer to candidates considered on each arm’s own funded path.']
    sizing+=['','A higher long target can change cap use, cash available for shorts, turnover and costs. The variants change funded paths. No matched-gross counterfactual, isolated LSTM skill, or exact per-lot allocation of portfolio costs is inferred. Consult the account and annual tables for every adverse outcome.']
    shorts=pd.read_parquet(OUT/'SHORT_EPISODE_EVENT_STUDY.parquet')
    for sid in ('BN-D05','LULL-M04'):
        v=shorts[(shorts.algorithm_id==sid)&(shorts.relative6>=0)].entry_h10.dropna()
        sizing.append(f'Among archived {sid} shorts failing the strict H1 sign test with a supported ten-session outcome, {(v>0).sum()} of {len(v)} subsequently moved favorably for a short. These potentially rejected winners illustrate the cost of applying trend confirmation to divergence or reversal signals.')
    (OUT/'SIZING_AND_ENTRY_EXIT_DIAGNOSTICS.md').write_text('\n'.join(sizing)+'\n')


if __name__=='__main__':
    write()
