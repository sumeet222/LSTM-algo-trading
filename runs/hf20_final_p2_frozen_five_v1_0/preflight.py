"""Verify and seal the five policies and a chronological F24 transfer before evaluation."""

from pathlib import Path
import csv
import hashlib
import json
import subprocess
from datetime import datetime, timezone

import pandas as pd

from lstm_data.trading.track2.final_directional_slate.common import RISK, CACHE
from lstm_data.p2_closure import load_deferred_work
from runs.hf20_final_p1_v1_2_recovery.common import REF, CTRL

OUT = Path("runs/hf20_final_p2_frozen_five_v1_0")
P1 = Path("runs/hf20_final_p1_v1_2_recovery")
PROMPT = next(Path(".").glob("HF20_Final_Phase_Prompt2_*.md"))
REGISTRY = Path("trading/track2/stage012/original_bundles.json")


def read(path: Path) -> dict:
    return json.loads(path.read_text())


def sha(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def canonical(record: dict) -> str:
    return hashlib.sha256(
        json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


def save(name: str, report: dict) -> None:
    with (OUT / name).open("x") as stream:
        json.dump(report, stream, default=str, indent=2, allow_nan=False)
        stream.write("\n")


def lock() -> None:
    freeze = read(P1 / "FINAL_FIVE_FREEZE.json")
    receipt = read(P1 / "HANDOFF_QA.json")
    files = {str(P1 / p): v["sha256"] for p, v in receipt["files"].items()}
    files.update(read(P1 / "FROZEN_DEPENDENCY_CHECK.json")["deps"])
    for folder in (REF, CTRL):
        files.update(
            {
                str(folder / n): v
                for n, v in read(folder / "HANDOFF_QA.json")["current_artifact_SHA256"].items()
            }
        )
    for path, expected in files.items():
        if sha(Path(path)) != expected:
            raise ValueError("Frozen dependency changed: " + path)
    expected_rows = [
        ("BN-D04", "W1", "C", "S1", False, False, 2.50, 1.80, 0.075),
        ("M05", "F4", "B", "J1", True, True, 2.85, 1.55, 0.075),
        ("MICRO-CROSS-60", "W2", "B", "L2", False, False, 2.85, 1.80, 0.060),
        ("M04", "F4", "B", "BASE", False, False, 2.50, 1.80, 0.060),
        ("BN-D05", "F4", "B", "H1", False, True, 2.50, 1.80, 0.060),
    ]
    fields = (
        "id",
        "cadence",
        "exit_method",
        "arm",
        "long_rel6",
        "short_rel6",
        "long_atr_intercept",
        "short_atr_intercept",
        "long_notional_coefficient",
    )
    for row, expected in zip(freeze["five"], expected_rows, strict=True):
        assert (
            tuple(row[k] for k in fields) == expected and row["short_notional_coefficient"] == 0.06
        )
        assert (
            canonical({k: v for k, v in row.items() if k != "policy_sha256"})
            == row["policy_sha256"]
        )
    bundle = read(REGISTRY)["bundles"]["2024"]
    for field, identity in zip(
        ("checkpoint", "recipe", "calibration", "phases"), bundle["sha256"], strict=True
    ):
        assert sha(Path(bundle[field])) == identity
    maturity_path = Path(bundle["checkpoint"]).with_name("calibration_scores.parquet")
    maturity = pd.read_parquet(maturity_path, columns=["label_maturity_utc"])["label_maturity_utc"]
    assert maturity.max() < pd.Timestamp("2025-01-01", tz="UTC")
    risk = read(RISK)
    assert canonical(risk["payload"]) == risk["sha256"]
    refs = [r for r in risk["payload"]["records"] if r["fold"] == "F24"]
    assert len(refs) == 140 and all(
        r["status"] == "READY" and r["latest_available_at"] < "2025" for r in refs
    )
    assert load_deferred_work(Path("configs/track_a_p2_engineering_handoff_v1.json"))
    spec_files = [
        PROMPT,
        Path("AGENTS.md"),
        *Path(".").glob("HF20_Hybrid_*v0.2*.md"),
        *Path(".").glob("HF20_Final_Phase_Prompt1_*.md"),
        *Path(".").glob("*Partner_Replication_Spec*.md"),
        P1 / "HANDOFF_QA.json",
        REF / "HANDOFF_QA.json",
        CTRL / "HANDOFF_QA.json",
        REGISTRY,
        RISK,
        CACHE / "CACHE_READY.json",
        maturity_path,
    ]
    files.update({str(p): sha(p) for p in spec_files})
    model_sources = [
        "hf1m_ft16_math",
        "hf1m_ft16_fit",
        "hf20_s4_preflight",
        "hf20_s4_witnesses",
        "hf20_stage2_bcd",
        "hf20_s2c_ca",
        "hf20_mag_c3_io",
    ]
    for p in [
        *(Path("src/lstm_data") / (name + ".py") for name in model_sources),
        *Path("src/lstm_data/trading/track2/stage35/completion_v2").glob("*.py"),
    ]:
        files[str(p)] = sha(p)
    inventory = subprocess.check_output(["git", "status", "--porcelain", "--branch"], text=True)
    (OUT / "FINAL_FIVE_FREEZE.snapshot.json").write_bytes(
        (P1 / "FINAL_FIVE_FREEZE.json").read_bytes()
    )
    save(
        "P2_PRE_OUTCOME_LOCK.json",
        dict(
            protocol="HF20-FINAL-P2-FROZEN-FIVE-v1.0",
            sealed_at=datetime.now(timezone.utc),
            git_head=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
            git_branch=inventory.splitlines()[0],
            git_status_sha256=hashlib.sha256(inventory.encode()).hexdigest(),
            staged_additions=sum(line.startswith("A ") for line in inventory.splitlines()),
            freeze=freeze,
            verified_hashes=files,
            model_choice="Chronologically latest eligible original F24 transferred unchanged across both periods",
            bundle=bundle,
            trained_through=read(Path(bundle["recipe"]))["fit_stop_inclusive"],
            latest_calibration_label=maturity.max(),
            prefix_reference_sha256=risk["sha256"],
            reference_records=refs,
            source_rules="Canonical raw observed XNYS minutes for physical execution, P019B original FT16, seven completed-time slots, prior mature M2, original received q, signed ex/pay/claims from verified provider actions; missing fields explicit. G1 receipt before first 2026 market input.",
            as_of="Lesser of last available completed session and 2026-11-19; no reconstructed observations",
            baseline_design="EQUAL, ROLLING_RISK, EWMA_RISK per frozen policy at both starts, only if original controls supported",
            account_design=[
                "2025 continuous through 2026 with actual carry",
                "fresh 2026; independent $100,000 per policy and sizing arm",
            ],
            test_plan=[
                "F24 first archived OOS session, all overlapping keys, input-only and original forecast comparison atol 1e-7 rtol 1e-5",
                "received feature & posting chronology",
                "conservation, short collateral, partial/mandatory fills and split stop",
                "2025 restart equivalence and year chain",
            ],
            metric_schema="Sections 5–6 of hash-bound Prompt 2 in full. Daily close-to-close equity returns incl first day vs assigned capital, sample std annualized 252, zero risk-free, negative semideviation, historical 5% lower-tail mean; exact signed ledger. Structural absence=null.",
            no_retune=True,
            incident=(P1 / "2025_INCIDENT_AND_SCOPE.md").read_text(),
            v12_authority="Owner-supplied v1.2 text and sealed P1 recovery; named standalone v1.2 Markdown unavailable",
            prior_2026_access="No 2026 observations inspected by this execution; independent project-wide access chronology unverified",
        ),
    )
    (OUT / "P2_PRE_OUTCOME_LOCK.sha256").write_text(sha(OUT / "P2_PRE_OUTCOME_LOCK.json") + "\n")


if __name__ == "__main__":
    lock()
