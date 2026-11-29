"""GET-only allowlisted options acquisition; bounded caches and secret-free receipts."""

import hashlib
import json
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

from lstm_data.alpaca import DataAccessError, credentials

from .common import ROOT, ident, load, publish

CONTRACTS = "https://paper-api.alpaca.markets/v2/options/contracts"
BARS = "https://data.alpaca.markets/v1beta1/options/bars"
TRADES = "https://data.alpaca.markets/v1beta1/options/trades"
CONDITIONS = "https://data.alpaca.markets/v1beta1/options/meta/conditions/trade"
ALLOWED = {CONDITIONS, CONTRACTS, CONTRACTS.replace("paper-api.", "api."), BARS, TRADES}


class Client:
    def __init__(self, cache_namespace: str = "authorized_options_cache"):
        if Path(cache_namespace).name != cache_namespace:
            raise ValueError("INVALID_CACHE_NAMESPACE")
        load_dotenv(Path(".env"), override=False)
        try:
            self.key, self.secret = credentials()
        except DataAccessError:
            self.key, self.secret = "", ""
        self.cache = ROOT / cache_namespace
        self.cache.mkdir(exist_ok=True)
        self.journal = ROOT / "HTTP_REQUEST_LOG.jsonl"
        self.cap = 300
        self.transport_failures = 0
        self.count = len(self.journal.read_text().splitlines()) if self.journal.exists() else 0

    def get(self, url: str, params: dict) -> dict:
        if url not in ALLOWED:
            raise ValueError("FORBIDDEN_ENDPOINT")
        key = ident({"endpoint": url, "params": params})
        path = self.cache / (key + ".json")
        if path.exists():
            return load(path)
        if not self.key:
            result = {
                "status": "MISSING_CREDENTIAL",
                "endpoint": url,
                "params": params,
                "data": None,
            }
            publish(path, result)
            return result
        result = {}
        for attempt in range(2):
            if self.count >= self.cap or self.count >= 1000 or self.transport_failures >= 3:
                return {"status": "BOUNDED_STOP", "data": None, "endpoint": url, "params": params}
            time.sleep(0.5)
            self.count += 1
            started = time.perf_counter()
            try:
                response = requests.get(
                    url,
                    params=params,
                    headers={"APCA-API-KEY-ID": self.key, "APCA-API-SECRET-KEY": self.secret},
                    timeout=15,
                    allow_redirects=False,
                )
                status = response.status_code
                body = response.content
                try:
                    data = response.json()
                except ValueError:
                    data = {}
                if not isinstance(data, dict):
                    data = {}
                message = (
                    str(data.get("message", ""))
                    .replace(self.key, "[REDACTED]")
                    .replace(self.secret, "[REDACTED]")[:250]
                )
                result = {
                    "status": status,
                    "endpoint": url,
                    "params": params,
                    "response_sha256": hashlib.sha256(body).hexdigest(),
                    "response_bytes": len(body),
                    "data": data if status == 200 else None,
                    "safe_error_message": message,
                    "received_UTC": __import__("datetime")
                    .datetime.now(__import__("datetime").timezone.utc)
                    .isoformat(),
                }
            except requests.RequestException:
                self.transport_failures += 1
                status = "TRANSPORT_ERROR"
                result = {
                    "status": status,
                    "endpoint": url,
                    "params": params,
                    "data": None,
                    "safe_error_message": (
                        "requests transport failure; details withheld to avoid credential leakage"
                    ),
                }
            with self.journal.open("a") as f:
                f.write(
                    json.dumps(
                        {k: v for k, v in result.items() if k != "data"}
                        | {"attempt": attempt + 1, "elapsed_seconds": time.perf_counter() - started}
                    )
                    + "\n"
                )
            if status not in (429, 500, 502, 503, 504, "TRANSPORT_ERROR"):
                break
            if attempt == 0:
                time.sleep(1)
        publish(path, result)
        return result

    def pages(self, url: str, params: dict, field: str) -> tuple[list, dict]:
        rows = []
        seen = set()
        base = dict(params)
        for page in range(3):
            r = self.get(url, base)
            if r["status"] != 200:
                return rows, {"status": r["status"], "pages": page + 1, "complete": False}
            payload = r["data"]
            part = payload.get(field, [])
            if isinstance(part, dict):
                for symbol, values in part.items():
                    for v in values:
                        rows.append({"symbol": symbol, **v})
            elif isinstance(part, list):
                rows.extend(part)
            else:
                return rows, {"status": "INVALID_SCHEMA", "complete": False}
            token = payload.get("next_page_token")
            if not token:
                return rows, {"status": 200, "pages": page + 1, "complete": True}
            if token in seen:
                return rows, {"status": "REPEATED_PAGE_TOKEN", "complete": False}
            seen.add(token)
            base["page_token"] = token
        return rows, {"status": "PAGE_CAP", "complete": False}
