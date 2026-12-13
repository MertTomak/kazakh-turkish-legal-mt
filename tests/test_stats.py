"""Tests for src/data/stats.py on tiny fake raw and cleaned files."""
import gzip
import json

from src.data import stats as st


def write_jsonl(path, rows, compress=False):
    opener = gzip.open if compress else open
    with opener(path, "wt", encoding="utf-8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


def row(i, kk, tr, split=None, **extra):
    return {"id": i, "kk": kk, "ru": "-", "en": "-", "tr": tr, "domain": "legal_docs", "official_split": split, **extra}


def test_raw_stats_per_official_split(tmp_path):
    write_jsonl(tmp_path / "raw.jsonl.gz", [row("L1", "Заң күшіне енеді", "Kanun yürürlüğe girer", "train"),
                                            row("L2", "Бап алынып тасталды", "Madde çıkarıldı", "test"),
                                            row("L3", "Бап", "Madde")], compress=True)
    (tmp_path / "SOURCES.json").write_text(json.dumps({"rows_per_domain": {"legal_docs": 3, "general": 5}}))
    raw, rows = st.raw_stats(tmp_path / "raw.jsonl.gz", tmp_path / "SOURCES.json")
    assert raw["legal"]["rows"] == 3 and len(rows) == 3
    assert raw["legal"]["kk_tokens"] == 7 and raw["legal_per_official_split"]["train"]["tr_mean"] == 3
    assert set(raw["legal_per_official_split"]) == {"train", "test", "None"}
    md = st.markdown({"raw": raw, "clean": None})
    assert "| not in kk-tr split | 1 |" in md and "Whole corpus: 8 rows" in md


def test_clean_stats_counts_groups_leaks_and_overlap(tmp_path):
    write_jsonl(tmp_path / "train.jsonl", [row("a", "Заң күшіне енеді.", "x", group=1)])
    write_jsonl(tmp_path / "test.jsonl", [row("b", "заң, күшіне енеді", "x", group=2, leaked_in_official_split=True),
                                          row("c", "Басқа сөйлем", "y", group=3, leaked_in_official_split=False)])
    out = st.clean_stats(tmp_path)
    assert out["overlap_with_train"]["test"] == {"rows": 2, "exact_kk_in_train": 1}
    assert out["per_split"]["test"]["groups"] == 2 and out["per_split"]["test"]["leaked_in_official_split"] == 1
    assert st.clean_stats(tmp_path / "missing") is None


def test_leaked_loose_matches_splits_leaked_and_other(tmp_path):
    legal = "Осы Заң алғашқы ресми жарияланған күнінен кейін күнтізбелік он күн өткен соң қолданысқа енгізіледі"
    write_jsonl(tmp_path / "train.jsonl.gz", [row("a", legal, "x", group=1)], compress=True)
    write_jsonl(tmp_path / "test.jsonl", [row("b", legal + ".", "x", group=2, leaked_in_official_split=True),
                                          row("c", "Мүлдем басқа қысқа сөйлем", "y", group=3,
                                              leaked_in_official_split=False)])
    out = st.leaked_loose_matches(tmp_path, st.CLEAN_CONFIG)
    assert out["leaked"] == {"rows": 1, "with_match": 1}
    assert out["not_leaked"] == {"rows": 1, "with_match": 0}
    assert st.leaked_loose_matches(tmp_path / "missing", st.CLEAN_CONFIG) is None
