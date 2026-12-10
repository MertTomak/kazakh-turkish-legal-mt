from src.judge.decisions import consistent_decision, is_conflict, make_mapping, to_system


def test_mapping_comes_from_calibration_and_round2_is_swapped():
    ids = [f"id{i}" for i in range(200)]
    m = make_mapping(ids, "sysx", "sysy", 13)
    assert m == make_mapping(list(reversed(ids)), "sysx", "sysy", 13)
    assert m["round3"] == m["round1"]
    for i in ids:
        assert m["round2"][i] == {"A": m["round1"][i]["B"], "B": m["round1"][i]["A"]}


def test_to_system():
    pos = {"A": "sysx", "B": "sysy"}
    assert to_system("A", pos) == "sysx"
    assert to_system("B", pos) == "sysy"
    assert to_system("tie", pos) == "tie"
    assert to_system("review", pos) == "review"


def test_consistent_decision():
    assert consistent_decision("sysx", "sysx") == "sysx"
    assert consistent_decision("tie", "tie") == "tie"
    assert consistent_decision("sysx", "sysy") == "review"
    assert consistent_decision("sysx", "tie") == "review"
    assert consistent_decision("review", "review") == "review"


def test_conflict():
    assert not is_conflict("sysx", "sysx", "sysx")
    assert is_conflict("sysx", "sysx", "sysy")
    assert is_conflict("tie", "tie", "sysx")
    assert not is_conflict("sysx", "sysy", "sysx")  # r1/r2 disagree: already review
    assert not is_conflict("sysx", "sysx", "review")
