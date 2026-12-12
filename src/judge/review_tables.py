"""Reading tables for people: judge-vs-human disagreements and raw material for the error analysis.

    python -m src.judge.review_tables disagreements   # -> results/calibration/disagreements_readable.md
    python -m src.judge.review_tables error-analysis  # -> results/error_analysis.tsv (annotation columns empty)

`disagreements` takes the human labels (data/calibration/labels.tsv, from `calibration collect`) and
lists every item where a judge decision differs from the human decision, with the source, both
translations under their system names, the human note and each judge's round-1 and round-2 reason.

`error-analysis` selects test sentences worth reading (a meaning check that one route kept and the
other lost, and the largest sentence-level chrF++ gaps) and writes them with the English middle step of the
pivot, so a reader can tell in which step an error appeared. The columns `error_type`, `error_step`,
`note` and `annotator` are left empty for the people who read the items.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from sacrebleu.metrics import CHRF

from src.eval import calibration as cal
from src.eval import diagnostics as dg
from src.eval.evaluate import load_split, read_predictions

DIRECT, PIVOT = "nllb600m_direct", "nllb600m_pivot_en"
JUDGE_NAMES = {"gemini": "J1 Gemini", "groq": "J2 Groq", "ollama": "J3 Ollama"}
ANNOTATION_COLUMNS = ["error_type", "error_step", "note", "annotator"]


def _read_jsonl(path: Path) -> dict[str, dict]:
    if not path.exists():
        return {}
    return {r["id"]: r for r in map(json.loads, path.read_text(encoding="utf-8").splitlines()) if r.get("id")}


def kind(human: str, judge: str) -> str:
    """How a judge differs from the human decision."""
    soft = (cal.TIE, cal.REVIEW)
    if human in soft and judge in soft:
        return "tie vs review"
    if judge in soft:
        return "judge undecided"
    if human in soft:
        return "human undecided"
    return "opposite system"


def disagreement_items(judge_dir: Path, labels_path: Path, judges: list[str], data_dir: str, pred_dir: str):
    result, rows = cal.report(judge_dir, labels_path, judges)
    mapping = json.loads((judge_dir / "mapping.json").read_text(encoding="utf-8"))
    test = {r["id"]: r for r in load_split(data_dir, "test")}
    order = [r["id"] for r in load_split(data_dir, "test")]
    hyps = {s: dict(zip(order, read_predictions(Path(pred_dir) / f"{s}__seed0__test.txt"))) for s in (DIRECT, PIVOT)}
    labels = cal.load_labels(labels_path)
    notes: dict[str, list[tuple[str, str, str]]] = {}
    for r in labels:
        notes.setdefault(r["id"], []).append((r["labeler"], cal.to_system(r["choice"], mapping["round1"][r["id"]]),
                                              r.get("note", "")))
    reasons = {j: [_read_jsonl(judge_dir / j / f"round{n}.jsonl") for n in (1, 2)] for j in judges}
    out = []
    for row in rows:
        item = row["id"]
        out.append({"row": row, "test": test[item], "direct": hyps[DIRECT][item], "pivot": hyps[PIVOT][item],
                    "notes": notes.get(item, []),
                    "reasons": {j: [reasons[j][n].get(item, {}).get("reason", "") for n in (0, 1)] for j in judges},
                    "judges": [j for j in judges if row.get(j) not in (None, "")]})
    return result, out


def short(system: str) -> str:
    return {DIRECT: "direct", PIVOT: "pivot", cal.TIE: "tie", cal.REVIEW: "review"}.get(system, system or "-")


def write_disagreements(result: dict, items: list[dict], out_dir: Path, judges: list[str]) -> Path:
    counts: dict[str, Counter] = {j: Counter() for j in judges}
    for it in items:
        for j in judges:
            v = it["row"].get(j)
            if v not in (None, "") and v != it["row"]["human"]:
                counts[j][kind(it["row"]["human"], v)] += 1
    lines = ["# Judge vs human disagreements", "",
             f"{result['human']['n_items']} human-labelled items; {len(items)} where at least one judge differs "
             "from the human decision. Systems are shown by name; the humans saw only A and B.", "",
             "| Judge | opposite system | judge undecided | human undecided | tie vs review |", "|---|---:|---:|---:|---:|"]
    for j in judges:
        c = counts[j]
        lines.append(f"| {JUDGE_NAMES.get(j, j)} | {c['opposite system']} | {c['judge undecided']} | "
                     f"{c['human undecided']} | {c['tie vs review']} |")
    lines += ["", "*opposite system* means the judge picked the other system than the human; those are the items "
              "to read first.", ""]
    order = {"opposite system": 0, "human undecided": 1, "judge undecided": 2, "tie vs review": 3}
    def worst(it):
        return min((order[kind(it["row"]["human"], it["row"][j])] for j in judges
                    if it["row"].get(j) not in (None, "") and it["row"][j] != it["row"]["human"]), default=9)
    for it in sorted(items, key=lambda x: (worst(x), x["row"]["id"])):
        row, t = it["row"], it["test"]
        lines += [f"## {row['id']}", "",
                  f"**Human:** {short(row['human'])}  |  " + "  |  ".join(
                      f"**{JUDGE_NAMES.get(j, j)}:** {short(row.get(j))}" for j in judges) +
                  f"  |  **Council:** {short(row.get('council'))}", "",
                  f"- KK: {t['kk']}", f"- EN: {t['en']}", f"- RU: {t['ru']}", f"- TR reference: {t['tr']}",
                  f"- direct: {it['direct']}", f"- pivot: {it['pivot']}"]
        for labeler, system, note in it["notes"]:
            lines.append(f"- human ({labeler}): {short(system)}" + (f" — {note}" if note else ""))
        for j in judges:
            if row.get(j) not in (None, "") and row[j] != row["human"]:
                r1, r2 = it["reasons"][j]
                lines.append(f"- {JUDGE_NAMES.get(j, j)} ({kind(row['human'], row[j])}): round 1: {r1} / round 2: {r2}")
        lines.append("")
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "disagreements_readable.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return path


def error_analysis_rows(data_dir: str, pred_dir: str, diag_path: str, judge_dir: Path, judges: list[str],
                        per_gap: int = 20) -> list[dict]:
    test = load_split(data_dir, "test")
    order = [r["id"] for r in test]
    by_id = {r["id"]: r for r in test}
    hyp = {s: dict(zip(order, read_predictions(Path(pred_dir) / f"{s}__seed0__test.txt"))) for s in (DIRECT, PIVOT)}
    middle = dict(zip(order, read_predictions(Path(pred_dir) / f"{PIVOT}__seed0__test.en.txt")))
    chrf = CHRF(word_order=2)
    score = {s: {i: chrf.sentence_score(hyp[s][i], [by_id[i]["tr"]]).score for i in order} for s in hyp}
    why: dict[str, list[str]] = {}
    for d in dg.load_diagnostic_set(diag_path):
        i = d["id"]
        if not d["ref_ok"] or i not in hyp[DIRECT]:
            continue
        checks = []
        if d["has_negation"]:
            checks.append(("negation", dg.has_negation))
        if d["has_obligation"]:
            checks.append(("obligation", dg.has_obligation))
        if d["numbers"]:
            checks.append(("numbers", lambda text, n=d["numbers"]: dg.numbers(text) == n))
        for name, fn in checks:
            kd, kp = fn(hyp[DIRECT][i]), fn(hyp[PIVOT][i])
            if kd != kp:
                why.setdefault(i, []).append(f"{name} kept only by {'direct' if kd else 'pivot'}")
    gap = sorted(order, key=lambda i: score[PIVOT][i] - score[DIRECT][i])
    for i in gap[:per_gap]:
        why.setdefault(i, []).append("direct much better by chrF++")
    for i in gap[-per_gap:]:
        why.setdefault(i, []).append("pivot much better by chrF++")
    decisions = {}
    for j in judges:
        jd = judge_dir / j
        if (jd / "round1.jsonl").exists() and (jd / "round2.jsonl").exists():
            decisions[j], _ = cal.judge_decisions(cal.read_jsonl(jd / "round1.jsonl"), cal.read_jsonl(jd / "round2.jsonl"),
                                                  json.loads((judge_dir / "mapping.json").read_text(encoding="utf-8")))
    council = cal.council(decisions) if len(decisions) >= 2 else {}
    rows = []
    for i in order:
        if i not in why:
            continue
        r = by_id[i]
        rows.append({"id": i, "selected_because": "; ".join(why[i]), "kk": r["kk"], "en_witness": r["en"],
                     "pivot_en_step": middle[i], "tr_reference": r["tr"], "direct_tr": hyp[DIRECT][i],
                     "pivot_tr": hyp[PIVOT][i], "chrfpp_direct": round(score[DIRECT][i], 1),
                     "chrfpp_pivot": round(score[PIVOT][i], 1),
                     **{f"judge_{j}": decisions.get(j, {}).get(i, "") for j in judges},
                     "council": council.get(i, ""), **{c: "" for c in ANNOTATION_COLUMNS}})
    return rows


def write_error_analysis(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["disagreements", "error-analysis"])
    p.add_argument("--judges", nargs="*", default=["gemini", "groq", "ollama"])
    p.add_argument("--judge-root", default="results/judge")
    p.add_argument("--labels", default="data/calibration/labels.tsv")
    p.add_argument("--data-dir", default="data/clean")
    p.add_argument("--pred-dir", default="results/predictions")
    p.add_argument("--diagnostic", default="data/diagnostic/negation_modality.tsv")
    p.add_argument("--out-dir", default="results/calibration")
    p.add_argument("--out", default="results/error_analysis.tsv")
    p.add_argument("--per-gap", type=int, default=20, help="items per direction of the largest chrF++ gaps")
    args = p.parse_args(argv)
    judge_dir = Path(args.judge_root) / cal.comparison_name(DIRECT, PIVOT)
    if args.command == "disagreements":
        result, items = disagreement_items(judge_dir, Path(args.labels), args.judges, args.data_dir, args.pred_dir)
        print(f"{len(items)} items -> {write_disagreements(result, items, Path(args.out_dir), args.judges)}")
    else:
        rows = error_analysis_rows(args.data_dir, args.pred_dir, args.diagnostic, judge_dir, args.judges, args.per_gap)
        write_error_analysis(rows, Path(args.out))
        print(f"{len(rows)} items -> {args.out}")


if __name__ == "__main__":
    main()
