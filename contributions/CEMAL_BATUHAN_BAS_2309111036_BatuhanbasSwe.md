# Cemal Batuhan Baş — 2309111036 — BatuhanbasSwe

Role: raw data import, evaluation and calibration pipeline, the local judge (J3), coordination and submission.

## What I did

- **Raw data.** I wrote the import of KazParC's legal domain. It reads the six downloaded CSV files and writes
  `data/raw/kazparc_legal.jsonl.gz`: 77,183 rows, text unchanged, plus each row's official kk-tr split. It also
  writes the SHA256 of every input and output file and has a `--check` mode that rebuilds the files byte for byte.
- **Evaluation.**
  - chrF++ (main metric) and BLEU through sacreBLEU, with the signatures stored.
  - 95% bootstrap confidence intervals and a paired bootstrap test.
  - Negation, obligation and number checks on the diagnostic set.
  - Leaked vs non-leaked scores on the official test rows, and per-domain scores.
  - `evaluate` refuses the test split without `--final`.
  - One run JSON per prediction file. `aggregate` checks all run files and builds the benchmark table and the figures.
- **Data statistics.** `stats.py` builds the data tables in the README and the sentence-length figure. Every
  number in those tables comes from this script.
- **Judge calibration.**
  - Cohen's kappa with a bootstrap interval.
  - The shared, seeded A/B mapping (`make_mapping`), which the judge script and the human sheets both use.
  - The judge decision per item, with the position-flip rate.
  - The council majority vote.
  - The labelling sheets: 25 items per person plus 20 double-labelled items, without the reference, the judge
    verdicts or the system names.
  - The report: judge-human, judge-judge and human-human kappa, and a disagreement table.
- **J3, the local judge.** I installed Ollama and ran `qwen3:8b` (Alibaba) on my GPU as the third judge of the
  council: 300 items × 3 rounds with no parse failure. I set `reasoning_effort: "none"` for Ollama in
  `src/judge/providers.py`, with a test.
- **Final test run.** I scored the direct and English-pivot systems on the test set with `--final` and ran the
  paired comparisons (#9, folded into #17).
- **README.** I wrote the kappa column and the calibration paragraph (section 4b), the results and leakage text
  (section 5), parts of the limits (section 7), the file table (section 8) and the team table (section 10), and
  merged the other members' sections into it.
- **Leakage check.** `stats.py` counts how many test sentences still have a looser train match (Jaccard ≥ 0.7):
  15 of the 38 leaked sentences, 23 of the 699 others (`results/data_stats.json`).
- **Coordination.** I wrote the team plan, reviewed PRs #1, #4, #5, #7, #8, #16 and #18, approved and merged
  #4, #5, #7, #8, #16 and #18, and labelled my 30 calibration items.

## Files I wrote

| File | Purpose |
|---|---|
| `src/data/import_kazparc.py` | KazParC CSV files → `data/raw/` with checksums and `--check` |
| `src/data/stats.py` | Data tables and the length figure |
| `src/eval/metrics.py` | chrF++, BLEU, per-sentence statistics |
| `src/eval/bootstrap.py` | Bootstrap interval, paired bootstrap |
| `src/eval/diagnostics.py` | Negation / obligation / number checks |
| `src/eval/evaluate.py` | Prediction file → run JSON (`--final` guard, leak and domain subsets) |
| `src/eval/compare.py` | Paired bootstrap between two systems |
| `src/eval/aggregate.py` | Run JSONs → `results/benchmark.csv` and figures |
| `src/eval/kappa.py` | Cohen's kappa with bootstrap interval |
| `src/eval/calibration.py` | A/B mapping, judge decisions, council, sheets, kappa report |
| `tests/test_metrics.py`, `test_stats.py`, `test_import_kazparc.py`, `test_calibration.py` | Tests for the above |
| `data/raw/*`, `data/calibration/sheets/*`, `results/judge/…/mapping.json` | Raw data, labelling sheets, shared mapping |
| `.gitattributes`, `requirements.txt` (evaluation pins), `DATA_LICENSE.md` (license check) | Repository setup |

## Problems and fixes

- **The plain legal JSONL is 103 MB, over GitHub's 100 MB limit.** I stored it gzip-compressed with a fixed
  timestamp, so the checksum is the same on every run.
- **CRLF line endings on Windows changed the checksums.** I made every writer use LF and added `.gitattributes`
  so that `data/` and `results/` stay byte-exact.
- **The first test design moved 226 near-copies from train into test.** That made 24% of the test set copies of 31
  boilerplate sentences. I found it while running the cleaning pipeline in review. The test set is now the
  official test rows only (737).
- **The leak comparison counted those moved rows as non-leaked.** It now uses only the official test rows.
- **The bootstrap had to be fast enough for 1000 resamples.** It works on summed per-sentence sacreBLEU
  statistics, and a test checks that it matches the full corpus score.
- **J3 (qwen3:8b) answers could not be parsed.** There were three causes:
  - The OpenAI-compatible endpoint ignores `think: false`, and the model wrote thousands of hidden reasoning
    tokens. Only `reasoning_effort: "none"` turns reasoning off.
  - The default 4,096-token context cut off the system prompt on long legal batches. I served Ollama with a
    6,144-token context, flash attention and a q8 KV cache.
  - On battery power the laptop GPU was throttled to about 3 tokens/s.
- **J3's prompt hash differed from J1 and J2.** My Windows checkout had CRLF line endings and the hash was taken
  over the raw bytes; the text sent to the model was the same. The hash now ignores line endings and
  `.gitattributes` keeps `prompts/` byte for byte.
- **A wrong claim in my README draft.** I first wrote that NLLB was never trained on KazParC. Mert pointed out
  that we can only say this for the official split; I reworded it and added the web-crawl limit.

## Pull requests

- #2 Raw legal data, data statistics, evaluation and calibration pipeline
- #6 Calibration labelling sheets, shared A/B mapping, my labels, this file
- #9 Final test scores: direct vs pivot, paired comparison (included in #17)
- #10 J3 judge (qwen3:8b, Ollama): results, council, inter-judge kappa
- #17 Judge-human calibration, README kappa column, results, limits, files, leakage count
- Reviews: #1 (changes requested, fixed by Mert), #4 and #5 (comments, then approved and merged), #7, #8, #16 and #18 (approved and merged)
