import csv

from src.eval import label_sheet as ls


def make_sheet(path, n=3):
    rows = [{"id": f"I{i}", "kk": "k", "en": "e", "ru": "r", "A": "a", "B": "b", "choice": "", "note": ""}
            for i in range(n)]
    ls.write_sheet(path, rows)


def answers(*keys):
    it = iter(keys)
    return lambda prompt="": next(it)


def read_choices(path):
    return [(r["choice"], r["note"]) for r in ls.read_sheet(path)]


def test_labels_are_saved_and_notes_asked_for_tie_and_review(tmp_path):
    p = tmp_path / "s.tsv"
    make_sheet(p)
    ls.run(p, ask=answers("a", "t", "same quality", "r", "both wrong"), out=lambda *a: None)
    assert read_choices(p) == [("A", ""), ("tie", "same quality"), ("review", "both wrong")]


def test_quit_resumes_where_it_stopped(tmp_path):
    p = tmp_path / "s.tsv"
    make_sheet(p)
    res = ls.run(p, ask=answers("b", "q"), out=lambda *a: None)
    assert res == {"labelled": 1, "left": 2}
    res = ls.run(p, ask=answers("a", "b"), out=lambda *a: None)
    assert res["left"] == 0 and read_choices(p)[0] == ("B", "")


def test_skip_comes_back_and_undo_clears_last(tmp_path):
    p = tmp_path / "s.tsv"
    make_sheet(p, 2)
    ls.run(p, ask=answers("s", "a", "u", "b", "b"), out=lambda *a: None)
    assert [c for c, _ in read_choices(p)] == ["B", "B"]


def test_invalid_key_is_asked_again_and_only_valid_choices_are_written(tmp_path):
    p = tmp_path / "s.tsv"
    make_sheet(p, 1)
    ls.run(p, ask=answers("x", "7", "a"), out=lambda *a: None)
    assert read_choices(p) == [("A", "")]
    with open(p, encoding="utf-8", newline="") as f:
        assert next(csv.reader(f, delimiter="\t")) == ls.FIELDS
