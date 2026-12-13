# Yağız Efe Gökçe — 2309111075 — YagizEfeGokce

Role: project presentation slides (`.pptx`), data visualizations for the talk, and live presentation delivery.

## What I did

- **Synthesis of repository results.** I reviewed the committed outputs across the data, translation, fine-tuning,
  diagnostic and judge pipelines (`results/benchmark.csv`, `results/comparisons/*.json`,
  `results/judge_summary.json`, `results/pivot_steps__dev.json`, `results/ft_train_loose_match__seed13.json`,
  `data/clean/split_report.json` and `data/audit/audit_summary.json`) so every number, confidence interval,
  kappa score and example on the slides comes strictly from committed scripts.
- **Presentation deck (`presentation/COE025_Project4_Kazakh_Turkish_Legal_MT.pptx`).** I designed and built a 12-slide
  technical research presentation tailored to the course rubric:
  - **7 main slides paced for under 2 minutes (target ~1:50)** covering problem motivation and leakage audit,
    controlled experimental setup (`NLLB-200-600M` direct, English pivot and 12k fine-tuned), core benchmarks
    with 95% paired bootstrap confidence intervals, legal meaning diagnostics (negation, obligation and numbers),
    the 3-vendor LLM judge council with A/B swap flip rates and human calibration kappa, and the engineering
    problems we hit and fixed.
  - **5 appendix slides for Q&A defense** covering intermediate English-step error propagation by quartile
    (`n = 7,488` dev, Spearman ρ = 0.551), concrete legal error examples from the 20-item human reading, the full
    cleaning rule log with 50-row manual audits for rules 4 and 5, the official vs loose-template leakage
    breakdown (`54.40` clean vs `65.13` leaked on fine-tuned), and dev-only judge model selection plus honest
    study limitations.
  - **Speaker notes.** Embedded concise pacing cues per slide inside the PowerPoint notes pane to support
    fluent delivery without reading from slides.
- **Publication-style charts.** Produced high-resolution figures specifically for slide readability: chrF++ and
  BLEU bar charts with 95% bootstrap CI error bars, the 200-item legal meaning diagnostic comparison, stacked
  3-round judge decisions with swap flip rates, a Cohen's kappa 95% CI forest plot (inter-judge, vs human, and
  human-human baseline), dev English-step quartile propagation, and clean vs leaked test subset scores.
- **Live presentation delivery.** Prepared the technical narrative and Q&A defense for presenting the project in
  class.

## Files I produced

| File | Purpose |
|---|---|
| `presentation/COE025_Project4_Kazakh_Turkish_Legal_MT.pptx` | 12-slide presentation (7 main slides + 5 Q&A appendix slides) with embedded charts and speaker notes |
| `contributions/YAGIZ_EFE_GOKCE_2309111075_YagizEfeGokce.md` | This contribution record |
| `README.md` (team table) | Added student ID, GitHub handle and contribution link |

## Problems and fixes

- **Fitting deep technical results into a strict sub-2-minute window.** The project has four evaluation layers
  (surface metrics, legal diagnostics, 3-vendor LLM judges and human calibration) plus fine-tuning and leakage
  audits. I split the deck into a tight 7-slide core narrative (~15–20 seconds per slide) and moved deep-dive
  tables, quartile plots and qualitative examples into 5 clearly labelled Q&A appendix slides.
- **Preventing slide clutter and visual clipping.** After rendering all 12 slides to PDF/PNG via LibreOffice for
  visual inspection, I caught wrapped 2-line headers, a tight legend on the diagnostics chart and slightly
  clipped funnel arrows; I tightened header typography, adjusted chart y-axis headroom and re-verified every
  slide.
- **Representing nuanced findings honestly.** Rather than showing a single headline score, the slides explicitly
  highlight that fine-tuning's `54.40` clean-only chrF++ is fairer than the `65.13` leaked subset, that higher
  chrF++ still hides obligation/negation drops, and that human-human kappa (`0.11`) makes judge-human kappa a
  lower bound.
