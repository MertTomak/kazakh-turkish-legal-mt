"""Terminal helper for filling one calibration sheet by hand.

    python -m src.eval.label_sheet --sheet data/calibration/sheets/zeynep.tsv

It shows one item at a time (Kazakh source, English and Russian translations, then candidates A and
B) and writes only what you type into the `choice` and `note` columns. It never suggests an answer,
never shows system names or judge results, and saves after every item, so you can stop and resume.

Keys: a / b / t (tie) / r (review) / s (skip, ask again later) / u (undo the last one) / q (quit).
`tie` and `review` ask for a one-sentence note, as the calibration rules require.
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

CHOICES = {"a": "A", "b": "B", "t": "tie", "r": "review"}
FIELDS = ["id", "kk", "en", "ru", "A", "B", "choice", "note"]


def read_sheet(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    missing = [c for c in FIELDS if rows and c not in rows[0]]
    if missing:
        raise ValueError(f"{path}: missing columns {missing}")
    return rows


def write_sheet(path: Path, rows: list[dict]) -> None:
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    tmp.replace(path)


def show(row: dict, number: int, total: int) -> None:
    print("\n" + "=" * 78)
    print(f"Item {number}/{total}   {row['id']}")
    print("-" * 78)
    print(f"KK : {row['kk']}\nEN : {row['en']}\nRU : {row['ru']}")
    print("-" * 78)
    print(f"A  : {row['A']}\n\nB  : {row['B']}")
    print("-" * 78)


def run(sheet: Path, ask=input, out=print) -> dict:
    rows = read_sheet(sheet)
    total = len(rows)
    history: list[int] = []
    skipped: list[int] = []
    queue = [i for i, r in enumerate(rows) if not r["choice"].strip()]
    done_before = total - len(queue)
    out(f"{sheet.name}: {done_before}/{total} already labelled, {len(queue)} to go.")
    while queue or skipped:
        if not queue:
            queue, skipped = skipped, []
            out("\nBack to the items you skipped.")
        i = queue.pop(0)
        row = rows[i]
        show(row, i + 1, total)
        while True:
            key = ask("a / b / t(ie) / r(eview) / s(kip) / u(ndo) / q(uit): ").strip().lower()
            if key in CHOICES:
                row["choice"] = CHOICES[key]
                row["note"] = ""
                if row["choice"] in ("tie", "review"):
                    row["note"] = ask("One sentence why: ").strip().replace("\t", " ").replace("\n", " ")
                write_sheet(sheet, rows)
                history.append(i)
                break
            if key == "s":
                skipped.append(i)
                break
            if key == "u":
                if not history:
                    out("Nothing to undo.")
                    continue
                last = history.pop()
                rows[last]["choice"] = rows[last]["note"] = ""
                write_sheet(sheet, rows)
                queue.insert(0, i)
                queue.insert(0, last)
                break
            if key == "q":
                left = sum(1 for r in rows if not r["choice"].strip())
                out(f"\nSaved. {total - left}/{total} labelled, {left} left.")
                return {"labelled": total - left, "left": left}
            out("Please type a, b, t, r, s, u or q.")
    out(f"\nAll {total} items labelled. Saved to {sheet}.")
    return {"labelled": total, "left": 0}


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--sheet", type=Path, required=True)
    args = p.parse_args(argv)
    try:
        run(args.sheet)
    except (KeyboardInterrupt, EOFError):
        print("\nStopped. Everything you answered is already saved.")
        sys.exit(0)


if __name__ == "__main__":
    main()
