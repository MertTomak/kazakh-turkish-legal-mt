"""Validate and count AI pivot annotations separately from human calibration.

Run from the repository root: python -m src.eval.pivot_ai_report
This summarizes existing AI judgments; it does not generate or verify those judgments.
Only the Python standard library is required.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

LABELS = {"source_evidence", "error_type", "severity", "pivot_step", "note"}
ERRORS = {"polarity", "omission", "addition", "term", "number", "role", "fluency", "none"}
PROVENANCE = {"annotation_origin", "annotation_model", "human_reviewed"}


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def summarize(rows: list[dict], source: list[dict]) -> dict:
    if not source or not rows:
        raise ValueError("Source and annotation sheets must not be empty")
    source_by_id = {row["id"]: row for row in source}
    ids = [row["id"] for row in rows]
    if len(source_by_id) != len(source) or len(set(ids)) != len(ids):
        raise ValueError("Duplicate IDs")
    if set(ids) != set(source_by_id):
        raise ValueError("Annotation IDs must match the complete source sheet")
    counts = {key: Counter() for key in ("error_type", "severity", "pivot_step")}
    models = set()
    for row in rows:
        identity = row["id"]
        if not (LABELS | PROVENANCE) <= row.keys():
            raise ValueError(f"{identity}: missing labels or provenance")
        if row["annotation_origin"] != "ai" or row["human_reviewed"] != "false":
            raise ValueError(f"{identity}: expected unreviewed AI provenance")
        if not row["annotation_model"].strip():
            raise ValueError(f"{identity}: missing annotation model")
        models.add(row["annotation_model"])
        for key, value in source_by_id[identity].items():
            if key not in LABELS and row.get(key) != value:
                raise ValueError(f"{identity}: source field changed: {key}")
        kinds = [value.strip() for value in row["error_type"].split(",")]
        if (not set(kinds) <= ERRORS or len(set(kinds)) != len(kinds)
                or ("none" in kinds and kinds != ["none"])):
            raise ValueError(f"{identity}: invalid error_type")
        step, severity = row["pivot_step"], row["severity"]
        if kinds == ["none"]:
            if step != "none" or severity:
                raise ValueError(f"{identity}: no-error row needs step none and empty severity")
        elif step not in {"en", "tr", "both"} or severity not in {"major", "minor"}:
            raise ValueError(f"{identity}: error row needs an error step and severity")
        if not row["note"].strip() or not row["source_evidence"].strip():
            raise ValueError(f"{identity}: missing explanation or evidence")
        counts["error_type"].update(kinds)
        counts["pivot_step"].update([step])
        if severity:
            counts["severity"].update([severity])
    return {
        "annotation_origin": "ai", "human_reviewed": False,
        "eligible_for_human_kappa": False, "annotation_models": sorted(models),
        "split": "dev", "n_items": len(rows),
        "n_with_error": len(rows) - counts["error_type"]["none"],
        **{key: dict(sorted(value.items())) for key, value in counts.items()},
        "scope": "Seed-13 sample from outputs below median pivot chrF++; not a corpus error rate.",
        "note": "AI judgments, not human validation. Error types may overlap within a row.",
    }


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sheet", type=Path,
                        default=Path("results/ai_analysis/error_analysis_pivot__dev.tsv"))
    parser.add_argument("--source", type=Path,
                        default=Path("results/error_analysis_pivot__dev.tsv"))
    parser.add_argument("--out", type=Path,
                        default=Path("results/ai_analysis/pivot_dev_summary.json"))
    args = parser.parse_args(argv)
    try:
        report = summarize(read_rows(args.sheet), read_rows(args.source))
    except (ValueError, KeyError) as error:
        parser.error(str(error))
    report["source_sha256"] = hashlib.sha256(args.source.read_bytes()).hexdigest()
    report["annotations_sha256"] = hashlib.sha256(args.sheet.read_bytes()).hexdigest()
    if args.out.resolve() in {args.source.resolve(), args.sheet.resolve()}:
        parser.error("Output must not overwrite either input sheet")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8", newline="\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
