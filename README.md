# Kazakh → Turkish Legal Machine Translation (COE025 Project 4)

We translate Kazakh legal text into Turkish. We clean the legal part of a human-translated parallel
corpus, remove train–test leakage, compare the classical and neural methods from the course with
pretrained multilingual models, and fine-tune NLLB-200 on our clean split. Because the corpus is
parallel in four languages, we also test whether translating through English or Russian helps.

> Results table goes here (copied from `results/benchmark.csv`).
>
> Sections marked `TODO(name)` are filled by that team member. Every number in this file must come
> from a committed script.

## 1. Why it is novel

`TODO(Mert, Görkem)`. Points to cover:

- Kazakh is a low-resource language. The legal domain matters, because a lost negation or
  obligation changes the law.
- KazParC's official test split is random by line, and legal text repeats boilerplate. We measure
  how many official test sentences have a near-copy in training, and how much that inflates scores.
- Direct kk→tr compared with kk→en→tr and kk→ru→tr on the same sentences.
- A hand-checked negation / obligation / number test set, because BLEU and chrF++ do not see a lost "not".

## 2. Data

### 2.1 Source and license

KazParC, the human-translated part (Yeshpanov et al., LREC-COLING 2024,
[arXiv:2403.19399](https://arxiv.org/abs/2403.19399)), CC BY 4.0, gated on
[Hugging Face](https://huggingface.co/datasets/issai/kazparc); see `DATA_LICENSE.md`. The synthetic
part (SynC, Google Translate output) is not used: machine output is not a trustworthy reference.

`src/data/import_kazparc.py` reads the six downloaded CSV files and writes
`data/raw/kazparc_legal.jsonl.gz`: every row of the `legal_docs` domain with its text unchanged, plus
`official_split`, the row's split in KazParC's own kk-tr split. The file is gzip-compressed with a
fixed timestamp (uncompressed it is about 103 MB, above GitHub's 100 MB limit), so the same input
always gives the same bytes. `data/raw/SOURCES.json` records the SHA256 of each downloaded file;
`data/raw/checksums.txt` records the SHA256 of the outputs.

### Raw data: KazParC legal domain

| Official KazParC split | Rows | kk tokens | tr tokens | kk mean len | tr mean len |
|---|---:|---:|---:|---:|---:|
| not in kk-tr split | 181 | 1,962 | 1,957 | 10.84 | 10.81 |
| test | 750 | 16,501 | 16,143 | 22.0 | 21.52 |
| train | 61,001 | 1,507,182 | 1,489,902 | 24.71 | 24.42 |
| valid | 15,251 | 376,082 | 371,540 | 24.66 | 24.36 |
| **all** | 77,183 | 1,901,727 | 1,879,542 | 24.64 | 24.35 |

Whole corpus: 371,902 rows (edu_and_sci 46,252, fiction 32,932, general 94,988, legal_docs 77,183, mass_media 120,547); only legal_docs is used.

Copied from `results/data_stats.md` (`python -m src.data.stats`). Tokens are whitespace tokens.
The length distribution is in `results/figures/length_legal.svg`.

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
| 6 | EN and RU as witnesses: both disagree with tr on numbers, or rule 4 flag + one disagrees on numbers | drop | 41 |
| 6 | any other witness disagreement (length, or numbers in one witness) | flag | 1,476 |
| 8 | exact duplicate (kk, tr) | drop | 156 |
| 8 | non-test row in the same near-duplicate group as an official test row | drop | 378 |

77,183 raw rows → 75,619 kept, 1,564 dropped.

- **Rule 2, one-word rows.** The 291 drops include correct glossary pairs such as
  "donor" → "bağışçı". We drop them on purpose: they are dictionary entries, not sentences, so
  they test nothing about sentence translation and give degenerate sentence-level BLEU/chrF.
- **Rule 4 only flags.** The percentile band removes about 1% of rows by construction, and most
  of them are correct (short headings, terms). A flagged row is dropped only when a witness
  (rule 6) also disagrees with the Turkish on numbers.
- **Rule 6 drops only on numbers.** The EN/RU lengths move with the Kazakh length, so a witness
  length check repeats rule 4's weak signal. When it could drop rows, it dropped 448 rows on
  length alone, and in the audit sample 25 of the 26 rows it dropped were correct translations
  ("İlaç üretimi.", "Genel oy hakkı"). Length disagreements are now only flagged.
- **There is no rule 7.** It was an IBM Model 1 alignment score; plan v5 removed the IBM1 model,
  and the rule went with it. The other rules keep their numbers so the logs stay comparable.
- **Manual audit of rules 4 and 5.** `python -m src.data.audit sample` draws 50 rows of each rule's
  decisions (seed 13) into `data/audit/`; every row was read against the EN and RU witnesses and marked
  `really_wrong` yes/no with a note. `python -m src.data.audit summarize` counts them in
  `data/audit/audit_summary.json`.
  - Rule 4 (flag): **5 of 50** flagged rows are real translation errors (a wrong term, a missing
    clause, a broken sentence). 45 are correct translations that are just short or long. One of the 5
    is dropped later by rule 5; the other 4 stay in the data, so about 8% of the flagged rows that we
    keep are bad. This supports flagging instead of dropping.
  - Rule 5 (drop): **38 of 50** dropped rows really disagree on numbers: misaligned sentence pairs,
    numbers left out or added by the Turkish (often from a different law version), or broken dates.
    12 are false alarms: Roman numerals (`XXI` = 21, 3 rows), numbers written as words
    (`он сегіз`, `yüzde on beş`, 5 rows), units (`m2`, `m3`, 2 rows), `90-шы жылдар` = 1990s and a
    list marker `3)`. So about a quarter of rule 5's drops are correct pairs; we accept this loss
    (under 1% of the data) to keep number errors out of the references.

### 2.3 Leakage measurement and group split

**Near duplicates.** Rows are grouped by the Jaccard similarity of character 5-gram sets of the
normalised Kazakh text (≥ 0.8). MinHash LSH (128 permutations, seed 13) only proposes candidate
pairs at a lower threshold (0.6), and the exact Jaccard decides. With LSH at 0.8, about half of
the pairs at Jaccard 0.80–0.85 were never proposed.

**Leakage of the official split.** 38 of the 737 official test rows (5.16%) have a near copy in
KazParC's official train or valid split (`leaked_in_official_split = true`). This is the only
leakage number: `cleaning_summary.json` and `split_report.json` both count this field.

**Our split.**

| Split | Rows | What it is |
|---|---|---|
| train | 67,394 | remaining groups, 90% |
| dev | 7,488 | remaining groups, 10%, seed 13 |
| test | 737 | official test rows after cleaning, nothing else |

The 378 official train/valid rows that share a group with a test row are dropped (rule 8 above),
so no group is in two splits and no test Kazakh source has an exact or ≥ 0.8 near copy in train
(`split_report.json`, `checks`). The 38 leaked rows stay in test; the evaluation reports their
scores separately.

**Frozen files** (gzip with mtime 0, so two runs give the same bytes):

| File | SHA256 |
|---|---|
| `data/clean/test.jsonl.gz` | `db1cb7a2922d88540c600f1874f6fea53e09cc0c60aa10875ee2f159b2d3c88c` |
| `data/sets/calib_ids.txt` (100 ids) | `8f5091b104dcace6b971bb37254254363f4bb61b284dedd93335807bac5957cf` |
| `data/sets/judge_ids.txt` (300 ids, contains calib) | `24402e670bd7406c1315cfcdbe5211829eb122e203268a0e821aa9b9e31ed1f8` |

### 2.4 Diagnostic set (negation / obligation / numbers)

`data/diagnostic/negation_modality.tsv` holds 200 test sentences with columns
`id, has_negation, has_obligation, numbers, ref_ok, note`. The evaluation uses it to check whether
a system keeps negation, obligation and numbers.

**Selection** (`python -m src.data.diagnostic_candidates select`, seed 13). From the 711 test rows
with at most 60 Kazakh tokens, three pools are built from Kazakh cues: negation (`емес`, `жоқ`, negative
verb suffixes; 121 rows), obligation (`тиіс`, `міндетті`, `керек`, `қажет`; 201 rows) and numbers
(113 rows). 80, 70 and 50 rows are drawn from them without repeats, which gives 200 candidates.
The cue lists drop known false hits such as `немесе` ("or") and `қамау` ("detention").

**Labels** (sentence-level, 0/1):

- `has_negation`: the sentence negates a predicate, prohibits something, or says "without"/"unless".
  Lexical negation inside a term (`резидент емес` "non-resident", `үкіметтік емес` "non-governmental")
  and "except" (`қоспағанда`) are not counted.
- `has_obligation`: the sentence states a duty (`тиіс`, `міндетті`, deontic `керек`/`қажет`,
  `міндеттенеді` "undertakes"). The nouns `міндет`/`міндеттеме` ("duty", "obligation"), the adjectives
  `міндетті`/`қажетті` ("compulsory", "necessary") and the adverb `міндетті түрде` ("certainly") are not.
- `ref_ok`: the Turkish reference keeps the negation, the obligation and every number of the source.
  An obligation rendered with the Turkish future tense (`içerecektir`) counts as kept.

Result: 73 rows with negation, 77 with obligation (18 with both, 68 with neither), 72 with numbers.
`ref_ok = 0` for 3 rows: two references drop the obligation, one drops "without forming a permanent
establishment". All numbers match between source and reference.

**Pattern check** (`measure` → `data/diagnostic/pattern_precision.json`). The Turkish patterns in
`src/eval/diagnostics.py` are run on the 197 references with `ref_ok = 1` or nothing to keep:

| Pattern | TP | FP | FN | Precision | Recall |
|---|---|---|---|---|---|
| negation | 50 | 8 | 22 | 0.862 | 0.694 |
| obligation | 57 | 26 | 17 | 0.687 | 0.770 |

The diagnostic scores therefore carry this pattern error. Most negation misses are nominal
negations (`olmaması`, `edilmemesi`, `sunulmaması`, `açıklamadan`); most false negations are lexical
`olmayan` ("non-"). Most false obligations are the noun `yükümlülük` and the adjective `zorunlu`;
most missed obligations use the future tense (`içerecektir`), first person `-malıyız`, or `taahhüt eder`.

## 3. Models

`TODO(Zeynep, Görkem)`: one table with role (baseline / contribution), architecture, exact model
(for example `facebook/nllb-200-distilled-600M`, not "NLLB"), pretrained or not, parameters,
hardware and training time. Baselines and our own trained models are kept in separate rows.

## 4. Metrics and protocol

- **Main metric: chrF++** (sacreBLEU, character n-grams up to 6 plus word bigrams). Kazakh and
  Turkish are agglutinative: one wrong suffix makes a whole word wrong for BLEU, while chrF++ still
  credits the shared characters. The KazParC paper also reports chrF, so our numbers can be compared.
- **Secondary metric: BLEU** (sacreBLEU defaults: 13a tokenizer, mixed case, exponential smoothing),
  because it is the most common MT metric. The exact sacreBLEU signature of each metric is stored in
  every run file.
- **Meaning checks** (`src/eval/diagnostics.py`): on the diagnostic set, the share of outputs that
  keep the source's negation, obligation and numbers. These are rule-based, so we also report how
  often the rules fire on the human references (the ceiling of the check).
- **Confidence:** 95% bootstrap interval over test sentences (1000 resamples, seed 2026). Two systems
  are compared with a paired bootstrap on the same resampled sentences (`src/eval/compare.py`).
- **Seeds:** models trained by us run with seeds 13, 42 and 2026; we report mean ± standard deviation.
- **Discipline:** every choice (thresholds, epochs, beam size) is made on `dev`. The `test` split is
  read only with `--final`, once, after everything is frozen.
- **Subsets:** each run also reports the test sentences that had a near-copy in KazParC's official
  train/valid (`leaked_in_official_split`) separately from the rest.

Each run writes `results/runs/<system>__seed<seed>__<split>.json`; `src/eval/aggregate.py` checks
all of them and builds `results/benchmark.csv` and the figures. No table is edited by hand.

## 5. Results

`TODO(Batuhan, 12 Dec)`: `results/benchmark.csv`, `results/figures/chrf_by_system.svg`,
`pivot.svg`, `leakage.svg`, `diagnostics.svg`, and what they show.

## 6. Error analysis

`TODO(Zeynep, Görkem)`: annotated outputs in `results/error_analysis.tsv` and the most telling examples.

## 7. Limitations

`TODO(all)`.

## 8. Folder structure

| Path | Purpose |
|---|---|
| `src/data/import_kazparc.py` | Downloaded KazParC CSVs → `data/raw/kazparc_legal.jsonl.gz` with checksums |
| `src/data/stats.py` | Data tables (`results/data_stats.*`) and `results/figures/length_legal.svg` |
| `src/eval/metrics.py` | chrF++ and BLEU via sacreBLEU, per-sentence statistics |
| `src/eval/bootstrap.py` | Bootstrap confidence interval and paired bootstrap test |
| `src/eval/diagnostics.py` | Negation, obligation and number checks on system outputs |
| `src/eval/evaluate.py` | Scores one prediction file → one run JSON |
| `src/eval/compare.py` | Paired bootstrap between two systems |
| `src/eval/aggregate.py` | All run JSONs → `results/benchmark.csv` and figures |
| `data/raw/` | Raw data, sources and checksums (see 2.1) |
| `results/` | `data_stats.*`, `predictions/`, `runs/`, `benchmark.csv`, `figures/` |
| `tests/` | Tests for data import, statistics and evaluation |
| `requirements.txt` | Pinned package versions (Python 3.12) |
| `pytest.ini` | Lets `pytest` import `src` from the repository root |
| `.gitignore` | Keeps caches, virtual environments, model weights and planning notes out of the repository |
| `LICENSE`, `DATA_LICENSE.md` | Code license (MIT) and data license (CC BY 4.0) |
| `contributions/` | One file per team member |
| `HANDOFFS.md`, `TODO.md` | Team coordination notes during the project; deleted before submission |

`TODO(all)`: add your own files to this table.

## 9. How to reproduce

```bash
python -m venv .venv && .venv/Scripts/activate      # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

# 1. Raw data: accept the KazParC terms on Hugging Face and download from its kazparc/ folder:
#    01_kazparc_all_entries.csv, 04_kazparc_train_kk_tr.csv, 10_kazparc_valid_kk_tr.csv,
#    16_kazparc_test_kk_tr.csv, 14_kazparc_test_kk_en.csv, 15_kazparc_test_kk_ru.csv
python -m src.data.import_kazparc --kazparc <folder>
python -m src.data.import_kazparc --kazparc <folder> --check   # rebuilds and compares checksums

# 2. Cleaning and split (thresholds are already in configs/clean.yaml; refit only on purpose)
python -m src.data.clean --fit-thresholds   # optional: refit bands on official train+valid
python -m src.data.clean                    # clean + dedup + split + item sets -> data/clean, data/sets
python -m src.data.diagnostic_candidates measure   # diagnostic pattern check
# 3. Training and translation: TODO(Zeynep, Görkem)

# 4. Scoring (one command per prediction file), then the table and figures
python -m src.eval.evaluate --system <system> --seed <seed> --split dev
python -m src.eval.evaluate --system <system> --seed <seed> --split test --final
python -m src.eval.aggregate
python -m src.data.stats

pytest
```

## 10. Licenses, citation and team

Our code is under the MIT License (`LICENSE`). The data in `data/` is derived from KazParC and keeps
its CC BY 4.0 license (`DATA_LICENSE.md`).

`TODO(Batuhan)`: team table (name, student ID, GitHub username, role) with links to `contributions/`.
