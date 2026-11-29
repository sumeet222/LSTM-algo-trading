"""Verify local links, figures, file caps, source receipts and inventory the delivered bundle."""

from pathlib import Path
from datetime import datetime, timezone
import importlib.metadata
import json
import re
import sys
import time
from PIL import Image
import pandas as pd
from shared import OUT, P1, P2, DATA, FIG, T, read, sha, dump


def run():
    proofs = {
        k: read(DATA / (k + "_qa.json")) for k in ("account", "dev", "later", "forecast", "closure")
    }
    tests = read(DATA / "test_receipt.json")
    files = sorted(
        p
        for p in OUT.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts and ".pytest_cache" not in p.parts
    )
    fin = read(P2 / "FINANCIAL_RECONCILIATION.json")
    pngs = sorted(FIG.glob("*.png"))
    assert 30 <= len(pngs) <= 48
    for p in pngs:
        with Image.open(p) as im:
            assert im.size[0] >= 1500 and im.size[1] >= 700
            im.verify()
    scores = pd.read_csv(T / "PERIOD_SCORECARD.csv")
    dump(
        "QA_AND_RECONCILIATION.json",
        dict(
            source_handoffs={
                str(p): sha(p)
                for p in (
                    P1 / "HANDOFF_QA.json",
                    P2 / "HANDOFF_QA.json",
                    P1 / "FINAL_FIVE_FREEZE.json",
                )
            },
            primary_evaluation=fin,
            diagnostic_proofs=proofs,
            scorecard_rows=len(scores),
            test=tests,
            five_original_policy_ids=True,
            checks="all source-bound hashes, all later calendar endpoints, daily side and book bridges, whole-period stock-attribution sums, monthly chains and zero-opportunity rates checked",
            later_account_reruns=0,
        ),
    )
    for p in [q for q in files if q.suffix == ".md"]:
        for link in re.findall(r"\]\(([^)]+)\)", p.read_text()):
            if "://" not in link and not link.startswith("#"):
                assert (p.parent / link.split("#")[0]).exists(), (p, link)
    files = sorted(
        p
        for p in OUT.rglob("*")
        if p.is_file()
        and p.name != "HANDOFF_QA.json"
        and "__pycache__" not in p.parts
        and ".pytest_cache" not in p.parts
    )
    times = {p.stem: read(p) for p in sorted(DATA.glob("*_resource.json"))}
    j = dict(
        status="PUBLISHED_WITH_EXPLICIT_GRAIN_LIMITS",
        asof=datetime.now(timezone.utc).isoformat(),
        frontier="2026-03-31",
        design="5 development, 5 later continuous, 5 later fresh, archived classical comparisons",
        forecast_source="original fold OOS and frozen F24 transfer files",
        control_paths_reused=30,
        primary_later_paths_reused=10,
        training=0,
        inference=0,
        strategy_changes=0,
        optional_long_only="LONG_ONLY_ABLATION_NOT_RUN: additional funded counterparts omitted in this archived-results pass",
        qualifications=[
            "incidental prior qualitative 2025 annotation",
            "2026 Merck dividend metadata retrieved before G1 seal, after lock; excluded from arithmetic",
            "development repeatedly selected",
        ],
        missing=dict(
            later_net_closed=346,
            later_exact_exit_minutes=27,
            later_full_stop_tape="NOT_OBSERVABLE_AT_SAVED_GRAIN",
            later_actual_initial_notional="NOT_OBSERVABLE_AT_SAVED_GRAIN",
            worst_day_ticker_split="NOT_OBSERVABLE_AT_SAVED_GRAIN",
            cost_side_components="Side cost is combined. Borrow is attributable to shorts. Unique per-side split of commissions/spread/impact unavailable across later episodes.",
        ),
        stage_resources=times,
        publication_elapsed_seconds_from_folder_creation=(time.time() - OUT.stat().st_birthtime)
        if hasattr(OUT.stat(), "st_birthtime")
        else None,
        stage_seconds=sum(v["seconds"] for v in times.values()),
        performance_measure="sum of completed measured analysis stages, excluding retries, documentation, static checks and QA; RSS largest single process on Darwin",
        max_stage_RSS_bytes=max(v["peak_rss_native"] for v in times.values()),
        derived_scratch_file_bytes=proofs["dev"]["scratch_bytes"],
        figure_count=len(pngs),
        svg_count=len(list(FIG.glob("*.svg"))),
        table_count=len(list(T.glob("*.csv"))),
        image_bytes=sum(p.stat().st_size for p in FIG.iterdir() if p.is_file()),
        python=sys.version,
        versions={
            k: importlib.metadata.version(k)
            for k in ("numpy", "pandas", "matplotlib", "pyarrow", "scipy", "pytest")
        },
        test=tests,
        static_check=read(DATA / "static_receipt.json"),
        files={str(p.relative_to(OUT)): dict(bytes=p.stat().st_size, sha256=sha(p)) for p in files},
        persistent_bytes=0,
    )
    # Include the receipt itself in the size bound. Avoid a self-hash.
    total = sum(p.stat().st_size for p in files)
    for _ in range(4):
        payload = json.dumps(j, indent=2, default=str) + "\n"
        j["persistent_bytes"] = total + len(payload.encode())
    dump("HANDOFF_QA.json", j)
    assert (
        j["persistent_bytes"] == total + (OUT / "HANDOFF_QA.json").stat().st_size
        and total + (OUT / "HANDOFF_QA.json").stat().st_size <= 100000000
    )


if __name__ == "__main__":
    run()
