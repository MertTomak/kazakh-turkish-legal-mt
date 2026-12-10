"""Validate all run JSONs and build the benchmark table and figures.

Usage:
    python -m src.eval.aggregate

Reads   results/runs/*.json   (written by src.eval.evaluate)
Writes  results/benchmark.csv
        results/figures/chrf_by_system.svg   chrF++ per system with 95% CI
        results/figures/pivot.svg            direct vs pivot translation
        results/figures/leakage.svg          chrF++ on leaked vs clean test sentences
        results/figures/diagnostics.svg      negation / obligation / numbers kept

Seeds of the same system are averaged (mean and sample std). Test rows are
used only if they were produced with --final. Figures use the test split when
it exists, otherwise dev (the figure title says which).
"""
from __future__ import annotations

import json
import statistics
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RUNS_DIR = Path("results/runs")
CSV_PATH = Path("results/benchmark.csv")
FIG_DIR = Path("results/figures")

REQUIRED = {"system": str, "seed": int, "split": str, "final": bool,
            "n_sentences": int, "metrics": dict, "ci95": dict, "signatures": dict}

# Fixed role order and colors (validated categorical slots 1-3, light surface).
ROLE_COLORS = {"baseline": "#257de0", "contribution": "#f47230", "experiment": "#00b894"}
METRIC_COLORS = {"negation_kept": "#257de0", "obligation_kept": "#f47230", "number_match": "#00b894"}
TEXT, TEXT_2, GRID = "#191919", "#666666", "#e5e5e5"
PIVOT_ORDER = ["nllb600m", "pivot_en", "pivot_ru", "pivot_en_oracle"]

CSV_COLUMNS = ["system", "role", "split", "n_seeds", "seeds", "n_sentences",
               "chrfpp_mean", "chrfpp_std", "chrfpp_ci_lo", "chrfpp_ci_hi",
               "bleu_mean", "bleu_std", "bleu_ci_lo", "bleu_ci_hi",
               "negation_kept", "obligation_kept", "number_match",
               "chrfpp_legal", "bleu_legal", "chrfpp_leaked", "chrfpp_clean", "model_id", "hardware",
               "train_minutes_mean"]


def load_runs(runs_dir: Path) -> list[dict]:
    runs = []
    for path in sorted(runs_dir.glob("*.json")):
        run = json.loads(path.read_text(encoding="utf-8"))
        for key, typ in REQUIRED.items():
            if not isinstance(run.get(key), typ):
                raise ValueError(f"{path.name}: field {key!r} missing or not {typ.__name__}")
        for metric in ("chrfpp", "bleu"):
            if metric not in run["metrics"] or len(run["ci95"].get(metric, [])) != 2:
                raise ValueError(f"{path.name}: metric {metric!r} or its ci95 is missing")
        if run["split"].startswith("test") and not run["final"]:
            raise ValueError(f"{path.name}: test results must come from a --final run")
        runs.append(run)
    return runs


def _mean(values):
    values = [v for v in values if v is not None]
    return round(statistics.fmean(values), 4) if values else None


def _std(values):
    values = [v for v in values if v is not None]
    return round(statistics.stdev(values), 4) if len(values) > 1 else None


def summarize(runs: list[dict]) -> list[dict]:
    groups = defaultdict(list)
    for run in runs:
        groups[(run["system"], run["split"])].append(run)
    rows = []
    for (system, split), group in sorted(groups.items()):
        group.sort(key=lambda r: r["seed"])
        row = {"system": system, "role": group[0].get("role") or "baseline", "split": split,
               "n_seeds": len(group), "seeds": " ".join(str(r["seed"]) for r in group),
               "n_sentences": group[0]["n_sentences"],
               "model_id": group[0].get("model_id"), "hardware": group[0].get("hardware"),
               "train_minutes_mean": _mean([r.get("train_minutes") for r in group])}
        for metric in ("chrfpp", "bleu"):
            row[f"{metric}_mean"] = _mean([r["metrics"][metric] for r in group])
            row[f"{metric}_std"] = _std([r["metrics"][metric] for r in group])
            row[f"{metric}_ci_lo"] = _mean([r["ci95"][metric][0] for r in group])
            row[f"{metric}_ci_hi"] = _mean([r["ci95"][metric][1] for r in group])
        for key in ("negation_kept", "obligation_kept", "number_match"):
            row[key] = _mean([(r.get("diagnostics") or {}).get(key) for r in group])
        for metric in ("chrfpp", "bleu"):
            row[f"{metric}_legal"] = _mean([((r.get("domain_subsets") or {}).get("legal_docs") or {}).get(metric)
                                            for r in group])
        for subset in ("leaked", "clean"):
            row[f"chrfpp_{subset}"] = _mean([((r.get("leak_subsets") or {}).get(subset) or {}).get("chrfpp")
                                             for r in group])
        rows.append(row)
    return rows


def write_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [",".join(CSV_COLUMNS)]
    for row in rows:
        lines.append(",".join("" if row.get(c) is None else str(row[c]) for c in CSV_COLUMNS))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- figures

def _style(ax, title: str, xlabel: str) -> None:
    ax.set_title(title, loc="left", fontsize=11, color=TEXT, pad=24)
    ax.set_xlabel(xlabel, color=TEXT_2, fontsize=9)
    ax.tick_params(colors=TEXT_2, labelsize=9, length=0)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)


def _save(fig, name: str) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / name, format="svg", bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)


def _pick_split(rows: list[dict]) -> str:
    for split in ("test", "test_clean"):
        if any(r["split"] == split for r in rows):
            return split
    return "dev"


def plot_chrf(rows: list[dict], split: str) -> None:
    data = sorted((r for r in rows if r["split"] == split and r["chrfpp_mean"] is not None),
                  key=lambda r: r["chrfpp_mean"])
    if not data:
        return
    fig, ax = plt.subplots(figsize=(7, 0.42 * len(data) + 1.2))
    y = range(len(data))
    ax.barh(y, [r["chrfpp_mean"] for r in data], height=0.62,
            color=[ROLE_COLORS.get(r["role"], ROLE_COLORS["baseline"]) for r in data],
            edgecolor="white", linewidth=2)
    lo = [r["chrfpp_mean"] - r["chrfpp_ci_lo"] for r in data]
    hi = [r["chrfpp_ci_hi"] - r["chrfpp_mean"] for r in data]
    ax.errorbar([r["chrfpp_mean"] for r in data], list(y), xerr=[lo, hi], fmt="none",
                ecolor=TEXT, elinewidth=1, capsize=3)
    ax.set_yticks(list(y), [f"{r['system']}  (n={r['n_seeds']})" for r in data], color=TEXT)
    best = data[-1]
    ax.annotate(f"{best['chrfpp_mean']:.1f}", (best["chrfpp_ci_hi"], len(data) - 1),
                xytext=(6, 0), textcoords="offset points", va="center", fontsize=9, color=TEXT)
    roles = [role for role in ROLE_COLORS if any(r["role"] == role for r in data)]
    if len(roles) > 1:
        handles = [plt.Rectangle((0, 0), 1, 1, color=ROLE_COLORS[role]) for role in roles]
        ax.legend(handles, roles, frameon=False, fontsize=9, ncol=len(roles),
                  loc="lower left", bbox_to_anchor=(0, 1.0))
    _style(ax, f"chrF++ by system ({split} split)",
           "chrF++ (0-100). Bar: mean over seeds (n). Whisker: 95% bootstrap CI.")
    _save(fig, "chrf_by_system.svg")


def plot_pivot(rows: list[dict], split: str) -> None:
    by_system = {r["system"]: r for r in rows if r["split"] == split}
    data = [by_system[s] for s in PIVOT_ORDER if s in by_system]
    if len(data) < 2:
        return
    fig, ax = plt.subplots(figsize=(7, 0.5 * len(data) + 1.2))
    y = list(range(len(data)))[::-1]
    ax.barh(y, [r["chrfpp_mean"] for r in data], height=0.6, color=ROLE_COLORS["baseline"],
            edgecolor="white", linewidth=2)
    labels = {"nllb600m": "direct kk→tr", "pivot_en": "kk→en→tr", "pivot_ru": "kk→ru→tr",
              "pivot_en_oracle": "human en→tr (oracle)"}
    ax.set_yticks(y, [labels[r["system"]] for r in data], color=TEXT)
    for yi, r in zip(y, data):
        ax.annotate(f"{r['chrfpp_mean']:.1f}", (r["chrfpp_mean"], yi), xytext=(4, 0),
                    textcoords="offset points", va="center", fontsize=9, color=TEXT)
    _style(ax, f"Direct vs pivot translation with NLLB-600M, {split} split", "chrF++ (0-100)")
    _save(fig, "pivot.svg")


def _grouped(rows, keys, colors, labels, title, xlabel, name, scale=1.0):
    data = [r for r in rows if any(r.get(k) is not None for k in keys)]
    if not data:
        return
    data.sort(key=lambda r: -(r.get(keys[-1]) or 0))
    height = 0.8 / len(keys)
    fig, ax = plt.subplots(figsize=(7, 0.2 * len(data) * len(keys) + 1.3))
    for i, key in enumerate(keys):
        ys = [j + i * height for j in range(len(data))]
        ax.barh(ys, [(r.get(key) or 0) * scale for r in data], height=height,
                color=colors[key], edgecolor="white", linewidth=2, label=labels[key])
    ax.set_yticks([j + height * (len(keys) - 1) / 2 for j in range(len(data))],
                  [r["system"] for r in data], color=TEXT)
    ax.invert_yaxis()
    ax.legend(frameon=False, fontsize=9, ncol=len(keys), loc="lower left", bbox_to_anchor=(0, 1.0))
    _style(ax, title, xlabel)
    ax.title.set_position((0, 1.08))
    _save(fig, name)


def plot_leakage(rows: list[dict], split: str) -> None:
    if any(r["split"] == "test_official" for r in rows):
        split = "test_official"
    subset = [r for r in rows if r["split"] == split]
    _grouped(subset, ["chrfpp_leaked", "chrfpp_clean"],
             {"chrfpp_leaked": "#f47230", "chrfpp_clean": "#257de0"},
             {"chrfpp_leaked": "near-copy in official train", "chrfpp_clean": "no near-copy"},
             f"chrF++ on leaked vs clean {split} sentences", "chrF++ (0-100)", "leakage.svg")


def plot_diagnostics(rows: list[dict], split: str) -> None:
    subset = [r for r in rows if r["split"] == split]
    _grouped(subset, list(METRIC_COLORS), METRIC_COLORS,
             {"negation_kept": "negation kept", "obligation_kept": "obligation kept",
              "number_match": "numbers kept"},
             f"Meaning checks on the diagnostic set ({split} split)", "% of items", "diagnostics.svg",
             scale=100)


def main() -> None:
    rows = summarize(load_runs(RUNS_DIR))
    write_csv(rows, CSV_PATH)
    split = _pick_split(rows)
    plot_chrf(rows, split)
    plot_pivot(rows, split)
    plot_leakage(rows, split)
    plot_diagnostics(rows, split)
    print(f"{len(rows)} rows -> {CSV_PATH}; figures for the {split} split -> {FIG_DIR}/")


if __name__ == "__main__":
    plt.rcParams["svg.hashsalt"] = "kk-tr-legal-mt"
    main()
