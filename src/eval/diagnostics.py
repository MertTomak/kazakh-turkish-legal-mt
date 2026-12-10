"""Meaning checks that BLEU and chrF++ cannot see.

For the hand-verified diagnostic set (data/diagnostic/negation_modality.tsv)
we check three things in each Turkish system output:

* negation kept   - the source says "must NOT", the output must also be negative
* obligation kept - the source says "must" (тиіс, міндетті), the output must too
* numbers kept    - article numbers, dates and amounts must not change

The checks are rule-based (regular expressions). Rules can miss paraphrases,
so pattern_quality() measures how often the rules fire on the human reference
translations. That number is reported next to the results as the ceiling of
the check.

Diagnostic TSV columns: id, has_negation, has_obligation, numbers, ref_ok, note
(written by src/data/diagnostic_candidates.py: numbers = the source's numbers joined by ";",
thousand groups merged and leading zeros removed, the same normalization as numbers() below;
ref_ok = 1 when a team member confirmed that the Turkish reference keeps the meaning).
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

# Turkish negation. Suffix rules anchor on verb endings to avoid common
# false positives such as "madde" (article) or "uygulanmasına".
NEGATION_PATTERNS = [
    r"\b(değil\w*|yok\w*|hiçbir|olmaksızın)\b",
    r"\w+m[ae]z(l[ae]r)?(d[ıi]r)?\b",                 # yapamaz, uygulanmaz(lar)
    r"\w+m[ae]y(?:[ae]n|[ae]c[ae]k|[ıiuü]p|[ae]r[ae]k|[ıiuü]z)\w*",  # olmayan, edilmeyecek (not "yapmaya")
    r"\w+m[ae]d[ıiuü]\w*",                            # yapmadı, olmadığı
    r"\w+m[ae]m[ıiuü]ş\w*",                           # yapmamış
    r"\w+m[ae]m[ae]l[ıi]\w*",                          # yapmamalı(dır)
    r"\w+m[ae]s[ıi]n\b",                              # yapmasın
    r"\w+m[ae]ks[ıi]z[ıi]n\b",                        # yapmaksızın
]

# Turkish obligation / necessity.
OBLIGATION_PATTERNS = [
    r"\b(?!temel)\w+m[ae]l[ıi](d[ıi]r|yd[ıi])?\b",    # yapmalı(dır), not "temeli"
    r"\b(zorunlu\w*|zorunda\w*|mecbur\w*|yükümlü\w*|gerek(?!çe)\w*|şarttır)\b",  # not "gerekçe", "şartlar"
]

_NEG_RE = re.compile("|".join(NEGATION_PATTERNS), re.IGNORECASE)
_OBL_RE = re.compile("|".join(OBLIGATION_PATTERNS), re.IGNORECASE)
_DIGITS_RE = re.compile(r"\d+")
# Same normalization as src/data/clean.py: "14,000", "14.000" and "14 000" are one number.
_GROUPED_NUMBER_RE = re.compile(r"(?<!\d)\d{1,3}(?:[ .,  ]\d{3})+(?!\d)")


def has_negation(text: str) -> bool:
    return bool(_NEG_RE.search(text))


def has_obligation(text: str) -> bool:
    return bool(_OBL_RE.search(text))


def numbers(text: str) -> set[str]:
    """Numbers in text: thousand groups merged, leading zeros removed ("1 000" -> "1000", "05" -> "5")."""
    text = _GROUPED_NUMBER_RE.sub(lambda m: re.sub(r"\D", "", m.group()), text)
    return {d.lstrip("0") or "0" for d in _DIGITS_RE.findall(text)}


def load_diagnostic_set(path: str | Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    for row in rows:
        row["has_negation"] = row["has_negation"].strip() == "1"
        row["has_obligation"] = row["has_obligation"].strip() == "1"
        row["ref_ok"] = row["ref_ok"].strip() == "1"
        row["numbers"] = {n for n in re.split(r"[;\s]+", row.get("numbers") or "") if n}
    return rows


def _rate(flags: list[bool]) -> float | None:
    return sum(flags) / len(flags) if flags else None


def diagnose(hyp_by_id: dict[str, str], diag_rows: list[dict]) -> dict:
    """Share of diagnostic items whose meaning survives in the system output.

    Only items with ref_ok = 1 are used, and only items present in hyp_by_id.
    """
    rows = [r for r in diag_rows if r["ref_ok"] and r["id"] in hyp_by_id]
    neg = [has_negation(hyp_by_id[r["id"]]) for r in rows if r["has_negation"]]
    obl = [has_obligation(hyp_by_id[r["id"]]) for r in rows if r["has_obligation"]]
    num = [numbers(hyp_by_id[r["id"]]) == r["numbers"] for r in rows if r["numbers"]]
    return {
        "negation_kept": _rate(neg),
        "obligation_kept": _rate(obl),
        "number_match": _rate(num),
        "n_negation": len(neg),
        "n_obligation": len(obl),
        "n_numbers": len(num),
    }


def pattern_quality(ref_by_id: dict[str, str], diag_rows: list[dict]) -> dict:
    """How well the rules work on human references (the ceiling of diagnose)."""
    return diagnose(ref_by_id, diag_rows)
