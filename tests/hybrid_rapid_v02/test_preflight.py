"""Source-gate tests only: these must never be confused with financial QA."""
import csv
import json
from pathlib import Path

import pytest

from lstm_data.trading.track2.hybrid_rapid_v02.preflight import (
    DOCUMENTS, IDS, LANES, PARAMETERS, REQUIRED_DOC_HOLD,
    digest, lane_rows, locate_documents, publish, require_documents, stamp, write_csv,
)


def test_exact_roster_and_no_extra_historical_variants() -> None:
    assert len(IDS) == len(set(IDS)) == 40
    assert len(LANES) == len(set(LANES)) == 6
    assert not {"R01-A", "M04-T480", "R07-PERSIST"}.intersection(IDS)


def test_exact_lane_population_and_absent_not_zero_finances() -> None:
    audit: list[dict[str, object]] = [{"algorithm_id": ident, "years": "2022-2024" if ident.startswith("T") else "2021-2024",
              "signal_status": "NOT_CERTIFIED"} for ident in IDS]
    rows = lane_rows(audit, REQUIRED_DOC_HOLD)
    assert len(rows) == len({(r["algorithm_id"], r["lane"]) for r in rows}) == 240
    assert all(r["net_USD"] is None and r["final_NAV_USD"] is None and r["orders"] is None for r in rows)
    assert all(r["economic_run"] == "NOT_RUN" for r in rows)


@pytest.mark.parametrize("missing", range(7))
def test_each_missing_required_document_blocks_independently(missing: int) -> None:
    rows: list[dict[str, object]] = [{"required_filename": name, "status": "MISSING" if i == missing else "PRESENT"}
            for i, name in enumerate(DOCUMENTS)]
    with pytest.raises(RuntimeError, match=REQUIRED_DOC_HOLD):
        require_documents(rows)


def test_all_document_slots_required_even_if_native_code_exists() -> None:
    rows: list[dict[str, object]] = [{"required_filename": n, "status": "PRESENT"} for n in DOCUMENTS]
    require_documents(rows)
    rows[5]["status"] = "AMBIGUOUS_COPIES"
    with pytest.raises(RuntimeError, match="Partner_Replication"):
        require_documents(rows)


def test_exact_case_and_nested_document_search(tmp_path: Path) -> None:
    # Synthetic text fixtures test discovery only, never source acceptance.
    for name in DOCUMENTS[:-1]:
        (tmp_path / name).write_text("synthetic test only\n")
    nested = tmp_path / "archive"
    nested.mkdir()
    (nested / DOCUMENTS[-1]).write_text("synthetic test only\n")
    rows, evidence = locate_documents(tmp_path)
    require_documents(rows)
    assert rows[-1]["path"] == "archive/" + DOCUMENTS[-1]
    assert evidence["matches"] == ["archive/" + DOCUMENTS[-1]]


def test_wrong_case_filename_never_satisfies_required_identity(tmp_path: Path) -> None:
    (tmp_path / DOCUMENTS[5].lower()).write_text("synthetic test only\n")
    rows, _ = locate_documents(tmp_path)
    assert rows[5]["status"] == "MISSING"


def test_duplicate_exact_basename_is_not_arbitrarily_selected(tmp_path: Path) -> None:
    for folder in ("a", "b"):
        (tmp_path / folder).mkdir()
        (tmp_path / folder / DOCUMENTS[5]).write_text("synthetic test only\n")
    rows, _ = locate_documents(tmp_path)
    assert rows[5]["status"] == "AMBIGUOUS_COPIES"


def test_hash_and_mtime_record_without_mutation(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.write_bytes(b"source fixture\n")
    before = stamp(source)
    assert digest(source) == before["sha256"]
    assert stamp(source) == before
    source.write_bytes(b"changed fixture\n")
    assert stamp(source)["sha256"] != before["sha256"]


def test_output_creation_is_exclusive(tmp_path: Path) -> None:
    path = tmp_path / "contract.json"
    publish(path, {"before_outcomes": True})
    first = path.read_bytes()
    with pytest.raises(FileExistsError):
        publish(path, {"before_outcomes": False})
    assert path.read_bytes() == first
    assert json.loads(first)["before_outcomes"] is True


def test_csv_null_preserves_not_evaluated_semantics(tmp_path: Path) -> None:
    path = tmp_path / "scores.csv"
    write_csv(path, [{"net_USD": None, "status": "NOT_RUN"}], ["net_USD", "status"])
    with path.open(newline="") as stream:
        row = next(csv.DictReader(stream))
    assert row == {"net_USD": "", "status": "NOT_RUN"}


def test_locked_methodology_does_not_inherit_fixed60_or_age_exit() -> None:
    assert PARAMETERS["maximum_holding_age"] is None
    assert PARAMETERS["automatic_flip_or_drop_exit"] is False
    assert PARAMETERS["caps"] == {"gross": 1., "long": .85, "short": .40, "name": .10,
                                  "sector": .30, "tickers": 14, "long_names": 10,
                                  "short_names": 6, "short_collateral": 1.5}
    assert PARAMETERS["new_model_fits"] == PARAMETERS["neural_forward_passes"] == 0


def test_cost_and_receipt_contract_uses_retail_and_previous_volume() -> None:
    assert PARAMETERS["costs"] == {"commission_per_share": .005, "cumulative_order_minimum": 1,
                                   "spread_per_side": .0005, "impact_per_side": .0005,
                                   "borrow_ACT365": .02}
    assert PARAMETERS["entry_expiry_minutes"] == 10
    assert PARAMETERS["participation_previous_volume"] == .01
    assert PARAMETERS["receipt_assumption_minutes"] == 2
