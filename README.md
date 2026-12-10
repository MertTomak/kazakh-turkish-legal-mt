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

`TODO(Mert)`: each rule, how many rows it removed or flagged and why (`data/clean/cleaning_log.csv`).

### 2.3 Leakage measurement and group split

`TODO(Mert)`. `python -m src.data.stats` adds the table of the cleaned splits here, including how
many dev/test Kazakh sources still occur in train (should be 0).

### 2.4 Diagnostic set (negation / obligation / numbers)

`TODO(Mert)`: `data/diagnostic/negation_modality.tsv`, how candidates were selected and labelled.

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

# 2. Cleaning and split: TODO(Mert)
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
