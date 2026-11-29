"""Open G2 only after the immutably stored G1 receipt and determine local source coverage."""

from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv
from .forecasts import HOURS, RAW, Calendar, SYMBOLS, inventory, INV, HOUR_INV
from .preflight import OUT, read, save, sha


def run() -> None:
    g1 = read(OUT / "G1_SEAL.json")
    assert g1["status"] == "COMPLETE" and sha(OUT / "DAILY_2025.parquet") == g1["daily_sha256"]
    assert (
        sha(OUT / "P2_PRE_OUTCOME_LOCK.json")
        == (OUT / "P2_PRE_OUTCOME_LOCK.sha256").read_text().strip()
    )
    frozen_date = "2026-11-19"
    latest = min(
        pd.Timestamp.now(tz="UTC"), pd.Timestamp(frozen_date + " 23:59", tz="America/New_York")
    )
    cal = Calendar().calendar
    pairs = sorted(
        p
        for p in HOURS.glob("2026-*.parquet")
        if p.stem <= frozen_date[:7] and (RAW / p.name).exists()
    )
    if not pairs:
        raise ValueError("NO_YEAR_TWO_MATCHED_SOURCE")
    ids = inventory(INV)
    hour_ids = inventory(HOUR_INV)
    stop = ""
    evidence = {}
    for h in pairs:
        raw = RAW / h.name
        assert hour_ids[str(h)] == sha(h) and ids[str(raw)] == sha(raw)
        dates = pd.read_parquet(h, columns=["session_date_et"]).session_date_et.unique()
        ts = pd.read_parquet(
            raw, columns=["timestamp"], filters=[("is_rth", "==", True), ("is_genuine", "==", True)]
        ).timestamp
        max_end = ts.max() + pd.Timedelta(minutes=1)
        sessions = cal.loc[h.stem]
        eligible = sessions.loc[(sessions.close <= latest) & (sessions.close <= max_end)]
        available = [str(d.date()) for d in eligible.index if str(d.date()) in dates]
        if available:
            stop = max(stop, max(available))
        evidence[h.stem] = {
            "last_genuine_minute": str(ts.max()),
            "last_complete_session": max(available) if available else None,
            "hour_sha256": hour_ids[str(h)],
            "raw_sha256": ids[str(raw)],
        }
    assert stop and stop <= frozen_date
    save(
        "G2_FRONTIER.json",
        dict(
            as_of=frozen_date,
            through=stop,
            matched_source=evidence,
            prior_g1_sha256=sha(OUT / "G1_SEAL.json"),
            scope="original canonical minute and P019B hourly source; future exchange schedule metadata only",
        ),
    )
    load_dotenv(".env", override=False)
    url = "https://data.alpaca.markets/v1/corporate-actions"
    params = dict(
        start="2026-01-01",
        end=min(str((pd.Timestamp(stop) + pd.Timedelta(days=94)).date()), frozen_date),
        symbols=",".join(SYMBOLS),
        sort="asc",
        data_quality="all",
        limit="1000",
    )
    r = requests.get(
        url,
        params=params,
        headers={
            "APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"],
            "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"],
        },
        timeout=25,
        allow_redirects=False,
    )
    r.raise_for_status()
    payload = r.json()
    assert not payload.get("next_page_token")
    rows = {
        k: [x for x in v if x.get("ex_date", x.get("effective_date", x["process_date"])) <= stop]
        for k, v in payload["corporate_actions"].items()
    }
    save(
        "ACTION_TERMS_2026.json",
        dict(
            frontier=stop,
            retrieved=datetime.now(timezone.utc),
            endpoint=url,
            query=params,
            response_sha256=hashlib.sha256(r.content).hexdigest(),
            events=rows,
            projection="Only terms effective/on ex date through final session. Payment boundary scanned for pre-frontier entitlements; later outcomes excluded.",
        ),
    )
    print(stop, {k: len(v) for k, v in rows.items()})


if __name__ == "__main__":
    run()
