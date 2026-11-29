"""Shared frozen identifiers and local-only publication helpers."""

from pathlib import Path
import hashlib
import json
import resource
import time
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parents[1]
T, DATA, FIG = OUT / "tables", OUT / "data", OUT / "figures"
P1 = Path("runs/hf20_final_p1_v1_2_recovery")
P2 = Path("runs/hf20_final_p2_frozen_five_v1_0")
REF = Path("reports/experiments/hf20_hybrid_40x3x2_v02_g0amend_20261113_r3")
CTRL = Path("reports/experiments/hf20_hybrid_36x6_3classical_weight_controls_20261113_r4")
FOLDS = Path("reports/experiments/hf20_s9_mag_stage2_s2c_ca_2026-10-28")


def read(p):
    return json.loads(Path(p).read_text())


def dump(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=2, default=str) + "\n")


def sha(p):
    with Path(p).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


FREEZE = read(P1 / "FINAL_FIVE_FREEZE.json")["five"]
IDS = {
    p["account_id"]: p["id"] + "_" + p["cadence"] + "-" + p["exit_method"] + "_" + p["arm"]
    for p in FREEZE
}
NAMES = {IDS[p["account_id"]]: p["id"] for p in FREEZE}
POL = list(NAMES)
COL = dict(zip(POL, ["#006e88", "#ba5325", "#634f9b", "#18754e", "#a03867"]))
plt.rcParams.update(
    {
        "figure.figsize": (10, 5.6),
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.alpha": 0.16,
        "svg.fonttype": "none",
        "savefig.facecolor": "white",
    }
)


def chart(fig, name, title, note, vector=True):
    fig.suptitle(title, x=0.075, y=0.97, ha="left", fontsize=16, weight="bold", color="#173547")
    fig.text(0.075, 0.021, note, fontsize=8, color="#3f535e")
    fig.tight_layout(rect=(0.03, 0.065, 0.99, 0.90))
    fig.savefig(FIG / (name + ".png"), dpi=165)
    if vector:
        fig.savefig(FIG / (name + ".svg"))
    plt.close(fig)


def write_table(name, rows):
    df = rows if isinstance(rows, pd.DataFrame) else pd.DataFrame(rows)
    df.to_csv(T / (name + ".csv"), index=False)


def perf(name, start):
    dump(
        "data/" + name + "_resource.json",
        dict(
            seconds=time.monotonic() - start,
            peak_rss_native=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        ),
    )
