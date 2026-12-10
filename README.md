# Kazakh → Turkish Legal Machine Translation (COE025 Project 4)

> Results table goes here (copied from `results/benchmark.csv`).

## 1. Why it is novel
## 2. Data
### 2.1 Source and license
### 2.2 Cleaning rules

`python -m src.data.clean` reads `data/raw/kazparc_legal.jsonl.gz` (77,183 legal rows) and applies
the rules below in order. A row dropped by one rule is not seen by the next one, so each dropped
row is counted once; raw = kept + dropped is checked on every run. Every decision is in
`data/clean/cleaning_log.csv` (`id, rule, action, detail`), the counts in
`data/clean/cleaning_summary.json`. Thresholds come only from official train+valid rows
(`--fit-thresholds`, written to `configs/clean.yaml`).

| Rule | What it checks | Action | Rows |
|---|---|---|---|
| 1 | Unicode NFC, zero-width characters, quotes, spaces | fix | (text fixed, row kept) |
| 2 | empty side, fewer than 2 words, kk copied into tr | drop | 291 |
| 3 | kk not Cyrillic / tr not Latin (≥ 80% of letters) | drop | 10 |
| 4 | length ratio len(tr)/len(kk) outside the 0.5–99.5 percentile band | flag | 782 |
| 5 | numbers (articles, dates, amounts) differ between kk and tr | drop | 688 |
| 6 | EN and RU as witnesses: both disagree with tr, or rule 4 flag + one disagrees | drop | 491 |
| 6 | only one witness disagrees | flag | 1,026 |
| 8 | exact duplicate (kk, tr) | drop | 155 |
| 8 | non-test row in the same near-duplicate group as an official test row | drop | 370 |

77,183 raw rows → 75,178 kept, 2,005 dropped.

- **Rule 2, one-word rows.** The 291 drops include correct glossary pairs such as
  "donor" → "bağışçı". We drop them on purpose: they are dictionary entries, not sentences, so
  they test nothing about sentence translation and give degenerate sentence-level BLEU/chrF.
- **Rule 4 only flags.** The percentile band removes about 1% of rows by construction, and most
  of them are correct (short headings, terms). A flagged row is dropped only when a witness
  (rule 6) also disagrees with the Turkish.
- **There is no rule 7.** It was an IBM Model 1 alignment score; plan v5 removed the IBM1 model,
  and the rule went with it. The other rules keep their numbers so the logs stay comparable.
- Manual audit of rules 4 and 5 (50 rows each): `TODO(Mert, 12 Dec)`.

### 2.3 Leakage measurement and group split

**Near duplicates.** Rows are grouped by the Jaccard similarity of character 5-gram sets of the
normalised Kazakh text (≥ 0.8). MinHash LSH (128 permutations, seed 13) only proposes candidate
pairs at a lower threshold (0.6), and the exact Jaccard decides. With LSH at 0.8, about half of
the pairs at Jaccard 0.80–0.85 were never proposed.

**Leakage of the official split.** 36 of the 729 official test rows (4.94%) have a near copy in
KazParC's official train or valid split (`leaked_in_official_split = true`). This is the only
leakage number: `cleaning_summary.json` and `split_report.json` both count this field.

**Our split.**

| Split | Rows | What it is |
|---|---|---|
| train | 67,004 | remaining groups, 90% |
| dev | 7,445 | remaining groups, 10%, seed 13 |
| test | 729 | official test rows after cleaning, nothing else |

The 370 official train/valid rows that share a group with a test row are dropped (rule 8 above),
so no group is in two splits and no test Kazakh source has an exact or ≥ 0.8 near copy in train
(`split_report.json`, `checks`). The 36 leaked rows stay in test; the evaluation reports their
scores separately.

**Frozen files** (gzip with mtime 0, so two runs give the same bytes):

| File | SHA256 |
|---|---|
| `data/clean/test.jsonl.gz` | `d6ddea2f3eed01a1aabd823055f8e2e91f093ed02e73f31cf95d4be3d0c955cf` |
| `data/sets/calib_ids.txt` (100 ids) | `4a1f9c5fdcdaadf125c71b079248f90d92a27d4f4c81eef69ec7d475df75dfcb` |
| `data/sets/judge_ids.txt` (300 ids, contains calib) | `810859ef1f153cd58292cd21237eb6e1310fa558c8c56d13692f38f1e797ceeb` |

### 2.4 Diagnostic set (negation / obligation / numbers)
## 3. Models
## 4. Metrics and protocol
## 5. Results
## 6. Error analysis
## 7. Limitations
## 8. Folder structure
## 9. How to reproduce
## 10. Licenses, citation and team
