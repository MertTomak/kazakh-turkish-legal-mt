"""finetune_nllb.py without a GPU or a model download: settings, data preparation, metrics, CLI."""
import argparse
from types import SimpleNamespace

import numpy as np
import pytest

from src import finetune_nllb as ft


@pytest.fixture
def cfg():
    return ft.load_config("configs/finetune.yaml")


def test_config_uses_the_baseline_model_and_codes(cfg):
    from src import translate_nllb as tn
    assert cfg["model_id"] == tn.MODEL_ID and cfg["revision"] == tn.REVISION
    assert (cfg["src_code"], cfg["tgt_code"]) == ("kaz_Cyrl", "tur_Latn")
    assert cfg["data"]["max_length"] == tn.MAX_LENGTH
    assert cfg["output_dir"] == "checkpoints"   # gitignored: weights never reach the repo


def test_overrides_win_and_do_not_touch_the_original(cfg):
    args = argparse.Namespace(lr=3e-5, epochs=1, batch_size=None, grad_accum=None, max_train_rows=1000,
                              dev_eval_rows=None, train=None, dev=None)
    new = ft.apply_overrides(cfg, args)
    assert new["train"]["learning_rate"] == 3e-5 and new["train"]["epochs"] == 1
    assert new["data"]["max_train_rows"] == 1000
    assert new["train"]["batch_size"] == cfg["train"]["batch_size"]
    assert cfg["train"]["learning_rate"] != 3e-5


@pytest.mark.parametrize("setting,cuda,bf16,expected", [
    ("auto", True, True, "bf16"), ("auto", True, False, "fp16"), ("auto", False, False, "fp32"),
    ("fp16", True, True, "fp16")])
def test_precision_choice(setting, cuda, bf16, expected):
    assert ft.choose_precision(setting, cuda, bf16) == expected


def test_warmup_steps():
    # 1000 rows, effective batch 32 -> 32 steps per epoch; 2 epochs, 5 % -> 3 steps
    assert ft.warmup_steps(1000, 8, 4, 2, 0.05) == 3
    assert ft.warmup_steps(0, 8, 4, 2, 0.05) == 0


def test_run_names():
    assert ft.run_name(42) == "nllb600m_ft_seed42"
    assert ft.run_name(13, "sweep_lr3e-5") == "sweep_lr3e-5"


def test_subsample_is_seeded_and_keeps_order():
    rows = [{"id": i} for i in range(100)]
    a, b = ft.subsample(rows, 10, 13), ft.subsample(rows, 10, 13)
    assert a == b and len(a) == 10
    assert [r["id"] for r in a] == sorted(r["id"] for r in a)
    assert ft.subsample(rows, 10, 42) != a
    assert ft.subsample(rows, None, 13) == rows and ft.subsample(rows, 500, 13) == rows


def test_usable_pairs_skip_empty_sides():
    rows = [{"kk": "заң", "tr": "kanun"}, {"kk": "", "tr": "boş"}, {"kk": "бап", "tr": ""}, {"kk": "сот"}]
    assert ft.usable_pairs(rows) == [("заң", "kanun")]


class FakeTokenizer:
    """Splits on spaces; ids are word lengths. Enough to check the feature layout."""
    pad_token_id = 1

    def __call__(self, src, text_target, max_length, truncation):
        ids = lambda texts: [[len(w) for w in t.split()][:max_length] for t in texts]
        src_ids = ids(src)
        return {"input_ids": src_ids, "attention_mask": [[1] * len(x) for x in src_ids], "labels": ids(text_target)}

    def batch_decode(self, ids, skip_special_tokens=True):
        return [" ".join(str(i) for i in row if i != self.pad_token_id) for row in ids]


def test_tokenize_pairs_layout_and_truncation():
    pairs = [("aa bbb c", "dddd"), ("e " * 10, "ff gg")]
    feats = ft.tokenize_pairs(FakeTokenizer(), pairs, max_length=4, chunk=1)
    assert len(feats) == 2
    assert feats[0] == {"input_ids": [2, 3, 1], "attention_mask": [1, 1, 1], "labels": [4]}
    assert len(feats[1]["input_ids"]) == 4
    ds = ft.PairDataset(feats)
    assert len(ds) == 2 and ds[1]["labels"] == [2, 2]


def test_decode_replaces_ignored_label_positions():
    assert ft.decode_ids(FakeTokenizer(), np.array([[5, 3, -100, -100]])) == ["5 3"]


def test_compute_metrics_scores_against_references():
    refs = ["5 3 4 6 2", "7 8 9 4"]   # at least 4 words, so BLEU-4 is defined
    compute = ft.make_compute_metrics(FakeTokenizer(), refs)
    perfect = compute(SimpleNamespace(predictions=np.array([[5, 3, 4, 6, 2], [7, 8, 9, 4, -100]])))
    assert perfect["chrfpp"] == pytest.approx(100.0) and perfect["bleu"] == pytest.approx(100.0)
    with pytest.raises(RuntimeError):
        compute(SimpleNamespace(predictions=np.array([[5, 3]])))


def test_epoch_scores_and_losses_from_trainer_log():
    log = [{"loss": 2.5, "step": 50, "epoch": 0.5}, {"eval_chrfpp": 50.123, "eval_bleu": 20.0,
            "eval_loss": 1.23456, "epoch": 1.0, "step": 100}, {"train_runtime": 10.0, "epoch": 1.0}]
    assert ft.epoch_scores(log) == [{"epoch": 1.0, "step": 100, "dev_chrfpp": 50.12, "dev_bleu": 20.0,
                                     "dev_loss": 1.2346}]
    assert ft.train_losses(log) == [[50, 2.5]]


def test_cli_checks():
    assert ft.parse_args(["--seed", "13"]).splits == ["dev"]
    with pytest.raises(SystemExit):
        ft.parse_args(["--seed", "13", "--translate-only", "--no-translate"])
    with pytest.raises(SystemExit):   # sweep runs must not write nllb600m_ft prediction files
        ft.parse_args(["--seed", "13", "--run-name", "sweep"])
    assert ft.parse_args(["--seed", "13", "--run-name", "sweep", "--no-translate"]).run_name == "sweep"
