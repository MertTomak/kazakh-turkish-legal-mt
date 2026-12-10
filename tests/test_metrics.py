"""Tests for src/eval: metrics, bootstrap, diagnostics, evaluate, aggregate."""
import json
import numpy as np
import pytest
from sacrebleu.metrics import BLEU

from src.eval import aggregate
from src.eval.bootstrap import bootstrap_ci, paired_bootstrap
from src.eval.diagnostics import diagnose, has_negation, has_obligation, load_diagnostic_set, numbers
from src.eval.evaluate import main as evaluate_main
from src.eval.evaluate import read_predictions
from src.eval.metrics import corpus_score, make_metric, score_from_stats, sentence_stats

# Week 11 slides 29-31: two notices, lowercased, split on spaces, no smoothing.
SLIDE_HYPS = ["the shuttle will stop today", "our bus leaves the station now"]
SLIDE_REFS = ["the shuttle will not stop today", "our bus leaves the station now"]
SLIDE_BLEU = BLEU(tokenize="none", lowercase=True, smooth_method="none")


def test_bleu_matches_week11_worked_example():
    result = SLIDE_BLEU.corpus_score(SLIDE_HYPS, [SLIDE_REFS])
    assert result.precisions == pytest.approx([100, 800 / 9, 500 / 7, 60])
    assert result.bp == pytest.approx(np.exp(1 - 12 / 11))
    assert round(result.score, 2) == 71.74


def test_clipped_unigram_precision_the_the_the():
    # Slide 26: "the the the" vs "the shuttle stops" -> 1/3.
    result = SLIDE_BLEU.corpus_score(["the the the"], [["the shuttle stops"]])
    assert result.precisions[0] == pytest.approx(100 / 3)


@pytest.mark.parametrize("name", ["chrfpp", "bleu"])
def test_summed_sentence_stats_equal_corpus_score(name):
    hyps = ["Bu kanun yayımı tarihinde yürürlüğe girer.", "Madde 5 uygulanmaz.", "Taraflar anlaşır."]
    refs = ["Bu Kanun yayımlandığı tarihte yürürlüğe girer.", "5 inci madde uygulanmaz.", "Taraflar uzlaşır."]
    metric = make_metric(name)
    stats = sentence_stats(metric, hyps, refs)
    assert score_from_stats(metric, stats.sum(axis=0)) == pytest.approx(corpus_score(metric, hyps, refs))


def _toy_corpus(n=40):
    rng = np.random.default_rng(0)
    words = ["kanun", "madde", "hak", "yükümlülük", "taraf", "sözleşme", "uygulanır", "uygulanmaz"]
    refs = [" ".join(rng.choice(words, 6)) for _ in range(n)]
    good = [r if i % 3 else r.replace("hak", "haklar") for i, r in enumerate(refs)]
    bad = [" ".join(r.split()[:3]) for r in refs]
    return refs, good, bad


def test_bootstrap_ci_is_deterministic_and_contains_point_estimate():
    refs, good, _ = _toy_corpus()
    metric = make_metric("chrfpp")
    ci1 = bootstrap_ci(metric, good, refs, n_resamples=200, seed=7)
    ci2 = bootstrap_ci(metric, good, refs, n_resamples=200, seed=7)
    assert ci1 == ci2
    assert ci1[0] <= corpus_score(metric, good, refs) <= ci1[1]


def test_paired_bootstrap_prefers_better_system():
    refs, good, bad = _toy_corpus()
    result = paired_bootstrap(make_metric("chrfpp"), good, bad, refs, n_resamples=200)
    assert result["delta"] > 0
    assert result["p_value"] < 0.05
    same = paired_bootstrap(make_metric("chrfpp"), good, good, refs, n_resamples=50)
    assert same["delta"] == 0 and same["p_value"] == 1.0


@pytest.mark.parametrize("text,expected", [
    ("Bu hüküm kamu görevlileri için uygulanmaz.", True),
    ("Yabancılar bu hakkı kullanamaz.", True),
    ("Başvuru süresi otuz günden az olmayan bir süredir.", True),
    ("Kişisel veriler rızası olmadan işlenmemelidir.", True),
    ("Bu durum bir suç değildir.", True),
    ("Madde 5 uygulanır.", False),
    ("Bakanlık yönetmelik hazırlamaya yetkilidir.", False),
    ("Kanunun uygulanmasına ilişkin esaslar belirlenir.", False),
])
def test_negation_rules(text, expected):
    assert has_negation(text) is expected


@pytest.mark.parametrize("text,expected", [
    ("Başvurular yazılı olarak yapılmalıdır.", True),
    ("İşveren sigorta yaptırmakla yükümlüdür.", True),
    ("Bu bildirim zorunludur.", True),
    ("Sözleşmenin temeli iyi niyettir.", False),
    ("Kararın gerekçesi yazılır.", False),
    ("Sözleşme şartları ekte yer alır.", False),
])
def test_obligation_rules(text, expected):
    assert has_obligation(text) is expected


def test_numbers_merge_thousand_groups_and_leading_zeros():
    assert numbers("1 000 теңге, 5-бап") == numbers("1.000 tenge, madde 5") == {"1000", "5"}
    assert numbers("14,000 and 05") == {"14000", "5"}
    assert numbers("2024 жылғы 1 қаңтар") != numbers("1 Ocak 2025")


def test_load_diagnostic_set_reads_semicolon_numbers(tmp_path):
    path = tmp_path / "d.tsv"
    header = "\t".join(["id", "has_negation", "has_obligation", "numbers", "ref_ok", "note"])
    body = ["\t".join(["a", "1", "0", "5;1000", "1", ""]), "\t".join(["b", "0", "1", "", "0", "ref drops duty"])]
    path.write_text("\n".join([header, *body]) + "\n", encoding="utf-8")
    rows = load_diagnostic_set(path)
    assert rows[0]["numbers"] == {"5", "1000"} and rows[0]["has_negation"] and rows[0]["ref_ok"]
    assert rows[1]["numbers"] == set() and rows[1]["has_obligation"] and not rows[1]["ref_ok"]


def test_diagnose_uses_only_confirmed_items():
    rows = [
        {"id": "a", "has_negation": True, "has_obligation": False, "numbers": set(), "ref_ok": True},
        {"id": "b", "has_negation": True, "has_obligation": False, "numbers": set(), "ref_ok": False},
        {"id": "c", "has_negation": False, "has_obligation": True, "numbers": {"5"}, "ref_ok": True},
    ]
    hyps = {"a": "Bu hüküm uygulanır.", "b": "Uygulanmaz.", "c": "5 inci maddeye uyulmalıdır."}
    out = diagnose(hyps, rows)
    assert out["negation_kept"] == 0.0 and out["n_negation"] == 1
    assert out["obligation_kept"] == 1.0 and out["number_match"] == 1.0


def test_read_predictions_trailing_newline_is_optional(tmp_path):
    with_nl, without_nl = tmp_path / "a.txt", tmp_path / "b.txt"
    with_nl.write_text("bir\niki\n\n", encoding="utf-8")
    without_nl.write_text("bir\niki\n", encoding="utf-8")
    assert read_predictions(with_nl) == ["bir", "iki", ""]
    assert read_predictions(without_nl) == ["bir", "iki"]


@pytest.fixture
def workspace(tmp_path):
    data, preds, runs = tmp_path / "data", tmp_path / "preds", tmp_path / "runs"
    for d in (data, preds, runs):
        d.mkdir()
    records = [{"id": f"r{i}", "kk": "-", "tr": t, "leaked_in_official_split": i % 2 == 0}
               for i, t in enumerate(["Bu Kanun yürürlüğe girer.", "Madde 5 uygulanmaz.", "Taraflar anlaşır."])]
    for split in ("dev", "test"):
        (data / f"{split}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records),
                                             encoding="utf-8")
        (preds / f"sys__seed13__{split}.txt").write_text("Bu kanun yürürlüğe girer.\nMadde 5 uygulanır.\nTaraflar anlaşır.\n",
                                                         encoding="utf-8")
    (preds / "sys__seed13__dev.meta.json").write_text(json.dumps({"role": "contribution", "hardware": "cpu"}),
                                                     encoding="utf-8")
    common = ["--system", "sys", "--seed", "13", "--data-dir", str(data), "--pred-dir", str(preds),
              "--runs-dir", str(runs), "--diagnostic", str(tmp_path / "none.tsv"), "--n-bootstrap", "50"]
    return tmp_path, common


def test_evaluate_writes_run_json(workspace):
    root, common = workspace
    evaluate_main(common + ["--split", "dev"])
    run = json.loads((root / "runs" / "sys__seed13__dev.json").read_text(encoding="utf-8"))
    assert run["n_sentences"] == 3 and run["role"] == "contribution" and run["final"] is False
    assert run["ci95"]["chrfpp"][0] <= run["metrics"]["chrfpp"] <= run["ci95"]["chrfpp"][1]
    assert run["leak_subsets"]["leaked"]["n"] == 2 and run["leak_subsets"]["clean"]["n"] == 1


def test_leak_subsets_use_only_official_test_rows(tmp_path):
    data, preds, runs = tmp_path / "data", tmp_path / "preds", tmp_path / "runs"
    for d in (data, preds, runs):
        d.mkdir()
    rows = [{"id": "a", "tr": "Bu Kanun yürürlüğe girer.", "official_split": "test", "leaked_in_official_split": True},
            {"id": "b", "tr": "Madde 5 uygulanmaz.", "official_split": "test", "leaked_in_official_split": False},
            {"id": "c", "tr": "Bu Kanun yürürlüğe girer.", "official_split": "train", "leaked_in_official_split": False}]
    (data / "test.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    (preds / "s__seed0__test.txt").write_text("Bu Kanun yürürlüğe girer.\nMadde 5 uygulanmaz.\nX.\n", encoding="utf-8")
    evaluate_main(["--system", "s", "--split", "test", "--final", "--data-dir", str(data), "--pred-dir", str(preds),
                   "--runs-dir", str(runs), "--diagnostic", str(tmp_path / "none.tsv"), "--n-bootstrap", "20"])
    run = json.loads((runs / "s__seed0__test.json").read_text(encoding="utf-8"))
    assert run["leak_subsets"]["leaked"]["n"] == 1 and run["leak_subsets"]["clean"]["n"] == 1  # row c left out


def test_evaluate_refuses_test_without_final(workspace):
    _, common = workspace
    with pytest.raises(SystemExit, match="--final"):
        evaluate_main(common + ["--split", "test"])


def test_evaluate_rejects_wrong_line_count(workspace):
    root, common = workspace
    (root / "preds" / "sys__seed13__dev.txt").write_text("tek satır\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="1 lines"):
        evaluate_main(common + ["--split", "dev"])


def test_evaluate_reads_gz_reports_legal_subset_and_official_leakage(tmp_path):
    import gzip
    data, preds, runs = tmp_path / "data", tmp_path / "preds", tmp_path / "runs"
    for d in (data, preds, runs):
        d.mkdir()
    official = [
        {"id": "LD1", "tr": "Bu Kanun yürürlüğe girer.", "domain": "legal_docs"},
        {"id": "LD2", "tr": "Madde 5 uygulanmaz.", "domain": "legal_docs"},
        {"id": "MM3", "tr": "Bugün yağmur yağdı.", "domain": "mass_media"},
    ]
    def write_gz(name, rows):
        with gzip.open(data / f"{name}.jsonl.gz", "wt", encoding="utf-8") as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    write_gz("test_official", official)
    write_gz("test_clean", [official[0], official[2]])  # LD2 leaked into train
    (preds / "sys__seed0__test_official.txt").write_text(
        "Bu Kanun yürürlüğe girer.\nMadde 5 uygulanır.\nBugün yağmur yağdı.\n", encoding="utf-8")
    evaluate_main(["--system", "sys", "--split", "test_official", "--final", "--data-dir", str(data),
                   "--pred-dir", str(preds), "--runs-dir", str(runs), "--diagnostic", str(tmp_path / "none.tsv"),
                   "--n-bootstrap", "50"])
    run = json.loads((runs / "sys__seed0__test_official.json").read_text(encoding="utf-8"))
    assert run["domain_subsets"]["legal_docs"]["n"] == 2 and "ci95_chrfpp" in run["domain_subsets"]["legal_docs"]
    assert run["domain_subsets"]["mass_media"]["chrfpp"] == pytest.approx(100.0)
    assert run["leak_subsets"]["leaked"]["n"] == 1 and run["leak_subsets"]["clean"]["n"] == 2


def test_aggregate_averages_seeds_and_rejects_bad_runs(tmp_path):
    def run(seed, chrf, split="dev", final=False):
        return {"system": "s", "seed": seed, "split": split, "final": final, "n_sentences": 10,
                "metrics": {"chrfpp": chrf, "bleu": 10.0}, "ci95": {"chrfpp": [chrf - 1, chrf + 1], "bleu": [9, 11]},
                "signatures": {}, "role": "contribution"}
    for seed, chrf in ((13, 50.0), (42, 52.0), (2026, 54.0)):
        (tmp_path / f"s__seed{seed}__dev.json").write_text(json.dumps(run(seed, chrf)), encoding="utf-8")
    rows = aggregate.summarize(aggregate.load_runs(tmp_path))
    assert rows[0]["n_seeds"] == 3 and rows[0]["chrfpp_mean"] == 52.0 and rows[0]["chrfpp_std"] == 2.0

    (tmp_path / "s__seed13__test.json").write_text(json.dumps(run(13, 50.0, "test", final=False)), encoding="utf-8")
    with pytest.raises(ValueError, match="--final"):
        aggregate.load_runs(tmp_path)
