"""Tests for src/eval/kappa.py and src/eval/calibration.py."""
import json

import pytest

from src.eval import calibration as C
from src.eval.kappa import agreement, cohen_kappa, kappa_ci

D, P = "nllb600m_direct", "nllb600m_pivot_en"


# ------------------------------------------------------------------ kappa

def test_kappa_matches_worked_example():
    # Plan v5, appendix E: 45 A/A, 15 A/B, 10 B/A, 30 B/B -> p_o 0.75, p_e 0.51, kappa 0.24/0.49
    human = ["A"] * 60 + ["B"] * 40
    judge = ["A"] * 45 + ["B"] * 15 + ["A"] * 10 + ["B"] * 30
    assert agreement(human, judge) == pytest.approx(0.75)
    assert cohen_kappa(human, judge) == pytest.approx(0.24 / 0.49)


def test_kappa_edge_cases():
    assert cohen_kappa(["A", "B", "tie"], ["A", "B", "tie"]) == pytest.approx(1.0)
    assert cohen_kappa(["A", "A"], ["A", "A"]) == 1.0          # one label everywhere
    assert cohen_kappa(["A", "B", "A", "B"], ["B", "A", "B", "A"]) == pytest.approx(-1.0)
    assert cohen_kappa([], []) is None
    with pytest.raises(ValueError):
        cohen_kappa(["A"], ["A", "B"])


def test_kappa_ci_is_deterministic_and_contains_estimate():
    human = ["A"] * 60 + ["B"] * 40
    judge = ["A"] * 45 + ["B"] * 15 + ["A"] * 10 + ["B"] * 30
    ci = kappa_ci(human, judge, n_resamples=300)
    assert ci == kappa_ci(human, judge, n_resamples=300)
    assert ci[0] <= cohen_kappa(human, judge) <= ci[1]


# ------------------------------------------------------------------ mapping and judges

def test_mapping_is_seeded_swapped_and_balanced():
    ids = [f"LD{i:06d}LD" for i in range(200)]
    m = C.make_mapping(ids, D, P)
    assert m == C.make_mapping(list(reversed(ids)), D, P)
    for i in ids:
        assert {m["round1"][i]["A"], m["round1"][i]["B"]} == {D, P}
        assert m["round2"][i] == {"A": m["round1"][i]["B"], "B": m["round1"][i]["A"]}
        assert m["round3"][i] == m["round1"][i]
    first_direct = sum(m["round1"][i]["A"] == D for i in ids)
    assert 70 < first_direct < 130


def make_mapping_fixed():
    return {"systems": [D, P],
            "round1": {"x": {"A": D, "B": P}, "y": {"A": P, "B": D}, "z": {"A": D, "B": P}},
            "round2": {"x": {"A": P, "B": D}, "y": {"A": D, "B": P}, "z": {"A": P, "B": D}}}


def test_judge_decisions_detect_position_flips():
    m = make_mapping_fixed()
    r1 = [{"id": "x", "verdict": "A"}, {"id": "y", "verdict": "A"}, {"id": "z", "verdict": "tie"}]
    # x: direct wins both times (A then B). y: A both times -> pivot then direct -> flip. z: tie twice.
    r2 = [{"id": "x", "verdict": "B"}, {"id": "y", "verdict": "A"}, {"id": "z", "verdict": "Tie"}]
    decisions, stats = C.judge_decisions(r1, r2, m)
    assert decisions == {"x": D, "y": "review", "z": "tie"}
    assert stats["position_flips"] == 1 and stats["position_flip_rate"] == pytest.approx(1 / 3)
    assert C.to_system("nonsense", m["round1"]["x"]) == "review"


def test_council_needs_a_strict_majority():
    votes = {"gemini": {"x": D, "y": D, "z": "tie"},
             "groq": {"x": D, "y": P, "z": "review"},
             "ollama": {"x": P, "y": "tie", "z": D}}
    assert C.council(votes) == {"x": D, "y": "review", "z": "review"}


# ------------------------------------------------------------------ humans and report

def test_human_reference_uses_round1_mapping_and_double_labels():
    m = make_mapping_fixed()
    labels = [{"id": "x", "labeler": "batuhan", "choice": "A", "note": ""},
              {"id": "y", "labeler": "mert", "choice": "B", "note": ""},     # y: B = direct
              {"id": "y", "labeler": "zeynep", "choice": "B", "note": ""},
              {"id": "z", "labeler": "gorkem", "choice": "A", "note": ""},
              {"id": "z", "labeler": "batuhan", "choice": "tie", "note": "close"}]
    ref, pairs, disagreements = C.human_reference(labels, m)
    assert ref == {"x": D, "y": D}
    assert pairs == [(D, D), (D, "tie")]
    assert disagreements[0]["id"] == "z" and disagreements[0]["notes"]["batuhan"] == "close"


def test_report_end_to_end(tmp_path):
    ids = [f"I{i:03d}" for i in range(40)]
    m = C.make_mapping(ids, D, P)
    jdir = tmp_path / "judge" / C.comparison_name(D, P)
    jdir.mkdir(parents=True)
    (jdir / "mapping.json").write_text(json.dumps(m), encoding="utf-8")

    def verdict(item, rnd, winner):
        return "A" if m[rnd][item]["A"] == winner else "B"
    truth = {i: (D if k % 3 else P) for k, i in enumerate(ids)}
    for judge, noise in (("gemini", 0), ("groq", 4)):
        (jdir / judge).mkdir()
        for rnd in ("round1", "round2"):
            lines = []
            for k, i in enumerate(ids):
                w = truth[i] if k >= noise else (P if truth[i] == D else D)
                lines.append(json.dumps({"id": i, "verdict": verdict(i, rnd, w)}))
            (jdir / judge / f"{rnd}.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    labels = tmp_path / "labels.tsv"
    rows = ["id\tlabeler\tchoice\tnote"] + [f"{i}\tbatuhan\t{verdict(i, 'round1', truth[i])}\t" for i in ids]
    labels.write_text("\n".join(rows) + "\n", encoding="utf-8")

    result, disagreement_rows = C.report(jdir, labels, ["gemini", "groq", "ollama"])
    assert set(result["judges"]) == {"gemini", "groq"}                  # ollama has no files: skipped
    assert result["judges"]["gemini"]["vs_human"]["all_labels"]["kappa"] == pytest.approx(1.0)
    assert result["judges"]["groq"]["vs_human"]["all_labels"]["kappa"] < 1.0
    assert result["judges"]["gemini"]["position_flips"] == 0
    assert "gemini|groq" in result["inter_judge"] and "council" in result
    assert {r["id"] for r in disagreement_rows} == set(ids[:4])


# ------------------------------------------------------------------ sheets

def test_assign_gives_25_plus_overlap_and_20_double_items():
    ids = [f"C{i:03d}" for i in range(100)]
    out = C.assign(ids)
    assert all(len(v) == 30 for v in out.values())
    counts = {}
    for v in out.values():
        for i in v:
            counts[i] = counts.get(i, 0) + 1
    assert set(counts) == set(ids) and sum(c == 2 for c in counts.values()) == 20
    assert all(len(set(v)) == len(v) for v in out.values())
    assert out == C.assign(list(reversed(ids)))
    with pytest.raises(ValueError):
        C.assign(ids[:50])


def test_sheets_hide_reference_and_collect_validates(tmp_path):
    ids = ["a", "b"]
    m = C.make_mapping(ids, D, P)
    rows = {i: {"id": i, "kk": "қ", "en": "e", "ru": "р", "tr": "REFERENCE"} for i in ids}
    hyps = {D: {"a": "direct a", "b": "direct b"}, P: {"a": "pivot a", "b": "pivot b"}}
    C.write_sheets({"batuhan": ids}, rows, hyps, m, tmp_path / "sheets")
    text = (tmp_path / "sheets" / "batuhan.tsv").read_text(encoding="utf-8")
    assert "REFERENCE" not in text and D not in text and P not in text
    a_text = hyps[m["round1"]["a"]["A"]]["a"]
    assert f"a\tқ\te\tр\t{a_text}\t" in text

    filled = text.replace("\t\t\n", "\tA\t\n", 1)
    (tmp_path / "sheets" / "batuhan.tsv").write_text(filled, encoding="utf-8")
    assert C.collect(tmp_path / "sheets", tmp_path / "labels.tsv") == 1
    (tmp_path / "sheets" / "batuhan.tsv").write_text(filled.replace("\tA\t", "\tmaybe\t"), encoding="utf-8")
    with pytest.raises(ValueError, match="choice"):
        C.collect(tmp_path / "sheets", tmp_path / "labels.tsv")
