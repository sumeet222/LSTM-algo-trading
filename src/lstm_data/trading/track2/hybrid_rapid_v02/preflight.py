"""Execute G0 without admitting financial work through a missing source gate.

This is a preflight/verification command, not an economic simulator. A missing
mandatory document cannot be repaired with a paraphrase of another experiment.
No market, forecast-array, checkpoint or financial-outcome reader is imported.
"""
from __future__ import annotations

import argparse
import ast
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[5]
CODE = Path("src/lstm_data/trading/track2/hybrid_rapid_v02")
PRIOR = Path("reports/experiments/hf20_literature_rapid_20261112_766912862099")
TWENTY = Path("trading/track2/incremental_s2c_screen_v1/runs/is2c-20261112-r2")
DOCUMENTS = (
    "HF20_Hybrid_40_Signal_Source_Registry_v0.2_2026-11-12.md",
    "HF20_Hybrid_Trading_Methodology_and_Frozen_Parameters_v0.2_2026-11-12.md",
    "HF20_Hybrid_240_Account_Rapid_Screen_Codex_Prompt_v1.0_2026-11-12.md",
    "HF20_Track2_Directional_Strategy_Research_Menu_Micro_and_Retail_2026-11-10.md",
    "HF20_Track2_Twenty_LongShort_Strategy_Design_60pct_Lull_Focused_v3_2026-11-11.md",
    "HF20_Track2_Three_Final_Trading_Strategies_Partner_Replication_Spec_2026-11-11.md",
    "HF20_Absolute_Magnitude_Trading_Literature_Strategy_Audit_2026-11-12.md",
)
NATIVE = tuple(f"M{k:02d}" for k in range(1, 10)) + tuple(f"R{k:02d}" for k in range(1, 10))
MICRO = ("MICRO-CROSS-60",) + tuple(f"BN-M{k:02d}" for k in range(1, 6)) + tuple(f"LULL-M{k:02d}" for k in range(1, 5))
DAILY = ("LONG-HORIZON-CROSS-60",) + tuple(f"BN-D{k:02d}" for k in range(1, 6)) + tuple(f"LULL-D{k:02d}" for k in range(1, 5))
CLASSIFIERS = ("T2-LITE-SIGN+MAG", "T3-LITE-FOUR-CLASS")
IDS = NATIVE + MICRO + DAILY + CLASSIFIERS
LANES = tuple(f"{cadence}-{method}" for cadence in ("F4", "W1", "W2") for method in ("B", "C"))
REQUIRED_DOC_HOLD = "FULL_RUN_HOLD_REQUIRED_DOCUMENT"

# Values are a machine-readable transcription of the authoritative methodology,
# never a claim that a new hybrid financial kernel has been implemented/tested.
PARAMETERS = {
    "methodology": "v0.2", "initial_USD": 100000,
    "period_native": ["2021-01-04", "2024-12-31"],
    "period_classifier": ["2022-01-03", "2024-12-31"],
    "selection_ET": "10:35", "resize_ET": "10:35",
    "check_ET": ["09:35", "10:35", "11:35", "12:35", "13:35", "14:35", "15:35"],
    "F4": "session index 0 modulo4 anchored2021-01-04, halfdays count",
    "W1": "first XNYS session of ISO week; no deferred selection",
    "W2": "first session of even elapsed Monday-week since ISO2021-W01",
    "maximum_holding_age": None, "automatic_flip_or_drop_exit": False,
    "q": "clip(original b/max(original calibrated m_hat,original floor),0.5,1.5)",
    "target": "NAV*min(.10,.06*q); no side renormalization or fixed gross",
    "continuous_Z": {"minimum_peers": 10, "MAD_scale": 1.4826, "long": .50, "short": -.85},
    "event_and_classifier_Z": "NOT_APPLICABLE; retain native signs/action map",
    "ATR": "14 preceding consecutive eligible full sessions; missing cannot expand window",
    "M": "clip(side*(.60*r6/a+.40*r24/(2*a)),-3,3); a=max(ATR/priorclose,.002)",
    "profit_lock": "1-.10*min(1,favorable_gain/.30)",
    "B_long_k": [2.50, .40], "B_short_k": [1.80, .25],
    "long_distance_caps": [.025, .20], "short_distance_caps": [.02, .15],
    "C": "(1+.15*R*tanh(M))*uncapped_B; minimum10 current legal rho=m_hat/b peers; midrank; else lawful B",
    "stop_episode": "first physical fill to physically flat; monotone; preserve on resize/actions",
    "stop_trigger": "latest received close at lawful check; never backdated intrahour touch",
    "pending_exit": "persistent prospective retry; not canceled by entry expiry",
    "costs": {"commission_per_share": .005, "cumulative_order_minimum": 1,
              "spread_per_side": .0005, "impact_per_side": .0005, "borrow_ACT365": .02},
    "cost_screen": {"new_ticket_minimum_USD": 2000, "roundtrip_strict_max": .0035,
                    "short_screen_days_only": 5},
    "resize_strict_bands": [.20, 1000],
    "increase_stop_distance": "max(.50*ATR,2*roundtrip_cost_ratio*reference_price)",
    "caps": {"gross": 1., "long": .85, "short": .40, "name": .10, "sector": .30,
             "tickers": 14, "long_names": 10, "short_names": 6, "short_collateral": 1.5},
    "EOD_drawdown_breaker": .25, "following_complete_session_entry_pause": 5,
    "receipt_assumption_minutes": 2, "entry_expiry_minutes": 10, "participation_previous_volume": .01,
    "pair": "atomic admission; actual failed leg => prospective companion exit",
    "terminal": "mark real inventory/claims, no invented2025 liquidations",
    "new_model_fits": 0, "neural_forward_passes": 0,
    "disk_target_bytes": 30000000, "disk_hard_bytes": 100000000, "scratch_hard_bytes": 350000000,
    "RSS_preferred_GiB": 1.25, "RSS_stop_launch_GiB": 2,
    "bin_net": "HOLD inherited; no per-bin net claims", "Stage6": "NOT_AUTHORIZED",
}


def digest(path: Path) -> str:
    """Hash only an explicitly selected, permitted source file."""
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def stamp(path: Path) -> dict[str, str | int]:
    stat = path.stat()
    return {"sha256": digest(path), "bytes": stat.st_size, "mtime_ns": stat.st_mtime_ns}


def publish(path: Path, value: object) -> None:
    """Exclusive creation; a previous attempt is never overwritten."""
    with path.open("x") as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + "\n")


def write_csv(path: Path, rows: list[dict[str, object]], columns: list[str]) -> None:
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def locate_documents(root: Path) -> tuple[list[dict[str, object]], dict[str, object]]:
    """Exact-case basename search reads names only; no protected dataset is opened."""
    # macOS can resolve a differently cased pathname. Match directory-entry
    # spelling before checking the required file, so portability is explicit.
    root_names = {p.name for p in root.iterdir()}
    present = {name for name in DOCUMENTS if name in root_names and (root / name).is_file()}
    missing = [name for name in DOCUMENTS if name not in present]
    command = ["rg", "--files", "--hidden", "--no-ignore", "-g", "!.git/**", "-g", "!.venv/**"]
    for name in missing:
        command.extend(["-g", name])
    matches: list[str] = []
    code = 0
    if missing:
        result = subprocess.run(command, cwd=root, capture_output=True, text=True, check=False)
        code = result.returncode
        if code not in (0, 1):
            raise RuntimeError("DOCUMENT_SEARCH_FAILED: " + result.stderr)
        matches = result.stdout.splitlines()
    rows: list[dict[str, object]] = []
    for name in DOCUMENTS:
        found = [name] if name in present else [p for p in matches if Path(p).name == name]
        if len(found) == 1:
            p = root / found[0]
            rows.append({"required_filename": name, "path": found[0], "status": "PRESENT", **stamp(p)})
        else:
            rows.append({"required_filename": name, "path": None, "status": "MISSING" if not found else "AMBIGUOUS_COPIES",
                         "sha256": None, "bytes": None, "mtime_ns": None})
    return rows, {"argv": command if missing else [], "returncode": code, "matches": matches,
                  "operation": "filename inventory only, not market/schema/statistics access"}


def require_documents(rows: list[dict[str, object]]) -> None:
    bad = [str(r["required_filename"]) for r in rows if r["status"] != "PRESENT"]
    if bad:
        raise RuntimeError(REQUIRED_DOC_HOLD + ": " + ", ".join(bad))


def signals(root: Path) -> list[dict[str, object]]:
    """Locate native score definitions; do not certify unexecuted adapters."""
    registry = root / "src/lstm_data/trading/track2/rapid_v1/registry.py"
    tree = ast.parse(registry.read_text())
    formula: dict[str, str] = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "FORMULAS" for t in node.targets):
            formula = ast.literal_eval(node.value)
    out: list[dict[str, object]] = []
    for ident in IDS:
        status = "SOURCE_CODE_LOCATED_ADAPTER_NOT_CERTIFIED"
        if ident in NATIVE:
            source = "src/lstm_data/trading/track2/rapid_v1/strategies.py"
            mechanism = formula[ident]
            function = "evaluate; source-native event signs/thresholds, no universal MAD"
            years = "2021-2024"
            clock = "native slot1=10:30 information; hybrid10:35 receipt audit pending"
            if ident in ("M09", "R08"):
                status = "HOLD_TIME"
                clock = "native late-day only; no authenticated10:35 entry variant"
            elif ident in ("R01", "M04", "R07"):
                status = "HOLD_REQUIRED_VARIANT_IDENTITY_DOCUMENT"
        elif ident in CLASSIFIERS:
            source = "src/lstm_data/trading/track2/literature_rapid_v1/models.py"
            mechanism = "signed2p-1" if ident == CLASSIFIERS[0] else "Pstrong+-Pstrong-+.25*(Pweak+-Pweak-)"
            function = "Fit.score; cards exist, original per-origin predictions were RAM-only"
            status = "HOLD_MODEL_SAVED_PREDICTIONS_NOT_RETAINED"
            clock = "original10:35 clock; no prediction reconstruction or refit authorized"
            years = "2022-2024 ONLY"
        else:
            source = "src/lstm_data/trading/track2/incremental_s2c_screen_v1/signals.py"
            mechanism = "executed " + (f"micro_scores output[{MICRO.index(ident)}]" if ident in MICRO else f"daily_scores output[{DAILY.index(ident)}]")
            function = "micro_scores" if ident in MICRO else "daily_scores; old weekly cached scores cannot substitute daily selection scores"
            clock = "10:35 using original matured frontiers; new cadence adapter not certified"
            years = "2021-2024"
        out.append({"algorithm_id": ident, "family": "M/R" if ident in NATIVE else "classifier" if ident in CLASSIFIERS else "v3 continuous",
                    "source_code": source, "source_code_sha256": digest(root / source), "native_formula_or_kernel": mechanism,
                    "function": function, "signal_status": status, "clock": clock, "years": years,
                    "source_available_at": "NOT_REMEASURED_G0_HOLD", "eligible_name_counts": "NOT_MEASURED_G0_HOLD",
                    "trained_model": str(PRIOR / "SMALL_MODEL_CARDS.json") if ident in CLASSIFIERS else "NOT_REQUIRED_FOR_DIRECTION",
                    "historical_variant": {"R01": "R01-A H85", "M04": "M04-T480", "R07": "R07-PERSIST H85"}.get(ident, ""),
                    "variant_equivalence": "NOT_CERTIFIED_MISSING_REQUIRED_SPEC" if ident in ("R01", "M04", "R07") else "NOT_APPLICABLE",
                    "root_source": DOCUMENTS[3] if ident in NATIVE else DOCUMENTS[6] if ident in CLASSIFIERS else DOCUMENTS[4]})
    return out


def lane_rows(audit: list[dict[str, object]], hold: str) -> list[dict[str, object]]:
    return [{"algorithm_id": r["algorithm_id"], "lane": lane, "years": r["years"], "status": hold,
             "individual_source_status": r["signal_status"], "economic_run": "NOT_RUN",
             "net_USD": None, "final_NAV_USD": None, "orders": None, "reason": "G0 requires all seven original documents before dependent execution"}
            for r in audit for lane in LANES]


def source_paths(root: Path) -> list[Path]:
    """Explicit metadata/code allowlist; no equity data or protected-source glob."""
    paths = [root / "AGENTS.md", root / "configs/track_a_p2_engineering_handoff_v1.json",
             root / "docs/track_a/P2_DEFERRED_WORK_REGISTER_v1.md",
             root / PRIOR / "LOCKED_CONFIG.json", root / PRIOR / "SMALL_MODEL_CARDS.json",
             root / PRIOR / "QA_AND_RESOURCE.json", root / TWENTY / "RUN_CONTRACT.json",
             root / TWENTY / "QA_AND_GATES.json", root / TWENTY / "SOURCE_MANIFEST.json",
             root / "trading/track2/rapid_v1/EXPERIMENT_REGISTRY.json",
             root / "trading/track2/stage012/original_bundles.json"]
    for folder in ("rapid_v1", "rapid_v2_diagnostics", "rapid_v3_dynamic", "final_directional_slate",
                   "incremental_s2c_screen_v1", "stage_b_60pct_source_repair_v1", "high_exposure_v1", "literature_rapid_v1", "hybrid_rapid_v02"):
        paths.extend((root / "src/lstm_data/trading/track2" / folder).glob("*.py"))
    paths.extend((root / "tests/hybrid_rapid_v02").glob("*.py"))
    return sorted(set(p for p in paths if p.is_file()))


def preflight(root: Path, run: Path) -> int:
    """Publish a truthful G0 receipt, and return2 when dependent work is blocked."""
    started = time.perf_counter()
    docs, search = locate_documents(root)
    missing = [r["required_filename"] for r in docs if r["status"] != "PRESENT"]
    if not missing:
        raise RuntimeError("PREFLIGHT_ONLY_NO_FINANCIAL_RUNNER: this version was created for a failed G0; do not auto-launch a future screen")
    audit = signals(root)
    sources = {str(p.relative_to(root)): stamp(p) for p in source_paths(root)}
    for row in docs:
        if row["status"] == "PRESENT":
            name = str(row["path"])
            sources[name] = stamp(root / name)
    run.mkdir(parents=True, exist_ok=False)
    git = {"branch": subprocess.check_output(["git", "branch", "--show-current"], cwd=root, text=True).strip(),
           "HEAD": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip(),
           "status": subprocess.check_output(["git", "status", "--short", "--branch"], cwd=root, text=True),
           "ahead_behind": subprocess.check_output(["git", "rev-list", "--left-right", "--count", "HEAD...@{upstream}"], cwd=root, text=True).strip()}
    lock = {"schema": "HF20_HYBRID_V02_G0_HOLD_1", "created_UTC": datetime.now(timezone.utc).isoformat(),
            "parameters": PARAMETERS, "documents": docs, "missing_required_documents": missing,
            "document_search": search, "git": git, "sources": sources,
            "ids": IDS, "lanes": LANES, "new_financial_outcomes_read": False,
            "contract_status": "INCOMPLETE_SOURCE_CONTRACT_NOT_AN_EXECUTION_AUTHORIZATION",
            "source_model": "Original S2-C C-A FT16/CLOCK/C3 F21-F24, unsigned240scheduled-XNYS-minute endpoint magnitude; original b/floor",
            "old_code_and_manifest_bindings": "hash verification of metadata/code only; raw/checkpoint/forecast-byte validation not reached",
            "environment": {"python": sys.version}, "initial_free_disk_bytes": shutil.disk_usage(root).free}
    publish(run / "FROZEN_RUN_CONTRACT.json", lock)
    write_csv(run / "SIGNAL_SOURCE_AUDIT.csv", audit, list(audit[0]))
    rows = lane_rows(audit, REQUIRED_DOC_HOLD)
    write_csv(run / "LANE_STATUS.csv", rows, list(rows[0]))
    write_csv(run / "ALL_ACCOUNT_SCORES.csv", rows, list(rows[0]))
    for filename, columns in {
        "PAIRED_B_C.csv": ["algorithm_id", "cadence", "period", "B_net_USD", "C_net_USD", "status"],
        "ANNUAL_RESULTS.csv": ["algorithm_id", "lane", "year", "net_USD", "status"],
        "EXPOSURE_COST_DIAGNOSTICS.csv": ["algorithm_id", "lane", "gross", "cost_USD", "status"],
        "C_MECHANISM.csv": ["algorithm_id", "lane", "legal_rank", "fallbacks", "changed_exits", "status"],
        "END_2024_OPEN_BOOKS.csv": ["algorithm_id", "lane", "ticker", "shares", "claim_USD", "status"],
    }.items():
        write_csv(run / filename, [], columns)
    message = "\n".join("- `" + str(n) + "`" for n in missing)
    (run / "SCREEN_SUMMARY.md").write_text(f"""# HF20 hybrid v0.2 — FULL_RUN_HOLD at G0

The required source contract is incomplete. Missing after exact root check and repository-wide exact-basename search:

{message}

Execution prompt §0 calls the seven documents required and requires reading every one before editing/execution. G0 requires every root source before new financial outcomes. Methodology §0 says verified source conflicts fail closed. Executed native code was located, but is not an unchanged copy of the missing required replication specification. No substitute was manufactured.

40 distinct IDs × six lanes =240 intended statuses. **0 economic accounts executed,0 valid-no-trade accounts certified,0 comparable B/C pairs. All240 lanes HOLD_REQUIRED_DOCUMENT.** M09/R08 additionally have12 native HOLD_TIME lanes. T2/T3 additionally have12 HOLD_MODEL lanes: coefficient cards are retained, but no original per-origin prediction/probability panel is among the12 prior saved files; prior source writes them only to RAM. No refit or reconstruction was attempted. R01/M04/R07 entry equivalence remains uncertified without the required spec. Secondary reasons overlap the240 system holds; do not sum them.

G0 source identity: HOLD. Independent roster, exclusivity and fail-closed unit tests are recorded separately; G1 financial/stop/state implementation, G2 actual-source pilot, G3 full economic screen and G4 financial ranking are **NOT_REACHED**, not PASS. Header-only financial tables and empty numeric account fields denote not run, never zero returns. DAILY_NAV and event traces are intentionally absent because no trading session/physical execution exists. **Top five positive net results: NOT_EVALUATED; no profit or negative-performance claim is possible.** No preparation/full-run throughput estimate was manufactured.

The lock binds the six present required documents, exact located code and previous manifests/cards, and the explicit missing seventh slot. This is an incomplete provenance lock, not a falsely complete seven-hash execution contract. Frozen model/raw/account validation remains unexecuted beyond read metadata/code hashes. No market/label array, checkpoint,2025price or protected2026 content/schema/hash was opened; no model fit/forward pass, orders, price copies or old account reruns.

Remedy: restore the genuine unchanged required replication specification (or explicitly amend the required-document rule), then complete source/alias/prediction readiness audit and implement/test the full v0.2 accounting/stop kernel before G2/G3. Existing code does not constitute that new kernel. The command intentionally cannot turn file presence alone into economic authorization. Preserve this failed receipt and use a new run namespace. Missing T2/T3 saved predictions require original lawful saved outputs or separately specified authority; cards alone are not represented as saved predictions.

No profitability, independent OOS, real locates/NBBO, Stage6 or2026 confirmation claim. The authorized sample remains repeatedly inspected2021–24, fixed20survivors, retrospective action vintage and hypothetical costs/receipt assumptions.
""")
    (run / "SOURCE_AND_RUNTIME_PLAN.md").write_text("""# Source and runtime receipt

Only explicit root documents, old code, prior manifests and classifier cards were read/hashed. Original source paths/identities are pointers, not newly validated financial inputs. No outcome table, raw-minute corpus, forecast array or checkpoint was loaded. Original source datasets cloned:0. New economic books:0. No annual reset/period truncation/model/source substitution occurred because no economic stage was admitted.

Planned reuse (not executed): original rapid raw-share/action kernel; correctedr2native signal functions; StageBfinite40 control lineage; original C-AFT16/CLOCK/C3 b/floor/forecast identities. Twenty-family old weekly score cache cannot replace freshly causal daily score availability for new F4cadence. BothB/Cmust receive independent real cash/shares/stop/order states if G0–G2eventually pass. No per-book price copy or old240mexit/60%-budget reuse is allowed.

The preflight writes a new exclusive directory and only new namespace code/tests/session report. It never writes existing source/artifact paths. Resource JSON reports measured G0time/RSS/bytes, not simulated full-screen performance. No scratchprice store or graphical artifact is created. Full-run resource estimates are NOT_MEASURED_G0_HOLD.
""")
    (run / "GATES_AND_TEST_MATRIX.md").write_text("""# Gate receipt

| Gate | Status | Evidence |
|---|---|---|
|G0|FULL_RUN_HOLD_REQUIRED_DOCUMENT|Missing required partner replication spec; exact search receipt and six present hashes in contract|
|G1|NOT_REACHED|No new hybrid financial/stop kernel certified; independent preflight tests are not financial QA|
|G2|NOT_REACHED|No2strategy×6lane actual-source pilot, overnight/action fixtures or throughput extrapolation|
|G3|NOT_RUN_DEPENDENCY_HOLD|0/240accounts,0source sessions, no B/C pairs|
|G4|STATUS_REPORT_ONLY|All240holds retained; no financial leaderboard or manufactured NAV|

Standalone command `.venv/bin/python -m lstm_data.trading.track2.hybrid_rapid_v02.preflight preflight --run NEW_PATH` returns2 for the expected source gate. `verify --run PATH` returns0 only for integrity of this HOLD receipt, never a passed economic gate. Focused tests: `.venv/bin/python -m pytest tests/hybrid_rapid_v02 -q`. Test/static receipts are recorded in RESOURCE_AND_INTEGRITY and the mandatory session report after execution. No prior frozen experiment or scientific gate status is upgraded.
""")
    unchanged = all(stamp(root / name) == value for name, value in sources.items())
    if not unchanged:
        raise AssertionError("ORIGINAL_METADATA_OR_CODE_MUTATED")
    info = {"status": REQUIRED_DOC_HOLD, "G0": "HOLD", "G1_G2_G3": "NOT_REACHED", "G4": "STATUS_REPORT_ONLY",
            "source_hashes_mtimes_unchanged": unchanged, "exact_read_metadata_code_files": len(sources),
            "intended_algorithms": 40, "intended_lanes": 240, "executed_accounts": 0, "valid_no_trade_accounts": 0,
            "comparable_pairs": 0, "new_fits": 0, "forward_passes": 0, "cloned_source_datasets": 0,
            "protected_market_data_read": False, "raw_market_data_read": False,
            "G0_wall_seconds": time.perf_counter() - started,
            "peak_RSS_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024),
            "scratch_price_bytes": 0, "full_run_seconds": None, "full_run_peak_RSS": None,
            "missing_documents": missing, "contract_SHA256": digest(run / "FROZEN_RUN_CONTRACT.json"),
            "financial_reconciliation": "NOT_APPLICABLE_NO_ACCOUNT_EXECUTED",
            "git_diff": subprocess.check_output(["git", "diff", "--stat"], cwd=root, text=True)}
    publish(run / "RESOURCE_AND_INTEGRITY.json", info)
    print(json.dumps(info, indent=2))
    return 2


def verify(root: Path, run: Path) -> int:
    lock = json.loads((run / "FROZEN_RUN_CONTRACT.json").read_text())
    for name, value in lock["sources"].items():
        if stamp(root / name) != value:
            raise AssertionError("SOURCE_MUTATION: " + name)
    with (run / "LANE_STATUS.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 240 or {(r["algorithm_id"], r["lane"]) for r in rows} != {(i, l) for i in IDS for l in LANES}:
        raise AssertionError("INCOMPLETE_240_LANE_ROSTER")
    if any(r["status"] != REQUIRED_DOC_HOLD or r["net_USD"] or r["final_NAV_USD"] or r["orders"] for r in rows):
        raise AssertionError("HOLD_MISREPRESENTED_AS_FINANCIAL_RESULT")
    print(json.dumps({"receipt_integrity": "PASS", "economic_status": REQUIRED_DOC_HOLD,
                      "intended_lanes": len(rows), "executed_accounts": 0,
                      "output_bytes": sum(p.stat().st_size for p in run.iterdir() if p.is_file())}))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("preflight", "verify"))
    parser.add_argument("--run", type=Path, required=True, help="new exclusive run directory, relative to project root")
    args = parser.parse_args()
    run = (ROOT / args.run).resolve()
    if not run.is_relative_to(ROOT / "reports/experiments"):
        raise ValueError("OUTPUT_MUST_BE_NEW_REPORTS_EXPERIMENTS_CHILD")
    return preflight(ROOT, run) if args.command == "preflight" else verify(ROOT, run)


if __name__ == "__main__":
    raise SystemExit(main())
