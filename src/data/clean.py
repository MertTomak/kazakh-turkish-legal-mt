"""Cleaning pipeline for the KazParC legal subset (rules 1-8, plan section 4.2).

Every rule is a separate function ``rule_N(row, cfg) -> (action, detail)`` where
action is one of ``keep``, ``fix``, ``flag`` or ``drop``. Rules run in order; a row
that is dropped by rule N is not seen by later rules, so every removed row is
counted exactly once. Every non-``keep`` decision is written to
``data/clean/cleaning_log.csv`` as ``id, rule, action, detail``.

Usage:
    python -m src.data.clean --fit-thresholds   # once: fit bands on train+valid, draw histograms
    python -m src.data.clean                    # raw -> cleaned.jsonl.gz (+ dedup, + split)
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Callable, Iterable

import numpy as np
import yaml

KEEP, FIX, FLAG, DROP = "keep", "fix", "flag", "drop"
LANGS = ("kk", "tr", "en", "ru")
TRAIN_SPLITS = ("train", "valid")
SPLIT_ALIASES = {"validation": "valid", "dev": "valid", "val": "valid"}
FITTED_MARKER = "# --- fitted:"
# gzip because the full cleaned file is over GitHub's 100 MB limit
CLEANED_FILE = "cleaned.jsonl.gz"

# --------------------------------------------------------------------------- io


def open_text(path: str | Path, mode: str = "r"):
    """Open a UTF-8 text file; ``.gz`` files are (de)compressed transparently."""
    if str(path).endswith(".gz"):
        # mtime=0 keeps the compressed bytes (and so their SHA256) the same on every run
        if "w" in mode:
            raw = open(path, "wb")
            gz = gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0)
            return _ClosingTextWrapper(gz, raw)
        return gzip.open(path, mode + "t", encoding="utf-8")
    return open(path, mode, encoding="utf-8", newline="\n" if "w" in mode else None)


class _ClosingTextWrapper:
    """Text writer over a GzipFile that also closes the underlying file."""

    def __init__(self, gz, raw):
        import io  # noqa: PLC0415
        self._gz, self._raw = gz, raw
        self._text = io.TextIOWrapper(gz, encoding="utf-8", newline="\n")

    def write(self, s: str) -> int:
        return self._text.write(s)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self._text.close()
        self._raw.close()


def read_jsonl(path: str | Path) -> list[dict]:
    with open_text(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(rows: Iterable[dict], path: str | Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open_text(path, "w") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def load_config(path: str | Path = "configs/clean.yaml") -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def prepare_row(row: dict) -> dict:
    """Return a copy with all four languages present and a canonical ``official_split``."""
    out = dict(row)
    for lang in LANGS:
        out[lang] = out.get(lang) or ""
    split = str(out.get("official_split") or out.get("split") or "").lower()
    out["official_split"] = SPLIT_ALIASES.get(split, split)
    out.pop("split", None)
    out["id"] = str(out["id"])
    return out


# ------------------------------------------------------------------ text tools

_ZERO_WIDTH = dict.fromkeys(map(ord, "​‌‍⁠﻿­"), None)
_QUOTES = str.maketrans({
    "«": '"', "»": '"', "“": '"', "”": '"', "„": '"', "‟": '"', "″": '"',
    "‘": "'", "’": "'", "‚": "'", "‛": "'", "`": "'", "´": "'",
})
_SPACES = re.compile(r"\s+")


def normalise_text(text: str) -> str:
    """NFC, no zero-width characters, one kind of quote, single spaces."""
    text = unicodedata.normalize("NFC", text)
    text = text.translate(_ZERO_WIDTH).translate(_QUOTES)
    return _SPACES.sub(" ", text).strip()


def lower(text: str, lang: str) -> str:
    if lang == "tr":  # Turkish dotted/dotless i
        text = text.replace("İ", "i").replace("I", "ı")
    return text.lower()


# Latin acronyms and Roman numerals ("VII бөлім", "ЮНИСЕФ, UNFPA") are normal in Kazakh text
_LATIN_ACRONYM = re.compile(r"\b[A-Z][A-Z0-9]{0,7}\b")


def script_ratio(text: str, script: str) -> float:
    """Share of alphabetic characters whose Unicode name starts with ``script``.

    Upper-case Latin acronyms and Roman numerals are ignored for Cyrillic.
    """
    if script == "CYRILLIC":
        text = _LATIN_ACRONYM.sub(" ", text)
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    hits = sum(unicodedata.name(c, "").startswith(script) for c in letters)
    return hits / len(letters)


# Number words that may stand for a digit on the other side (exception list of rule 5).
# Exact tokens, plus month names that are matched as prefixes because of inflection.
NUMBER_WORDS = {
    "kk": {
        "бір": "1", "екі": "2", "үш": "3", "төрт": "4", "бес": "5", "алты": "6",
        "жеті": "7", "сегіз": "8", "тоғыз": "9", "он": "10", "жиырма": "20",
        "отыз": "30", "қырық": "40", "елу": "50", "алпыс": "60", "жетпіс": "70",
        "сексен": "80", "тоқсан": "90", "жүз": "100", "мың": "1000",
        "бірінші": "1", "екінші": "2", "үшінші": "3", "төртінші": "4", "бесінші": "5",
        "алтыншы": "6", "жетінші": "7", "сегізінші": "8", "тоғызыншы": "9", "оныншы": "10",
    },
    "tr": {
        "bir": "1", "iki": "2", "üç": "3", "dört": "4", "beş": "5", "altı": "6",
        "yedi": "7", "sekiz": "8", "dokuz": "9", "on": "10", "yirmi": "20",
        "otuz": "30", "kırk": "40", "elli": "50", "altmış": "60", "yetmiş": "70",
        "seksen": "80", "doksan": "90", "yüz": "100", "bin": "1000",
        "birinci": "1", "ikinci": "2", "üçüncü": "3", "dördüncü": "4", "beşinci": "5",
        "altıncı": "6", "yedinci": "7", "sekizinci": "8", "dokuzuncu": "9", "onuncu": "10",
    },
    "en": {
        "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6",
        "seven": "7", "eight": "8", "nine": "9", "ten": "10", "twenty": "20",
        "thirty": "30", "forty": "40", "fifty": "50", "hundred": "100", "thousand": "1000",
        "first": "1", "second": "2", "third": "3", "fourth": "4", "fifth": "5",
        "sixth": "6", "seventh": "7", "eighth": "8", "ninth": "9", "tenth": "10",
    },
    "ru": {
        "один": "1", "одна": "1", "одно": "1", "одного": "1", "одной": "1",
        "два": "2", "две": "2", "двух": "2", "три": "3", "трех": "3", "трёх": "3",
        "четыре": "4", "пять": "5", "шесть": "6", "семь": "7", "восемь": "8",
        "девять": "9", "десять": "10", "двадцать": "20", "тридцать": "30",
        "сто": "100", "тысяча": "1000", "тысячи": "1000",
        "первый": "1", "первого": "1", "первой": "1", "второй": "2", "второго": "2",
        "третий": "3", "третьего": "3",
    },
}
MONTH_PREFIXES = {
    "kk": ["қаңтар", "ақпан", "наурыз", "сәуір", "мамыр", "маусым", "шілде",
           "тамыз", "қыркүйек", "қазан", "қараша", "желтоқсан"],
    "tr": ["ocak", "şubat", "mart", "nisan", "mayıs", "haziran", "temmuz",
           "ağustos", "eylül", "ekim", "kasım", "aralık"],
    "en": ["january", "february", "march", "april", "may", "june", "july",
           "august", "september", "october", "november", "december"],
    "ru": ["январ", "феврал", "март", "апрел", "мая", "июн", "июл",
           "август", "сентябр", "октябр", "ноябр", "декабр"],
}
# "1 000 000", "1.000.000", "1,000" -> one number
_GROUPED_NUMBER = re.compile(r"(?<!\d)\d{1,3}(?:[ .,  ]\d{3})+(?!\d)")
_DIGITS = re.compile(r"\d+")
_WORD = re.compile(r"\w+")


def numbers(text: str) -> set[str]:
    """Digit sequences in ``text``; thousand groups are merged, leading zeros removed."""
    text = _GROUPED_NUMBER.sub(lambda m: re.sub(r"\D", "", m.group()), text)
    return {d.lstrip("0") or "0" for d in _DIGITS.findall(text)}


def number_words(text: str, lang: str) -> set[str]:
    """Numbers written as words or month names (the rule-5 exception list)."""
    words = NUMBER_WORDS.get(lang, {})
    months = MONTH_PREFIXES.get(lang, [])
    found = set()
    for tok in _WORD.findall(lower(text, lang)):
        if tok in words:
            found.add(words[tok])
        for i, month in enumerate(months, start=1):
            if tok.startswith(month):
                found.add(str(i))
    return found


def _strip0(d: str) -> str:
    return d.lstrip("0") or "0"


def number_items(text: str) -> list[tuple[str, tuple[str, ...]]]:
    """Each number as (merged value, its digit runs).

    "1 000" gives ("1000", ("1", "0")). A list such as "286,297" also looks like a
    thousand group, so the other side may match either the merged value or every run.
    """
    items, end = [], 0
    for m in _GROUPED_NUMBER.finditer(text):
        items += [(_strip0(d), (_strip0(d),)) for d in _DIGITS.findall(text[end:m.start()])]
        runs = tuple(_strip0(d) for d in _DIGITS.findall(m.group()))
        items.append((_strip0(re.sub(r"\D", "", m.group())), runs))
        end = m.end()
    items += [(_strip0(d), (_strip0(d),)) for d in _DIGITS.findall(text[end:])]
    return items


def _available(text: str, lang: str) -> set[str]:
    merged = {v for v, _ in number_items(text)}
    runs = {r for _, rs in number_items(text) for r in rs}
    return merged | runs | number_words(text, lang)


def _missing(a: str, b: str, b_lang: str) -> list[str]:
    have = _available(b, b_lang)
    return sorted({v for v, runs in number_items(a) if v not in have and not set(runs) <= have})


def number_mismatch(src: str, src_lang: str, tgt: str, tgt_lang: str) -> tuple[list[str], list[str]]:
    """Numbers of one side that the other side has neither as digits nor as words."""
    return _missing(src, tgt, tgt_lang), _missing(tgt, src, src_lang)


def char_ratio(a: str, b: str) -> float:
    return len(a) / max(len(b), 1)


# ----------------------------------------------------------------------- rules


def rule_1(row: dict, cfg: dict) -> tuple[str, str]:
    """Unicode and whitespace normalisation (fixes the row in place)."""
    changed = []
    for lang in LANGS:
        new = normalise_text(row[lang])
        if new != row[lang]:
            row[lang] = new
            changed.append(lang)
    return (FIX, "normalised " + ",".join(changed)) if changed else (KEEP, "")


def rule_2(row: dict, cfg: dict) -> tuple[str, str]:
    """Empty, too short, or source copied into the target."""
    kk, tr = row["kk"], row["tr"]
    if not kk or not tr:
        return DROP, "empty " + ("kk" if not kk else "tr")
    n_kk, n_tr = len(kk.split()), len(tr.split())
    if min(n_kk, n_tr) < cfg["min_tokens"]:
        return DROP, f"too short kk={n_kk} tr={n_tr} tokens"
    if lower(kk, "kk") == lower(tr, "tr"):
        return DROP, "kk identical to tr"
    return KEEP, ""


def rule_3(row: dict, cfg: dict) -> tuple[str, str]:
    """kk must be Cyrillic, tr must be Latin (wrong language or swapped column)."""
    cyr = script_ratio(row["kk"], "CYRILLIC")
    lat = script_ratio(row["tr"], "LATIN")
    bad = []
    if cyr < cfg["min_cyrillic_ratio_kk"]:
        bad.append(f"kk cyrillic={cyr:.2f}")
    if lat < cfg["min_latin_ratio_tr"]:
        bad.append(f"tr latin={lat:.2f}")
    return (DROP, "; ".join(bad)) if bad else (KEEP, "")


def _band(cfg: dict, key: str) -> tuple[float, float]:
    fitted = cfg.get("fitted") or {}
    if key not in fitted:
        raise RuntimeError(f"threshold '{key}' is not fitted: run `python -m src.data.clean --fit-thresholds`")
    low, high = fitted[key]
    return float(low), float(high)


def rule_4(row: dict, cfg: dict) -> tuple[str, str]:
    """Character length ratio len(tr)/len(kk) outside the fitted percentile band."""
    low, high = _band(cfg, "length_ratio_tr_kk")
    ratio = char_ratio(row["tr"], row["kk"])
    if ratio < low or ratio > high:
        return DROP, f"len ratio tr/kk={ratio:.3f} outside [{low:.3f}, {high:.3f}]"
    return KEEP, ""


def rule_5(row: dict, cfg: dict) -> tuple[str, str]:
    """The numbers (article numbers, dates, percentages) of kk and tr must agree."""
    miss_tr, miss_kk = number_mismatch(row["kk"], "kk", row["tr"], "tr")
    if miss_tr or miss_kk:
        return DROP, f"numbers only in kk={miss_tr} only in tr={miss_kk}"
    return KEEP, ""


def rule_6(row: dict, cfg: dict) -> tuple[str, str]:
    """en and ru act as witnesses for tr: same numbers and a plausible length."""
    reasons = {}
    for lang in ("en", "ru"):
        wit = row[lang]
        if not wit:
            continue
        low, high = _band(cfg, f"length_ratio_tr_{lang}")
        ratio = char_ratio(row["tr"], wit)
        problems = []
        if ratio < low or ratio > high:
            problems.append(f"len tr/{lang}={ratio:.3f}")
        miss_wit, miss_tr = number_mismatch(row["tr"], "tr", wit, lang)
        if miss_wit or miss_tr:
            problems.append(f"numbers tr-{lang} {miss_wit}/{miss_tr}")
        if problems:
            reasons[lang] = ", ".join(problems)
    if not reasons:
        return KEEP, ""
    detail = "; ".join(f"{k}: {v}" for k, v in reasons.items())
    if len(reasons) == 2 and cfg["witness"]["drop_if_both_disagree"]:
        return DROP, "both witnesses disagree: " + detail
    return FLAG, "one witness disagrees: " + detail


def rule_7(row: dict, cfg: dict) -> tuple[str, str]:
    """IBM Model 1 score below the train+valid quantile (score precomputed in ``_ibm1``)."""
    score = row.get("_ibm1")
    threshold = cfg.get("_ibm1_threshold")
    if score is None or threshold is None:
        return KEEP, ""
    if score < threshold:
        return cfg["ibm1"]["action"], f"ibm1 score={score:.3f} < {threshold:.3f}"
    return KEEP, ""


ROW_RULES: list[tuple[str, Callable[[dict, dict], tuple[str, str]]]] = [
    ("1_normalise", rule_1),
    ("2_empty_short_copy", rule_2),
    ("3_script", rule_3),
    ("4_length_ratio", rule_4),
    ("5_numbers", rule_5),
    ("6_witness", rule_6),
    ("7_ibm1", rule_7),
]

# ------------------------------------------------------------------ rule 7 io


def load_ibm1_scorer(model_path: str | None) -> Callable[[str, str], float] | None:
    """Zeynep's IBM1 scorer, or None if it is not available yet.

    Expected interface in ``src/models/ibm1.py`` (agree with Zeynep):
        load(path) -> model with model.score(kk, tr) -> float
    where the score is the length-normalised log P(tr | kk) (higher = better aligned).
    """
    if not model_path:
        return None
    try:
        from src.models import ibm1  # noqa: PLC0415  (optional dependency on Zeynep's code)
    except ImportError:
        print("[rule 7] src/models/ibm1.py not found, rule 7 skipped", file=sys.stderr)
        return None
    model = ibm1.load(model_path)
    return model.score


def apply_ibm1(rows: list[dict], cfg: dict, scorer: Callable[[str, str], float] | None,
               review_path: Path | None) -> None:
    """Score rows, set the train+valid quantile threshold and write the manual review file."""
    if scorer is None or not cfg["ibm1"]["enabled"]:
        cfg["_ibm1_threshold"] = None
        return
    for row in rows:
        row["_ibm1"] = float(scorer(row["kk"], row["tr"]))
    train = [r for r in rows if r["official_split"] in TRAIN_SPLITS]
    scores = np.array([r["_ibm1"] for r in train])
    cfg["_ibm1_threshold"] = float(np.quantile(scores, cfg["ibm1"]["flag_quantile"]))
    if review_path is not None:
        lowest = sorted(train, key=lambda r: r["_ibm1"])[: cfg["ibm1"]["review_size"]]
        with open(review_path, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t")
            w.writerow(["id", "score", "kk", "tr", "en", "really_bad", "note"])
            for r in lowest:
                w.writerow([r["id"], f"{r['_ibm1']:.4f}", r["kk"], r["tr"], r["en"], "", ""])


# --------------------------------------------------------------------- pipeline


def clean_rows(rows: list[dict], cfg: dict, ibm1_scorer=None, review_path: Path | None = None,
               rules: list | None = None) -> tuple[list[dict], list[dict]]:
    """Apply rules 1-7. Returns (kept rows, log entries)."""
    rules = ROW_RULES if rules is None else rules
    rows = [prepare_row(r) for r in rows]
    log: list[dict] = []
    alive = rows
    for name, fn in rules:
        if fn is rule_7:
            apply_ibm1(alive, cfg, ibm1_scorer, review_path)
        survivors = []
        for row in alive:
            action, detail = fn(row, cfg)
            if action != KEEP:
                log.append({"id": row["id"], "rule": name, "action": action, "detail": detail})
            if action != DROP:
                survivors.append(row)
        alive = survivors
    for row in alive:
        row.pop("_ibm1", None)
    return alive, log


def write_log(log: list[dict], path: Path) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "rule", "action", "detail"])
        w.writeheader()
        w.writerows(log)


def summarise(n_raw: int, n_out: int, log: list[dict], extra: dict) -> dict:
    by_rule: dict[str, Counter] = {}
    for e in log:
        by_rule.setdefault(e["rule"], Counter())[e["action"]] += 1
    dropped = sum(c[DROP] for c in by_rule.values())
    summary = {
        "raw_rows": n_raw,
        "kept_rows": n_out,
        "dropped_rows": dropped,
        "check_raw_equals_kept_plus_dropped": n_raw == n_out + dropped,
        "by_rule": {k: dict(v) for k, v in sorted(by_rule.items())},
    }
    summary.update(extra)
    return summary


# --------------------------------------------------------------- fit thresholds


def fit_thresholds(rows: list[dict], cfg: dict, figures_dir: Path) -> dict:
    """Percentile bands from official train+valid rows that survive rules 1-3."""
    pre, _ = clean_rows(rows, cfg, rules=ROW_RULES[:3])
    train = [r for r in pre if r["official_split"] in TRAIN_SPLITS]
    lo_p = cfg["length_ratio"]["low_percentile"]
    hi_p = cfg["length_ratio"]["high_percentile"]
    fitted = {"fitted_on": {"rows": len(train), "splits": list(TRAIN_SPLITS), "after_rules": "1-3",
                            "percentiles": [lo_p, hi_p]}}
    ratios = {}
    for other in ("kk", "en", "ru"):
        vals = np.array([char_ratio(r["tr"], r[other]) for r in train if r[other]])
        ratios[other] = vals
        fitted[f"length_ratio_tr_{other}"] = [round(float(np.percentile(vals, lo_p)), 4),
                                              round(float(np.percentile(vals, hi_p)), 4)]
    # script ratios on everything (rules 1-2 only) so the histogram shows what rule 3 removes
    pre2, _ = clean_rows(rows, cfg, rules=ROW_RULES[:2])
    train2 = [r for r in pre2 if r["official_split"] in TRAIN_SPLITS]
    cyr = np.array([script_ratio(r["kk"], "CYRILLIC") for r in train2])
    lat = np.array([script_ratio(r["tr"], "LATIN") for r in train2])
    fitted["script_rows_below_threshold"] = {
        "kk_cyrillic": int((cyr < cfg["min_cyrillic_ratio_kk"]).sum()),
        "tr_latin": int((lat < cfg["min_latin_ratio_tr"]).sum()),
    }
    draw_histograms(ratios, fitted, cyr, lat, cfg, figures_dir)
    return fitted


def draw_histograms(ratios, fitted, cyr, lat, cfg, figures_dir: Path) -> None:
    import matplotlib  # noqa: PLC0415
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt  # noqa: PLC0415

    plt.rcParams["svg.hashsalt"] = "13"
    figures_dir.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.6))
    for ax, other in zip(axes, ("kk", "en", "ru")):
        vals = ratios[other]
        low, high = fitted[f"length_ratio_tr_{other}"]
        ax.hist(np.clip(vals, 0, 3), bins=120, color="#4C72B0")
        for x in (low, high):
            ax.axvline(x, color="#C44E52", ls="--", lw=1)
        ax.set_yscale("log")
        ax.set_title(f"len(tr)/len({other})  band [{low:.2f}, {high:.2f}]")
        ax.set_xlabel("character length ratio (clipped at 3)")
    axes[0].set_ylabel("rows (log)")
    fig.tight_layout()
    fig.savefig(figures_dir / "clean_length_ratio.svg", metadata={"Date": None})
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
    for ax, vals, name, thr in ((axes[0], cyr, "kk Cyrillic share", cfg["min_cyrillic_ratio_kk"]),
                                (axes[1], lat, "tr Latin share", cfg["min_latin_ratio_tr"])):
        ax.hist(vals, bins=50, range=(0, 1), color="#4C72B0")
        ax.axvline(thr, color="#C44E52", ls="--", lw=1)
        ax.set_yscale("log")
        ax.set_title(f"{name} (threshold {thr})")
    axes[0].set_ylabel("rows (log)")
    fig.tight_layout()
    fig.savefig(figures_dir / "clean_script_ratio.svg", metadata={"Date": None})
    plt.close(fig)


def write_fitted(config_path: Path, fitted: dict) -> None:
    """Replace everything after the fitted marker; the hand-written part stays as it is."""
    text = config_path.read_text(encoding="utf-8")
    head = text.split(FITTED_MARKER)[0].rstrip() + "\n\n"
    block = yaml.safe_dump({"fitted": fitted}, sort_keys=False, allow_unicode=True,
                           default_flow_style=None)
    config_path.write_text(
        head + FITTED_MARKER + " written by `python -m src.data.clean --fit-thresholds`; "
        "do not edit by hand ---\n" + block, encoding="utf-8")


# -------------------------------------------------------------------------- cli


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/clean.yaml")
    ap.add_argument("--fit-thresholds", action="store_true",
                    help="fit length-ratio bands on train+valid and draw histograms, then exit")
    ap.add_argument("--ibm1-model", default=None, help="trained IBM1 model for rule 7 (overrides config)")
    ap.add_argument("--no-split", action="store_true", help="stop after cleaning + dedup")
    args = ap.parse_args(argv)

    config_path = Path(args.config)
    cfg = load_config(config_path)
    raw = read_jsonl(cfg["paths"]["raw"])
    clean_dir = Path(cfg["paths"]["clean_dir"])
    clean_dir.mkdir(parents=True, exist_ok=True)

    if args.fit_thresholds:
        fitted = fit_thresholds(raw, cfg, Path(cfg["paths"]["figures_dir"]))
        write_fitted(config_path, fitted)
        print(json.dumps(fitted, indent=2, ensure_ascii=False))
        return

    from src.data import dedup  # noqa: PLC0415

    scorer = load_ibm1_scorer(args.ibm1_model or cfg["ibm1"]["model_path"])
    kept, log = clean_rows(raw, cfg, scorer, review_path=clean_dir / "ibm1_review.tsv")
    kept, dedup_log, dedup_report = dedup.apply(kept, cfg)
    log += dedup_log
    write_jsonl(kept, clean_dir / CLEANED_FILE)
    write_log(log, clean_dir / "cleaning_log.csv")
    summary = summarise(len(raw), len(kept), log, {
        "ibm1_threshold": cfg.get("_ibm1_threshold"),
        "dedup": dedup_report,
    })
    with open(clean_dir / "cleaning_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(json.dumps({k: summary[k] for k in ("raw_rows", "kept_rows", "dropped_rows", "by_rule")},
                     indent=2, ensure_ascii=False))
    if not summary["check_raw_equals_kept_plus_dropped"]:
        sys.exit("row counts do not add up: raw != kept + dropped")

    if not args.no_split:
        from src.data import split  # noqa: PLC0415
        split.main(["--config", str(config_path)])


if __name__ == "__main__":
    main()
