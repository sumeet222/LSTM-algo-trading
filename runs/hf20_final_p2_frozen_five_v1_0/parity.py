"""Recompute the sealed historical overlap, reading no realized-return columns."""

import resource
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from lstm_data.hf20_mag_c3_io import decode
from lstm_data.hf20_stage2_bcd import clock_values
from lstm_data.trading.track2.final_directional_slate.common import CACHE, COVERAGE
from lstm_data.trading.track2.stage012.calendar_schedule import MarketClock
from lstm_data.trading.track2.stage012.model_registry import ModelRegistry, SYMBOLS
from lstm_data.trading.track2.stage35.completion_v2.signals import Inputs
from .preflight import REGISTRY, OUT, read, save, sha


def run() -> None:
    start = time.perf_counter()
    assert (
        sha(OUT / "P2_PRE_OUTCOME_LOCK.json")
        == (OUT / "P2_PRE_OUTCOME_LOCK.sha256").read_text().strip()
    )
    bundle = ModelRegistry(Path("."), REGISTRY).load(2024)
    original = bundle.bundle.checkpoint.with_name("oos_scores.parquet")
    old = pd.read_parquet(original, columns=["session_date_et", "slot", "ticker", "S2C-C3"])
    day = str(old.session_date_et.min())
    old = old.loc[old.session_date_et.eq(day)]
    part = next(r for r in read(COVERAGE)["partitions"] if r["date"] == day)
    path = Path(part["path"])
    assert sha(path) == part["sha256"]
    saved = pd.read_parquet(
        path,
        columns=[
            "origin",
            "ticker",
            "input_eligible",
            "magnitude_c3",
            "input_hash",
            "checkpoint_hash",
            "recipe_hash",
            "c3_hash",
        ],
    )
    saved["slot"] = (
        pd.to_datetime(saved.origin, utc=True)
        .dt.tz_convert("America/New_York")
        .dt.strftime("%H:%M")
    )
    geo = pd.read_parquet(
        CACHE / "movement_geometry.parquet", filters=[("session_date_et", "==", day)]
    )
    cache = Inputs(CACHE, 2024)
    x = cache.x(geo)
    clock = MarketClock("2023-12-01", "2024-12-31")
    clocks, _ = clock_values(geo, clock.calendar)
    torch.set_num_threads(2)
    with torch.inference_mode():
        z = (
            bundle.model(
                torch.from_numpy(x.reshape(-1, 48, 16)),
                torch.from_numpy(np.repeat(clocks, 20, axis=0)),
            )
            .numpy()
            .reshape(-1, 20)
        )
    values = decode(z, bundle.scale, np.array([bundle.factors[c] for c in geo.category])[:, None])
    import hashlib

    rows = [
        (slot, s, values[i, j], hashlib.sha256(x[i, j].tobytes() + clocks[i].tobytes()).hexdigest())
        for i, slot in enumerate(geo.slot)
        for j, s in enumerate(SYMBOLS)
    ]
    got = (
        pd.DataFrame(rows, columns=["slot", "ticker", "recomputed", "hash"])
        .merge(saved, validate="one_to_one")
        .merge(old, how="left", validate="one_to_one")
    )
    legal = got.loc[got.input_eligible].copy()
    assert legal["hash"].eq(legal["input_hash"]).all()
    difference = {}
    for name in ["magnitude_c3", "S2C-C3"]:
        subset = legal.dropna(subset=[name])
        error = abs(subset["recomputed"] - subset[name])
        difference[name] = dict(
            compared=len(error),
            within=int(np.isclose(subset["recomputed"], subset[name], atol=1e-7, rtol=1e-5).sum()),
            maximum_absolute_error=float(error.max()),
        )
    legal.drop(columns=["origin"]).to_csv(OUT / "F24_PARITY_KEYS.csv", index=False)
    save(
        "F24_PARITY.json",
        dict(
            fixture=day,
            selection="Earliest actual original F24 OOS session; all common legal keys",
            tolerance={"atol": 1e-7, "rtol": 1e-5},
            hash_matched=len(legal),
            comparisons=difference,
            source_sha256={str(path): sha(path), str(original): sha(original)},
            seconds=time.perf_counter() - start,
            process=tuple(resource.getrusage(resource.RUSAGE_SELF))[:3],
        ),
    )
    print(difference)


if __name__ == "__main__":
    run()
