"""Postrun-only descriptive diagnostics; no feedback path into entry selection."""

import itertools
import json

import numpy as np
import pandas as pd

from .common import (
    CACHE,
    NAMES,
    ROOT,
    column,
    csv_out,
    frame,
    load,
    publish,
    verify,
)
from .economics import package
from .inputs import minutes
from .prepare_references import virtual_values


def md(headers: list[str], rows: list[list]) -> str:
    return "\n".join(
        [
            "| " + " | ".join(headers) + " |",
            "| " + " | ".join("---" for _ in headers) + " |",
            *["| " + " | ".join(str(v) for v in row) + " |" for row in rows],
        ]
    )


def write(name: str, text: str) -> None:
    with (ROOT / name).open("x") as f:
        f.write(text.strip() + "\n")


def sensitivity(trades: pd.DataFrame, model: bool) -> list[dict]:
    out = []
    for group, block in trades.groupby(["mechanism", "selector"]):
        if not isinstance(group, tuple):
            raise ValueError("GROUP")
        kind, selector = group
        rows = frame(block).to_dict("records")
        cases = [("FRICTION", 1.25, 0.0, rate) for rate in (0.025, 0.05, 0.10)]
        if model:
            cases += [
                ("IV", v, shock, 0.05)
                for v, shock in itertools.product((1.0, 1.25, 1.5), (-0.05, 0, 0.05))
            ]
        for family, vol, shock, rate in cases:
            sums = {
                k: 0.0
                for k in (
                    "gross_price_PnL",
                    "net_PnL",
                    "commission",
                    "concession",
                    "impact",
                    "raw_entry_premium",
                )
            }
            violations = 0
            byday = {}
            for r in rows:
                en = (
                    virtual_values(r, "entry", vol, 0)
                    if model and family == "IV"
                    else [r["entry_C_raw"], r["entry_P_raw"]]
                )
                ex = (
                    virtual_values(r, "exit", vol, shock)
                    if model and family == "IV"
                    else [r["exit_C"], r["exit_P"]]
                )
                result = package(en, ex, rate)
                violations += result["entry_debit"] > 2000
                byday[r["day"]] = byday.get(r["day"], 0) + result["entry_debit"]
                for k in sums:
                    sums[k] += result[k]
            out.append(
                {
                    "mechanism": kind,
                    "selector": selector,
                    "scenario_family": family,
                    "entry_vol_multiplier": vol,
                    "exit_vol_shock": shock,
                    "halfspread_rate": rate,
                    "packages": len(rows),
                    "price_basis": "MODEL_GENERATED" if model else "HISTORICAL_PRINT",
                    "scope": "ARITHMETIC_SAME_BASE_PACKAGES_NOT_A_FUNDED_REPLAY",
                    "position_cap_violations_if_repriced": violations,
                    "concurrent_cap_violation_days_if_repriced": sum(
                        x > 5000 for x in byday.values()
                    ),
                    **sums,
                }
            )
    return out


def movement(opps: pd.DataFrame) -> list[dict]:
    eligible = frame(
        opps.loc[
            (column(opps, "status") == "READY")
            & column(opps, "scheduled_TT")
            & column(opps, "action_exclusion").eq("")
        ]
    ).copy()
    # Postrun rank only: all causal-ready opportunities, not outcome-complete winners.
    eligible["a_hat_quartile"] = np.minimum(
        4, np.ceil(column(eligible, "a_hat").rank(method="average", pct=True) * 4)
    ).astype(int)
    ranks = {(r["day"], r["symbol"]): r["a_hat_quartile"] for r in eligible.to_dict("records")}
    geometry = pd.read_parquet(
        CACHE / "movement_geometry.parquet", columns=["entry_end_utc", "slot"]
    )
    origins = minutes(column(geometry, "entry_end_utc"))
    moves = np.load(CACHE / "matured_source_moves.npy", mmap_mode="r")
    origin_map = {int(t): i for i, t in enumerate(origins)}
    allsymbols = (
        "VZ COP BAC BA AAPL PEP MRK SBUX CVX MS AMD KO JNJ AMZN XOM WFC AVGO TSLA MA CSCO".split()
    )
    summaries = []
    for phase in ("TT_SECONDARY", "M"):
        refs = pd.read_parquet(ROOT / ("references_" + phase) / "REFERENCES.parquet")
        scored = []
        for r in refs.to_dict("records"):
            q = ranks.get((r["day"], r["symbol"]))
            if q is None:
                continue
            complete = all(
                np.isfinite(float(r.get(k, np.nan)))
                for k in ("entry_C", "entry_P", "exit_C", "exit_P")
            )
            native = origin_map.get(int(r["origin"]))
            score = {
                "mechanism": r["mechanism"],
                "quartile": q,
                "a_hat": r["a_hat"],
                "complete": complete,
                "cached_nominal_target_abs": abs(
                    float(moves[native, allsymbols.index(r["symbol"])])
                )
                if native is not None
                else np.nan,
                "underlying_proxy_entry_exit_abs": abs(np.log(r["exit_stock"] / r["entry_stock"]))
                if r.get("entry_stock", 0) > 0 and r.get("exit_stock", 0) > 0
                else np.nan,
            }
            if complete:
                p = package([r["entry_C"], r["entry_P"]], [r["exit_C"], r["exit_P"]])
                score.update(
                    raw_one_package_PnL=p["gross_price_PnL"],
                    base_concession_one_package_PnL=p["net_PnL"],
                )
            scored.append(score)
        d = pd.DataFrame(scored)
        for group, block in d.groupby(["mechanism", "quartile"]):
            if not isinstance(group, tuple):
                raise ValueError("GROUP")
            kind, q = group
            b = frame(block)
            valid = frame(b.loc[column(b, "complete")])
            summaries.append(
                {
                    "tier": phase,
                    "mechanism": kind,
                    "a_hat_quartile_POSTRUN_ONLY": q,
                    "causal_ready_denominator": len(b),
                    "paired_outcome_rows": len(valid),
                    "censored": len(b) - len(valid),
                    "mean_a_hat": float(column(b, "a_hat").mean()),
                    "cached_nominal_target_valid_count": int(
                        column(b, "cached_nominal_target_abs").notna().sum()
                    ),
                    "stock_proxy_move_valid_count": int(
                        column(b, "underlying_proxy_entry_exit_abs").notna().sum()
                    ),
                    "mean_cached_nominal_target_abs": float(
                        column(b, "cached_nominal_target_abs").mean()
                    ),
                    "mean_stock_proxy_postissuance_abs": float(
                        column(b, "underlying_proxy_entry_exit_abs").mean()
                    ),
                    "mean_raw_option_PnL_UNFUNDED_ONE_PACKAGE": float(
                        column(valid, "raw_one_package_PnL").mean()
                    )
                    if len(valid)
                    else None,
                    "mean_proxy_option_PnL_UNFUNDED_ONE_PACKAGE": float(
                        column(valid, "base_concession_one_package_PnL").mean()
                    )
                    if len(valid)
                    else None,
                    "not_a_portfolio_or_eligibility_filter": True,
                    "stock_proxy_times_not_always_sparse_option_leg_times": True,
                }
            )
    return summaries


def main() -> None:
    verify()
    opps = pd.read_parquet(ROOT / "OPPORTUNITIES.parquet")
    tpath = ROOT / "runs/t-full-02"
    mpath = ROOT / "runs/m-full-01"
    ts = pd.read_csv(tpath / "SUMMARY.csv")
    ms = pd.read_csv(mpath / "SUMMARY.csv")
    tp = pd.read_parquet(tpath / "PACKAGES.parquet")
    mp = pd.read_parquet(mpath / "PACKAGES.parquet")
    source = load(ROOT / "observed_TT/DOWNLOAD_RECEIPT.json")
    repair = load(ROOT / "observed_TT/SECOND_ENDPOINT_TRADES.json")
    hist = pd.read_parquet(ROOT / "observed_TT/HISTORICAL_BARS.parquet")
    http = [json.loads(x) for x in (ROOT / "HTTP_REQUEST_LOG.jsonl").read_text().splitlines()]
    identities = load(ROOT / "observed_TT/SELECTED_CONTRACT_IDENTITIES.json")["contracts"]
    csv_out(
        ROOT / "MODEL_PNL_AND_STRESSES.csv",
        sensitivity(frame(mp.loc[column(mp, "final_status") == "CLOSED"]), True),
    )
    csv_out(
        ROOT / "OBSERVED_CLOSED_SUBSET_FRICTION_SENSITIVITY.csv",
        sensitivity(frame(tp.loc[column(tp, "final_status") == "CLOSED"]), False),
    )
    csv_out(ROOT / "MOVEMENT_VS_OPTION_PNL.csv", movement(opps))
    context = []
    paired = []
    for phase, summaries, packages in [("T", ts, tp), ("M", ms, mp)]:
        closed = frame(packages.loc[column(packages, "final_status") == "CLOSED"])
        for keys, block in closed.groupby(["mechanism", "selector"]):
            if not isinstance(keys, tuple):
                raise ValueError("GROUP")
            kind, selector = keys
            b = frame(block)
            for axis in ("symbol", "day"):
                grouped = b.copy()
                grouped["label"] = (
                    column(grouped, axis).str.slice(0, 7)
                    if axis == "day"
                    else column(grouped, axis)
                )
                for label, part in grouped.groupby("label"):
                    z = frame(part)
                    context.append(
                        {
                            "tier": phase,
                            "mechanism": kind,
                            "selector": selector,
                            "axis": "month" if axis == "day" else "symbol",
                            "label": label,
                            "closed_packages": len(z),
                            "gross_USD": float(column(z, "gross_price_PnL").sum()),
                            "net_closed_subset_USD": float(column(z, "net_PnL").sum()),
                            "commission_USD": float(column(z, "commission").sum()),
                            "concession_USD": float(column(z, "concession").sum()),
                            "impact_USD": float(column(z, "impact").sum()),
                            "T_is_closed_subset_not_account_PnL": phase == "T",
                        }
                    )
            s = frame(
                closed.loc[
                    (column(closed, "mechanism") == kind) & (column(closed, "selector") == "S2C")
                ]
            )
            if selector not in ("S2C", "NO_TRADE"):
                left = {(r["day"], r["symbol"]): r for r in s.to_dict("records")}
                right = {(r["day"], r["symbol"]): r for r in b.to_dict("records")}
                common = left.keys() & right.keys()
                paired.append(
                    {
                        "tier": phase,
                        "mechanism": kind,
                        "control": selector,
                        "shared_closed_packages": len(common),
                        "S2C_only_closed": len(left.keys() - right.keys()),
                        "control_only_closed": len(right.keys() - left.keys()),
                        "shared_net_S2C": sum(left[k]["net_PnL"] for k in common),
                        "shared_net_control": sum(right[k]["net_PnL"] for k in common),
                        "future_complete_intersection_DIAGNOSTIC_ONLY": True,
                        "same_causal_opportunity_base_not_identical_funded_path": True,
                    }
                )
    csv_out(ROOT / "MONTH_AND_STOCK_CLOSED_PACKAGE_CONTEXT.csv", context)
    csv_out(ROOT / "SAME_OPPORTUNITY_DIAGNOSTIC.csv", paired)
    # No absent exit is replaced with zero; expose entry costs/cash on censored accounts.
    gaps = []
    for keys, block in tp.groupby(["mechanism", "selector"]):
        if not isinstance(keys, tuple):
            raise ValueError("GROUP")
        kind, selector = keys
        b = frame(block)
        opened = frame(b.loc[column(b, "final_status") != "CLOSED"])
        for r in opened.to_dict("records"):
            gaps.append(
                {
                    "mechanism": kind,
                    "selector": selector,
                    "day": r["day"],
                    "symbol": r["symbol"],
                    "call_symbol": r.get("call_symbol"),
                    "put_symbol": r.get("put_symbol"),
                    "known_entry_debit": r["entry_debit"],
                    "exit_order_effective": r["endpoint"] + 2,
                    "status": "EXIT_PRICE_UNOBSERVED_WITHIN10MIN",
                    "certified_PnL": None,
                    "known_entry_commission": 1.30,
                }
            )
    csv_out(ROOT / "UNPRICED_OPTIONS_WITNESSES.csv", gaps)
    coverage = []
    ref = pd.read_parquet(ROOT / "references_TT_SECONDARY/REFERENCES.parquet")
    for group, block in ref.groupby(["symbol", column(ref, "day").str.slice(0, 7), "mechanism"]):
        if not isinstance(group, tuple):
            raise ValueError("GROUP")
        symbol, month, kind = group
        b = frame(block)
        ready = column(b, "status").eq("READY") & column(b, "action_exclusion").fillna("").eq("")
        prior = column(b, "known_status").eq("OBSERVED")
        entry = column(b, "entry_status").eq("OBSERVED")
        ex = column(b, "exit_status").eq("OBSERVED")
        coverage.append(
            {
                "symbol": symbol,
                "month": month,
                "mechanism": kind,
                "scheduled_candidates": len(b),
                "causal_input_ready": int(ready.sum()),
                "causal_prior_option_pair": int((ready & prior).sum()),
                "entry_pair": int((ready & prior & entry).sum()),
                "completed_reference_pair": int((ready & prior & entry & ex).sum()),
                "unpriced_exit": int((ready & prior & entry & ~ex).sum()),
                "quote_pairs": 0,
            }
        )
    csv_out(ROOT / "DATA_COVERAGE_BY_STOCK_MONTH.csv", coverage)
    assumptions = []
    entries = [
        (
            "QUOTE_DATA",
            "No historical quote endpoint in documented API",
            "Q unavailable; latest never used",
            "OPTION_IMPLIED_CONTROL_UNAVAILABLE",
        ),
        (
            "FREE_ENTITLEMENT",
            "Historical GETs worked on existing credentials; no purchase; billing plan not queried",
            "No claim of free-plan billing certification",
            "none",
        ),
        (
            "OPTIONS_REFERENCE",
            "positive-tradecount raw bars; I/S timely trades only for secondary holes",
            "not midpoint/NBBO, no guaranteed fill",
            "missing legs abstain, missing exit HOLD",
        ),
        (
            "CONCESSION",
            "max(0.02,5% premium) +1% per side, fee0.65/leg/side",
            "2.5%/10% same-package arithmetic; no retuned strategies",
            "all arms symmetric",
        ),
        (
            "PREMIUM_SIZE",
            "one package; <=2000 entry debit and<=5000 concurrent",
            "prior received price budget; no leverage or resize after fill",
            "expensive packages rejected",
        ),
        (
            "EXPIRY_METADATA",
            "nearest14DTE Friday beyond2024 causes abstention",
            "avoid incidental post2024 expiry-close fields; no earlier substitute",
            "lateDecember Q/T censored",
        ),
        (
            "M_VOL",
            "clip(1.25*sqrt252*sampleSD20prior daily returns),.20,.90)",
            "NOT observed IV; 1/1.25/1.5 and exit±5pp stress",
            "20/20 required",
        ),
        (
            "M_R_Q",
            "r=0,q=0 European virtual100share options",
            "not listed/American market value; known action-life exclusions",
            "implied comparator unavailable",
        ),
        (
            "M_DATES",
            "14 calendar days; actual elapsed calendar time ACT365",
            "virtual expiry may be2025 metadata, but no2025 prices",
            "same-day actual observed stock endpoint only",
        ),
        (
            "RECEIPT",
            "original S2C max(issuance,inputend+2); historical bars completed+2; trades+2",
            "assumed, not measured broker latency",
            "<=5-minute prior age,<=2minute leg skew",
        ),
        (
            "CONTROL",
            "native frozen EWMA_RMS versus prior40median; count-match inherits daily S2C count",
            "count match isolates name selection not independent timing",
            "budgets can make filled counts differ",
        ),
        (
            "SOURCE_SAMPLE",
            "fixed20survivors narrowed a priori AAPL/AMD/TSLA; repeatedly explored2024",
            "not untouched confirmation or Stage6",
            "no return-based exclusion",
        ),
    ]
    for field, cause, assumption, impact in entries:
        assumptions.append(
            {
                "field": field,
                "symbol": "ALL",
                "period": "2024-07-01..2024-12-31",
                "cause_or_source": cause,
                "assumption_or_sensitivity": assumption,
                "censoring_impact": impact,
                "source": "PILOT_REGISTRY.json / INPUTS_BEFORE.json / HTTP_REQUEST_LOG.jsonl",
            }
        )
    for symbol in NAMES:
        b = frame(opps.loc[column(opps, "symbol") == symbol])
        for status, count in column(b, "status").value_counts().items():
            assumptions.append(
                {
                    "field": "INPUT_STATUS",
                    "symbol": symbol,
                    "period": "2024-07..12_ALL_SESSIONS",
                    "cause_or_source": status,
                    "assumption_or_sensitivity": "no substitution",
                    "censoring_impact": int(count),
                }
            )
    csv_out(ROOT / "ASSUMPTIONS_AND_MISSINGNESS_LEDGER.csv", assumptions)
    rows = []
    for tier, d in [("T", ts), ("M", ms)]:
        for r in d.to_dict("records"):
            value = (
                "UNPRICED / HOLD"
                if pd.isna(r["net_PnL_USD"])
                else f"{float(r['net_PnL_USD']):+,.2f}"
            )
            rows.append(
                [
                    tier,
                    r["mechanism"],
                    r["selector"],
                    r["status"],
                    r["closed_packages"],
                    r["unpriced_packages"],
                    value,
                ]
            )
    results = md(["Tier", "Strategy", "Selector", "Status", "Closed", "Unpriced", "Net USD"], rows)
    request_bytes = sum(int(r.get("response_bytes", 0)) for r in http if r["status"] == 200)
    publish(
        ROOT / "ACQUISITION_AND_RUN_CENSUS.json",
        {
            "HTTP_attempts": len(http),
            "HTTP_successes": sum(r["status"] == 200 for r in http),
            "response_bytes_successful": request_bytes,
            "bars_downloaded_TT": len(hist),
            "bar_symbols_unique": int(column(hist, "symbol").nunique()),
            "trade_rows_corroboration": source["historical_trade_rows"],
            "trade_rows_secondary": len(repair["trades"]),
            "rows_may_overlap_not_unique_executions": True,
            "quotes": 0,
            "contract_identity_symbols_unique": len({r["symbol"] for r in identities}),
            "bar_first_timestamp": str(column(hist, "t").min()),
            "bar_last_timestamp": str(column(hist, "t").max()),
            "T_reference_pairs": 84,
            "T_material_unpriced_books": int(column(ts, "status").eq("HOLD_UNPRICED_EXIT").sum()),
            "M_closed_packages_including_control_books": int(column(ms, "closed_packages").sum()),
            "no_combined_account_or_combined_T_M_returns": True,
        },
    )
    write(
        "PILOT_RESULT_AND_DATA_QUALITY.md",
        f"""# S2-C free options pilot: result and data quality

**Primary verdict: MODEL_PRICED_OPTIONS_SCENARIO_ONLY.** Observed-data T pilot retained
separately as PARTIAL / HOLD, with no certified full-period S2C portfolio P&L. Q did
not run: no documented historical bid/ask endpoint. No latest snapshot was backdated.
Both strategies and controls were actually evaluated; negative/unknown outcomes remain.

Alpaca expired contract metadata, historical minute bars and historical trades worked
on existing credentials, with no purchase/account change. {len(http)} HTTP attempts,
{request_bytes:,} successful-response bytes; {len(hist):,} TT bar rows over
{int(column(hist, "symbol").nunique())} price-observed series, plus 1,698 corroboration
and 7,166 second-endpoint trade rows (overlap possible; not unique executions).
Actual bar observations: {column(hist, "t").min()} through {column(hist, "t").max()}.
Selected identity metadata covers {len({r["symbol"] for r in identities})} distinct
standard100-share symbols. These are raw trade/aggregate proxies, **not historical
bid/ask or certified OPRA-executable fills**. Billing tier is not independently
verified; successful historical access and zero new purchases are the facts.

The fixed calendar has128 sessions,51 Tuesday/Thursday sessions×3 names=153 candidates
per strategy. Missing past inputs/40-move support and known action masks leave99
causal-ready candidates per strategy. The T source has84 complete A/B reference pairs
across3 names; these are diagnostic coverage, NOT entry eligibility. There remain24
ready-entry package references with unobserved exits inside the fixed10-minute window.
Both primary S2C T accounts encountered such a position and become HOLD; later entries
are stopped, not secretly scored on a future-complete subset. See concrete contract/
date witnesses and complete monthly denominators in CSVs. More calendar dates cannot
repair an already unpriced holding; no profit-driven coverage expansion was performed.
The overall completed-funded Q/T comparison is INSUFFICIENT_OPTIONS_HISTORY even
though the source-only reference count exceeds20. One count-matched B control fully
closes13 packages, below20 and not the LSTM strategy. No unknown exit is assigned zero.

{results}

T net values, where present, apply only to complete accounts; known closed-subset
P&L on HOLD books is explicitly uncertified, not an account return. M prices are
virtual European Black–Scholes values on genuine stock observations and frozen F24
forecasts, not listed quotes. Model A/S2C closes32 packages, gross+$131.43 but net
−$4,700.54 after modeled concession/impact and fees. Model B/S2C closes17 packages,
gross+$18.15 but net−$2,185.91. Cash/no-trade wins. Lower loss than native historical
control mainly accompanies fewer funded packages/premium; count-matched controls
fund fewer because costly names fail the same cash cap. It is not evidence that S2C
beats option-implied volatility or improves predictive accuracy.

The model assumes r=q=0, annualized prior20-day realized volatility×1.25 clipped20–90%,
fixed base IV through exit and14-calendar-day virtual expiry; actual calendar theta
and the stock path determine marks. Raw zero-concession model net after fees is
+$48.23 for A and−$26.05 for B, **not executable options profit**. The frozen 9 IV
stress cases and3 friction cases are all published, never selected by P&L. A forecast
of nominal240-minute absolute endpoint movement cannot price a14-day option or
predict its IV change. OPTION_IMPLIED_CONTROL is UNAVAILABLE in both T and M.

Controls: native EWMA magnitude / same historical40median at the fixed1.25/1.5
thresholds; causal daily intent-count rank matching (inherits S2C timing); unconditional
ready exposure; cash. No neural fit/forward, recalibration, direction inference,
post2024 market-price read, options writing, leverage, real orders or Stage6 audit.
All2024 results are repeatedly researched, exploratory, with survivor/action/latency
and hypothetical friction limitations. Raw data stay private; no redistribution
rights or exchange quote accuracy are inferred from a successful request.
""",
    )
    write(
        "MODEL_BASED_DIAGNOSTIC.md",
        """# MODEL_PRICED_OPTIONS_SCENARIO_ONLY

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
""",
    )
    write(
        "PROVENANCE_AND_REUSE.md",
        """# Provenance and safe reuse

F24 original C-A/O1/FT16/CLOCK/C3 bundle is anchored by stage012/original_bundles.json;
all4 F24 checkpoint/recipe/calibration/phases SHA256 values matched before use.
Existing SIGN_INDEPENDENT_RISK_INPUTS.npz SHA256 and original signal-manifest association
were checked. Each selected 10:30 F24 key was compared exactly to its hash-verified
original signals_release daily partition. No forward pass, tensor rebuild, signed
auxiliary head or independent Phase2 substitution. Existing131111 forecasts were
reused; calibrated decimal absolute log-movement is not annual sigma or direction.

Canonical raw-share May–December2024 partitions were projected for3 names once;
20 prior closes and received minute marks serve the pilot. INPUTS_BEFORE and projection
receipt list exact hashes/rows. Past same-slot controls use40 scheduled fully matured
moves, all40 finite; no missing-window pooling or F09 endpoint-completeness selection.
The native EWMA control comes from the frozen sign-independent past-only risk cache.
Metadata calendar alone may reach a2025 endpoint/virtual expiry; no2025 market price
is opened. Known action-life masks use declarations strictly before decision day
or an effective action already today; same-day date-only announcements are not
assumed known at10:32. This is inherited retrospective action vintage, not new PIT QA.

Alpaca GET-only metadata/bars/trades,276 attempted requests,<=300 initial cap. Initial
sandbox transport failures were retried in an authorized network-enabled process;
they were not historical-data errors. Six invalid feed parameters on the trade probe
were corrected using the documented endpoint. No account, order, exercise or billing
endpoint called. Trade-condition dictionary filters corrections/late/complex trades
out of secondary references (I/S retained); aggregate condition mixture remains an
unmeasured limitation. Identity selection never reads expiry closing price or OI.
Only <=2024 expiry metadata is requested in the main batch to avoid incidental2025
close fields. Current metadata plus predecision actual dated transactions corroborates
2024 contract existence; this is not a historical chain/OI archive.

No-lookahead boundaries: forecast/source completion→decision; prior option price
completed+2 available before budgeting; order before actual observed future reference;
<=2min leg skew and<=5min prior age; endpoint+2 before exit record; unknown exit→HOLD.
Exit outcomes and model stress repricing live in this report module only. Sizing and
selection do not import diagnostics. Raw bars carry their actual timestamps; prices
are never interpolated, backdated, or inferred from current snapshots.

Official docs reviewed:
- https://docs.alpaca.markets/us/docs/historical-option-data
- https://docs.alpaca.markets/us/reference/optionbars
- https://docs.alpaca.markets/us/reference/optiontrades
- https://docs.alpaca.markets/us/reference/get-options-contracts
- https://docs.alpaca.markets/us/reference/optionchain
- https://docs.alpaca.markets/us/reference/optionmetaconditions
- https://massive.com/docs/flat-files/options/minute-aggregates (free plan not included)
- https://www.quantconnect.com/docs/v2/writing-algorithms/datasets/algoseek/us-equity-options

No usable local alternate options cache was found. Massive free minute flat files
are not included, so no paid object download was attempted. QuantConnect access
inside Cloud is not free bulk local entitlement; no existing authenticated local
export/project source was available. A later separately arranged Cloud export of
these exact contracts/times and quote fields could repair gaps, subject to rights;
no account creation, paid plan or login/project action was undertaken. M completes
independent work now rather than promising a future cloud backtest. Source responses
are private authorized research caches; successful HTTP access does not grant
redistribution rights. No exchange data is pasted into these human reports.
""",
    )
    verify()
    publish(
        ROOT / "REPORT_RECEIPT.json",
        {
            "tier": "MODEL_PRICED_OPTIONS_SCENARIO_ONLY",
            "observed_tier": "PARTIAL_T_WITH_UNPRICED_ACCOUNTS",
            "selection_threshold_changes": 0,
        },
    )


if __name__ == "__main__":
    main()
