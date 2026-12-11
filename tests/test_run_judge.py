import gzip
import json
from argparse import Namespace

import pytest

from src.judge import run_judge as rj
from src.judge.decisions import to_system
from src.judge.providers import QuotaExhausted

N = 25


class FakeProvider:
    """Judge that always prefers the text of one system (or answers from a script)."""

    model = "fake-1"

    def __init__(self, prefer=None, replies=None, fail_after=None):
        self.calls = []
        self.prefer = prefer
        self.replies = list(replies or [])
        self.fail_after = fail_after

    def complete(self, system, user):
        self.calls.append((system, user))
        if self.fail_after is not None and len(self.calls) > self.fail_after:
            raise QuotaExhausted("limit")
        if self.replies:
            return self.replies.pop(0)
        items = json.loads(user)
        out = []
        for it in items:
            verdict = "A" if it["A"].startswith(self.prefer) else "B"
            out.append({"id": it["id"], "verdict": verdict, "reason": "r"})
        return json.dumps(out)


@pytest.fixture
def setup(tmp_path):
    data = tmp_path / "clean"
    pred = tmp_path / "pred"
    data.mkdir()
    pred.mkdir()
    rows = [{"id": f"i{k:03d}", "kk": f"kk{k}", "tr": f"ref{k}"} for k in range(N)]
    with gzip.open(data / "test.jsonl.gz", "wt", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    (pred / "sysx__seed0__test.txt").write_text("\n".join(f"X{k}" for k in range(N)) + "\n")
    (pred / "sysy__seed0__test.txt").write_text("\n".join(f"Y{k}" for k in range(N)) + "\n")
    prompt = tmp_path / "judge_v1.txt"
    prompt.write_text("SYSTEM PROMPT")
    return Namespace(
        judge="gemini", a="sysx", b="sysy", split="test", ids=None, round=1,
        comparison="sysx__vs__sysy", vendor="Google", seed=13, seed_a=0, seed_b=0,
        batch_size=10, max_retries=3, sleep=0, limit=0, prompt=str(prompt),
        data_dir=str(data), pred_dir=str(pred), out_root=str(tmp_path / "out"), retry_parse_failed=False,
    )


def lines(args, n):
    path = rj.Path(args.out_root) / args.comparison / args.judge / f"round{n}.jsonl"
    return [json.loads(l) for l in path.read_text().splitlines()]


def test_parse_response_variants():
    ids = ["a", "b"]
    ok = '```json\n[{"id":"a","verdict":"a","reason":"x"},{"id":"b","verdict":"TIE","reason":"y"}]\n```'
    assert rj.parse_response(ok, ids) == {"a": ("A", "x"), "b": ("tie", "y")}
    wrapped = '{"results":[{"id":"a","verdict":"B"},{"id":"b","verdict":"review"}]}'
    assert rj.parse_response(wrapped, ids)["b"][0] == "review"
    for bad in ["nope", '[{"id":"a","verdict":"A"}]', '[{"id":"a","verdict":"C"},{"id":"b","verdict":"A"}]',
                '[{"id":"a","verdict":"A"},{"id":"a","verdict":"A"}]']:
        with pytest.raises(rj.ParseError):
            rj.parse_response(bad, ids)


def test_parse_response_strips_think_block():
    text = '<think>maybe [A] or {"x": [1]} hmm</think>\n[{"id":"a","verdict":"B","reason":"r"}]'
    assert rj.parse_response(text, ["a"]) == {"a": ("B", "r")}
    multi = "<think>\nline [1]\nline ]</think>[{\"id\":\"a\",\"verdict\":\"tie\"}]"
    assert rj.parse_response(multi, ["a"])["a"][0] == "tie"


def test_round1_batches_blind_payload_and_files(setup):
    prov = FakeProvider(prefer="X")
    summary = rj.run(setup, prov)
    assert summary == {"done": N, "total": N, "stopped": None, "requests": 3,
                       "parse_retries": 0, "conflicts": None}
    first_system, first_user = prov.calls[0]
    assert first_system == "SYSTEM PROMPT"
    payload = json.loads(first_user)
    assert len(payload) == 10
    assert all(set(p) == {"id", "source", "A", "B"} for p in payload)  # no reference, no system names
    assert "sysx" not in first_user and "sysy" not in first_user
    assert {r["id"] for r in lines(setup, 1)} == {f"i{k:03d}" for k in range(N)}
    meta = json.loads((rj.Path(setup.out_root) / "sysx__vs__sysy" / "gemini" / "judge_meta.json").read_text())
    assert meta["judge"] == "J1" and meta["model"] == "fake-1" and meta["prompt_version"] == "judge_v1"
    assert meta["rounds"]["1"]["n_requests"] == 3


def test_round2_is_swapped_and_consistent_judge_shows_no_bias(setup):
    prov = FakeProvider(prefer="X")
    rj.run(setup, prov)
    setup.round = 2
    rj.run(setup, prov)
    mapping = json.loads((rj.Path(setup.out_root) / "sysx__vs__sysy" / "mapping.json").read_text())
    r1 = {r["id"]: r["verdict"] for r in lines(setup, 1)}
    r2 = {r["id"]: r["verdict"] for r in lines(setup, 2)}
    for i in r1:
        w1 = to_system(r1[i], mapping["round1"][i])
        w2 = to_system(r2[i], mapping["round2"][i])
        assert w1 == w2 == "sysx"  # content-based judge: same text wins after the swap
    # in round 2 the A text really is the round-1 B text
    swapped = [json.loads(u) for _, u in prov.calls[3:]]
    first = json.loads(prov.calls[0][1])
    a_text = {p["id"]: p["A"] for p in first}
    b_text = {p["id"]: p["B"] for p in first}
    for batch in swapped:
        for p in batch:
            if p["id"] in a_text:
                assert p["A"] == b_text[p["id"]] and p["B"] == a_text[p["id"]]


def test_round3_has_reference_note_and_conflicts(setup):
    # rounds 1 and 2 prefer X, round 3 prefers Y for everyone -> every item is a conflict
    rj.run(setup, FakeProvider(prefer="X"))
    setup.round = 2
    rj.run(setup, FakeProvider(prefer="X"))
    setup.round = 3
    prov = FakeProvider(prefer="Y")
    summary = rj.run(setup, prov)
    system, user = prov.calls[0]
    assert rj.ROUND3_NOTE in system
    assert all("reference" in p for p in json.loads(user))
    assert summary["conflicts"] == N
    rows = (rj.Path(setup.out_root) / "sysx__vs__sysy" / "gemini" / "conflicts.tsv").read_text().splitlines()
    assert len(rows) == N + 1 and rows[0].startswith("id\t")


def test_parse_retry_then_success_and_failure(setup):
    setup.limit = 10
    good = json.dumps([{"id": f"i{k:03d}", "verdict": "tie", "reason": ""} for k in range(10)])
    prov = FakeProvider(replies=["garbage", "[]", good])
    summary = rj.run(setup, prov)
    assert summary["parse_retries"] == 2 and summary["requests"] == 3
    assert all(r["verdict"] == "tie" and not r["parse_failed"] for r in lines(setup, 1))


def test_parse_failure_becomes_review(tmp_path, setup):
    setup.limit = 10
    setup.out_root = str(tmp_path / "out2")
    prov = FakeProvider(replies=["bad"] * 4)
    summary = rj.run(setup, prov)
    assert summary["parse_retries"] == 3
    got = lines(setup, 1)
    assert len(got) == 10 and all(r["verdict"] == "review" and r["parse_failed"] for r in got)


def test_resume_after_quota_stop(setup):
    prov = FakeProvider(prefer="X", fail_after=1)
    first = rj.run(setup, prov)
    assert first["stopped"] == "limit" and first["done"] == 10
    second = rj.run(setup, FakeProvider(prefer="X"))
    assert second["stopped"] is None and second["done"] == N and second["requests"] == 2
    ids = [r["id"] for r in lines(setup, 1)]
    assert len(ids) == len(set(ids)) == N
    meta = json.loads((rj.Path(setup.out_root) / "sysx__vs__sysy" / "gemini" / "judge_meta.json").read_text())
    assert meta["rounds"]["1"]["n_requests"] == 3


def test_mapping_is_shared_and_not_regenerated(setup, tmp_path):
    ids = tmp_path / "ids.txt"
    ids.write_text("i003\ni007\n")
    setup.ids = str(ids)
    rj.run(setup, FakeProvider(prefer="X"))
    setup.ids = None  # now ask for ids that are not in the stored mapping
    with pytest.raises(SystemExit):
        rj.run(setup, FakeProvider(prefer="X"))


def test_mapping_seed_change_is_refused(setup):
    rj.run(setup, FakeProvider(prefer="X"))
    setup.seed = 99
    setup.round = 2
    with pytest.raises(SystemExit):
        rj.run(setup, FakeProvider(prefer="X"))


def test_prediction_line_count_mismatch(setup):
    (rj.Path(setup.pred_dir) / "sysx__seed0__test.txt").write_text("only one\n")
    with pytest.raises(ValueError):
        rj.run(setup, FakeProvider(prefer="X"))


def test_ids_file_selects_subset(setup, tmp_path):
    ids = tmp_path / "ids.txt"
    ids.write_text("i003\ni007\n")
    setup.ids = str(ids)
    rj.run(setup, FakeProvider(prefer="X"))
    assert sorted(r["id"] for r in lines(setup, 1)) == ["i003", "i007"]


def test_vendor_required_for_groq():
    with pytest.raises(SystemExit):
        rj.parse_args(["--judge", "groq", "--a", "x", "--b", "y", "--split", "dev", "--round", "1"])


def test_conflicts_cover_all_runs_and_done_counts_only_this_run(setup, tmp_path):
    # run 1: items 0-9 in all three rounds (round 3 disagrees); run 2: items 10-24 the same way
    first, second = tmp_path / "a.txt", tmp_path / "b.txt"
    first.write_text("\n".join(f"i{k:03d}" for k in range(10)) + "\n")
    second.write_text("\n".join(f"i{k:03d}" for k in range(10, N)) + "\n")
    # the mapping must exist for every id from the first run on (as in the real runs)
    rj.ensure_mapping(rj.Path(setup.out_root) / setup.comparison, setup, [f"i{k:03d}" for k in range(N)])
    results = []
    for ids in (first, second):
        setup.ids = str(ids)
        for rnd, pref in ((1, "X"), (2, "X"), (3, "Y")):
            setup.round = rnd
            results.append(rj.run(setup, FakeProvider(prefer=pref)))
    assert results[0]["done"] == 10 and results[3]["done"] == N - 10  # only the items of that run
    rows = (rj.Path(setup.out_root) / "sysx__vs__sysy" / "gemini" / "conflicts.tsv").read_text().splitlines()
    assert len(rows) == N + 1  # header + every item of both runs


def test_retry_parse_failed_asks_those_items_again(setup):
    setup.limit = 10
    bad = FakeProvider(replies=["bad"] * 4)
    assert rj.run(setup, bad)["parse_retries"] == 3
    assert all(r["parse_failed"] for r in lines(setup, 1))
    # without the flag the failed rows count as done
    assert rj.run(setup, FakeProvider(prefer="X"))["requests"] == 0
    setup.retry_parse_failed = True
    summary = rj.run(setup, FakeProvider(prefer="X"))
    assert summary["requests"] == 1 and summary["done"] == 10
    assert not any(r["parse_failed"] for r in lines(setup, 1))
