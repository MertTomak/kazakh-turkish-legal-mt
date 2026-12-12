import json

from src.eval import calibration as cal
from src.judge import summarize as sm

IDS = [f"i{k:02d}" for k in range(20)]
A, B = "sysx", "sysy"


def write_round(path, mapping, round_no, winners):
    """winners: id -> system | tie | review; stored as the displayed A/B verdict."""
    path.mkdir(parents=True, exist_ok=True)
    with open(path / f"round{round_no}.jsonl", "a", encoding="utf-8") as fh:
        for i, w in winners.items():
            pos = mapping[f"round{round_no}"][i]
            verdict = w if w in ("tie", "review") else next(k for k, v in pos.items() if v == w)
            fh.write(json.dumps({"id": i, "verdict": verdict, "reason": ""}) + "\n")


def setup(tmp_path):
    mapping = cal.make_mapping(IDS, A, B)
    comp = tmp_path / "root" / cal.comparison_name(A, B)
    comp.mkdir(parents=True)
    (comp / "mapping.json").write_text(json.dumps(mapping))
    return mapping, comp


def test_judge_stats_flips_conflicts_and_council(tmp_path):
    mapping, comp = setup(tmp_path)
    # gemini: prefers sysx everywhere, but flips on the first 4 items in round 2, reference changes 2 items
    g1 = {i: A for i in IDS}
    g2 = {i: (B if k < 4 else A) for k, i in enumerate(IDS)}
    g3 = {i: (B if k in (10, 11) else A) for k, i in enumerate(IDS)}
    for n, w in ((1, g1), (2, g2), (3, g3)):
        write_round(comp / "gemini", mapping, n, w)
    # groq and ollama: sysx wins every item in rounds 1 and 2
    for j in ("groq", "ollama"):
        for n in (1, 2):
            write_round(comp / j, mapping, n, {i: A for i in IDS})
    (comp / "gemini" / "judge_meta.json").write_text(json.dumps({"judge": "J1", "model": "m1", "vendor": "Google"}))

    result, _ = sm.summarize_pair(comp, tmp_path / "none.tsv", ["gemini", "groq", "ollama"])
    g = result["judges"]["gemini"]
    assert g["n"] == 20 and g["position_flips"] == 4
    assert abs(g["position_flip_rate"] - 0.2) < 1e-9
    assert g["wins"] == {A: 16, B: 0, "tie": 0, "review": 4}
    assert abs(g["review_share"] - 0.2) < 1e-9
    assert g["n_conflicts"] == 2 and g["n_round3"] == 20
    assert g["model"] == "m1" and g["judge_code"] == "J1"
    assert g["win_rate_of_decided"] == {A: 1.0, B: 0.0}
    assert result["judges"]["groq"]["position_flips"] == 0
    # council: groq and ollama beat gemini's reviews, so sysx wins all 20
    assert result["council"]["wins"] == {A: 20, B: 0, "tie": 0, "review": 0}
    assert result["inter_judge"]["groq|ollama"]["all_labels"]["agreement"] == 1.0


def test_summary_files_and_human_kappa(tmp_path):
    mapping, comp = setup(tmp_path)
    for j in ("gemini", "groq"):
        for n in (1, 2):
            write_round(comp / j, mapping, n, {i: A for i in IDS})
    labels = tmp_path / "labels.tsv"
    lines = ["id\tlabeler\tchoice\tnote"]
    for i in IDS[:10]:
        pos = mapping["round1"][i]
        choice = next(k for k, v in pos.items() if v == A)  # human also prefers sysx
        lines.append(f"{i}\tzeynep\t{choice}\t")
    labels.write_text("\n".join(lines) + "\n")
    out, csv_path = tmp_path / "summary.json", tmp_path / "rec" / "judge_summary.csv"
    sm.main(["--pairs", f"{A}:{B}", "--judges", "gemini", "groq", "--judge-root", str(tmp_path / "root"),
             "--labels", str(labels), "--out", str(out), "--csv", str(csv_path)])
    data = json.loads(out.read_text())[cal.comparison_name(A, B)]
    assert data["judges"]["gemini"]["vs_human"]["all_labels"]["n"] == 10
    header, *rows = csv_path.read_text().splitlines()
    assert header.startswith("judge,model,comparison,n_items")
    assert [r.split(",")[0] for r in rows] == ["gemini", "groq", "council"]


def test_missing_comparison_is_skipped(tmp_path):
    out = tmp_path / "s.json"
    sm.main(["--pairs", "a:b", "--judge-root", str(tmp_path), "--out", str(out), "--csv", str(tmp_path / "c.csv")])
    assert json.loads(out.read_text()) == {}
