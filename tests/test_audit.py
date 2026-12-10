"""Audit sheets: seeded samples, final fate of each row, safe counting."""
import pytest

from src.data import audit

LOG = (
    [{"id": f"a{i}", "rule": "4_length_ratio", "action": "flag", "detail": "len"} for i in range(20)]
    + [{"id": "a3", "rule": "6_witness", "action": "drop", "detail": "w"}]
    + [{"id": f"b{i}", "rule": "5_numbers", "action": "drop", "detail": "num"} for i in range(20)]
)
RAW = {e["id"]: {"id": e["id"], "kk": "қаз\tмәтін", "tr": "tr", "en": "en", "ru": "ru",
                 "official_split": "train"} for e in LOG}


def test_sample_is_seeded_sized_and_from_one_rule():
    a = audit.sample_rule(LOG, "4_length_ratio", "flag", 5, seed=13)
    assert a == audit.sample_rule(LOG, "4_length_ratio", "flag", 5, seed=13)
    assert len(a) == 5 and all(e["rule"] == "4_length_ratio" for e in a)
    assert a != audit.sample_rule(LOG, "4_length_ratio", "flag", 5, seed=42)


def test_sample_too_large_raises():
    with pytest.raises(ValueError):
        audit.sample_rule(LOG, "5_numbers", "drop", 21, seed=13)


def test_sheet_has_final_fate_and_no_tabs():
    entries = [e for e in LOG if e["id"] in ("a3", "a4") and e["rule"] == "4_length_ratio"]
    rows = audit.build_sheet(entries, RAW, audit.final_fate(LOG))
    assert [r["final"] for r in rows] == ["dropped by 6_witness", "kept"]
    assert "\t" not in rows[0]["kk"]


def test_tsv_round_trip_and_summary(tmp_path):
    rows = audit.build_sheet(LOG[:4], RAW, audit.final_fate(LOG))
    for r, a in zip(rows, ["yes", "no", "?", ""]):
        r["really_wrong"] = a
    path = tmp_path / "s.tsv"
    audit.write_tsv(rows, path)
    s = audit.summarize_sheet(audit.read_tsv(path))
    assert (s["n"], s["labelled"], s["yes"], s["no"], s["?"]) == (4, 3, 1, 1, 1)
    assert s["by_final"]["dropped by 6_witness"] == {"unlabelled": 1}   # a3, the 4th row


def test_summary_rejects_unknown_answers():
    with pytest.raises(ValueError):
        audit.summarize_sheet([{"really_wrong": "evet", "final": "kept"}])
