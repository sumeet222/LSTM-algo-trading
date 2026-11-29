"""Amended source lock; all preceding experiments remain read-only."""
from __future__ import annotations
from datetime import datetime, timezone
import csv
import hashlib
import json
import math
from pathlib import Path
import resource
import subprocess
import sys

from ..hybrid_rapid_v02.preflight import DOCUMENTS, IDS, LANES, MICRO, DAILY, PARAMETERS
from ..rapid_v1.paths import digest

ROOT = Path(__file__).resolve().parents[5]
CODE = Path("src/lstm_data/trading/track2/hybrid_screen_v02")
AMENDMENT = Path("HF20_Hybrid_240_Account_Rapid_Screen_Continuation_Amendment_v1.1_2026-11-12.md")
OLD = Path("reports/experiments/hf20_hybrid_40x3x2_v02_20261113T023649Z_g0")
OLD2 = Path("reports/experiments/hf20_hybrid_40x3x2_v02_20261113T003500Z_g0")
CACHE = Path("trading/track2/rapid_v1/cache/49a590a7d44f5900b67cf2faf37584b584a942807cca2fbab262250b80ea1f93")
PRIOR = Path("reports/experiments/hf20_literature_rapid_20261112_766912862099")
R2 = Path("trading/track2/incremental_s2c_screen_v1/runs/is2c-20261112-r2")
HELD = {"M09": "HOLD_TIME", "R08": "HOLD_TIME", "T2-LITE-SIGN+MAG": "HOLD_MODEL", "T3-LITE-FOUR-CLASS": "HOLD_MODEL"}
VALID = tuple(s for s in IDS if s not in HELD)
SECTOR_PATH = Path("configs/hf_twelvedata_hourly_audit_v3.json")


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def peak_rss() -> int:
    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * (1 if sys.platform == "darwin" else 1024)


def clean(value):
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(clean(value), indent=2, default=str, allow_nan=False) + "\n")


def csv_rows(path: Path, rows: list[dict], columns: list[str] | None = None) -> None:
    columns = columns or list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def stamp(path: Path) -> dict:
    return {"sha256": digest(path), "bytes": path.stat().st_size, "mtime_ns": path.stat().st_mtime_ns}


def budget(run: Path) -> int:
    size = sum(p.stat().st_size for p in run.rglob("*") if p.is_file())
    if size > 100000000:
        raise RuntimeError("RESOURCE_HOLD_PERSISTENT_HARD_CAP")
    if peak_rss() >= 2 * 2**30:
        raise RuntimeError("RESOURCE_HOLD_2GiB_PAUSE_EXPANSION")
    return size


def freeze(run: Path) -> dict:
    """Verify source manifests and hash the actual six-plus-amendment contract."""
    from ..rapid_v1.sources import RawMarket
    from ..hybrid_rapid_v02.preflight import signals
    market = RawMarket()
    previous = json.loads((OLD / "FROZEN_RUN_CONTRACT.json").read_text())
    docs = []
    for row in previous["documents"]:
        if row["required_filename"] == DOCUMENTS[5]:
            continue
        p = Path(row["required_filename"])
        if digest(p) != row["sha256"]:
            raise ValueError("ROOT_SOURCE_CHANGED_SINCE_FULL_READ: " + str(p))
        docs.append({"basename": p.name, **stamp(p)})
    if len(docs) != 6 or not AMENDMENT.is_file():
        raise ValueError("SIX_ROOTS_AND_OWNER_AMENDMENT_REQUIRED")
    files = [AMENDMENT, Path("AGENTS.md"), SECTOR_PATH, CACHE / "manifest.json", CACHE / "features.npz",
             Path("trading/track2/final_directional_slate_v1/SIGN_INDEPENDENT_RISK_INPUTS.npz"),
             Path("trading/track2/final_directional_slate_v1/RISK_INPUT_READINESS.json"),
             Path("trading/track2/stage35/completion_v2/FULL_SIGNAL_COVERAGE_REPORT.json"),
             Path("trading/track2/stage012/original_bundles.json"),
             Path("trading/track2/stage012/audits/completion_v1/historical_run_v1/RISK_REFERENCE_MANIFEST.json"),
             Path("trading/track2/rapid_v1/EXPERIMENT_REGISTRY.json"),
             Path("trading/track2/rapid_v1/SOURCE_AND_SUPPORT_DEFAULTS_V1.json"),
             Path("trading/track2/rapid_v1/audits/FROZEN_BOUNDARY_BASELINE.json"),
             Path("configs/hf1m_p019_verified_event_facts_v1.json"),
             Path("trading/track2/stage35/completion_v3/ACTION_PROVENANCE_V3.jsonl"),
             Path("trading/track2/stage35/final_backtest_v4/ECONOMIC_GAP_SUPPLEMENT_MANIFEST_V4.json"),
             Path("trading/track2/stage35/final_backtest_v4/MRK_OGN_SOURCE_AND_ACCOUNTING_MANIFEST_V4.json"),
             Path("trading/track2/stage35/final_backtest_v4/sources/ogn_sip.json"),
             PRIOR / "SMALL_MODEL_CARDS.json", PRIOR / "LOCKED_CONFIG.json", R2 / "RUN_CONTRACT.json", R2 / "QA_AND_GATES.json"]
    files += [Path(r["path"]) for r in market.parts.values()] + [Path(r["path"]) for r in market.gaps.values()]
    coverage = json.loads(files[7].read_text())
    for row in coverage["partitions"]:
        p = Path(row["path"])
        if digest(p) != row["sha256"]:
            raise ValueError("ORIGINAL_FORECAST_IDENTITY_HOLD")
        files.append(p)
    bundles = json.loads(Path("trading/track2/stage012/original_bundles.json").read_text())["bundles"]
    for year, row in bundles.items():
        if year not in ("2021", "2022", "2023", "2024"):
            raise ValueError("UNAUTHORIZED_BUNDLE_YEAR")
        for key, sha in zip(("checkpoint", "recipe", "calibration", "phases"), row["sha256"], strict=True):
            p = Path(row[key])
            if digest(p) != sha:
                raise ValueError("ORIGINAL_BUNDLE_HASH_HOLD")
            files.append(p)
    for folder in ("rapid_v1", "rapid_v2_diagnostics", "rapid_v3_dynamic", "rapid_final_diag", "high_exposure_v1", "incremental_s2c_screen_v1", "final_directional_slate", "hybrid_rapid_v02", "hybrid_screen_v02"):
        files += list(Path("src/lstm_data/trading/track2", folder).glob("*.py"))
    files += list(Path("tests/hybrid_screen_v02").glob("*.py"))
    for old in (OLD, OLD2):
        files += [p for p in old.iterdir() if p.is_file()]
    optional = Path(DOCUMENTS[5])
    if optional.is_file():
        files.append(optional)
    files += [Path(r["basename"]) for r in docs]
    sources = {str(p): stamp(p) for p in sorted(set(files))}
    for row in list(market.parts.values()) + list(market.gaps.values()):
        expected = row.get("projected_sha256", row.get("sha256"))
        if sources[row["path"]]["sha256"] != expected:
            raise ValueError("RAW_SOURCE_MANIFEST_IDENTITY_HOLD")
    for name, previous_source in previous["sources"].items():
        if name in sources and not name.startswith(("src/lstm_data/trading/track2/hybrid_", "tests/hybrid_")) and sources[name] != previous_source:
            raise ValueError("PREVIOUSLY_SEALED_SOURCE_DRIFT: " + name)
    audit = signals(ROOT)
    for row in audit:
        sid = row["algorithm_id"]
        root_source = row["root_source"]
        if not isinstance(sid, str) or not isinstance(root_source, str):
            raise TypeError("SOURCE_AUDIT_STRING_IDENTITIES_REQUIRED")
        row["signal_status"] = HELD.get(sid, "VERIFIED_NATIVE_SOURCE_PENDING_G1_G2")
        row["available_at"] = "exact completed source frontier+2minutes; actual later original issuance prevails"
        row["clock"] = "10:35 using native received slot1" if sid not in HELD else row["clock"]
        row["variant_equivalence"] = "ENTRY_IDENTICAL: native evaluate() in V2 and V3; FINAL cases change funding/exit only" if sid in ("R01", "M04", "R07") else "NOT_APPLICABLE"
        row["root_source_SHA256"] = digest(Path(root_source))
        row["executed_receipts"] = "rapid_v1 registry; V2 retime(evaluate.intents), V3 evaluate; final_directional_slate.POLICIES" if sid.startswith(("M", "R")) and sid not in ("MICRO-CROSS-60",) else "is2c-20261112-r2 code/config" if sid not in HELD else "prior literature run savedcards; no retained origin panel"
    body = {"schema": "HF20_HYBRID_V02_AMENDMENT_11", "locked_UTC": now(), "six_actual_roots": docs,
            "amendment": {"path": str(AMENDMENT), **stamp(AMENDMENT)},
            "waived_historical_seventh": {"basename": DOCUMENTS[5], "status": "ABSENT_WAIVED_AS_GLOBAL_PREREQUISITE", "sha256": None, "reason": "explicit owner-authorized v1.1 scope amendment", "scope": "historical prerequisite, not a statement of current filesystem absence"},
            "optional_seventh_now_discovered": stamp(optional) if optional.is_file() else None,
            "prior_failed_G0": {str(OLD): stamp(OLD / "RESOURCE_AND_INTEGRITY.json"), str(OLD2): stamp(OLD2 / "RESOURCE_AND_INTEGRITY.json")},
            "G0": "PASS_SIX_ROOT_AMENDMENT_AND_VERIFIED_NATIVE_SOURCES", "ids": IDS, "lanes": LANES,
            "parameters": PARAMETERS, "sources": sources, "no_new_financial_outcomes_read": True,
            "decisions_before_PnL": {"pilot": "first20sessions BN-M02 continuous and R07 sparse, all6lanes; no outcome-based substitute",
                "ATR": "prior14eligible full scheduledsessions; missing full-session bars never dropped",
                "first_fill_basis": "modeled external fill price for unique stop entry E; raw basis remains financial price PnL plus once-only costs",
                "R05": "native residual/sign/atomic pair; v02 per-name S2C notional overrides old beta-weight sizing; not called beta-neutral",
                "caps": "check current received marks every minute; deterministic pro-rata compulsory reductions for marked breaches",
                "entry_expiry": "decision+10wall minutes, same receipt-safe standing-order kernel; mandatory exits never expire",
                "forecasts": "exact current nominal hourly origin only; C fallback B, no stale rank reuse",
                "memory": "one scratch float64 raw OOS mmap312552000bytes; shared source pass/warmup; no per-account corpus",
                "metadata": "calendar may extend beyond2024 for endpoint geometry only; no2025prices/labels/protected2026"},
            "git": {"branch": subprocess.check_output(["git", "branch", "--show-current"], text=True).strip(), "HEAD": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(), "status": subprocess.check_output(["git", "status", "--short", "--branch"], text=True)},
            "model": "original C-A FT16/CLOCK/C3, expected endpoint unsigned absolute log-return240XNYSminutes; no model operations"}
    run.mkdir(parents=True, exist_ok=False)
    write_json(run / "FROZEN_RUN_CONTRACT.json", body)
    csv_rows(run / "SIGNAL_SOURCE_AUDIT.csv", audit)
    initial_status(run, "NOT_RUN")
    (run / "G0_AMENDMENT_AND_BRIDGE.md").write_text("""# G0 amendment and bridge

Both original G0HOLD attempts remain immutable, with0financial accounts and0no-trade certifications. The six required roots match their previously fully read hashes. The exact owner v1.1amendment is transcribed at root and hashed. Its historical seventh absent/waived record is retained with null hash; the actual optional replication document has since appeared and is separately hashed/read as supplementary evidence. No absence is falsely claimed for the current filesystem, and no seven-required-file lock is claimed. Native executed code/config/run receipts govern entry identity.

R01-A/R01 and R07-PERSIST/R07 source entry evaluate() are unchanged through V3; H85, channel-failure persistence and maximum ages are funding/exit treatments superseded here. V2 M04-T480 uses the same evaluate(M04) then retimes only the endpoint. No extra families and no old exits imported. Native10:35availability remains independently tested. M09/R08 are late-only HOLD_TIME; T2/T3 original saved per-origin predictions are not retained and remain HOLD_MODEL. Their twelve+ twelve holds do not block the other36candidate IDs. Global G0PASS is not a G1/G2financial pass or a claim that216books are already executed.
""")
    return body


def initial_status(run: Path, default: str, reason: str = "") -> None:
    rows = [{"algorithm_id": sid, "lane": lane, "status": HELD.get(sid, default),
             "primary_reason": HELD.get(sid, reason), "secondary_reasons": "", "period": "2022-2024" if sid.startswith("T") else "2021-2024",
             "net_USD": None, "final_NAV": None} for sid in IDS for lane in LANES]
    csv_rows(run / "LANE_STATUS.csv", rows)


def verify_sources(run: Path) -> dict:
    locked = json.loads((run / "FROZEN_RUN_CONTRACT.json").read_text())
    for name, row in locked["sources"].items():
        if stamp(Path(name)) != row:
            raise ValueError("IMMUTABLE_SOURCE_DRIFT: " + name)
    return {"status": "PASS", "files": len(locked["sources"]), "hash_and_mtime_unchanged": True, "previous_HOLD_receipts_unchanged": True}
