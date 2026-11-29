"""Small source seal and experiment configuration; every original input is read-only."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from ..final_directional_slate.risk_inputs import RiskInputs
from ..rapid_v1.sources import RawMarket

ROOT = Path(__file__).resolve().parents[5]
HOME = Path("trading/track2/high_exposure_v1")
BASE = Path("trading/track2/final_directional_slate_v1")
STRATEGIES = ("MICRO-CROSS", "LONG-HORIZON-CROSS")
ARMS = ("EQUAL", "ROLLING_RISK", "EWMA_RISK", "S2C_RISK")


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(2**20), b""):
            h.update(block)
    return h.hexdigest()


def load(path: Path) -> dict:
    return json.loads(path.read_text())


def publish(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        stream.write(json.dumps(value, indent=2, default=str, allow_nan=False)+"\n")


def parquet(path: Path, rows: list[dict]) -> None:
    if path.exists():
        raise FileExistsError(path)
    pd.DataFrame(rows).to_parquet(path, index=False, compression="zstd")


def config() -> dict:
    return {"version":"HIGH_EXPOSURE_1", "strategies":STRATEGIES, "arms":ARMS,
        "first":"2021-01-04", "last":"2024-12-31", "warmup":"2020-01-01",
        "initial_USD":100000, "gross":1., "side":.5, "name_cap":.15,
        "names_per_side":5, "minimum_per_side":4, "long_min_sessions":10,
        "receipt_lag_minutes":2, "next_open_after_decision":True,
        "order_lifetime_wall_minutes":10, "participation":.01, "borrow":.02,
        "micro": {"fee":.002,"minimum":0.,"spread_bps":3,"impact_bps":3},
        "long": {"fee":.005,"minimum":1.,"spread_bps":5,"impact_bps":5},
        "missing":"COMMON_KEEP_BASKET_AND_WEIGHTS_OR_DEFER_WHOLE_OPEN",
        "risk":"FIRST_RECEIVED_MARK_BREACH_TRIM_GROSS_AND_15PCT_NAME; NO_H85",
        "shorts":"CONDITIONAL_SAME_20_NAME_ACADEMIC_BORROW; NO_VERIFIED_LOCATES",
        "collateral":"150% OF_MARKED_SHORT_PROCEEDS_RESERVED; NO_FUNDING_LEVERAGE",
        "ties":"UNIVERSE_INDEX_STABLE", "ordering":"REDUCTIONS_COVERS_THEN_SHORTS_THEN_LONGS; UNIVERSE_INDEX",
        "boundaries":"EOD_LAST_RECEIVED_MARK; PENDING_2024_INVENTORY_MARKED_NOT_LIQUIDATED",
        "output_target_bytes":30000000, "output_hard_bytes":100000000}


def preflight(run: Path) -> None:
    if run.exists():
        raise FileExistsError("IMMUTABLE_RUN_ID_ALREADY_EXISTS")
    market = RawMarket()
    manifest: dict[str, dict] = {}
    def add(path: Path, role: str, expected: str | None = None) -> None:
        sha = digest(path)
        if expected is not None and sha != expected:
            raise ValueError("SOURCE_HASH_HOLD "+str(path))
        manifest[str(path)] = {"sha256":sha,"bytes":path.stat().st_size,"mtime_ns":path.stat().st_mtime_ns,"role":role}
    prompts = [Path("HF20_High_Exposure_LongShort_Micro_and_Multiday_Strategy_Design_v1_2026-11-11.md"), Path("HF20_Track2_High_Exposure_Two_Strategies_Fast_Implementation_and_Diagnostics_Codex_Prompt_2026-11-11.md")]
    for p in prompts:
        add(p,"owner normative design/authorization")
    readiness = load(BASE/"RISK_INPUT_READINESS.json")
    add(BASE/"RISK_INPUT_READINESS.json","original executed risk tensor source seal")
    add(BASE/"SIGN_INDEPENDENT_RISK_INPUTS.npz","original C-A FT16/CLOCK/C3 and frozen causal controls",readiness["cache_sha256"])
    coverage_path = Path("trading/track2/stage35/completion_v2/FULL_SIGNAL_COVERAGE_REPORT.json")
    add(coverage_path,"original annual prediction partitions",readiness["original_source_manifest_sha256"])
    coverage = load(coverage_path)
    risk = RiskInputs()
    checked = 0
    for part in coverage["partitions"]:
        p = Path(part["path"])
        add(p,"genuine original prediction partition",part["sha256"])
        # Original source/cache equality, without any neural model loading.
        d = pd.read_parquet(p,columns=["origin","ticker","magnitude_c3","input_eligible"])
        from ..stage012.model_registry import SYMBOLS
        for origin, ticker, magnitude, eligible in d.itertuples(index=False,name=None):
            if eligible:
                stamp = pd.Timestamp(origin)
                if not isinstance(stamp,pd.Timestamp):
                    raise ValueError("INVALID_ORIGINAL_ORIGIN")
                i = risk.index[int(stamp.timestamp()//60)]
                j = SYMBOLS.index(ticker)
                if not np.isclose(risk.data["magnitude"][i,j], magnitude, rtol=0, atol=1e-14):
                    raise ValueError("ORIGINAL_FORECAST_CACHE_PARITY_HOLD")
                checked += 1
    assert checked == readiness["original_forecasts"] == 131111
    for p in [Path("trading/track2/stage012/original_bundles.json"),Path("trading/track2/stage35/completion_v3/ACTION_PROVENANCE_V3.jsonl"),Path("configs/hf1m_p019_verified_event_facts_v1.json"),Path("trading/track2/rapid_v1/audits/FROZEN_BOUNDARY_BASELINE.json"),Path("trading/track2/stage35/final_backtest_v4/ECONOMIC_GAP_SUPPLEMENT_MANIFEST_V4.json"),Path("trading/track2/stage35/final_backtest_v4/MRK_OGN_SOURCE_AND_ACCOUNTING_MANIFEST_V4.json")]:
        add(p,"original model/action/raw/source contract")
    for r in market.parts.values():
        add(Path(r["path"]),"raw-share observed OHLCV",r["sha256"])
    for r in market.gaps.values():
        add(Path(r["path"]),"existing executed raw missing-minute supplement",r["projected_sha256"])
    add(Path("trading/track2/stage35/final_backtest_v4/sources/ogn_sip.json"),"original OGN regular-way raw observations",market.ogn_source_hash)
    for name in ["matured_source_moves.npy","movement_geometry.parquet"]:
        add(Path("trading/track2/stage35/completion_v2/audits/cache")/name,"report-only genuine realized endpoint diagnostic; not engine input")
    run.mkdir(parents=True)
    cfg = config()
    publish(run/"SEALED_CONFIG.json", {**cfg,"protocol_sha256":hashlib.sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest()})
    publish(run/"SOURCE_MANIFEST.json", {"files":manifest,"forecasts_verified":checked,"timezone":"UTC epochs; America/New_York scheduled slots; XNYS metadata only beyond2024", "known_missing":"certified NBBO/locates/PIT action receipts; causal prefix20th percentile"})


def verify_sources(run: Path) -> dict:
    rows = load(run/"SOURCE_MANIFEST.json")["files"]
    for name, r in rows.items():
        p = Path(name)
        if p.stat().st_mtime_ns != r["mtime_ns"] or digest(p) != r["sha256"]:
            raise ValueError("ORIGINAL_MUTATION_HOLD "+name)
    return {"status":"PASS","files":len(rows),"all_original_hashes_and_mtimes_unchanged":True}
