"""translate_nllb.py without downloading the model: routes, file contract (plan 11), run record (plan 10)."""
import gzip
import json

import pytest

from src import translate_nllb as tn


def fake_translate(texts, src, tgt):
    """Marks every sentence with its language pair so the route can be checked."""
    return [f"[{src}>{tgt}] {t}" for t in texts]


ROWS = [{"id": "LD1", "kk": "Заң күшіне енеді."}, {"id": "LD2", "kk": "Азамат міндетті."}]

# ------------------------------------------------------------------- routes


def test_route_table_matches_plan_6():
    assert tn.ROUTES == {"direct": None, "pivot_en": "en", "pivot_ru": "ru"}
    assert [tn.system_name(r) for r in ("direct", "pivot_en", "pivot_ru")] == [
        "nllb600m_direct", "nllb600m_pivot_en", "nllb600m_pivot_ru"]
    assert tn.CODES == {"kk": "kaz_Cyrl", "tr": "tur_Latn", "en": "eng_Latn", "ru": "rus_Cyrl"}
    assert (tn.NUM_BEAMS, tn.MAX_LENGTH) == (4, 256)


def test_direct_route_is_one_call():
    hyps, middle = tn.run_route(["a", "b"], "direct", fake_translate)
    assert hyps == ["[kk>tr] a", "[kk>tr] b"]
    assert middle is None


@pytest.mark.parametrize("route,lang", [("pivot_en", "en"), ("pivot_ru", "ru")])
def test_pivot_route_goes_through_the_pivot_and_keeps_it(route, lang):
    hyps, middle = tn.run_route(["a"], route, fake_translate)
    assert middle == [f"[kk>{lang}] a"]
    assert hyps == [f"[{lang}>tr] [kk>{lang}] a"]  # the second call sees only the intermediate text


def test_pivot_intermediate_is_kept_on_one_line():
    hyps, middle = tn.run_route(["a"], "pivot_en", lambda t, s, g: [x + "\nsecond line" for x in t])
    assert middle == ["a second line"]


def test_model_revision_is_pinned():
    assert tn.MODEL_ID == "facebook/nllb-200-distilled-600M"
    assert len(tn.REVISION) == 40 and all(c in "0123456789abcdef" for c in tn.REVISION)

# -------------------------------------------------------------------- batching


def test_outputs_come_back_in_input_order():
    texts = ["a", "ccc", "bb", "dddd", "", "ee"]
    seen = []

    def upper(batch):
        seen.append(list(batch))
        return [t.upper() for t in batch]

    assert tn.translate_all(texts, upper, batch_size=4, progress=False) == [t.upper() for t in texts]
    assert [len(b) for b in seen] == [4, 2] and seen[0][0] == "dddd"  # longest first


def test_wrong_number_of_outputs_is_an_error():
    with pytest.raises(RuntimeError):
        tn.translate_all(["a", "b"], lambda batch: ["x"], batch_size=2, progress=False)

# ----------------------------------------------------------------------- files


def test_file_names_follow_plan_11(tmp_path):
    pred = tn.prediction_path("nllb600m_pivot_en", 0, "dev", tmp_path)
    assert pred.name == "nllb600m_pivot_en__seed0__dev.txt"
    assert tn.meta_path(pred).name == "nllb600m_pivot_en__seed0__dev.meta.json"
    assert tn.intermediate_path(pred, "en").name == "nllb600m_pivot_en__seed0__dev.en.txt"


def test_reads_plain_and_gzipped_splits(tmp_path):
    with gzip.open(tmp_path / "test.jsonl.gz", "wt", encoding="utf-8") as f:
        f.write(json.dumps(ROWS[0], ensure_ascii=False) + "\n")
    (tmp_path / "dev.jsonl").write_text(json.dumps(ROWS[1], ensure_ascii=False) + "\n", encoding="utf-8")
    assert tn.read_jsonl(tn.split_path("test", tmp_path)) == [ROWS[0]]
    assert tn.split_path("dev", tmp_path).name == "dev.jsonl"
    with pytest.raises(SystemExit):
        tn.split_path("train", tmp_path)


def test_items_sha256_depends_on_ids_and_order():
    a = tn.items_sha256(ROWS)
    assert a == tn.items_sha256([dict(r, kk="other text") for r in ROWS])
    assert a != tn.items_sha256(list(reversed(ROWS)))


def make_meta(route="pivot_en", **kw):
    bos = {"eng_Latn": 256047, "tur_Latn": 256172} if route == "pivot_en" else {"tur_Latn": 256172}
    return tn.build_meta(system=tn.system_name(route), route=route, split="dev", seed=0, rows=ROWS,
                         forced_bos=bos, batch_size=16, infer_seconds=90.0, n_params=615_000_000, **kw)


def test_run_record_has_plan_10_and_evaluate_fields():
    meta = make_meta()
    plan_10 = ["run", "system", "route", "model_id", "revision", "src_code", "tgt_code", "pivot_code",
               "forced_bos", "num_beams", "max_length", "batch_size", "seed", "split", "n_items",
               "items_sha256", "hardware", "transformers_version", "date"]
    evaluate_fields = ["role", "architecture", "model_id", "revision", "hardware", "n_params",
                       "train_minutes", "infer_minutes"]
    for key in plan_10 + evaluate_fields:
        assert key in meta, key
    assert meta["run"] == "nllb600m_pivot_en__seed0__dev"
    assert (meta["src_code"], meta["tgt_code"], meta["pivot_code"]) == ("kaz_Cyrl", "tur_Latn", "eng_Latn")
    assert meta["forced_bos"] == "eng_Latn:256047 -> tur_Latn:256172"
    assert meta["role"] == "baseline" and meta["n_items"] == 2 and meta["infer_minutes"] == 1.5
    json.dumps(meta)


def test_direct_record_has_no_pivot_and_roles_follow_plan_6():
    assert make_meta("direct")["pivot_code"] is None
    assert make_meta("pivot_ru")["role"] == "experiment"
    assert make_meta("direct", role="contribution")["role"] == "contribution"


def test_write_run_writes_prediction_intermediate_and_record(tmp_path):
    out = tmp_path / "nllb600m_pivot_en__seed0__dev.txt"
    tn.write_run(ROWS, ["Kanun\nyürürlüğe girer.", "Vatandaş yükümlüdür."], ["The law", "A citizen"],
                 out, make_meta())
    assert out.read_text(encoding="utf-8") == "Kanun yürürlüğe girer.\nVatandaş yükümlüdür.\n"
    assert (tmp_path / "nllb600m_pivot_en__seed0__dev.en.txt").read_text(encoding="utf-8") == "The law\nA citizen\n"
    assert json.loads((tmp_path / "nllb600m_pivot_en__seed0__dev.meta.json").read_text(encoding="utf-8"))["n_items"] == 2


def test_write_run_refuses_a_wrong_line_count(tmp_path):
    with pytest.raises(RuntimeError):
        tn.write_run(ROWS, ["only one"], None, tmp_path / "x.txt", make_meta("direct"))

# ------------------------------------------------------------------------- cli


def test_cli_checks(tmp_path):
    with pytest.raises(SystemExit):   # partial run without an explicit output file
        tn.parse_args(["--route", "direct", "--split", "dev", "--limit", "5"])
    with pytest.raises(SystemExit):   # fine-tuned checkpoint without system name and seed
        tn.parse_args(["--route", "direct", "--split", "dev", "--checkpoint", "ckpt"])
    args = tn.parse_args(["--route", "pivot_en", "--split", "test"])
    assert args.seed is None and args.system is None
