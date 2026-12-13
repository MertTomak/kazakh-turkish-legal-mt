# AI qualitative pivot analysis

`error_analysis_pivot__dev.tsv` contains AI judgments by OpenAI Codex (gpt-6.1-sol).
Every row explicitly records `annotation_origin=ai`, `human_reviewed=false` and the model.
The annotations were prepared for Görkem's section 6 work and have not been validated by
a human Kazakh reader. They must not be described as human annotations or used as human
ground truth for Cohen's kappa. The calibration collector reads `data/calibration/sheets/`,
not this directory; this change does not alter that collector, its inputs or its results.

## Source and procedure

The 30 examples and all their text and score fields are copied unchanged from
`results/error_analysis_pivot__dev.tsv`. That sheet was drawn with seed 13 from dev outputs
below the median pivot chrF++. This is an error-enriched selection, not a random sample
of all translations. It cannot support corpus error rates or an independent test ranking.

The AI compared professional English, generated English and final Turkish, consulting
the Turkish reference as a cross-check. The aim is to identify where information changes,
not to prefer a translation because it has more words in common with a reference. `en`
means the issue already appears in the English intermediate and persists in Turkish;
`tr` means a new issue appears in the Turkish step; `both` records distinct issues in both
steps. These attributions are judgments, not causal experiments or expert adjudications.
The English and Turkish witnesses can themselves be incomplete or wrong.

`source_evidence` is a short anchor for the explanation, not necessarily a verbatim quote.
Error tags may overlap; `major` means a material loss/change of meaning or legal relation,
and `minor` means a localized terminology or fluency problem with the main content intact.
These severity judgments are also provisional.

Known qualifications:

- `LD052547LD`: the English witness is incomplete; the Turkish reference supports the
  additional clause in the generated English. The annotation flags repetition rather
  than asserting a semantic addition.
- `LD070905LD`: the fixed taxonomy has no tense category. `term` is an approximate tag;
  the note specifies the actual past-to-general/future change.
- `LD076839LD`: no clear meaning error is identified despite the selection based on a
  low surface-overlap score.

The source derives from KazParC (Yeshpanov et al., 2024) and retains CC BY 4.0;
see the repository's `DATA_LICENSE.md`. The new categorical judgments and notes are
AI-produced additions, not KazParC's annotations.

## Reproduce the counts

From the repository root, using Python's standard library only:

```sh
python -m src.eval.pivot_ai_report
```

This checks the exact source IDs and text/score fields, validates provenance and label
combinations, and writes `pivot_dev_summary.json` with input SHA256 hashes. It counts
the existing judgments; it does not regenerate the annotations or validate their truth.
The original human-reading sheet stays unchanged. Its future human completion is a
separate result and should have its own summary.
