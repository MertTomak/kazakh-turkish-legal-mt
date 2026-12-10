"""Tests for src/data/import_kazparc.py on a tiny fake download folder."""
import csv
import gzip
import json
from pathlib import Path

import pytest

from src.data import import_kazparc as ik


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def fake_download(folder: Path, test_ids=("LD000003LD",), train_ids=("LD000001LD", "MM000002MM")) -> None:
    folder.mkdir()
    entries = [
        {"id": "LD000003LD", "kk": "Осы бап жойылды.", "ru": "Статья исключена.", "en": "This article is deleted.", "tr": "Bu madde çıkarıldı.", "domain": "legal_docs"},
        {"id": "LD000001LD", "kk": "Заң күшіне енеді.", "ru": "Закон вступает в силу.", "en": "The law enters into force.", "tr": "Kanun yürürlüğe girer.", "domain": "legal_docs"},
        {"id": "MM000002MM", "kk": "Бүгін жаңбыр жауды.", "ru": "Сегодня шел дождь.", "en": "It rained today.", "tr": "Bugün yağmur yağdı.", "domain": "mass_media"},
        {"id": "LD000004LD", "kk": "Бап.", "ru": "Статья.", "en": "Article.", "tr": "Madde.", "domain": "legal_docs"},
    ]
    write_csv(folder / ik.ALL_ENTRIES, entries, list(ik.FIELDS))
    pair = ["id", "source_lang", "target_lang", "domain", "pair"]

    def pair_rows(ids):
        return [{"id": i, "source_lang": "s", "target_lang": "t", "domain": "d", "pair": "kk_tr"} for i in ids]
    write_csv(folder / ik.SPLIT_FILES["train"], pair_rows(train_ids), pair)
    write_csv(folder / ik.SPLIT_FILES["valid"], pair_rows([]), pair)
    write_csv(folder / ik.SPLIT_FILES["test"], pair_rows(test_ids), pair)
    for name in ik.PIVOT_TEST_FILES:
        write_csv(folder / name, pair_rows(test_ids), pair)


def read_output(out: Path) -> list[dict]:
    with gzip.open(out / ik.OUTPUT, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def test_build_keeps_legal_rows_unchanged_with_official_split(tmp_path):
    fake_download(tmp_path / "dl")
    out = tmp_path / "raw"
    src = ik.build(tmp_path / "dl", out)
    rows = read_output(out)
    assert [r["id"] for r in rows] == ["LD000001LD", "LD000003LD", "LD000004LD"]
    assert rows[0]["tr"] == "Kanun yürürlüğe girer." and rows[0]["kk"] == "Заң күшіне енеді."
    assert [r["official_split"] for r in rows] == ["train", "test", None]
    assert src["rows_per_domain"] == {"legal_docs": 3, "mass_media": 1}
    assert src["legal_rows"] == 3 and src["legal_official_split_sizes"] == {"train": 1, "test": 1, "None": 1}
    assert src["kk_tr_test_ids_equal_to_pivot_test_ids"] is True
    checks = (out / "checksums.txt").read_text(encoding="utf-8")
    assert ik.OUTPUT in checks and "SOURCES.json" in checks


def test_build_is_byte_reproducible(tmp_path):
    fake_download(tmp_path / "dl")
    ik.build(tmp_path / "dl", tmp_path / "a")
    ik.build(tmp_path / "dl", tmp_path / "b")
    assert (tmp_path / "a" / "checksums.txt").read_text() == (tmp_path / "b" / "checksums.txt").read_text()


def test_unknown_split_id_fails(tmp_path):
    fake_download(tmp_path / "dl", test_ids=("LD999999LD",))
    with pytest.raises(ValueError, match="not in"):
        ik.build(tmp_path / "dl", tmp_path / "raw")


def test_id_in_two_splits_fails(tmp_path):
    fake_download(tmp_path / "dl", test_ids=("LD000001LD",))
    with pytest.raises(ValueError, match="both"):
        ik.build(tmp_path / "dl", tmp_path / "raw")
