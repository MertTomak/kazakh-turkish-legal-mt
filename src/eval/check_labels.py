"""Terminal helper for checking AI-drafted error-analysis labels by hand.

    python -m src.eval.check_labels --sheet results/error_analysis.tsv --annotator zeynep

It goes through the rows whose `annotator` is `ai_draft` and shows the English witness, the pivot's
English step, the Turkish reference and both outputs, then the drafted label. You answer:

    y  I agree: `annotator` becomes the name you gave
    e  I disagree: you type the right `error_step`, `error_type` and `note`, then `annotator` changes
    s  skip: the row stays `ai_draft`
    u  undo the last answer
    q  quit

Everything is saved after each row, only the four annotation columns change, and the rest of the
file stays as it was. Values are checked against the allowed lists.
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

DRAFT = "ai_draft"
STEPS = ("direct", "pivot_en", "pivot_tr", "both", "none")
TYPES = ("term", "omission", "addition", "obligation", "role", "number", "fluency", "none")
SHOWN = [("KK", "kk"), ("EN witness", "en_witness"), ("EN pivot step", "pivot_en_step"),
         ("TR reference", "tr_reference"), ("direct", "direct_tr"), ("pivot", "pivot_tr")]
EDITED = ("error_step", "error_type", "note", "annotator")


def read_sheet(path: Path) -> tuple[list[str], list[dict]]:
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        fields = list(reader.fieldnames or [])
        rows = list(reader)
    missing = [c for c in EDITED if c not in fields]
    if missing:
        raise ValueError(f"{path}: missing columns {missing}")
    return fields, rows


def write_sheet(path: Path, fields: list[str], rows: list[dict]) -> None:
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    tmp.replace(path)


def clean_types(value: str) -> str | None:
    parts = [p.strip() for p in value.replace(";", ",").split(",") if p.strip()]
    return ",".join(parts) if parts and all(p in TYPES for p in parts) else None


def show(row: dict, number: int, total: int) -> None:
    print("\n" + "=" * 78)
    print(f"Row {number}/{total}   {row['id']}   ({row.get('selected_because', '')})")
    print("-" * 78)
    for label, key in SHOWN:
        print(f"{label:<14}{row[key]}")
    print("-" * 78)
    print(f"Draft label   error_step: {row['error_step']}   error_type: {row['error_type']}")
    print(f"              note: {row['note']}")
    print("-" * 78)


def ask_choice(ask, out, prompt: str, allowed: tuple[str, ...]) -> str:
    while True:
        value = ask(f"{prompt} ({'/'.join(allowed)}): ").strip()
        if value in allowed:
            return value
        out(f"Please type one of: {', '.join(allowed)}")


def run(sheet: Path, annotator: str, ask=input, out=print) -> dict:
    fields, rows = read_sheet(sheet)
    todo = [i for i, r in enumerate(rows) if r["annotator"] == DRAFT]
    out(f"{len(todo)} rows with annotator={DRAFT} in {sheet.name}.")
    history: list[tuple[int, dict]] = []
    queue = list(todo)
    while queue:
        i = queue.pop(0)
        row = rows[i]
        show(row, todo.index(i) + 1, len(todo))
        while True:
            key = ask("y(es, I agree) / e(dit) / s(kip) / u(ndo) / q(uit): ").strip().lower()
            if key == "y":
                history.append((i, {c: row[c] for c in EDITED}))
                row["annotator"] = annotator
                write_sheet(sheet, fields, rows)
                break
            if key == "e":
                before = {c: row[c] for c in EDITED}
                step = ask_choice(ask, out, "error_step", STEPS)
                while True:
                    types = clean_types(ask(f"error_type ({', '.join(TYPES)}; comma-separated): "))
                    if types:
                        break
                    out("Use only the listed types.")
                note = ask("note (one sentence, English): ").strip().replace("\t", " ").replace("\n", " ")
                history.append((i, before))
                row.update({"error_step": step, "error_type": types, "note": note, "annotator": annotator})
                write_sheet(sheet, fields, rows)
                break
            if key == "s":
                break
            if key == "u":
                if not history:
                    out("Nothing to undo.")
                    continue
                j, before = history.pop()
                rows[j].update(before)
                write_sheet(sheet, fields, rows)
                queue[:0] = [i, j] if j != i else [i]
                break
            if key == "q":
                left = sum(1 for r in rows if r["annotator"] == DRAFT)
                out(f"\nSaved. {left} rows still `{DRAFT}`.")
                return {"left": left}
            out("Please type y, e, s, u or q.")
    left = sum(1 for r in rows if r["annotator"] == DRAFT)
    out(f"\nDone. {left} rows still `{DRAFT}`. Saved to {sheet}.")
    return {"left": left}


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--sheet", type=Path, default=Path("results/error_analysis.tsv"))
    p.add_argument("--annotator", required=True, help="name written to `annotator` for rows you check, e.g. zeynep")
    args = p.parse_args(argv)
    if args.annotator == DRAFT:
        sys.exit("--annotator must be a person's name")
    try:
        run(args.sheet, args.annotator)
    except (KeyboardInterrupt, EOFError):
        print("\nStopped. Everything you answered is already saved.")


if __name__ == "__main__":
    main()
