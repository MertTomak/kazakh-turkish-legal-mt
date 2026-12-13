# Görkem Göksu — 2309111084 (GitHub: gorkemgoksu)

Role: the NLLB translation systems (direct, English pivot, fine-tuning) and the pivot error analysis.

## Code

| File | What it does |
|---|---|
| `src/translate_nllb.py` | `nllb600m_direct`, `nllb600m_pivot_en`, `nllb600m_pivot_ru` with one pinned checkpoint and fixed decoding settings; keeps the pivot intermediate text; writes a `.meta.json` record for every run; refuses to fall back to the CPU silently |
| `src/finetune_nllb.py`, `configs/finetune.yaml` | `nllb600m_ft`: fine-tuning on the clean train split with per-epoch dev selection, sized for an 8 GB GPU; then decodes through `translate_nllb` with the baseline settings |
| `src/pivot_analysis.py` | English-step scores of the pivot route and the 30-item error-analysis sheet (appendix G columns), with a label checker |
| `src/ft_leakage.py` | loose train matches of the test set inside the fine-tuning sample (`results/ft_train_loose_match__seed13.json`) |
| `tests/test_translate_nllb.py`, `tests/test_finetune_nllb.py`, `tests/test_pivot_analysis.py`, `tests/test_ft_leakage.py` | unit tests; none of them downloads a model |

## Runs and results

- Dev and test predictions of `nllb600m_direct` and `nllb600m_pivot_en` (with `.en.txt` and
  `.meta.json`), run on an RTX 4050 Laptop GPU after the test freeze.
- Pivot step analysis on dev (`results/pivot_steps__dev.json`).
- AI-produced qualitative pivot analysis, prepared with OpenAI Codex (gpt-6.1-sol): 30 dev
  annotations with evidence and provenance in `results/ai_analysis/`, summarized by
  `src/eval/pivot_ai_report.py` and discussed in README section 6. These are AI judgments,
  not independently validated human annotations, and are excluded from human calibration.
- Quantitative pivot finding: English-step quality and final Turkish pivot quality have a
  sentence-level Spearman correlation of 0.551; the pivot beats direct on 49.7% of sentences in
  the lowest English-step quartile and 71.4% in the highest quartile.
- Memory and speed measurements that set the fine-tuning batch size (peak 8.9 GB at batch 8,
  5.8 GB at batch 2).
- `nllb600m_ft` seed 13 on the RTX 4050 Laptop GPU: 12,000 train pairs, 1 epoch, 69.8 min of
  training; dev and test predictions with `.meta.json`.
- Calibration labels: 30 items in `data/calibration/sheets/gorkem.tsv` (PR #18).
- Error analysis, direct vs pivot on test: labelled 20 of the 69 rows of `results/error_analysis.tsv`
  (seed-13 random sample; `annotator` = `gorkem`) and wrote the findings in README section 6.

## Reviews

- PR #1 (cleaning): found that the near-duplicate search missed pairs just above the 0.8 Jaccard
  threshold (LSH recall); fixed before PR #1 was merged.
- PR #3 (rule 6): re-ran the cleaning from raw data and confirmed identical splits and item sets;
  noted that the `.gz` hashes depend on the zlib build.

## Problems and how they were solved

- `M2M100`'s slow tokenizer could not open the Hugging Face cache under a non-ASCII Windows user
  folder: set `HF_HOME` to an ASCII path (NLLB uses the fast tokenizer and is not affected).
- `transformers` 5 does not record the model revision: the revision is pinned in the code and
  written to every record.
- A 30-step fine-tuning smoke run used 10.2 GB on a 6 GB GPU: dev checks now run in half precision,
  the submitted run uses batch 2 × 16 accumulation, and memory is logged separately for training
  and the dev check.
- The laptop GPU disappeared on battery power and a test run silently fell back to the CPU: the
  script now stops when no GPU is visible.
- The fine-tuned model's dev translation took 250 min instead of about 45: the Windows system log
  shows the laptop asleep from 19:36 to 23:04 during the run, so the recorded time is wall-clock.
