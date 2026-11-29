"""Provider condition definitions, no market prices or account operations."""

from .acquisition import CONDITIONS, Client
from .common import ROOT, publish

if __name__ == "__main__":
    c = Client("authorized_options_cache_retry_01")
    r = c.get(CONDITIONS, {})
    publish(ROOT / "TRADE_CONDITION_DEFINITIONS.json", r)
    print(r["status"], r.get("data"))
