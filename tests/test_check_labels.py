from src.eval import check_labels as cl

FIELDS = ["id", "selected_because", "kk", "en_witness", "pivot_en_step", "tr_reference", "direct_tr",
          "pivot_tr", "error_type", "error_step", "note", "annotator"]


def make(path, annotators=("ai_draft", "ai_draft", "gorkem", "")):
    rows = [{**{f: "x" for f in FIELDS}, "id": f"I{n}", "error_type": "term", "error_step": "both",
             "note": "draft", "annotator": a} for n, a in enumerate(annotators)]
    cl.write_sheet(path, FIELDS, rows)


def answers(*keys):
    it = iter(keys)
    return lambda prompt="": next(it)


def annotators(path):
    return [r["annotator"] for r in cl.read_sheet(path)[1]]


def test_yes_marks_only_draft_rows_and_leaves_others_alone(tmp_path):
    p = tmp_path / "s.tsv"
    make(p)
    cl.run(p, "zeynep", ask=answers("y", "y"), out=lambda *a: None)
    assert annotators(p) == ["zeynep", "zeynep", "gorkem", ""]


def test_edit_replaces_labels_after_validation(tmp_path):
    p = tmp_path / "s.tsv"
    make(p, ("ai_draft",))
    cl.run(p, "zeynep", ask=answers("e", "huh", "direct", "bad", "term, role", "A new note"), out=lambda *a: None)
    row = cl.read_sheet(p)[1][0]
    assert (row["error_step"], row["error_type"], row["note"], row["annotator"]) == (
        "direct", "term,role", "A new note", "zeynep")


def test_skip_keeps_draft_and_quit_saves(tmp_path):
    p = tmp_path / "s.tsv"
    make(p)
    res = cl.run(p, "zeynep", ask=answers("y", "q"), out=lambda *a: None)
    assert res == {"left": 1} and annotators(p)[:2] == ["zeynep", "ai_draft"]
    res = cl.run(p, "zeynep", ask=answers("s"), out=lambda *a: None)
    assert res == {"left": 1}


def test_undo_restores_the_draft(tmp_path):
    p = tmp_path / "s.tsv"
    make(p, ("ai_draft", "ai_draft"))
    cl.run(p, "zeynep", ask=answers("y", "u", "s", "s"), out=lambda *a: None)
    assert annotators(p) == ["ai_draft", "ai_draft"]
