from src import ft_leakage as fl
from src.finetune_nllb import subsample


def fake_counter(test, train, cfg, threshold):
    """A test row matches when its kk text occurs in train."""
    seen = {r["kk"] for r in train}
    return sum(r["kk"] in seen for r in test)


def rows():
    train = [{"kk": f"t{i}"} for i in range(20)]
    test = [{"kk": "t1", "leaked_in_official_split": True},
            {"kk": "x", "leaked_in_official_split": True},
            {"kk": "t2"}, {"kk": "y"}, {"kk": "z"}]
    return train, test


def test_count_matches_splits_leaked_and_other():
    train, test = rows()
    out = fl.count_matches(train, test, {}, counter=fake_counter)
    assert out == {"leaked": {"rows": 2, "with_match": 1}, "not_leaked": {"rows": 3, "with_match": 1}}


def test_report_uses_the_finetune_subsample():
    train, test = rows()
    out = fl.report(train, test, {}, seed=13, max_train_rows=5, counter=fake_counter)
    sample = {r["kk"] for r in subsample(train, 5, 13)}
    assert out["sample_rows"] == 5 and out["train_rows"] == 20
    assert out["full_train"]["leaked"]["with_match"] == 1
    assert out["ft_sample"]["leaked"]["with_match"] == int("t1" in sample)
    assert out["ft_sample"]["not_leaked"]["with_match"] == int("t2" in sample)
