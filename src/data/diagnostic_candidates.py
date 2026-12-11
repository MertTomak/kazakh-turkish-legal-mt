"""Diagnostic set: negation, obligation and numbers (plan v5, sections 5 and 7).

Step 1, select ~200 candidates from test.jsonl.gz and write a sheet to label by hand:
    python -m src.data.diagnostic_candidates select
  -> data/diagnostic/candidates.tsv
     The sug_* columns are automatic hints from the English witness. Fill in
     has_negation, has_obligation, ref_ok (1/0) and note yourself.

Step 2, check the sheet and write the final labels:
    python -m src.data.diagnostic_candidates finalize
  -> data/diagnostic/negation_modality.tsv  (id, has_negation, has_obligation, numbers, ref_ok, note)

Step 3, measure the Turkish patterns that the evaluation uses (src/eval/diagnostics.py)
on the references:
    python -m src.data.diagnostic_candidates measure
  -> data/diagnostic/pattern_precision.json

Label meaning:
  has_negation   the source sentence (checked through English) negates or prohibits something
  has_obligation the source sentence states a duty ("shall", "must", "is obliged")
  ref_ok         the Turkish reference keeps that negation / obligation and the numbers
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import re
from pathlib import Path

from src.data.clean import lower, number_mismatch, numbers, read_jsonl

DIAG_DIR = Path("data/diagnostic")
CANDIDATES = DIAG_DIR / "candidates.tsv"
LABELS = DIAG_DIR / "negation_modality.tsv"
LABEL_COLUMNS = ["id", "has_negation", "has_obligation", "numbers", "ref_ok", "note"]

# ---------------------------------------------------------------- Kazakh cues
# negation: "емес", "жоқ", or a verb with the negative suffix -ма/-ме/-ба/-бе/-па/-пе
# followed by a typical ending (-йды, -у, -ған, -са, -сқа, -стан, -ңыз ...)
KK_NEGATION = re.compile(
    r"\b(?:емес\w*|жоқ\w*)\b"
    r"|\b\w+?(?:ма|ме|ба|бе|па|пе)"
    r"(?:й(?:ды|ді|тын|тін|ынша|інше|мын|мін)|у(?:ға|ге|ы|і|ына|іне|да|де|)?|ған\w*|ген\w*"
    r"|са(?:\w*)|се(?:\w*)|сқа|ске|стан|стен|ңыз|ңдар)\b"
)
# words that only look like a negative suffix: "басқа" (other), "немесе" (or),
# "қарамастан" (regardless of), "қамау-" (arrest, detention)
KK_NEGATION_EXCLUDE = {"басқа", "басқаға", "басқасы", "немесе", "қарамастан"}
KK_NEGATION_EXCLUDE_PREFIXES = ("қамау",)
KK_OBLIGATION = re.compile(r"\b(?:тиіс|міндетт\w*|қажет\w*|керек\w*)\b")

# ---------------------------------------------------------------- English hints
EN_NEGATION = re.compile(
    r"\b(?:not|no|never|neither|nor|none|cannot|without|prohibited|forbidden|shall\s+not|may\s+not)\b|n't\b",
    re.I)
EN_OBLIGATION = re.compile(
    r"\b(?:shall|must|obliged|obligated|obligation|required|mandatory|obligatory|has\s+to|have\s+to|"
    r"is\s+to\s+be|are\s+to\s+be|duty|duties)\b", re.I)

# ---------------------------------------------------------------- Turkish patterns
# Used only for the sug_ref_ok hint in the candidate sheet. The evaluation uses the
# patterns in src/eval/diagnostics.py, and `measure` scores those.
TR_NEGATION_PATTERNS = [
    r"\bdeğil\w*",
    r"\byok(?:tur|tu|sa|ken)?\b",
    r"\bolmayan\w*",
    r"\bolmaksızın\b",
    r"\bhiçbir\b",
    r"\bhariç\w*",
    r"\w+m[ae]z\b|\w+m[ae]z(?:lar|ler|sa|se|dı|di)\w*",          # -maz/-mez (aorist)
    r"\w+m[ae]y(?:an|en|acak|ecek|abil|ebil|ıp|ip|ın|in)\w*",     # -mayan, -meyecek, -mayıp ...
    r"\w+m[ae]d(?:an|en|ı|i|ığ|iğ)\w*",                            # -madan, -medi, -madığı
    r"\w+m[ae]m(?:ak|ek|ış|iş|as|es|al|el)\w*",                    # -mamak, -memiş, -maması, -mamalı
    r"\w+m[ae]s[ıi]n\b",                                           # -masın (negative imperative)
    r"\w+m[ae]ks[ıi]z[ıi]n\b",                                     # -maksızın
    r"\w+m[ıiuü]yor\w*",                                           # -mıyor
]
TR_OBLIGATION_PATTERNS = [
    r"\w{2,}m[ae]l[ıi](?:d[ıi]r|ys[ae]|\b)",                       # -malı/-meli(dir)
    r"\bzorunlu\w*",
    r"\bzorunda\w*",
    r"\bgerek(?!çe)\w*",                                           # gerekir, gerekli; not "gerekçe" (justification)
    r"\bmecbur\w*",
    r"\byükümlü\w*",
    r"\bşarttır\b",
]
TR_OBLIGATION_EXCLUDE = {"temeli", "kemali", "cemali"}
TR_NEGATION_RE = re.compile("|".join(TR_NEGATION_PATTERNS))
TR_OBLIGATION_RE = re.compile("|".join(TR_OBLIGATION_PATTERNS))


def kk_negation_cues(text: str) -> list[str]:
    return [m.group() for m in KK_NEGATION.finditer(lower(text, "kk"))
            if m.group() not in KK_NEGATION_EXCLUDE and not m.group().startswith(KK_NEGATION_EXCLUDE_PREFIXES)]


def kk_obligation_cues(text: str) -> list[str]:
    return [m.group() for m in KK_OBLIGATION.finditer(lower(text, "kk"))]


def tr_has_negation(text: str) -> bool:
    return TR_NEGATION_RE.search(lower(text, "tr")) is not None


def tr_has_obligation(text: str) -> bool:
    return any(m.group() not in TR_OBLIGATION_EXCLUDE for m in TR_OBLIGATION_RE.finditer(lower(text, "tr")))


def number_match(src_kk: str, hyp_tr: str) -> bool:
    """True when the Turkish text keeps every number of the Kazakh source and adds none."""
    a, b = number_mismatch(src_kk, "kk", hyp_tr, "tr")
    return not a and not b


# ---------------------------------------------------------------------- select


def select(test_rows: list[dict], n_neg: int, n_obl: int, n_num: int, seed: int,
           max_tokens: int) -> list[dict]:
    rng = random.Random(seed)
    pools = {"neg": [], "obl": [], "num": []}
    for r in test_rows:
        if len(r["kk"].split()) > max_tokens:
            continue
        if kk_negation_cues(r["kk"]):
            pools["neg"].append(r)
        if kk_obligation_cues(r["kk"]):
            pools["obl"].append(r)
        if numbers(r["kk"]):
            pools["num"].append(r)
    chosen: dict[str, dict] = {}
    for key, n in (("neg", n_neg), ("obl", n_obl), ("num", n_num)):
        pool = [r for r in pools[key] if r["id"] not in chosen]
        for r in rng.sample(pool, min(n, len(pool))):
            chosen[r["id"]] = r
    print({k: len(v) for k, v in pools.items()}, "->", len(chosen), "candidates")
    return sorted(chosen.values(), key=lambda r: r["id"])


def write_candidates(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    cols = ["id", "kk_negation_cues", "kk_obligation_cues", "numbers",
            "sug_negation", "sug_obligation", "sug_ref_ok",
            "has_negation", "has_obligation", "ref_ok", "note", "kk", "en", "tr"]
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(cols)
        for r in rows:
            neg = bool(EN_NEGATION.search(r["en"]))
            obl = bool(EN_OBLIGATION.search(r["en"]))
            ref_ok = ((not neg or tr_has_negation(r["tr"])) and (not obl or tr_has_obligation(r["tr"]))
                      and number_match(r["kk"], r["tr"]))
            w.writerow([r["id"], " ".join(kk_negation_cues(r["kk"])), " ".join(kk_obligation_cues(r["kk"])),
                        ";".join(sorted(numbers(r["kk"]), key=lambda x: (len(x), x))),
                        int(neg), int(obl), int(ref_ok), "", "", "", "", r["kk"], r["en"], r["tr"]])


# -------------------------------------------------------------------- finalize


def read_tsv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def finalize(candidates: Path, out: Path) -> int:
    rows = read_tsv(candidates)
    missing = [r["id"] for r in rows
               if any(r[c].strip() not in ("0", "1") for c in ("has_negation", "has_obligation", "ref_ok"))]
    if missing:
        raise SystemExit(f"{len(missing)} rows are not labelled yet (need 0/1), e.g. {missing[:5]}")
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(LABEL_COLUMNS)
        for r in rows:
            w.writerow([r["id"], r["has_negation"].strip(), r["has_obligation"].strip(),
                        r["numbers"], r["ref_ok"].strip(), r["note"].strip()])
    agree = {c: sum(r[f"sug_{c}"] == r[k].strip() for r in rows) / len(rows)
             for c, k in (("negation", "has_negation"), ("obligation", "has_obligation"), ("ref_ok", "ref_ok"))}
    print(f"wrote {len(rows)} labels to {out}; agreement of automatic hints with labels: "
          + ", ".join(f"{k}={v:.2f}" for k, v in agree.items()))
    return len(rows)


# ---------------------------------------------------------------------- measure


def _prf(pred: list[bool], gold: list[bool]) -> dict:
    tp = sum(p and g for p, g in zip(pred, gold))
    fp = sum(p and not g for p, g in zip(pred, gold))
    fn = sum(g and not p for p, g in zip(pred, gold))
    return {"tp": tp, "fp": fp, "fn": fn,
            "precision": round(tp / (tp + fp), 3) if tp + fp else None,
            "recall": round(tp / (tp + fn), 3) if tp + fn else None}


def measure(labels: Path, test_path: Path) -> dict:
    """Evaluation patterns on the Turkish references. Gold = label is 1 and the reference keeps it (ref_ok=1)."""
    from src.eval.diagnostics import has_negation, has_obligation  # noqa: PLC0415

    test = {r["id"]: r for r in read_jsonl(test_path)}
    rows = [r for r in read_tsv(labels) if r["id"] in test]
    usable = [r for r in rows if r["ref_ok"] == "1" or (r["has_negation"] == "0" and r["has_obligation"] == "0")]
    refs = [test[r["id"]]["tr"] for r in usable]
    result = {
        "n_labelled": len(rows),
        "n_used": len(usable),
        "patterns": "src/eval/diagnostics.py",
        "negation": _prf([has_negation(t) for t in refs], [r["has_negation"] == "1" for r in usable]),
        "obligation": _prf([has_obligation(t) for t in refs], [r["has_obligation"] == "1" for r in usable]),
        "number_match_on_references": round(
            sum(number_match(test[r["id"]]["kk"], test[r["id"]]["tr"]) for r in rows) / len(rows), 3)
        if rows else None,
    }
    return result


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["select", "finalize", "measure"])
    ap.add_argument("--test", default="data/clean/test.jsonl.gz")
    ap.add_argument("--n-negation", type=int, default=80)
    ap.add_argument("--n-obligation", type=int, default=70)
    ap.add_argument("--n-numbers", type=int, default=50)
    ap.add_argument("--max-tokens", type=int, default=60)
    ap.add_argument("--seed", type=int, default=13)
    args = ap.parse_args(argv)

    if args.step == "select":
        rows = select(read_jsonl(args.test), args.n_negation, args.n_obligation, args.n_numbers,
                      args.seed, args.max_tokens)
        write_candidates(rows, CANDIDATES)
        print(f"wrote {CANDIDATES}")
    elif args.step == "finalize":
        finalize(CANDIDATES, LABELS)
    else:
        result = measure(LABELS, Path(args.test))
        with open(DIAG_DIR / "pattern_precision.json", "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
