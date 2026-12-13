import csv
import json

from src.eval import records as rec


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def test_translation_rows_keep_plan_columns(tmp_path):
    write_json(tmp_path / "x__seed0__dev.meta.json", {"run": "x__seed0__dev", "system": "x", "seed": 0,
                                                      "pivot_code": None, "extra": 1})
    rows = rec.translation_rows(tmp_path)
    assert list(rows[0]) == rec.TRANSLATION_COLUMNS
    assert rows[0]["run"] == "x__seed0__dev" and rows[0]["pivot_code"] == ""


def test_judge_rows_one_per_round(tmp_path):
    write_json(tmp_path / "a__vs__b" / "gemini" / "judge_meta.json",
               {"judge": "J1", "model": "m", "rounds": {"2": {"n_items": 5, "n_requests": 1},
                                                        "1": {"n_items": 5, "n_requests": 2}}})
    rows = rec.judge_rows(tmp_path)
    assert [r["round"] for r in rows] == [1, 2]
    assert rows[0]["n_requests"] == 2 and rows[0]["judge"] == "J1"


def test_score_rows_flatten_metrics_and_missing_subsets(tmp_path):
    base = {"system": "x", "seed": 0, "final": False, "n_sentences": 3, "metrics": {"bleu": 10.0, "chrfpp": 40.12346},
            "ci95": {"bleu": [9, 11], "chrfpp": [39, 41]}, "signatures": {"bleu": "s1", "chrfpp": "s2"}}
    write_json(tmp_path / "dev.json", {**base, "split": "dev", "leak_subsets": None, "diagnostics": None})
    write_json(tmp_path / "test.json", {**base, "split": "test", "final": True,
                                        "leak_subsets": {"leaked": {"n": 1, "chrfpp": 60.0}, "clean": {"n": 2}},
                                        "diagnostics": {"negation_kept": 0.5}})
    dev, test = rec.score_rows(tmp_path)
    assert dev["chrfpp"] == 40.1235 and dev["chrfpp_ci_lo"] == 39 and dev["n_leaked"] == ""
    assert test["n_leaked"] == 1 and test["chrfpp_leaked"] == 60.0 and test["negation_kept"] == 0.5


def test_calibration_rows_map_positions_to_systems(tmp_path):
    comp = tmp_path / "judge" / "a__vs__b"
    write_json(comp / "mapping.json", {"round1": {"i1": {"A": "a", "B": "b"}, "i2": {"A": "b", "B": "a"}},
                                       "round2": {"i1": {"A": "b", "B": "a"}, "i2": {"A": "a", "B": "b"}}})
    for judge, (r1, r2) in {"gemini": (["A", "A"], ["B", "B"]), "groq": (["A", "B"], ["B", "A"])}.items():
        write_jsonl(comp / judge / "round1.jsonl", [{"id": "i1", "verdict": r1[0]}, {"id": "i2", "verdict": r1[1]}])
        write_jsonl(comp / judge / "round2.jsonl", [{"id": "i1", "verdict": r2[0]}, {"id": "i2", "verdict": r2[1]}])
    labels = tmp_path / "labels.tsv"
    with open(labels, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerows([["id", "labeler", "choice", "note"], ["i1", "mert", "A", ""], ["i2", "mert", "A", "x"],
                     ["zz", "mert", "B", ""]])
    rows = rec.calibration_rows(tmp_path / "judge", labels)
    assert [r["id"] for r in rows] == ["i1", "i2"]
    i1, i2 = rows
    assert i1["human"] == "a" and i1["gemini"] == "a" and i1["groq"] == "a" and i1["council"] == "a"
    assert i1["agrees_with_council"] == 1 and i1["ollama"] == ""
    assert i2["human"] == "b" and i2["gemini"] == "b" and i2["groq"] == "a" and i2["council"] == "review"
    assert i2["agrees_with_council"] == 0 and i2["note"] == "x"
    assert rec.calibration_rows(tmp_path / "judge", tmp_path / "missing.tsv") == []
