"""G0 lock → G1 fixtures → G2 measured real pilot → all feasible G3/G4."""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import pickle
import subprocess
import sys
import tempfile
import time
import traceback
import pandas as pd

from .common import ROOT, VALID, LANES, CODE, freeze, write_json, csv_rows, peak_rss, verify_sources, initial_status, budget, clean
from .data import Data
from .engine import Engine, Lane
from .fixtures import verify as source_fixtures
from .report import finish, financial_verify


def gate_report(run: Path, qa: dict) -> None:
    rows = ["# Actual gates and tests", "", "|Gate|Actual status|", "|---|---|"]
    rows += [f"|{name}|{qa.get(name, 'NOT_REACHED')}|" for name in ("G0", "G1", "G2", "G3", "G4")]
    rows += ["", "The missing seventh root is waived only as a universal prerequisite. Native time/model holds remain distinct. Unit tests and pilots do not themselves certify a full-period account. Prior failed G0receipts remain unchanged.", "",
             "Commands: `env PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m lstm_data.trading.track2.hybrid_screen_v02.cli all --run-id NEW_UNIQUE_ID`; `...cli verify --run-id EXISTING_ID`. G1 runs `...python -m pytest tests/hybrid_screen_v02 tests/track2_high_exposure_v1 tests/stage_b_60pct_source_repair_v1 tests/incremental_s2c_screen_v1 -q`. G2 first20XNYSsessions, continuousBN-M02+sparseR07, six lanes each; resumed and uninterrupted paths checked. Actual source fixture details and stdout/failures are in RESOURCE_AND_INTEGRITY.json.", "",
             "Financialidentity tolerance1e-7USD, exact Decimal cash/position/claim/price/action/cost bridges; no execution/NBBO/locate/independentStage6certification. BIN_NET_HOLD, no per-bin net claim. Full-period numerical fields are published only after G3saved accounting validation. Protected2026and2025price/label access prohibited."]
    if "blocker" in qa:
        rows += ["", "## Exact blocker", "", str(qa["blocker"])]
    (run / "GATES_AND_TEST_MATRIX.md").write_text("\n".join(rows)+"\n")


def save_ending(run: Path, e: Engine) -> None:
    fields = ("lanes", "books", "Q", "marks", "mark_at", "episodes", "lots", "origin", "counts", "year_counts", "order_sums",
              "stock_year", "episode_exits", "durations", "samples", "sectors", "max_residual", "pending_borrow", "last_time")
    state = {k: dict(getattr(e, k)) if isinstance(getattr(e, k), (Counter, defaultdict)) else getattr(e, k) for k in fields}
    with gzip.open(run / "ENDING_AGGREGATE_STATE.pkl.gz", "xb", compresslevel=6) as stream:
        pickle.dump(state, stream, protocol=5)


def seal(run: Path, qa: dict, started: float) -> None:
    qa["source_integrity"] = verify_sources(run)
    qa["total_pipeline_wall_seconds"] = time.perf_counter()-started
    qa["peak_RSS_bytes"] = peak_rss()
    qa["new_source_datasets_cloned"] = 0
    qa["neural_fits"] = qa["classifier_fits"] = qa["forward_passes"] = 0
    qa["original_2025_price_or_protected2026_access"] = False
    qa["artifact_SHA256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in run.iterdir() if p.is_file() and p.name != "RESOURCE_AND_INTEGRITY.json"}
    qa["code_at_end_SHA256"] = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in CODE.glob("*.py")}
    for _ in range(6):
        write_json(run / "RESOURCE_AND_INTEGRITY.json", qa)
        n = budget(run)
        if qa.get("new_output_bytes") == n:
            break
        qa["new_output_bytes"] = n


def execute(run: Path) -> int:
    started = time.perf_counter()
    freeze(run)
    qa: dict = {"G0": "PASS_AMENDED_SIX_ROOT_SOURCE_CONTRACT", "G1": "NOT_REACHED", "G2": "NOT_REACHED", "G3": "NOT_REACHED", "G4": "NOT_REACHED"}
    gate_report(run, qa)
    (run / "SOURCE_AND_RUNTIME_PLAN.md").write_text("""# Shared source and runtime plan (locked before pilot returns)

Original raw-share canonical2020–24months and accepted oldr4gaps, oldactiontape/OGNquotes, original input-only C-AFT16/CLOCK/C3magnitude/b/floor and originalnativefeatures cache are read-only. No new market/model data or post2024equity read. Original classicfinite40derivative remains unchanged and is not a new prerequisite for neural-onlyhybrid sizing. Exact source manifests and code/config hashes in FROZEN_RUN_CONTRACT.

One raw/month decoding pass builds causalATR/daily/hourly/native10:35sources and an exactfloat64 sharedOOSscratch mmap312552000bytes, below350MBscratchcap. Warmup2020notcopied to scratch. Scratch is per-run, removed only after its own measured cleanup. No per-account price/feature/model copies. All independent books share this stream with separate cash, lots, stop episodes, order states and claims. Dailyrows compressed monthly, not minute×account journals. All source-validIDs×3cadences×B/Crun, no PnLshortlist. Pilotfirst20sessions BN-M02/R07all6each; targetedsplit/dividend/OGN/partial-source fixtures. Benchmark measured before G3; projections labeled estimates. Frozen per-name q6%, no fixed60%30/30 budget/oldhold/close policy imported.

RSSpreferred1.25GiB, pauseexpansion2GiB; finaltarget30MB/hard100MB, scratchhard350MB. Report all monitored sizes/runtimes, not a claim of a guaranteed speed. No web/services, classifier/LSTMfit/inference, vendorfeeds, plots or dashboard. Continuous2021–24calendar, terminalpositionsmarkednotfake2025liquidated. Currentper-originT2/T3predictions absent→HOLD_MODEL; M09/R08late-only→HOLD_TIME. Optional replicationdocnewlypresent is supplementary; six-rootamendmentand oldabsence receiptsremain distinct.
""")
    scratch_path: Path | None = None
    try:
        command = [sys.executable, "-m", "pytest", "tests/hybrid_screen_v02", "tests/track2_high_exposure_v1", "tests/stage_b_60pct_source_repair_v1", "tests/incremental_s2c_screen_v1", "-q"]
        test_start = time.perf_counter()
        tested = subprocess.run(command, text=True, capture_output=True, check=False)
        qa["unit_tests"] = {"command": command, "returncode": tested.returncode, "stdout": tested.stdout, "stderr": tested.stderr, "seconds": time.perf_counter()-test_start}
        if tested.returncode:
            raise AssertionError("G1_UNIT_TEST_HOLD")
        qa["G1"] = "PASS_SYNTHETIC_AND_INHERITED_INVARIANTS"
        gate_report(run, qa)
        with tempfile.TemporaryDirectory(prefix="hf20-hybrid-v02-") as scratch:
            scratch_path = Path(scratch)
            data = Data(scratch_path)
            qa["preparation"] = data.prepare()
            qa["scratch_peak_bytes"] = sum(p.stat().st_size for p in scratch_path.iterdir() if p.is_file())
            if qa["scratch_peak_bytes"] > 350000000:
                raise RuntimeError("G2_RESOURCE_HOLD_SCRATCH")
            qa["G2"] = "RUNNING_SOURCE_FIXTURES"
            qa["source_fixtures"] = source_fixtures(data)
            pilot_lanes = [Lane(s, c, m) for s in ("BN-M02", "R07") for c in ("F4", "W1", "W2") for m in ("B", "C")]
            qa["G2"] = "RUNNING_REAL_PILOT"
            pilot = Engine(data, pilot_lanes)
            qa["pilot_resumed"] = pilot.run_days(list(range(20)), restart_check=True)
            uninterrupted = Engine(data, pilot_lanes)
            qa["pilot_uninterrupted"] = uninterrupted.run_days(list(range(20)))
            assert pilot.days == uninterrupted.days, "RESUMED_VS_UNINTERRUPTED_DAILY_BRIDGE_HOLD"
            assert qa["pilot_resumed"]["order_digest"] == qa["pilot_uninterrupted"]["order_digest"], "RESTART_ORDER_IDENTITY_HOLD"
            qa["pilot_rows"] = len(pilot.days)
            qa["pilot_reconciliation_residual"] = str(pilot.max_residual)
            qa["resume_vs_uninterrupted"] = "EXACT_DAILY_AND_ORDER_DIGEST_PARITY"
            qa["full_run_seconds_linear_pilot_ESTIMATE"] = qa["pilot_uninterrupted"]["seconds"]*(len(VALID)*6/12)*(1005/20)
            qa["pilot_native_opportunity_counts"] = [{"algorithm_id": s, "first20native_candidate_names": sum(data.counts[k][s][1] for k in range(20))} for s in ("BN-M02", "R07")]
            qa["G2"] = "PASS_REAL12LANE20SESSION_PILOT_AND_SOURCE_FIXTURES"
            gate_report(run, qa)
            write_json(run / "RESOURCE_AND_INTEGRITY.json", qa)
            print("G2_PASS", json.dumps({"pilot": qa["pilot_uninterrupted"], "full_seconds_ESTIMATE": qa["full_run_seconds_linear_pilot_ESTIMATE"], "source_candidates": len(VALID), "RSS": peak_rss()}), flush=True)
            del pilot, uninterrupted
            if peak_rss() >= 2*2**30:
                raise RuntimeError("G3_RESOURCE_HOLD_RSS")
            all_lanes = [Lane(s, c, m) for s in VALID for c in ("F4", "W1", "W2") for m in ("B", "C")]
            full = Engine(data, all_lanes, run / "DAILY_NAV.parquet")
            qa["G3"] = "RUNNING_FULL_ECONOMIC_BOOKS"
            qa["G3_run"] = full.run_days(list(range(1005)))
            qa["G3"] = "COMPLETE_PENDING_INDEPENDENT_SAVED_BRIDGE"
            save_ending(run, full)
            qa["ending_state_SHA256"] = hashlib.sha256((run / "ENDING_AGGREGATE_STATE.pkl.gz").read_bytes()).hexdigest()
            # Numerical memory mapping is closed after full execution; all financial
            # report inputs are the compact ledger and retained ending aggregates.
            qa["G4_result"] = finish(run, full, qa)
            qa["G3"] = "PASS_COMPLETE_RECONCILED"
            qa["G4"] = "COMPLETE_EXPLORATORY"
            del full, data
        qa["scratch_removed"] = not scratch_path.exists()
        gate_report(run, qa)
        seal(run, qa, started)
        print("COMPLETE", json.dumps(clean(qa["G4_result"]), default=str), flush=True)
        return 0
    except Exception as error:
        for stage in ("G2", "G3"):
            if str(qa[stage]).startswith("RUNNING"):
                qa[stage] = "FAIL_"+str(qa[stage])
        qa["blocker"] = {"type": type(error).__name__, "message": str(error), "traceback": traceback.format_exc()}
        qa["status"] = "FULL_RUN_HOLD_SYSTEMIC_GATE"
        qa["scratch_removed"] = scratch_path is None or not scratch_path.exists()
        if qa["G4"] != "COMPLETE_EXPLORATORY":
            initial_status(run, "HOLD_FINANCE", str(error))
        gate_report(run, qa)
        (run / "SCREEN_SUMMARY.md").write_text("# FULL_RUN_HOLD — amended G0 passed, dependent technical gate failed\n\n"+json.dumps(qa["blocker"], indent=2)+"\n\nNo held lane has a fabricated zero return. G0waiver is not a waiver of this systemic gate. See RESOURCE_AND_INTEGRITY for actual stages/partial economic execution, if any. Prior G0receipts and all original sources remain unchanged.\n")
        seal(run, qa, started)
        print(json.dumps(qa["blocker"], indent=2), flush=True)
        return 2


def verify(run: Path) -> int:
    integrity = verify_sources(run)
    qa = json.loads((run / "RESOURCE_AND_INTEGRITY.json").read_text())
    if qa.get("G3") == "PASS_COMPLETE_RECONCILED":
        finance = financial_verify(pd.read_parquet(run / "DAILY_NAV.parquet"))
    else:
        finance = {"status": "NOT_CERTIFIED", "G3": qa.get("G3")}
    rows = pd.read_csv(run / "LANE_STATUS.csv")
    assert len(rows) == 240 and not rows.duplicated(["algorithm_id", "lane"]).any()
    print(json.dumps({"source": integrity, "finance": finance, "lanes": len(rows), "statuses": rows.status.value_counts().to_dict(), "bytes": budget(run)}, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("all", "verify"))
    parser.add_argument("--run-id", default="hf20_hybrid_40x3x2_v02_g0amend_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
    args = parser.parse_args()
    if Path(args.run_id).name != args.run_id:
        raise ValueError("RUN_ID_MUST_BE_SIMPLE_NEW_CHILD_NAME")
    run = ROOT / "reports/experiments" / args.run_id
    return execute(run) if args.command == "all" else verify(run)


if __name__ == "__main__":
    raise SystemExit(main())
