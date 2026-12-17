# Zeynep Çelik — 2309111135 — zeynepcelikx

Role: LLM judge pipeline (J1 Gemini and J2 Groq runs, prompt, summary), judge section of the README, calibration labels.

## What I did

- **Judge runner.** One script (`src/judge/run_judge.py`) runs all three providers (Gemini, Groq, Ollama) with the
  same prompt, items, A/B mapping and rounds:
  - Round 1 is blind A/B, round 2 swaps A and B in a new request, round 3 adds the human reference.
  - Every request is a separate call with no chat history, with `temperature=0`.
  - The answer must be a strict JSON list with the exact ids. A wrong answer is asked again (at most 3 times);
    after that the items are stored as `review` with `parse_failed = true`, and the retries are counted.
  - Runs resume after a quota stop, and `--retry-parse-failed` asks the failed items again.
  - It uses the shared mapping from `src.eval.calibration.make_mapping` and never regenerates it.
- **Providers** (`src/judge/providers.py`). Gemini through google-genai with key rotation on rate limits and
  retries on server overload. Groq and Ollama through the OpenAI-compatible client, with several Groq keys used
  in turn. Settings that reasoning models need (`reasoning_effort: low` for gpt-oss) are stored in `judge_meta.json`.
- **Prompt** (`prompts/judge_v1.txt`). It names the text as legal, makes the judge check facts first (parties,
  negation, obligation, numbers, dates, durations, conditions) and fluency second, and forbids choosing by position
  or length. It was developed on `dev` only.
- **Choosing the judges on `dev`.** I compared models on the first 30 `dev` items by how steady they are
  (position flip rate, review share, JSON errors, agreement with each other), with no test data:
  `gemini-3.8-flash` for J1 and `openai/gpt-oss-120b` for J2. Both Gemini Lite models and `gpt-oss-20b` were
  rejected (`results/judge_dev/`, `src/judge/compare_judges.py`).
- **Real runs.** J1 and J2, 300 items x 3 rounds each, direct vs pivot_en (`results/judge/.../gemini`, `.../groq`).
  Decisions, position flip rate, review share, conflicts and inter-judge kappa are in `results/judge_summary.json`
  (built by `src/judge/summarize.py`).
- **README.** Section 4b (judges, choice of J1 and J2, protocol, definitions, reproduction, results, limits) and
  the pretraining-data note in section 7.
- **Calibration.** I labelled my 30 items by hand (`data/calibration/sheets/zeynep.tsv`) and wrote a small terminal
  helper for filling label sheets (`src/eval/label_sheet.py`) that shows no system names or judge results.
- **Reading tables.** `src/judge/review_tables.py` builds two tables for people: the judge-vs-human disagreements
  with the source, both outputs under their system names, the human note and each judge's reasons
  (`results/calibration/disagreements_readable.md`), and the raw error-analysis sheet of 69 test sentences
  (`results/error_analysis.tsv`) with the pivot's English middle step, so a reader can see in which step an error
  appeared.
- **Error analysis labels.** An AI assistant drafted the labels for 15 rows of that sheet (drawn at random with seed 13
  from the rows Görkem did not label; `annotator` = `ai_draft`). I checked all 15 by hand with
  `src/eval/check_labels.py`, which shows each row next to its draft label and changes `annotator` to `zeynep` only
  for the rows I confirm; I agreed with all 15, so these labels are not independent of the AI draft. README section 6
  counts them together with Görkem's 20.
- **Reviews.** I reviewed and merged Mert's PRs #11–#14 and Görkem's PR #23.

## Files I wrote

| File | Purpose |
|---|---|
| `src/judge/run_judge.py` | Judge runner, three rounds, resume, parse retries, conflicts file |
| `src/judge/providers.py` | Gemini, Groq and Ollama providers, key rotation, retries, provider settings |
| `src/judge/decisions.py` | Decision rule, conflicts, verdict labels (built on `src/eval/calibration.py`) |
| `src/judge/summarize.py` | Wins, review share, flips, conflicts, council, inter-judge kappa → `results/judge_summary.json` |
| `src/judge/compare_judges.py` | Agreement between two runs, used to choose J1 and J2 on `dev` |
| `src/eval/label_sheet.py` | Terminal helper for filling one calibration sheet |
| `src/eval/check_labels.py` | Terminal helper for checking AI-drafted error-analysis labels by hand |
| `src/judge/review_tables.py` | Disagreement table and the raw error-analysis sheet |
| `prompts/judge_v1.txt` | The judge prompt |
| `tests/test_run_judge.py`, `test_judge_decisions.py`, `test_summarize.py`, `test_providers.py`, `test_compare_judges.py`, `test_label_sheet.py`, `test_check_labels.py`, `test_review_tables.py` | Tests for the above |
| `results/judge/…/{gemini,groq}`, `results/judge_dev/`, `results/judge_summary.json` | Judge outputs and dev trials |

## Results

- J1 (`gemini-3.8-flash`): position flip rate 0.18, review share 0.22, 13 conflicts with the reference.
- J2 (`gpt-oss-120b`): position flip rate 0.34, review share 0.35, 41 conflicts.
- J1 and J2 agree on the system in 91% of the 112 items where both picked one (kappa 0.81); over all four labels
  kappa is only 0.34, because they disagree mostly on tie against review.
- Both judges prefer the English pivot among the items they decide (57% and 60%).

## Problems and how I solved them

- **My first mapping and folder layout differed from the team contract.** I moved the runner to the shared
  `make_mapping` and the `results/judge/<a>__vs__<b>/<judge>/` layout.
- **Gemini's free tier allows 20 requests a day per project for the strongest models.** J1 uses 20 items per
  request and several keys from separate accounts; on `dev` the same winner was chosen for 27 of 30 items as with 10
  items per request.
- **Gemini sometimes answered 503.** The runner now waits and retries, then stops cleanly so the run can resume.
- **`gpt-oss-120b` returned empty answers**, because its reasoning used the whole token budget. J2 runs with
  `reasoning_effort: low`, recorded in `judge_meta.json`.
- **Groq's daily token limit stopped round 3.** I added rotation over several keys and finished all 300 items.
- **One 10-item Groq request failed JSON parsing three times.** I added `--retry-parse-failed`, reran only
  those items and regenerated the summary.
- **`<think>` blocks from reasoning models broke parsing** (found in review). The runner strips them.
- **`conflicts.tsv` first covered only the ids of the last run.** It is now written over all 300 items.

## Still to do

- Nothing open on my side.
