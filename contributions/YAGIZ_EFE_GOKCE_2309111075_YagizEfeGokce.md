# Yağız Efe Gökçe — 2309111075 — YagizEfeGokce

Role: project presentation slides (`.pptx`), data visualizations for the talk, and live presentation delivery.

## What I did

- **Synthesis of repository results.** I reviewed the committed outputs across the data, translation, fine-tuning,
  diagnostic and judge pipelines (`results/benchmark.csv`, `results/comparisons/*.json`,
  `results/judge_summary.json`, `results/pivot_steps__dev.json`, `results/ft_train_loose_match__seed13.json`,
  `data/clean/split_report.json` and `data/audit/audit_summary.json`) so every number, confidence interval,
  kappa score and example on the slides comes strictly from committed scripts.
- **Presentation deck (`presentation/COE025_Project4_Kazakh_Turkish_Legal_MT.pptx`).** I designed and built a compact
  6-slide technical deck tailored to the course rubric:
  - Slide 1: Dataset & Cleaning (`KazParC legal_docs`, 7 deterministic rules, manual audits, 5.16% leakage purge).
  - Slide 2: Experimental Setup (`NLLB-200-600M` direct, English pivot and 12k fine-tuned, plus 4-layer evaluation).
  - Slide 3: Test Benchmarks (`n = 737` chrF++ & BLEU with 95% paired bootstrap CIs and clean vs leaked FT scores).
  - Slide 4: Legal Meaning Diagnostics (`n = 200` negation, obligation and numbers + `LD004305LD` modal drop).
  - Slide 5: LLM Judge Council & Calibration (`n = 300`, 3 vendors × 3 rounds, swap flip rates and Cohen's κ CIs).
  - Slide 6: Pivot Error Propagation (`n = 7,488` dev, EN-step quartiles and Spearman ρ = 0.551).
- **Publication-style charts.** Produced high-resolution figures specifically for slide readability: chrF++ and
  BLEU bar charts with 95% bootstrap CI error bars, the 200-item legal meaning diagnostic comparison, stacked
  3-round judge decisions with swap flip rates, a Cohen's kappa 95% CI forest plot (inter-judge, vs human, and
  human-human baseline), dev English-step quartile propagation, and clean vs leaked test subset scores.
- **Live presentation delivery.** Prepared the technical narrative and Q&A defense for presenting the project in
  class.

## Files I produced

| File | Purpose |
|---|---|
| `presentation/COE025_Project4_Kazakh_Turkish_Legal_MT.pptx` | 6-slide compact technical presentation with embedded high-resolution charts |
| `contributions/YAGIZ_EFE_GOKCE_2309111075_YagizEfeGokce.md` | This contribution record |
| `README.md` (team table) | Added student ID, GitHub handle and contribution link |

## Problems and fixes

- **Keeping slides compact for a strict sub-2-minute window.** The project has four evaluation layers
  (surface metrics, legal diagnostics, 3-vendor LLM judges and human calibration) plus fine-tuning and leakage
  audits. I trimmed the deck down to 6 direct, chart-first technical slides with minimal text so the presenter
  can speak fluently without reading.
- **Preventing slide clutter and visual clipping.** After rendering all slides to PDF/PNG via LibreOffice for
  visual inspection, I caught multi-line alignment drift in funnel cards, a tight legend on the diagnostics chart
  and redundant text; I tightened the layout, adjusted chart headroom and re-verified every slide.
- **Representing nuanced findings honestly.** Rather than showing a single headline score, the slides explicitly
  highlight that fine-tuning's `54.40` clean-only chrF++ is fairer than the `65.13` leaked subset, that higher
  chrF++ still hides obligation/negation drops, and that human-human kappa (`0.11`) makes judge-human kappa a
  lower bound.
