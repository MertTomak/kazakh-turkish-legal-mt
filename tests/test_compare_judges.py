import json

from src.eval import calibration as cal
from src.judge import compare_judges as cj

COMP = cal.comparison_name("sysx", "sysy")
IDS = [f"i{k}" for k in range(6)]


def make_run(root, wins):
    """wins: round -> {id: system|tie|review}, stored as the displayed verdict."""
    mapping = cal.make_mapping(IDS, "sysx", "sysy")
    base = root / COMP
    (base / "gemini").mkdir(parents=True)
    (base / "mapping.json").write_text(json.dumps(mapping))
    for n, ws in wins.items():
        lines = []
        for i, w in ws.items():
            pos = mapping[f"round{n}"][i]
            v = w if w in ("tie", "review") else next(k for k, s in pos.items() if s == w)
            lines.append(json.dumps({"id": i, "verdict": v, "reason": ""}))
        (base / "gemini" / f"round{n}.jsonl").write_text("\n".join(lines) + "\n")


def test_compare_two_runs(tmp_path):
    x = {i: "sysx" for i in IDS}
    run_a = {1: x, 2: x}
    run_b_1 = dict(x, i0="sysy", i1="review")
    run_b_2 = dict(x, i0="sysy", i1="review", i2="sysy")  # i2 flips in b -> review
    make_run(tmp_path / "a", run_a)
    make_run(tmp_path / "b", {1: run_b_1, 2: run_b_2})
    la = cj.labels(tmp_path / "a", COMP, "gemini", [1, 2])
    lb = cj.labels(tmp_path / "b", COMP, "gemini", [1, 2])
    assert lb["i2"] == "review" and lb["i0"] == "sysy"
    res = cj.compare(la, lb)
    assert res == {"n": 6, "same": 3, "both_decided": 4, "same_when_both_decided": 3}
    only1 = cj.compare(cj.labels(tmp_path / "a", COMP, "gemini", [1]), cj.labels(tmp_path / "b", COMP, "gemini", [1]))
    assert only1["same"] == 4
