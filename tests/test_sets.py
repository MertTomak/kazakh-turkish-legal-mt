"""calib and judge id sets: seeded, nested, inside test, in test order."""
import pytest

from src.data import sets

TEST_IDS = [f"LD{i:06d}LD" for i in range(722)]


def test_sizes_nesting_and_order():
    s = sets.make_sets(TEST_IDS, seed=13, calib_size=100, judge_size=300)
    assert len(s["calib"]) == 100 and len(s["judge"]) == 300
    assert set(s["calib"]) <= set(s["judge"]) <= set(TEST_IDS)
    for ids in s.values():
        assert ids == sorted(ids, key=TEST_IDS.index)   # test-file order


def test_same_seed_same_sets_other_seed_other_sets():
    a = sets.make_sets(TEST_IDS, 13, 100, 300)
    assert a == sets.make_sets(TEST_IDS, 13, 100, 300)
    assert a["calib"] != sets.make_sets(TEST_IDS, 42, 100, 300)["calib"]


@pytest.mark.parametrize("calib, judge", [(301, 300), (100, 723)])
def test_bad_sizes_raise(calib, judge):
    with pytest.raises(ValueError):
        sets.make_sets(TEST_IDS, 13, calib, judge)


def test_duplicate_ids_raise():
    with pytest.raises(ValueError):
        sets.make_sets(TEST_IDS + TEST_IDS[:1], 13, 1, 2)


def test_write_sets_files_and_report(tmp_path):
    cfg = {"sets": {"seed": 13, "calib_size": 3, "judge_size": 5, "out_dir": str(tmp_path)}}
    report = sets.write_sets(TEST_IDS[:10], cfg)
    lines = (tmp_path / "judge_ids.txt").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 5 and report["judge_ids.txt"]["ids"] == 5
    assert (tmp_path / "calib_ids.txt").read_bytes().endswith(b"LD\n")
