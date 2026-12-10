"""The group split must be leak-free and reproducible."""
import random

import pytest

from src.data import clean, dedup, split

WORDS = ("заң бап тармақ құқық міндет мемлекет азамат сот шешім талап тәртіп өкілет "
         "кодекс қаулы орган жауапкершілік мүлік келісім салық төлем").split()


def synthetic_rows(n=300, seed=0):
    """Random kk sentences; every 5th row gets a near copy with another official split."""
    rng = random.Random(seed)
    rows = []
    for i in range(n):
        kk = " ".join(rng.choice(WORDS) for _ in range(12))
        official = "test" if i % 10 == 0 else ("valid" if i % 10 == 1 else "train")
        rows.append({"id": str(len(rows)), "kk": kk, "tr": f"cümle {i}", "en": "", "ru": "",
                     "domain": "legal", "official_split": official})
        if i % 5 == 0:
            rows.append({"id": str(len(rows)), "kk": kk + " бап", "tr": f"cümle {i} madde", "en": "",
                         "ru": "", "domain": "legal", "official_split": "train"})
    return rows


@pytest.fixture
def cfg():
    return clean.load_config("configs/clean.yaml")


@pytest.fixture
def grouped(cfg):
    rows = [clean.prepare_row(r) for r in synthetic_rows()]
    kept, _, _ = dedup.apply(rows, cfg)
    return kept


def test_no_group_in_two_splits(grouped, cfg):
    splits, report = split.make_split(grouped, cfg)
    groups = {k: {r["group"] for r in v} for k, v in splits.items()}
    assert not groups["train"] & groups["dev"]
    assert not groups["train"] & groups["test"]
    assert not groups["dev"] & groups["test"]
    assert all(v == 0 for k, v in report["checks"].items() if k.startswith(("group_overlap", "test_")))


def test_train_and_test_ids_disjoint_and_nothing_lost(grouped, cfg):
    splits, _ = split.make_split(grouped, cfg)
    ids = {k: [r["id"] for r in v] for k, v in splits.items()}
    assert not set(ids["train"]) & set(ids["test"])
    assert sorted(sum(ids.values(), [])) == sorted(r["id"] for r in grouped)


def test_official_test_rows_and_their_near_copies_go_to_test(grouped, cfg):
    splits, report = split.make_split(grouped, cfg)
    test_ids = {r["id"] for r in splits["test"]}
    assert all(r["id"] in test_ids for r in grouped if r["official_split"] == "test")
    # the near copies we planted were official train rows; they must now be in test
    assert report["splits"]["test"]["official_split_counts"].get("train", 0) > 0
    assert report["official_split_leakage"]["leaked"] > 0


def test_same_seed_same_split(grouped, cfg):
    a, _ = split.make_split(grouped, cfg)
    b, _ = split.make_split(list(reversed(grouped)), cfg)
    for name in split.SPLITS:
        assert sorted(r["id"] for r in a[name]) == sorted(r["id"] for r in b[name])


def test_dev_is_about_ten_percent(grouped, cfg):
    splits, _ = split.make_split(grouped, cfg)
    n_rest = len(splits["train"]) + len(splits["dev"])
    assert abs(len(splits["dev"]) / n_rest - cfg["split"]["dev_fraction"]) < 0.03


def test_min_test_rows_adds_whole_groups(grouped, cfg):
    cfg["split"]["min_test_rows"] = 120
    splits, report = split.make_split(grouped, cfg)
    assert len(splits["test"]) >= 120
    assert report["test_extra"]["groups"] > 0
    groups = {k: {r["group"] for r in v} for k, v in splits.items()}
    assert not groups["train"] & groups["test"]


def test_main_writes_gzipped_train_and_plain_dev_test(grouped, cfg, tmp_path):
    import json

    import yaml

    cfg["paths"]["clean_dir"] = str(tmp_path)
    config = tmp_path / "clean.yaml"
    config.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    clean.write_jsonl(grouped, tmp_path / clean.CLEANED_FILE)

    split.main(["--config", str(config)])

    assert sorted(p.name for p in tmp_path.glob("*.jsonl*")) == \
        sorted([clean.CLEANED_FILE, "train.jsonl.gz", "dev.jsonl", "test.jsonl"])
    assert (tmp_path / "train.jsonl.gz").read_bytes()[:2] == b"\x1f\x8b"   # gzip magic
    n = sum(len(clean.read_jsonl(tmp_path / f)) for f in split.SPLIT_FILES.values())
    assert n == len(grouped)
    report = json.loads((tmp_path / "split_report.json").read_text(encoding="utf-8"))
    assert set(report["sha256"]) == set(split.SPLIT_FILES.values())
