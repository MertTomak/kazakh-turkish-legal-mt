# Kazakh → Turkish Legal Machine Translation (COE025 Project 4)

We translate Kazakh legal text into Turkish. We clean the legal part of a human-translated parallel
corpus (KazParC), remove train–test leakage, and compare direct kk→tr translation with going through
English (kk→en→tr) using the same NLLB-200 600M model. We also fine-tune NLLB-200 on our clean split.
Three LLM judges compare the two routes, and we check them against human labels.

Test set: 737 official legal sentences, scored once (`results/benchmark.csv`, section 5).

| System | chrF++ | BLEU | Negation kept | Obligation kept | Numbers kept |
|---|---|---|---|---|---|
| `nllb600m_direct` kk→tr | 45.45 | 14.93 | 69.4% | 82.4% | 93.1% |
| `nllb600m_pivot_en` kk→en→tr | 49.10 | 18.00 | 68.1% | 71.6% | 90.3% |
| `nllb600m_ft` kk→tr, fine-tuned (seed 13) | **55.09** | **25.12** | 63.9% | 78.4% | 95.8% |

> Every number in this file comes from a committed script.

## Contents

1. [Why it is novel](#1-why-it-is-novel)
2. [Data (source, cleaning, leakage & diagnostics)](#2-data)
3. [Models (Direct, Pivot & Fine-Tuning)](#3-models)
4. [Metrics and protocol](#4-metrics-and-protocol) · [4b. LLM judges (council of three)](#4b-llm-judges-council-of-three)
5. [Results](#5-results)
6. [Error analysis](#6-error-analysis)
7. [Limitations](#7-limitations)
8. [Folder structure](#8-folder-structure)
9. [How to reproduce](#9-how-to-reproduce)
10. [Licenses, citation and team](#10-licenses-citation-and-team)

## 1. Why it is novel

**Who needs it.** Kazakhstan and Türkiye share treaties, trade and investment, and a growing
amount of Kazakh law has to be read in Turkish. Kazakh is a low-resource language, and parallel
Kazakh–Turkish legal data is scarce. In law a small error is not small: a lost "not" or a "shall"
that becomes "may" changes what the text requires.

**The data is ours to clean.** We take the legal part of KazParC (77,183 rows), clean it with
logged rules and audit two of the rules by hand (section 2.2). KazParC's official test split is
random by line, and legal text repeats the same boilerplate, so we measure how many official test
sentences have a near copy in the official train or valid split: 38 of 737 (5.16%, section 2.3). We
remove those copies from our training data and report the leaked sentences separately.

**The pivot question.** Kazakh and Turkish are both Turkic languages, so a direct model may keep the
structure better, while the English pivot has far more training data behind it. We compare direct
kk→tr with kk→en→tr using the same NLLB-200 model on the same frozen test sentences, and we keep the
English middle step so we can see where an error happens.

**Measuring what BLEU misses.** We built a hand-labelled set of 200 test sentences for negation,
obligation and numbers (section 2.4). It shows whether each route keeps the legal meaning, which
surface overlap scores do not show.

**Checking the judges.** Three LLM judges from three companies compare the two routes in three rounds,
and we measure how often they agree with each other and with human labels (Cohen's kappa,
section 4b).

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

All systems use one pretrained checkpoint, `facebook/nllb-200-distilled-600M` (Transformer
encoder-decoder, 615,073,792 parameters, revision `f8d333a`). The source language is set on the
tokenizer (`kaz_Cyrl`) and the target language is forced as the first generated token
(`forced_bos_token_id`: `tur_Latn` = 256184, `eng_Latn` = 256047). Every route decodes with the same
settings: beam 4, `max_length` 256, batch 16, fp16 on GPU. Each prediction file has a
`.meta.json` record next to it with every setting, the input hash and the timings.

**Baselines (pretrained, not trained by us)**

| System | Route | Training | Hardware | Inference dev / test (7,488 / 737 rows) |
|---|---|---|---|---|
| `nllb600m_direct` | kk → tr | none | RTX 4050 Laptop 6 GB | 47.7 / 3.4 min |
| `nllb600m_pivot_en` | kk → en → tr, English kept in `.en.txt` | none | RTX 4050 Laptop 6 GB | 76.9 / 7.1 min |

**Our contribution (trained by us)**

| System | Route | Training | Hardware | Training time | Inference dev / test |
|---|---|---|---|---|---|
| `nllb600m_ft` | kk → tr | 12,000 pairs sampled from our clean train split, 1 epoch, seed 13 | RTX 4050 Laptop 6 GB | 69.8 min | 250.1 / 3.1 min |

Fine-tuning (`src/finetune_nllb.py`, defaults in `configs/finetune.yaml`): Adafactor, learning rate
1e-4, 5% warm-up, bf16 on RTX 30/40 cards and fp16 on others. The shared 256k-token embedding
stays frozen, so 352.7M of the 615M weights are trained (peak training memory 5.8 GB). After every
epoch a fixed dev sample (seed 13) is translated with the baseline decoding settings, and the epoch
with the best dev chrF++ is kept. The kept model then translates dev and test through the same code
as the baselines, so the fine-tuned system differs from `nllb600m_direct` only in its weights.

The submitted run was cut down to fit the time we had on one laptop GPU: 12,000 of the 67,394
train pairs (seeded sample), 1 epoch, batch 2 × 16 gradient accumulation (effective 32), and a
200-row dev check. The command is in section 9; the record is
`checkpoints/nllb600m_ft_seed13/train_summary.json`, copied into the `.meta.json` of each
prediction file. Only seed 13 was trained. The 250.1 min of dev inference is wall-clock time: the
laptop went to sleep from 19:36 to 23:04 during the run (Windows system log), so about 42 min was
spent translating, in line with the 47.7 min of `nllb600m_direct`.

Why fine-tuning counts as our contribution and the pretrained routes do not: the baselines are
someone else's model run as published; `nllb600m_ft` is a model we trained on data we cleaned and
split, and it is compared with the same checkpoint before training.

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
- **Seeds:** the submitted fine-tuned model was run once, with seed 13. Seeds 42 and 2026 were not
  completed before the compute deadline, so we report the single run and do not claim a mean or
  standard deviation across seeds.
- **Discipline:** every choice (thresholds, epochs, beam size) is made on `dev`. The `test` split is
  read only with `--final`, once, after everything is frozen.
- **Subsets:** each run also reports the test sentences that had a near-copy in KazParC's official
  train/valid (`leaked_in_official_split`) separately from the rest.

Each run writes `results/runs/<system>__seed<seed>__<split>.json`; `src/eval/aggregate.py` checks
all of them and builds `results/benchmark.csv` and the figures. No table is edited by hand.

## 4b. LLM judges (council of three)

BLEU and chrF++ compare strings. They do not tell us whether a translation kept the legal meaning,
so we also ask LLM judges which of two translations is better, and then check the judges against
humans (section 4, calibration). The compared systems are `nllb600m_direct` and `nllb600m_pivot_en`
(required); `nllb600m_ft` against the better baseline is run if quota and time allow.

### Judges

| Judge | Provider | Model | Vendor | Runs on |
|---|---|---|---|---|
| J1 (main) | Gemini API, free key | `gemini-3.8-flash` (chosen on `dev`, see below) | Google | Zeynep |
| J2 | Groq, free key (OpenAI-compatible API) | `openai/gpt-oss-120b` (chosen on `dev`, see below) | OpenAI | Zeynep |
| J3 | Ollama 0.40.21, local (OpenAI-compatible API) | `qwen3:8b` (digest `500a1f067a9f`, 5.2 GB, 4-bit) | Alibaba | Batuhan (RTX 4070 Laptop, 8 GB) |

Three vendors, so the judges do not share one training history. J1 was chosen on the first 30 `dev`
items (next section). J2 was chosen on the same items. J3 is the largest open model that fits an
8 GB laptop GPU, from a third vendor. Three settings were needed to get valid answers, all found on
dev or on 5–10 test items before the full run (no scores were looked at):

- reasoning off with `reasoning_effort: "none"` (`src/judge/providers.py`). Ollama's `/v1` endpoint
  ignores `"think": false`: on 5 items it then wrote 1,312 tokens with 3.5k characters of hidden
  reasoning, against 230 tokens without;
- the server started with `OLLAMA_CONTEXT_LENGTH=6144 OLLAMA_FLASH_ATTENTION=1
  OLLAMA_KV_CACHE_TYPE=q8_0`. With the default 4,096-token context, a 10-item legal batch (about
  3,350 prompt tokens) overflowed, the system prompt was dropped and every answer failed to parse;
- the laptop on mains power: on battery the GPU was throttled to about 3 tokens/s.

With these, J3 judged 300 items × 3 rounds in 30 requests per round with no parse failure
(`ollama/judge_meta.json`).
Exact model names, dates and the prompt hash are in each `judge_meta.json`. J3's hash
(`463ac305…`) differs from J1 and J2 (`a60bf6fc…`) only because J3 ran on a Windows checkout with
CRLF line endings; the prompt text sent to the model was the same. `run_judge.py` now hashes the
prompt with LF endings, and `.gitattributes` keeps `prompts/` byte for byte. If two judges agree on
almost every item, the second adds nothing; the inter-judge kappa below shows whether that happens.

### Choosing J1 (dev only, no test data)

The free Gemini tier limits requests **per project and per day**, and the limits differ a lot by model.
On the AI Studio rate-limit page (11 Dec 2026) the text models with a non-zero limit were:

| Model | RPM | TPM | RPD |
|---|---:|---:|---:|
| `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite` | 15 | 250K | 500 |
| `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-2.5-flash-lite` and others | 5-10 | 250K | 20 |

One comparison needs 90 requests (300 items x 3 rounds / 10 per request), so the 20-per-day models
need several keys. We tried one strong model and both Lite models on the first 30 `dev` items,
rounds 1 and 2, with `prompts/judge_v1.txt` (`results/judge_dev/`, produced by
`run_judge.py --split dev --limit 30 --out-root results/judge_dev/<model>` and `summarize.py`):

| 30 dev items | `gemini-3.1-flash-lite` | `gemini-3.5-flash-lite` | `gemini-3.8-flash` |
|---|---:|---:|---:|
| items lost to JSON errors (after 3 retries) | 10 per round | 0 | 0 |
| position flip rate | 0.43 | 0.30 | 0.13 |
| review share of decisions | 0.57 | 0.30 | 0.13 |
| wins direct / pivot_en / review | 3 / 10 / 17 | 2 / 19 / 9 | 4 / 22 / 4 |

`gemini-3.8-flash` was by far the most consistent, so it is J1. Agreement between runs comes from
`python -m src.judge.compare_judges --a <run> --b <run> --rounds 1 2`: `gemini-3.5-flash-lite` and
`gemini-3.8-flash` gave the same decision on 21 of 30 items, and on 18 of the 20 items where both
decided (`gemini-3.5-flash-lite` and `gemini-3.1-flash-lite`: 10 of 30). Two things to keep in mind:

- This is a consistency check on 30 items without human labels. It shows which model is steadier,
  not which is right; accuracy against humans is the calibration kappa.
- Quota forces a deviation from the 10-items rule: J1 uses 20 items per request (45 requests per
  comparison, several keys of different team members, each from its own account). On the same 30
  `dev` items, round 1 with 20 items per request gave the same winner as with 10 on 27 of 30
  (`results/judge_dev/gemini-3.8-flash_batch20/`, `compare_judges --rounds 1`). `judge_meta.json`
  records `items_per_request`.

### Choosing J2 (dev only, no test data)

On Groq we tried `openai/gpt-oss-120b` and `openai/gpt-oss-20b` on the same first 30 `dev` items,
rounds 1 and 2, with the same prompt (`results/judge_dev/groq_gpt-oss-*`). Both are reasoning models.
With default settings `gpt-oss-120b` spent its whole token budget on reasoning and returned empty
answers, so J2 runs with `reasoning_effort: low` (recorded as `provider_settings` in
`judge_meta.json`).

| 30 dev items | `gpt-oss-20b` | `gpt-oss-120b` |
|---|---:|---:|
| position flip rate | 0.60 | 0.23 |
| review share of decisions | 0.87 | 0.23 |
| wins direct / pivot_en / tie / review | 0 / 0 / 4 / 26 | 5 / 16 / 2 / 7 |

`gpt-oss-20b` sent 87% of the items to review and is useless as a judge. `gpt-oss-120b` gave the
same decision as `gemini-3.8-flash` on 18 of the 20 items where both decided. Its vendor (OpenAI)
differs from J1 (Google). The free tier allows about 200K tokens per day per organization, so the
real run used three keys from separate accounts in turn and 10 items per request.

### Protocol

One script runs all three providers with the same prompt, items, A/B assignment and rounds. Only
the model changes: `python -m src.judge.run_judge --judge gemini|groq|ollama ...`.

| Round | The judge sees | Purpose |
|---|---|---|
| 1 | Kazakh source, A, B (system names hidden) | first decision: A / B / tie / review |
| 2 | same items, A and B swapped, in a new request | position bias: does the same text win? |
| 3 | source, A, B and the human reference | does the reference change the decision? |

- **A/B assignment:** seeded (13), made with `src.eval.calibration.make_mapping` and stored in
  `results/judge/<a>__vs__<b>/mapping.json`. The human labelling sheets use the same mapping. No
  analysis code reads it until all judges and rounds are finished.
- **Items:** the 300 ids in `data/sets/judge_ids.txt` (they contain the 100 calibration ids).
- **Requests:** 10 items per request (J1: 20, see "Choosing J1"), in a new random order each time; every request is a separate
  call with no chat history, so round 2 really is a new session. `temperature=0`. 300 items x 3
  rounds = 90 requests per judge and comparison (45 for J1 with 20 items per request).
- **Strict JSON:** the answer must be a list with the exact ids. A wrong answer is asked again
  (at most 3 retries); after that the items are stored as `review` with `parse_failed = true` and the
  retries are counted in `judge_meta.json`. Runs resume where they stopped (free-tier quota).
- **Prompt:** `prompts/judge_v1.txt`. It names the text as legal, makes the judge check facts first
  (parties, negation, obligation, numbers, dates, durations, conditions) and fluency second, and
  forbids choosing by position or length. It was developed on `dev` only and never tuned on test.
  Any change makes it `judge_v2` and all rounds are rerun. In round 3 one sentence is added: the
  reference is a human translation and can also contain errors.
- **Keys** are read from the environment only (`GEMINI_API_KEYS`, `GROQ_API_KEY`); several Gemini
  keys are used in turn when one hits its limit.

### Definitions

| Term | Definition |
|---|---|
| decision | round 1 and round 2 pick the same system (or both say tie); otherwise `review` |
| position flip rate | items where the winning text changed after the swap / items judged in both rounds |
| review share | items whose decision is `review` (flips included) / items judged |
| conflict | round 3 picks another system or tie than the decision of rounds 1-2 (items already `review` are not counted); written to `conflicts.tsv` for bilingual reading |
| council decision | majority of the three judges' decisions, `review` when there is no majority |

### Outputs and reproduction

```bash
python -m src.judge.run_judge --judge gemini --a nllb600m_direct --b nllb600m_pivot_en \
    --split test --ids data/sets/judge_ids.txt --round 1    # then --round 2, --round 3
python -m src.judge.summarize                                 # after all judges and rounds
python -m src.eval.calibration report --a nllb600m_direct --b nllb600m_pivot_en
```

- `results/judge/<a>__vs__<b>/<judge>/round{1,2,3}.jsonl`, `conflicts.tsv`, `judge_meta.json`
- `results/judge_summary.json` and `results/records/judge_summary.csv`: wins per system, ties,
  review share, position flip rate, conflicts, council result, inter-judge kappa and kappa against
  the human labels (with and without the `tie`/`review` labels).
- `results/records/` (`python -m src.eval.records`): the other record tables, built from the
  committed JSON files: `translation_runs.csv` (one row per prediction file), `judge_runs.csv` (one
  row per judge and round), `scores.csv` (one row per scored run) and `calibration.csv` (each human
  label next to every judge's decision and the council's).

### Results

Numbers are copied from `results/judge_summary.json` (300 items, `nllb600m_direct` vs
`nllb600m_pivot_en`, `judge_v1`). Kappa against humans uses the labels in
`data/calibration/labels.tsv` (`python -m src.eval.calibration collect`): 120 labels from the four
labellers on all 100 calibration items, 20 of them labelled by two people. Items labelled twice
count only when the two people agree, so 89 items are compared. Kappa is over the four labels
(A/B/tie/review mapped to systems), with a 95% bootstrap interval.

| Judge | Wins direct | Wins pivot | Tie | Review share | Position flip rate | Conflicts | kappa vs humans |
|---|---:|---:|---:|---:|---:|---:|---:|
| J1 | 92 | 123 | 19 | 0.22 | 0.18 | 13 | 0.33 [0.18, 0.47] |
| J2 | 51 | 78 | 66 | 0.35 | 0.34 | 41 | 0.20 [0.09, 0.30] |
| J3 | 58 | 70 | 11 | 0.54 | 0.53 | 37 | 0.14 [0.01, 0.26] |
| Council | 62 | 85 | 16 | 0.46 | n/a | n/a | 0.28 [0.16, 0.39] |

Wins exclude `review` (J1: 66 items, J2: 105, J3: 161, council: 137). Among the decided items J1
prefers the pivot in 57%, J2 in 60%, J3 in 55% and the council in 58%. J2 says `tie` far more often than J1 and is less stable under the A/B swap.

Inter-judge kappa J1-J2: 0.34 (95% CI 0.27-0.41, agreement 0.50) over all four labels, but 0.81
(95% CI 0.70-0.91, agreement 0.91, n=112) on the items where both picked a system. They disagree
mostly on whether an item is a tie or needs review, not on which system is better. J1-J3: 0.20
(95% CI 0.13-0.28) over all labels, 0.57 (0.39-0.73, n=99) where both picked a system. J2-J3: 0.12
(0.04-0.19), 0.68 (0.43-0.86, n=57). J3 flips its answer after the A/B swap on 53% of the items, so
more than half of its decisions become `review`: the small local model reads Kazakh legal text far
less reliably than J1 and J2. Where it does commit, it mostly agrees with them. Did the reference change decisions (round 3)? J1 contradicted its own round 1-2 decision on
13 items and J2 on 41; the items are in each judge's `conflicts.tsv` for bilingual reading.
**Calibration against the humans.** On the items where both the judge and the human picked a
system, kappa is J1 0.46 (n=56), J2 0.46 (n=33),
J3 0.12 (n=44) and the council 0.52 (n=43). Over all four labels
J1 agrees with the humans best (0.33), and the
council of three is close to it while also deciding more items. J3 alone is near chance, so it should not be
trusted on its own. Two things limit these numbers. First, the human reference is noisy: on the
20 items labelled by two people they agreed on 9 (kappa 0.11,
95% CI [-0.21, 0.45]); nobody on the team reads Kazakh, and the labellers worked from the English
and Russian witnesses. Second, the samples are small (89 items), so the intervals are wide.
Reading the disagreements shows that the human label is not always the right one. For `LD000699LD` the
human picked the pivot, but the pivot drops "well-prepared" (*hazırlıklı*), which the English witness
and the Turkish reference both keep; J1 and J2 picked the direct output for exactly that reason. The
kappa is therefore a lower bound on how well the judges work, not a verdict against them. Every
disagreement, with the source, both outputs, the human note and each judge's reasons, is in
`results/calibration/disagreements_readable.md` (`python -m src.judge.review_tables disagreements`).

### Limits of the judges

- Nobody on the team reads Kazakh, and the judges may read it less well than Turkish. A low kappa
  against humans is a finding, not a bug, and is reported as it is.
- Free-tier quota limited the number of items (300 of the test split, not all of it) and made J1 use 20 items per request.
- Human labels come from the English and Russian professional translations of the same source, so
  the calibration is only as good as those witnesses.
- Position bias is measured per judge with one swap; it is not removed, only reported.

## 5. Results

All numbers come from `results/benchmark.csv`, `results/runs/*.json` and `results/comparisons/*.json`.
The test split (737 official legal sentences) was scored once, with `--final`, on 12 Dec.

| System (NLLB-200 600M) | chrF++ [95% CI] | BLEU [95% CI] | Negation kept | Obligation kept | Numbers kept |
|---|---|---|---|---|---|
| `nllb600m_direct` kk→tr | 45.45 [44.51, 46.47] | 14.93 [13.77, 16.10] | 69.4% | 82.4% | 93.1% |
| `nllb600m_pivot_en` kk→en→tr | 49.10 [48.15, 50.04] | 18.00 [16.81, 19.21] | 68.1% | 71.6% | 90.3% |
| `nllb600m_ft` kk→tr, fine-tuned (seed 13) | **55.09** [53.98, 56.21] | **25.12** [23.49, 26.77] | 63.9% | 78.4% | 95.8% |

Dev (7,488 sentences) shows the same order: chrF++ 44.43 direct, 47.87 pivot, 57.93
fine-tuned. The fine-tuned model is one training run (seed 13), so its row has no spread over seeds
(section 3).

- **Pivot beats direct on surface overlap.** The paired bootstrap (1000 resamples, seed 2026) gives
  pivot − direct = **+3.65 chrF++ [+2.79, +4.50]** and **+3.08 BLEU [+2.24, +4.02]**, p < 0.001
  (`results/comparisons/`). All three LLM judges and the council also prefer the pivot on the items
  they decide (section 4b).
- **Fine-tuning on our clean legal data helps most.** Paired bootstrap: fine-tuned − direct =
  **+9.65 [+8.36, +10.84] chrF++** and +10.19 [+8.74, +11.71] BLEU; fine-tuned − pivot =
  **+6.00 [+4.93, +7.11] chrF++** and +7.11 [+5.52, +8.78] BLEU, both p < 0.001. Starting from the
  same checkpoint, in-domain Kazakh-Turkish training beats the English bridge.
- **The pivot loses more legal meaning.** On the diagnostic set (`data/diagnostic/`), the pivot keeps
  the obligation in 71.6% of the 74 obligation items, against 82.4% for the direct route. It also
  keeps the numbers slightly less often (90.3% vs 93.1% of 72 items), and the negation is kept equally
  rarely by both (about 69% of 72 items). The sets are small, so this is a signal, not a verdict. It is
  the kind of error BLEU and chrF++ do not see: through English, "shall" and "must" become plain
  statements. The fine-tuned model keeps the numbers best (95.8%) but the negation
  least often (63.9%), so a higher chrF++ does not mean every legal fact is safe.
- **Leakage.** The 38 official test sentences with a near-copy in KazParC's official train/valid score
  like the rest for the two off-the-shelf routes: direct 41.8 vs 45.7 chrF++, pivot 49.1 vs 49.1. The off-the-shelf
  NLLB checkpoint was not trained on KazParC's official train split, so this split's leakage gives it
  no advantage. It matters for models trained on that split, such as a model fine-tuned on it or
  ISSAI's Tilmash. Whether NLLB saw the same laws in its web-crawled pretraining data is a separate
  question that we cannot check (section 7). The fine-tuned model shows the effect we removed copies
  for: it scores 65.1 chrF++ on the 38 leaked sentences against
  54.4 on the rest. Their near-copies (Jaccard ≥ 0.8) are not in our training data
  (`split_report.json`: 0 test rows with such a copy), but 15 of the 38 leaked sentences still have
  a looser match (Jaccard 0.7–0.8) in train, against 23 of the 699 other sentences
  (`data_stats.json`, `test_loose_train_match`). The leaked sentences are legal boilerplate, so
  looser variants of the same templates that we did not remove are a likely part of the reason.
  The gap is larger in the 12,000 rows the model was actually trained on: 9 of the 38 leaked
  sentences have such a match there, against 5 of the 699 others
  (`results/ft_train_loose_match__seed13.json`, `python -m src.ft_leakage`).
  The fine-tuned score on the 699 other sentences (54.4) is the fairer number.

Figures: `results/figures/chrf_by_system.svg` (scores with intervals), `diagnostics.svg` (meaning
checks), `leakage.svg` (leaked vs clean sentences) and `length_legal.svg` (data).

## 6. Error analysis

**Direct vs pivot on test (reading of 35 items).** `results/error_analysis.tsv` holds 69 test
sentences where one route kept a meaning check the other lost, or where the sentence-level chrF++ gap
was largest (`python -m src.judge.review_tables error-analysis`). Two team members labelled 35 of
them, always from the English witness, the pivot's English step, the Turkish reference and both
outputs. Görkem labelled 20, drawn at random with seed 13 (`annotator` = `gorkem`; an AI assistant
showed each item and pointed at the differences, the decisions are Görkem's). Zeynep labelled 15,
drawn at random with seed 13 from the other 49 (`annotator` = `zeynep`; an AI assistant drafted each
label from the same columns, Zeynep checked every row and agreed with all 15, so these labels are
not independent of the AI draft). The other 34 rows are not labelled. Nobody on the team reads
Kazakh, so the readings rest on the English witness and the Turkish reference. Because the rows were
selected for disagreement, the counts describe this sample, not the error rate of either system.

In the 35 items, `error_step` is `both` 16 times, `direct` 10, `pivot_en` 4, `pivot_tr` 3 and `none`
twice, so the direct output has a meaning error in 26 of them and the pivot output in 23. The
`error_type` tags overlap: `term` 22, `omission` 8, `fluency` 7, `obligation` 4, `role` 4,
`addition` 3 and `number` 1. Of the 7 items where only the pivot is wrong, 4 start in the English
step and 3 in the Turkish step. Terms dominate for both routes; the pivot's characteristic failure
is a change in obligation or in who may do what, as in `LD076394LD` below.

| Test item | What happened | Label |
|---|---|---|
| `LD004305LD` | The witness says the Government *should ensure*; the English step makes it *will*, so the pivot Turkish loses the obligation (-malıdır) that direct keeps. | `obligation`, `pivot_en` |
| `LD049761LD` | The English step keeps *a professional state*; the Turkish step picks the wrong sense, *durum* instead of *devlet*. | `term`, `pivot_tr` |
| `LD031666LD` | Direct turns *Global Education Monitoring Report* into *Küresel Bilim İzleme Hesapı*; the pivot matches the reference. | `term`, `direct` |
| `LD074572LD` | Direct turns *hydrocarbons* into *karbonhidratlar*; the pivot's Turkish step repeats *yetkili* over and over and loses the whole sentence. | `term, number, fluency, omission`, `both` |
| `LD037764LD` | Both say *kavramlar* for *tanımlar*; the large chrF++ gap is word overlap, not a meaning error. | `none` |
| `LD076394LD` | The English step is right ("None of the Members ... may apply"), but the Turkish says *hiçbiri ... uygulayabilir*, so the prohibition becomes permission. | `obligation`, `pivot_tr` |
| `LD074211LD` | The witness has no subject; the English step adds *The public has the right*, and both Turkish outputs name *Halk* as the one entitled. | `role, addition`, `both` |
| `LD073172LD` | Direct repeats *her yıl* four times and loses the selection and transfer of functions; the pivot keeps the meaning with awkward word order. | `term, omission, fluency`, `direct` |

The English-pivot route can be inspected before its second translation step because KazParC has a
human English witness. On all 7,488 dev sentences, the generated English reaches 63.16 chrF++
against that witness. Its sentence-level score has a Spearman correlation of 0.551 with the final
Turkish pivot score. The pivot beats the direct route on 62.0% of dev sentences, but this share is
only 49.7% in the lowest English-step quartile and rises to 71.4% in the highest quartile. This
is consistent with error propagation, but correlation of overlap scores alone cannot establish
which step caused a semantic error. The committed source is `results/pivot_steps__dev.json`,
produced by `python -m src.pivot_analysis steps --split dev`.

**AI qualitative reading of the pivot steps (not human labels).** OpenAI Codex (gpt-6.1-sol)
annotated the 30 dev items in `results/ai_analysis/error_analysis_pivot__dev.tsv`, comparing the
human English witness, generated English and final Turkish, with the Turkish reference as a
cross-check. Each row records the error types, severity, step, evidence, explanation and AI
provenance. These annotations have not been validated by a human Kazakh reader. They are not part
of the human calibration or the judge-human kappa. The original human-reading sheet at
`results/error_analysis_pivot__dev.tsv` remains separate.

The sample was drawn with seed 13 **only from dev outputs below the median pivot chrF++**; it
cannot estimate the error rate of the whole dev or test set. The AI reading identifies an error
in 29 items (24 major, 5 minor), with one item judged to have no clear error. The reported step is
`en` for 9 items, `tr` for 9 and `both` for 11; the no-error item has step `none`. Error tags overlap:
20 items have `term`, 10 `omission`, 10 `role`, 6 `fluency` and 2 `number`. Counts come from
`results/ai_analysis/pivot_dev_summary.json`, regenerated and validated with
`python -m src.eval.pivot_ai_report`. This command counts the committed judgments; it does not
independently establish their correctness.

| Dev item | Evidence in the outputs | AI interpretation |
|---|---|---|
| `LD003852LD` | Human and generated English both say "compulsory insurance"; final Turkish says "İhtiyaclı sigorta". | `term`, `tr`: the second step loses the compulsory-insurance concept. |
| `LD008124LD` | The witness says "ninety calendar days prior"; generated English changes the temporal relation, and final Turkish says "dokuz takvim günü". | `number, term, role`, `both`: the English step damages the condition, and the Turkish step additionally changes ninety to nine. |
| `LD056052LD` | The witness prohibits covert actions **against** advocates; generated English instead starts "Lawyers ... are prohibited from conducting". | `role`, `en`: the protected party is recast as the actor; Turkish carries the confusion forward. |
| `LD075239LD` | Generated English retains the President as the submitting authority; final Turkish starts with the Prime Minister's candidacy and leaves the authority unspecified. | `omission, role`, `tr`: a legally relevant actor disappears. |
| `LD076839LD` | "Enrolment in the registers of voters" becomes "Seçmenler listesine dahil edilme". | `none`: a low overlap score does not by itself establish a meaning error. |

References also need checking: for `LD052547LD`, the English witness is a fragment, while the
Turkish reference supports the generated English clause about taking conditions into account.
The AI annotation therefore records repetition/fluency, rather than treating that clause as an
unsupported addition. The fixed tag set has no tense category; the `term` tag for `LD070905LD`
(past failure changed into a general/future statement) is an approximate classification, with
the exact problem recorded in its note.

## 7. Limitations

- **Few and noisy human labels.** The judge-human kappa rests on 89 items and the human-human
  check on 20, where two labellers agreed on only 9. The labellers do not read Kazakh and judged
  through the English and Russian translations, so they can miss what only the Kazakh source shows.
- **One reference per sentence and a small diagnostic set.** BLEU and chrF++ compare against one
  professional translation, which also contains errors (section 2.2). The negation, obligation and
  number checks are rule-based and cover 72–74 items each, so a difference of a few items moves them by
  several points.
- **J3 depends on its settings.** The local judge only works with reasoning switched off, a larger
  context and mains power (section 4b). With other settings or another quantization its answers, and
  so its kappa, may differ.

- **NLLB's own training data.** We measured leakage inside KazParC (section 2.3), but NLLB was
  pretrained on a large web crawl and we cannot check whether it saw these Kazakh laws or their
  Turkish translations, because such texts are openly available. A high score on a test sentence
  may therefore partly be memory. The same question applies to every pretrained model we compare,
  and to the fine-tuned model, which starts from the same checkpoint. We report it as a limit,
  not as a measured number.
- **The judges see part of the test set, through small free models.** The three judges rate 300 of the
  737 test sentences (`data/sets/judge_ids.txt`), and all three are free-tier or local models: J1 reads
  20 items per request, J3 flips its answer after the A/B swap on 53% of the items, and J2 on 34%.
  Their agreement with the humans rests on 100 calibration items labelled by four people who do not
  read Kazakh (section 4b). We report this as a limit of the method, not as a ranking of the models.
- **Cleaning is not perfect in either direction.** Rule 5 (numbers) drops 688 rows; in a seeded
  audit of 50, 12 were correct translations (Roman numerals, numbers written as words, units), so
  it also removes some good data. Rule 4 (length ratio) only flags; 5 of 50 audited flagged rows
  were really wrong, and 4 of those stay in the data (section 2.2).
- **Leakage is measured on the Kazakh side only,** with character 5-gram Jaccard ≥ 0.8. A
  reworded copy of a test sentence below that threshold is not caught.
- **The test set is small and mixed.** 737 sentences give wide confidence intervals for small
  differences, and KazParC's "legal" domain also holds speeches and UN documents, not only statutes.
- **The diagnostic set has one labeller,** who read the Kazakh meaning through the English and
  Russian translations. The automatic Turkish checks it measures are imperfect: precision 0.86 /
  recall 0.69 for negation and 0.69 / 0.77 for obligation (`data/diagnostic/pattern_precision.json`),
  so the "kept" rates in section 5 are estimates.
- **The fine-tuning run is a constrained single run.** It uses a seeded sample of 12,000 of the
  67,394 clean training pairs, one epoch and seed 13 because only one 6 GB laptop GPU was available.
  It therefore does not measure the variance across seeds requested in the original plan, and it
  must not be read as the result of training on the full clean split.

## 8. Folder structure

| Path | Purpose |
|---|---|
| `configs/clean.yaml` | Cleaning thresholds, seeds and split sizes |
| `configs/finetune.yaml` | Default NLLB fine-tuning hyperparameters and memory-conscious batch settings |
| `src/translate_nllb.py` | Direct and English-pivot NLLB translation, intermediate English output and run metadata |
| `src/finetune_nllb.py` | NLLB fine-tuning, dev checkpoint selection and final split decoding |
| `src/pivot_analysis.py` | English-step metrics and the seeded 30-item pivot error-analysis sheet |
| `src/ft_leakage.py` | Loose train matches (Jaccard ≥ 0.7) of the test set inside the fine-tuning sample |
| `src/data/clean.py` | Cleaning rules 1–6 and 8 → `data/clean/cleaned.jsonl.gz`, `cleaning_log.csv`, `cleaning_summary.json` |
| `src/data/dedup.py` | Near-duplicate groups (MinHash LSH + exact Jaccard) and leakage of the official split |
| `src/data/split.py` | Leak-free group split → `data/clean/{train,dev,test}.jsonl.gz`, `split_report.json` |
| `src/data/sets.py` | Calibration (100) and judge (300) item ids → `data/sets/` |
| `src/data/audit.py` | Seeded audit sheets for rules 4 and 5 and their summary → `data/audit/` |
| `src/data/diagnostic_candidates.py` | Diagnostic set: candidate draw, final file and pattern check → `data/diagnostic/` |
| `src/data/import_kazparc.py` | Downloaded KazParC CSVs → `data/raw/kazparc_legal.jsonl.gz` with checksums |
| `src/data/stats.py` | Data tables (`results/data_stats.*`) and `results/figures/length_legal.svg` |
| `src/**/__init__.py` | Empty package markers, so `python -m src....` works |
| `src/eval/metrics.py` | chrF++ and BLEU via sacreBLEU, per-sentence statistics |
| `src/eval/bootstrap.py` | Bootstrap confidence interval and paired bootstrap test |
| `src/eval/diagnostics.py` | Negation, obligation and number checks on system outputs |
| `src/eval/evaluate.py` | Scores one prediction file → one run JSON |
| `src/eval/compare.py` | Paired bootstrap between two systems |
| `src/eval/aggregate.py` | All run JSONs → `results/benchmark.csv` and figures |
| `src/eval/records.py` | Prediction, judge, run and label files → record tables in `results/records/` |
| `src/eval/kappa.py` | Cohen's kappa with a bootstrap interval |
| `src/eval/calibration.py` | Shared A/B mapping, judge decisions, council vote, labelling sheets, `collect` and kappa report |
| `src/judge/run_judge.py` | LLM judge runner for Gemini, Groq and Ollama, three rounds, resume, parse retries |
| `src/judge/providers.py` | Provider clients, key rotation, retries and provider settings |
| `src/judge/decisions.py` | Decision rule and conflicts, built on `src/eval/calibration.py` |
| `src/judge/summarize.py` | Judge summary, council and inter-judge kappa → `results/judge_summary.json`, `results/records/judge_summary.csv` |
| `src/judge/review_tables.py` | Reading tables: judge-human disagreements → `results/calibration/disagreements_readable.md`, error-analysis candidates → `results/error_analysis.tsv` |
| `src/judge/compare_judges.py` | Agreement between two judge runs, used to choose J1 and J2 on `dev` |
| `src/eval/label_sheet.py` | Terminal helper for filling a calibration sheet |
| `src/eval/check_labels.py` | Terminal helper for checking AI-drafted error-analysis labels by hand (`python -m src.eval.check_labels --annotator <name>`) |
| `src/eval/pivot_ai_report.py` | Validate AI provenance and source-text identity; summarize the separate pivot AI annotations |
| `prompts/judge_v1.txt` | The judge prompt |
| `data/raw/` | Raw data, sources and checksums (see 2.1) |
| `data/clean/` | Cleaned data, frozen splits and their reports (see 2.2–2.3) |
| `data/sets/` | Frozen calibration and judge item ids |
| `data/audit/` | Rule 4 and 5 audit sheets and `audit_summary.json` |
| `data/diagnostic/` | Labelled negation / obligation / number set and `pattern_precision.json` |
| `data/calibration/sheets/` | One labelling sheet per person (30 items each) |
| `data/calibration/labels.tsv` | All filled labels, merged by `src.eval.calibration collect` |
| `results/judge/`, `results/judge_dev/` | Judge outputs per comparison and judge, and the `dev` trials used to choose J1 and J2 (`results/judge_dev/<model>/s.json` and `s.csv` are `summarize.py`'s output for that trial) |
| `results/figures/` | All figures: cleaning histograms (`clean_length_ratio.svg`, `clean_script_ratio.svg`), data (`length_legal.svg`) and results (`chrf_by_system.svg`, `diagnostics.svg`, `leakage.svg`) |
| `results/pivot_steps__dev.json`, `results/error_analysis_pivot__dev.tsv` | Quantitative pivot-step analysis and its human-reading sheet |
| `results/ft_train_loose_match__seed13.json` | Loose train matches of leaked and other test rows, full train vs the fine-tuning sample |
| `results/` | `data_stats.*`, `predictions/`, `runs/`, `benchmark.csv`, `figures/` |
| `results/comparisons/` | Paired bootstrap results between two systems (`src.eval.compare`) |
| `results/calibration/` | Judge-human disagreements as a reading table |
| `results/ai_analysis/` | Explicitly AI-produced pivot annotations, provenance notes and a reproducible count summary; excluded from human calibration |
| `results/records/` | Record tables as CSV: translation runs, judge runs, scores, judge summary, calibration |
| `tests/` | Tests for data import, cleaning, split, item sets, audit, diagnostic set, statistics and evaluation |
| `requirements.txt` | Pinned package versions (Python 3.12) |
| `pytest.ini` | Lets `pytest` import `src` from the repository root |
| `.gitignore` | Keeps caches, virtual environments, model weights and planning notes out of the repository |
| `.gitattributes` | Stores `data/`, `results/` and `prompts/` byte for byte (no CRLF conversion), so checksums match on every OS |
| `LICENSE`, `DATA_LICENSE.md` | Code license (MIT) and data license (CC BY 4.0) |
| `contributions/` | One file per team member |
| `presentation/` | Project presentation deck (`COE025_Project4_Kazakh_Turkish_Legal_MT.pptx`, 7 main slides + 5 Q&A appendix slides) |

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
# 3. Translation and fine-tuning (NLLB-200 600M; needs a CUDA GPU, or pass --cpu)
#    For a CUDA build of torch: pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cu130
python -m src.translate_nllb --route direct   --split dev     # and --split test
python -m src.translate_nllb --route pivot_en --split dev     # and --split test
python -m src.finetune_nllb --seed 13 --max-train-rows 12000 --epochs 1 --batch-size 2 \
    --grad-accum 16 --dev-eval-rows 200 --splits test dev     # the submitted run
python -m src.pivot_analysis steps --split dev                # English-step scores of the pivot
python -m src.ft_leakage --seed 13 --max-train-rows 12000     # loose train matches in the ft sample

# 4. Scoring (one command per prediction file), then the table and figures
python -m src.eval.evaluate --system <system> --seed <seed> --split dev
python -m src.eval.evaluate --system <system> --seed <seed> --split test --final
python -m src.eval.aggregate
python -m src.eval.pivot_ai_report                            # count existing AI annotations; does not generate human labels
python -m src.data.stats

# 5. LLM judges (keys only in the environment; see section 4b)
python -m src.judge.run_judge --judge gemini --a nllb600m_direct --b nllb600m_pivot_en \
    --split test --ids data/sets/judge_ids.txt --round 1          # then --round 2, --round 3
python -m src.judge.run_judge --judge groq --model openai/gpt-oss-120b --vendor OpenAI ...   # J2
python -m src.judge.run_judge --judge ollama --model qwen3:8b --vendor Alibaba ...           # J3
python -m src.judge.summarize --judges gemini groq ollama
python -m src.eval.label_sheet --sheet data/calibration/sheets/<name>.tsv   # human labels
python -m src.eval.calibration collect && python -m src.eval.calibration report \
    --a nllb600m_direct --b nllb600m_pivot_en
python -m src.eval.records                                  # record tables

pytest
```

## 10. Licenses, citation and team

Our code is under the MIT License (`LICENSE`). The data in `data/` is derived from KazParC and keeps
its CC BY 4.0 license (`DATA_LICENSE.md`).

| Name | Student ID | GitHub | Role | Contribution |
|---|---|---|---|---|
| Cemal Batuhan Baş | 2309111036 | `BatuhanbasSwe` | Raw data, evaluation and calibration, J3 judge, coordination | [file](contributions/CEMAL_BATUHAN_BAS_2309111036_BatuhanbasSwe.md) |
| Mert Tomak | 2409011055 | `MertTomak` | Cleaning, leak-free split, item sets, audit, diagnostic set | [file](contributions/MERT_TOMAK_2409011055_MertTomak.md) |
| Zeynep Çelik | 2309111135 | `zeynepcelikx` | LLM judges (J1, J2), prompt, judge summary | [file](contributions/ZEYNEP_CELIK_2309111135_zeynepcelikx.md) |
| Görkem Göksu | 2309111084 | `gorkemgoksu` | NLLB direct and pivot translation, fine-tuning, pivot analysis | [file](contributions/GORKEM_GOKSU_2309111084_gorkemgoksu.md) |
| Yağız Efe Gökçe | 2309111075 | `YagizEfeGokce` | Presentation slides and live delivery | [file](contributions/YAGIZ_EFE_GOKCE_2309111075_YagizEfeGokce.md) |
