"""Stage I identities, immutable treatment definitions and source checks."""
from pathlib import Path
import json
import os
from datetime import datetime, timezone
from runs.hf20_final_p2_frozen_five_v1_0.preflight import read, sha, canonical, P1, OUT as P2
from lstm_data.p2_closure import load_deferred_work

OUT = Path(os.environ.get("HF20_PIT_OUTPUT", "runs/hf20_pit_feature_repair_2021_2026_v2_0"))
STORE = OUT / "FEATURE_STORE"
DIAG = Path("runs/hf20_final_five_presentation_and_lstm_diagnostics_v1_1")
POLICIES = read(P1 / "FINAL_FIVE_FREEZE.json")["five"]
CODE = Path(__file__).parent
ARMS = ("R0", "R1", "R2", "R3")


def save(path: Path, value: dict):
    with path.open("x") as f:
        json.dump(value, f, indent=2, allow_nan=False, default=str)
        f.write("\n")


def verify():
    source = read(P2 / "P2_PRE_OUTCOME_LOCK.json")
    bindings = dict(source["verified_hashes"])
    for root in [P1, P2, DIAG]:
        bindings.update({str(root / p): row["sha256"] for p, row in read(root / "HANDOFF_QA.json")["files"].items()})
    for k, expected in zip(("checkpoint", "recipe", "calibration", "phases"), source["bundle"]["sha256"], strict=True):
        bindings[source["bundle"][k]] = expected
    for p, expected in bindings.items():
        if sha(Path(p)) != expected:
            raise ValueError("Source fingerprint mismatch " + p)
    assert sha(P1 / "FINAL_FIVE_FREEZE.json") == sha(P2 / "FINAL_FIVE_FREEZE.snapshot.json")
    assert load_deferred_work(Path("configs/track_a_p2_engineering_handoff_v1.json"))
    return bindings


def lock():
    bindings = verify()
    STORE.mkdir(exist_ok=True, parents=True)
    (OUT / "PRESENTATION_FIGURES").mkdir(exist_ok=True)
    spec = dict(frontier="2026-03-31", start="2021-01-04", warmup="2020", price_basis="raw share, apply split factor forward from effective session only",
        publication="User-authorized immutable archive and original bar-end + 2 minute modeled receipt; provider publication unmeasured. No later source revisions, gap fills or external supplements beyond frozen baseline.",
        R0="Archived P1/P2. Control trace requires numerical parity.",
        R1="Same original fully observed points and strict complete-hour and session rules. No alternate vintage or relaxed physical predicate.",
        R2="R1 plus partial extrema of genuine observed H/L on 390-minute sessions, >=385 valid, max missing run 2, valid first and last, consistent units. Prior intervals only. Only ATR and BN-D04 channel change.",
        R3="R2 then prior raw-equivalent close times .94 EWMA(abs(adjacent close log return)) times pooled earlier median ratio (original ATR/(prior close times EWMA)). First valid return initializes, missing adjacency skips update. At least 20 returns per name and 60 pooled points. Expanding strictly earlier 2021-24 session snapshots, last snapshot at 2024 close frozen for 2025+. Estimated ATR/prior close must lie in earlier calibration sample min/max. Neutral exit M only if either horizon missing; actual six-hour entry gate preserved.",
        mask="Pre-2025 complete ordinary sessions: 1/2/5 missing with anchors and <=2 consecutive; deterministic positions plus most recent earlier observed qualifying pattern per ticker. Compare one-day masked TR/extrema and propagated ATR/channel/rank decisions. Systemic severe error gate: hold R2 if >1% of valid fixture ATR14 errors below -10% or >1% individual native admissions flip on otherwise valid cross-sections. Evaluate before funding.",
        contract="Original signed policies, all q/C/model and stops/capital/cost/fill kernels. 15 independent continuous and 15 independent fresh accounts. No Stage II.",
        frozen_sha256=sha(P1 / "FINAL_FIVE_FREEZE.json"), model=read(P2 / "INPUT_MODEL_SOURCE_AUDIT.json")["model_registry"],
        algorithms={k:sha(CODE / k) for k in ["contract.py","features.py"]},
        policies={p["account_id"]:p["policy_sha256"] for p in POLICIES},
        timestamp=datetime.now(timezone.utc).isoformat())
    save(OUT / "FEATURE_TREATMENTS_LOCK.json", spec)
    save(OUT / "SOURCE_BINDINGS.json", {"files":bindings, "treatment_sha256":sha(OUT/"FEATURE_TREATMENTS_LOCK.json")})


if __name__ == "__main__":
    lock()
