# Data license

The files in `data/raw/`, `data/clean/` and `data/diagnostic/` are derived from
**KazParC** (Kazakh Parallel Corpus), released by ISSAI, Nazarbayev University,
under the Creative Commons Attribution 4.0 International license (CC BY 4.0).

> Yeshpanov et al., "KazParC: Kazakh Parallel Corpus for Machine Translation",
> LREC-COLING 2024. arXiv:2403.19399. https://huggingface.co/datasets/issai/kazparc

Changes we made: we kept only the `legal` domain, removed or flagged lines with
the cleaning rules described in the README (every removed line is listed in
`data/clean/cleaning_log.csv`), grouped near-duplicates and re-split by group.
The labels in `data/diagnostic/negation_modality.tsv` are our own work and are
released under the same license.

TODO (Batuhan): confirm the license tag on the Hugging Face dataset card.
