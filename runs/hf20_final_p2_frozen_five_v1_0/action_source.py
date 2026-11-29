"""Retrieve only the predeclared 2025 corporate-action terms from the original provider."""

import os
from datetime import datetime, timezone
from hashlib import sha256

import requests
from dotenv import load_dotenv
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from .preflight import OUT, save, sha


def acquire() -> None:
    assert (
        sha(OUT / "P2_PRE_OUTCOME_LOCK.json")
        == (OUT / "P2_PRE_OUTCOME_LOCK.sha256").read_text().strip()
    )
    load_dotenv(".env", override=False)
    url = "https://data.alpaca.markets/v1/corporate-actions"
    params = {
        "start": "2025-01-01",
        "end": "2025-12-31",
        "symbols": ",".join(SYMBOLS),
        "data_quality": "all",
        "sort": "asc",
        "limit": "1000",
    }
    headers = {
        "APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"],
        "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"],
    }
    response = requests.get(url, params=params, headers=headers, timeout=25, allow_redirects=False)
    response.raise_for_status()
    payload = response.json()
    if payload.get("next_page_token"):
        raise ValueError("INCOMPLETE_PROVIDER_PAGE")
    events = payload["corporate_actions"]
    save(
        "ACTION_TERMS_2025.json",
        dict(
            endpoint=url,
            query=params,
            retrieved=datetime.now(timezone.utc),
            response_sha256=sha256(response.content).hexdigest(),
            events=events,
        ),
    )
    print({k: len(v) for k, v in events.items()})


if __name__ == "__main__":
    acquire()
