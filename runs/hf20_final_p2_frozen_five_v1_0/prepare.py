"""Save only this evaluation's compact shared preparation in caller-supplied scratch."""

from pathlib import Path
import gzip
import pickle
import sys
import time
import resource
from .market import LaterData, prepare
from .preflight import save, sha, OUT, read


def build(folder: Path, year: int, stop: str):
    started = time.perf_counter()
    folder.mkdir(exist_ok=True)
    path = folder / f"market_{year}.pkl.gz"
    if path.exists():
        raise ValueError("Occupied scratch")
    state = None
    if year == 2026:
        assert read(OUT / "G1_SEAL.json")["status"] == "COMPLETE"
        history = folder / "history_2025.pkl.gz"
        assert sha(history) == read(OUT / "MARKET_2025.json")["history_sha256"]
        with gzip.open(history, "rb") as f:
            state = pickle.load(f)
    data = LaterData("2024-02-01" if year == 2025 else "2026-01-01", stop)
    data.add_forecast(year)
    state = prepare(data, state)
    with gzip.open(path, "xb", compresslevel=1) as stream:
        pickle.dump(data, stream, protocol=5)
    hp = folder / f"history_{year}.pkl.gz"
    with gzip.open(hp, "xb", compresslevel=1) as stream:
        pickle.dump(state, stream, protocol=5)
    save(
        f"MARKET_{year}.json",
        dict(
            sources=data.market.reads,
            through=stop,
            market_sha256=sha(path),
            history_sha256=sha(hp),
            seconds=time.perf_counter() - started,
            scratch_bytes=sum(p.stat().st_size for p in folder.iterdir()),
            process=tuple(resource.getrusage(resource.RUSAGE_SELF))[:3],
        ),
    )


if __name__ == "__main__":
    build(Path(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
