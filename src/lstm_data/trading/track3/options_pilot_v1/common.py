"""Immutable publication, protocol and hash boundaries for the options pilot."""

import csv
import hashlib
import json
import os
from pathlib import Path

import pandas as pd

ROOT = Path(os.environ.get("HF20_OPTIONS_PILOT_ROOT", "trading/track3/options_s2c_free_pilot_v1"))
CODE = Path("src/lstm_data/trading/track3/options_pilot_v1")
SLATE = Path("trading/track2/final_directional_slate_v1")
CACHE = Path("trading/track2/stage35/completion_v2/audits/cache")
BUNDLES = Path("trading/track2/stage012/original_bundles.json")
ACTION = Path("trading/track2/stage35/completion_v3/ACTION_PROVENANCE_V3.jsonl")
SYMBOLS = "VZ COP BAC BA AAPL PEP MRK SBUX CVX MS AMD KO JNJ AMZN XOM WFC AVGO TSLA MA CSCO".split()
NAMES = ("AAPL", "AMD", "TSLA")


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(2**20), b""):
            h.update(b)
    return h.hexdigest()


def ident(x: object) -> str:
    return hashlib.sha256(json.dumps(x, sort_keys=True, default=str).encode()).hexdigest()


def load(path: Path) -> dict:
    return json.loads(path.read_text())


def publish(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as f:
        json.dump(value, f, sort_keys=True, indent=2, default=str)
        f.write("\n")


def csv_out(path: Path, rows: list[dict]) -> None:
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with path.open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def column(d: pd.DataFrame, key: str) -> pd.Series:
    x = d[key]
    if not isinstance(x, pd.Series):
        raise ValueError("DUPLICATE_COLUMN")
    return x


def frame(x: object) -> pd.DataFrame:
    if not isinstance(x, pd.DataFrame):
        raise ValueError("NOT_A_TABLE")
    return x


def freeze() -> None:
    if ROOT.exists():
        raise FileExistsError("EXISTING_PILOT_NAMESPACE_PRESERVED")
    bundle = load(BUNDLES)["bundles"]["2024"]
    paths = [
        BUNDLES,
        ACTION,
        SLATE / "SIGN_INDEPENDENT_RISK_INPUTS.npz",
        SLATE / "RISK_INPUT_READINESS.json",
        CACHE / "movement_geometry.parquet",
        CACHE / "matured_source_moves.npy",
        Path("trading/track2/rapid_v1/audits/FROZEN_BOUNDARY_BASELINE.json"),
        Path("trading/track2/stage35/completion_v2/FULL_SIGNAL_COVERAGE_REPORT.json"),
    ]
    for k, expected in zip(
        ("checkpoint", "recipe", "calibration", "phases"), bundle["sha256"], strict=True
    ):
        p = Path(bundle[k])
        if digest(p) != expected:
            raise ValueError("S2C_ORIGINAL_SIGNAL_HOLD " + k)
        paths.append(p)
    readiness = load(SLATE / "RISK_INPUT_READINESS.json")
    if digest(SLATE / "SIGN_INDEPENDENT_RISK_INPUTS.npz") != readiness["cache_sha256"]:
        raise ValueError("RISK_FORECAST_CACHE_HASH")
    coverage = paths[7]
    if digest(coverage) != readiness["original_source_manifest_sha256"]:
        raise ValueError("ORIGINAL_SIGNAL_MANIFEST_IDENTITY")
    raw = load(paths[6])
    for r in raw["files"]:
        if "/canonical_observed/" in r["path"] and "2024-05" <= Path(r["path"]).stem <= "2024-12":
            p = Path(r["path"])
            if digest(p) != r["sha256"]:
                raise ValueError("RAW_STOCK_IDENTITY")
            paths.append(p)
    source = [
        {
            "path": str(p),
            "sha256": digest(p),
            "bytes": p.stat().st_size,
            "mtime_ns": p.stat().st_mtime_ns,
        }
        for p in paths
    ]
    ROOT.mkdir(parents=True, exist_ok=False)
    publish(ROOT / "INPUTS_BEFORE.json", {"files": source})
    protocol = {
        "version": "OPTIONS_PILOT_V1",
        "scope": "2024-07-01..2024-12-31",
        "underlyings": NAMES,
        "schedule": (
            "Tuesday/Thursday 10:30 ET; full-session same-day 240 scheduled-minute endpoint only"
        ),
        "Q_T_expansion": "all eligible 10:30 full sessions only for insufficient observed coverage",
        "M_schedule": (
            "same fixed Tuesday/Thursday calendar, no coverage expansion for synthetic support"
        ),
        "probe_dates": ["2024-07-02", "2024-10-01"],
        "smoke": "2024-07-01..2024-07-05 AAPL",
        "forecast": (
            "original F24 calibrated magnitude from hash-bound input-only cache; no sign/F09"
        ),
        "benchmark": (
            "median latest40 scheduled same-slot matured moves, all40 finite, endpoint+2 < decision"
        ),
        "A_threshold": 1.25,
        "B_threshold": 1.5,
        "prior_daily_vol": "20 prior completed close returns, sample ddof1, all20 valid",
        "control": (
            "existing frozen EWMA_RISK magnitude / same40 median, same "
            "thresholds, native causal count"
        ),
        "secondary_control": (
            "HIST_RANK_COUNT_MATCHED: daily known S2C count, rank frozen EWMA "
            "among same ready names; tests name selection only, inherits S2C "
            "date/count"
        ),
        "unconditional_control": (
            "ALL_READY, optional descriptive premium exposure; same causal input population"
        ),
        "decision": (
            "max(origin+2, forecast availability); stock strike spot last "
            "valid minute completed+2 <=decision"
        ),
        "earliest_entry": (
            "strictly after decision; bar open booked only after minute completion/receipt"
        ),
        "exit": (
            "strictly after nominal endpoint+2; <=10 trading-minute forward "
            "search; <=2 minute leg skew"
        ),
        "option_age_limit_minutes": 5,
        "quote_relative_spread_cap": 0.20,
        "listed_expiry": (
            "7..21 calendar DTE, nearest14; earlier expiry breaks ties, "
            "confirmed standard deliverable100"
        ),
        "M_expiry": (
            "14 calendar days,16:00 ET; virtual$1 grid: ATM nearest with "
            "half-up tie, OTM outward >=1%"
        ),
        "M_rate": 0,
        "M_dividend_yield": 0,
        "M_base_vol_multiplier": 1.25,
        "M_entry_vol_clip": [0.20, 0.90],
        "M_vol_multipliers": [1.0, 1.25, 1.50],
        "M_exit_vol_shocks": [-0.05, 0, 0.05],
        "M_exit_vol_clip": [0.05, 1.50],
        "action_gate": (
            "exclude virtual/listed life crossing known "
            "split/spinoff/ex-dividend; retrospective date-only action vintage "
            "disclosed"
        ),
        "fee_per_leg_per_side": 0.65,
        "print_halfspread_rates": [0.025, 0.05, 0.10],
        "print_halfspread_floor": 0.02,
        "extra_impact_rate": 0.01,
        "nonnegative_exit": True,
        "initial_cash": 100000,
        "max_position_debit": 2000,
        "max_total_deployed_debit": 5000,
        "quantity": (
            "largest whole packages fitting debit including entry fees; frozen "
            "ticker priority; no leverage; reject if zero"
        ),
        "M_sizing_stress": (
            "same selected opportunities/quantities as base, raw/low/high and "
            "IV stresses arithmetic same holdings; flag stress capital "
            "violations, not funded reruns"
        ),
        "NO_TRADE": True,
        "implied_control": (
            "only with validated contemporaneous quote-quality IV, otherwise unavailable"
        ),
        "http_initial_cap": 300,
        "http_hard_cap": 1000,
        "max_pages_per_query": 3,
        "retry_attempts": 2,
        "rate_requests_per_second": 2,
        "timeout_seconds": 15,
        "max_repeated_transport_failures": 3,
        "viability": "20 paired roundtrips across>=2 underlyings, no inference guarantee",
        "no_neural_activity": True,
        "no_post2024_prices": True,
        "final_bytes_cap": 20000000,
    }
    protocol["identity"] = ident(protocol)
    publish(ROOT / "PILOT_REGISTRY.json", protocol)


def verify() -> None:
    for r in load(ROOT / "INPUTS_BEFORE.json")["files"]:
        p = Path(r["path"])
        if digest(p) != r["sha256"] or p.stat().st_mtime_ns != r["mtime_ns"]:
            raise ValueError("PROTECTED_INPUT_MUTATION " + str(p))


def stamp(value: object) -> pd.Timestamp:
    x = pd.Timestamp(str(value))
    if not isinstance(x, pd.Timestamp):
        raise ValueError("MISSING_TIMESTAMP")
    return x
