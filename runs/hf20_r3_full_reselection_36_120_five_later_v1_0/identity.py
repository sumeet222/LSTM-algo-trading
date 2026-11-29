"""Verify initial source receipts and the narrowly scoped type-check addendum."""
from .shared import OUT,read,sha

def verify_precommit(contract):
    for name,expected in contract["code"].items():
        if sha(OUT/name)==expected:
            continue
        entry=read(OUT/"PRECOMMIT_TYPE_ADDENDUM.json")["files"][name]
        assert sha(OUT/"precommit_sources"/(name+".txt"))==entry["original"]==expected
        assert sha(OUT/name)==entry["current"]
