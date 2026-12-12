import csv

from src.judge import review_tables as rt


def test_kind_separates_serious_from_soft_disagreements():
    assert rt.kind("nllb600m_direct", "nllb600m_pivot_en") == "opposite system"
    assert rt.kind("nllb600m_direct", "tie") == "judge undecided"
    assert rt.kind("review", "nllb600m_pivot_en") == "human undecided"
    assert rt.kind("tie", "review") == "tie vs review"


def test_short_names_systems_and_keeps_missing_readable():
    assert rt.short("nllb600m_direct") == "direct"
    assert rt.short("tie") == "tie"
    assert rt.short(None) == "-"


def test_error_analysis_file_has_empty_annotation_columns(tmp_path):
    row = {"id": "I1", "selected_because": "x", **{c: "" for c in rt.ANNOTATION_COLUMNS}}
    path = tmp_path / "e.tsv"
    rt.write_error_analysis([row], path)
    with open(path, encoding="utf-8", newline="") as f:
        got = list(csv.DictReader(f, delimiter="\t"))
    assert got[0]["id"] == "I1" and all(got[0][c] == "" for c in rt.ANNOTATION_COLUMNS)
