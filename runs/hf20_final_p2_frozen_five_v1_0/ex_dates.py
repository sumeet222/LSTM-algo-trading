"""Complete December ex-date entitlements using a date-scoped exchange calendar."""

from datetime import date
from hashlib import sha256
import requests
from .preflight import OUT, save, sha
from .forecasts import Calendar, SYMBOLS


def run() -> None:
    assert (
        sha(OUT / "P2_PRE_OUTCOME_LOCK.json")
        == (OUT / "P2_PRE_OUTCOME_LOCK.sha256").read_text().strip()
    )
    dates = Calendar().calendar.loc["2025-12-01":"2025-12-31"].index
    rows = []
    proofs = []
    with requests.Session() as session:
        session.headers.update(
            {
                "User-Agent": "Mozilla/5.0",
                "Accept": "application/json, text/plain, */*",
                "Referer": "https://www.nasdaq.com/",
            }
        )
        for t in dates:
            day = str(t.date())
            r = session.get(
                "https://api.nasdaq.com/api/calendar/dividends", params={"date": day}, timeout=12
            )
            r.raise_for_status()
            data = r.json()["data"]
            if data is None or data["calendar"]["rows"] is None:
                raise ValueError("EX_DATE_COVERAGE_UNAVAILABLE " + day)
            for x in data["calendar"]["rows"]:
                if x["symbol"] in SYMBOLS:
                    rows.append(dict(requested=day, **x))
            proofs.append(dict(date=day, sha256=sha256(r.content).hexdigest()))
    save("DECEMBER_EX_DATE_CROSSCHECK.json", dict(rows=rows, requests=proofs))


if __name__ == "__main__":
    run()
