import csv
import json

import numpy as np
import pytest

from src import pivot_analysis as pa

ROWS = [
    {"id": f"LD{i:03d}", "kk": f"заң {i}", "tr": f"kanun maddesi {i} uygulanır ve yürürlüğe girer",
     "en": f"the law article {i} applies and enters into force", "ru": "", "domain": "legal_docs"}
    for i in range(8)
]


def make_split(tmp_path, en_pivot=None, tr_pivot=None, tr_direct=None, split="dev"):
    data, pred = tmp_path / "data", tmp_path / "pred"
    data.mkdir(), pred.mkdir()
    (data / f"{split}.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in ROWS) + "\n",
                                         encoding="utf-8")
    en_pivot = en_pivot or [r["en"] for r in ROWS]
    tr_pivot = tr_pivot or [r["tr"] for r in ROWS]
    tr_direct = tr_direct or ["bir şey" for _ in ROWS]
    (pred / f"nllb600m_pivot_en__seed0__{split}.en.txt").write_text("\n".join(en_pivot) + "\n", encoding="utf-8")
    (pred / f"nllb600m_pivot_en__seed0__{split}.txt").write_text("\n".join(tr_pivot) + "\n", encoding="utf-8")
    (pred / f"nllb600m_direct__seed0__{split}.txt").write_text("\n".join(tr_direct) + "\n", encoding="utf-8")
    return data, pred


def test_average_ranks_handles_ties():
    assert pa.average_ranks(np.array([10.0, 20.0, 20.0, 5.0])).tolist() == [2.0, 3.5, 3.5, 1.0]


def test_spearman():
    a = np.array([1.0, 2.0, 3.0, 4.0])
    assert pa.spearman(a, a * 10) == pytest.approx(1.0)
    assert pa.spearman(a, -a) == pytest.approx(-1.0)
    assert np.isnan(pa.spearman(a, np.ones(4)))


def test_quartile_buckets_cover_every_row_lowest_first():
    step = np.arange(8, dtype=float)
    buckets = pa.quartile_buckets(step, step * 2, np.full(8, 5.0))
    assert [b["n"] for b in buckets] == [2, 2, 2, 2]
    assert buckets[0]["en_step_chrf_range"] == [0.0, 1.0]
    assert buckets[-1]["share_pivot_better"] == 1.0 and buckets[0]["share_pivot_better"] == 0.0


def test_pick_items_is_seeded_and_below_median():
    scores = np.arange(100, dtype=float)
    a, b = pa.pick_items(scores, 10), pa.pick_items(scores, 10)
    assert a == b == sorted(a) and len(set(a)) == 10
    assert all(scores[i] < np.median(scores) for i in a)
    with pytest.raises(SystemExit):
        pa.pick_items(scores, 60)


def test_load_split_refuses_wrong_line_count(tmp_path):
    data, pred = make_split(tmp_path, tr_direct=["x"] * 3)
    with pytest.raises(SystemExit, match="tr_direct"):
        pa.load_split("dev", data, pred)


def test_step_report_perfect_english_step(tmp_path):
    data, pred = make_split(tmp_path)
    report = pa.step_report(pa.load_split("dev", data, pred), "dev")
    assert report["n_items"] == 8
    assert report["en_step"]["chrF++"] == pytest.approx(100.0)
    assert report["pivot_final"]["chrF++"] > report["direct_final"]["chrF++"]
    assert report["share_pivot_better_sentence"] == 1.0
    assert sum(b["n"] for b in report["by_en_step_quartile"]) == 8


def test_sheet_has_template_columns_empty_labels_and_one_line_per_item(tmp_path):
    data, pred = make_split(tmp_path)
    loaded = pa.load_split("dev", data, pred)
    loaded["tr_pivot"][0] = "yanlış\tçeviri\n  burada"   # tabs and newlines must not break the TSV
    path = tmp_path / "sheet.tsv"
    pa.write_sheet(path, pa.sheet_rows(loaded, [0, 2]))
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert tuple(rows[0].keys()) == pa.SHEET_COLUMNS
    assert [r["id"] for r in rows] == ["LD000", "LD002"]
    assert all(r[c] == "" for r in rows for c in pa.LABEL_COLUMNS)
    assert len(path.read_text(encoding="utf-8").splitlines()) == 3


def test_write_sheet_never_overwrites_labels_without_force(tmp_path):
    path = tmp_path / "sheet.tsv"
    path.write_text("labelled\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="--force"):
        pa.write_sheet(path, [])
    pa.write_sheet(path, [], force=True)
    assert path.read_text(encoding="utf-8").startswith("id\t")


def write_labels(path, labels):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=pa.SHEET_COLUMNS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for i, (etype, sev, step) in enumerate(labels):
            w.writerow({**{c: "" for c in pa.SHEET_COLUMNS}, "id": f"LD{i}",
                        "error_type": etype, "severity": sev, "pivot_step": step})


def test_check_labels_and_summary(tmp_path):
    path = tmp_path / "sheet.tsv"
    write_labels(path, [("term", "major", "en"), ("omission, number", "minor", "tr"), ("none", "", "none")])
    assert pa.check_labels(path) == []
    summary = pa.label_summary(path)
    assert summary["n_items"] == 3
    assert summary["error_type"] == {"term": 1, "omission": 1, "number": 1, "none": 1}
    assert summary["pivot_step"] == {"en": 1, "tr": 1, "none": 1}

    write_labels(path, [("typo", "huge", "middle"), ("", "", "")])
    problems = pa.check_labels(path)
    assert any("unknown error_type 'typo'" in p for p in problems)
    assert any("severity" in p for p in problems)
    assert any("pivot_step" in p for p in problems)
    assert any("error_type is empty" in p for p in problems)


def test_test_split_needs_final():
    with pytest.raises(SystemExit):
        pa.parse_args(["steps", "--split", "test"])
    assert pa.parse_args(["steps", "--split", "test", "--final"]).final


def test_cli_steps_and_sheet(tmp_path, capsys):
    tr_pivot = [" ".join(r["tr"].split()[: i + 1]) for i, r in enumerate(ROWS)]   # worse for low i
    data, pred = make_split(tmp_path, tr_pivot=tr_pivot)
    out = tmp_path / "results"
    pa.main(["steps", "--data", str(data), "--pred", str(pred), "--out", str(out)])
    assert json.loads((out / "pivot_steps__dev.json").read_text(encoding="utf-8"))["n_items"] == 8
    pa.main(["sheet", "--n", "3", "--data", str(data), "--pred", str(pred), "--out", str(out)])
    lines = (out / "error_analysis_pivot__dev.tsv").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 4
