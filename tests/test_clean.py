"""One known-bad and one known-good row for every cleaning rule."""
import copy

import pytest

from src.data import clean, dedup
from src.data.clean import DROP, FIX, FLAG, KEEP

GOOD = {
    "id": "1",
    "kk": "2. Осы баптың 1-тармағында көзделген талаптар 2020 жылғы 1 қаңтардан бастап қолданылады.",
    "tr": "2. Bu maddenin 1. fıkrasında öngörülen şartlar 1 Ocak 2020 tarihinden itibaren uygulanır.",
    "en": "2. The requirements provided for in paragraph 1 of this article shall apply from 1 January 2020.",
    "ru": "2. Требования, предусмотренные пунктом 1 настоящей статьи, применяются с 1 января 2020 года.",
    "domain": "legal",
    "official_split": "train",
}


@pytest.fixture
def cfg():
    c = clean.load_config("configs/clean.yaml")
    c["fitted"] = {
        "length_ratio_tr_kk": [0.6, 1.6],
        "length_ratio_tr_en": [0.6, 1.6],
        "length_ratio_tr_ru": [0.6, 1.6],
    }
    return c


def row(**changes):
    r = copy.deepcopy(GOOD)
    r.update(changes)
    return clean.prepare_row(r)


@pytest.mark.parametrize("rule", [clean.rule_1, clean.rule_2, clean.rule_3, clean.rule_4,
                                  clean.rule_5, clean.rule_6])
def test_good_row_passes_every_rule(rule, cfg):
    assert rule(row(), cfg)[0] == KEEP


def test_rule_1_fixes_zero_width_quotes_and_spaces(cfg):
    r = row(tr="Bu  «Kanun»​ yürürlüğe girer. ")
    action, _ = clean.rule_1(r, cfg)
    assert action == FIX
    assert r["tr"] == 'Bu "Kanun" yürürlüğe girer.'


@pytest.mark.parametrize("changes", [
    {"tr": ""},                       # empty target
    {"kk": "Бап"},                    # one token
    {"tr": GOOD["kk"]},               # source copied into target
])
def test_rule_2_drops(changes, cfg):
    assert clean.rule_2(row(**changes), cfg)[0] == DROP


def test_rule_3_drops_wrong_script(cfg):
    assert clean.rule_3(row(tr=GOOD["ru"]), cfg)[0] == DROP          # Russian in the tr column
    assert clean.rule_3(row(kk=GOOD["tr"], tr=GOOD["kk"]), cfg)[0] == DROP  # swapped columns


def test_rule_4_only_flags_bad_length_ratio(cfg):
    assert clean.rule_4(row(tr=GOOD["tr"] + " " + GOOD["tr"]), cfg)[0] == FLAG
    assert clean.rule_4(row(tr="Bu madde uygulanır."), cfg)[0] == FLAG


def test_rule_4_flag_is_kept_unless_a_witness_disagrees(cfg):
    # a correct but short translation: length band says no, en and ru agree with tr
    short = {"kk": "Дәрілік заттарды өндіру мәселелері туралы.", "tr": "İlaç üretimi.",
             "en": "Production of medicines.", "ru": "Производство лекарств."}
    cfg["fitted"]["length_ratio_tr_en"] = [0.3, 1.6]
    cfg["fitted"]["length_ratio_tr_ru"] = [0.3, 1.6]
    kept, log = clean.clean_rows([dict(GOOD, id="s", **short)], cfg)
    assert [r["id"] for r in kept] == ["s"]
    assert [(e["rule"], e["action"]) for e in log] == [("4_length_ratio", FLAG)]
    assert clean.LENGTH_FLAG not in kept[0]

    # the same row with one witness that disagrees is dropped by rule 6
    kept, log = clean.clean_rows([dict(GOOD, id="s", **dict(short, en="Production of 5 medicines."))], cfg)
    assert kept == []
    assert log[-1]["rule"] == "6_witness" and log[-1]["action"] == DROP


def test_rule_4_needs_fitted_thresholds(cfg):
    cfg["fitted"] = None
    with pytest.raises(RuntimeError):
        clean.rule_4(row(), cfg)


def test_rule_5_drops_number_mismatch(cfg):
    assert clean.rule_5(row(tr=GOOD["tr"].replace("2020", "2021")), cfg)[0] == DROP


@pytest.mark.parametrize("kk, tr", [
    ("Айыппұл 1 000 000 теңге мөлшерінде салынады.", "Para cezası 1.000.000 tenge tutarında verilir."),
    ("Шешім он күн ішінде қабылданады.", "Karar 10 gün içinde alınır."),
    ("2020 жылғы 5 желтоқсандағы шешім.", "05.12.2020 tarihli karar."),
])
def test_rule_5_accepts_grouped_numbers_words_and_months(kk, tr, cfg):
    assert clean.rule_5(row(kk=kk, tr=tr), cfg)[0] == KEEP


def test_rule_6_drops_when_both_witnesses_disagree(cfg):
    r = row(kk=GOOD["kk"].replace("2020", "2021"), tr=GOOD["tr"].replace("2020", "2021"))
    assert clean.rule_5(r, cfg)[0] == KEEP           # kk and tr agree with each other ...
    assert clean.rule_6(r, cfg)[0] == DROP           # ... but en and ru say 2020


def test_rule_6_flags_when_one_witness_disagrees(cfg):
    r = row(en=GOOD["en"].replace("2020", "2019"))
    assert clean.rule_6(r, cfg)[0] == FLAG


def test_rule_6_ignores_missing_witness(cfg):
    assert clean.rule_6(row(en="", ru=""), cfg)[0] == KEEP


def test_rule_6_length_alone_never_drops(cfg):
    # both witnesses far too long for tr, but the numbers agree: flag, not drop
    r = row(en=GOOD["en"] + " " + GOOD["en"], ru=GOOD["ru"] + " " + GOOD["ru"])
    action, detail = clean.rule_6(r, cfg)
    assert action == FLAG and detail.startswith("both witnesses disagree")
    # the same with a rule 4 flag: still kept
    r[clean.LENGTH_FLAG] = True
    assert clean.rule_6(r, cfg)[0] == FLAG


def test_rule_6_rule4_flag_plus_one_number_witness_drops(cfg):
    r = row(en=GOOD["en"].replace("2020", "2019"))
    r[clean.LENGTH_FLAG] = True
    assert clean.rule_6(r, cfg)[0] == DROP


def test_log_counts_add_up(cfg):
    raw = [GOOD, dict(GOOD, id="2", tr=""), dict(GOOD, id="3", tr=GOOD["tr"].replace("2020", "1999")),
           dict(GOOD, id="4", tr=GOOD["tr"].replace(" Bu ", "  Bu​ "))]
    kept, log = clean.clean_rows(raw, cfg)
    dropped = [e for e in log if e["action"] == DROP]
    assert len(raw) == len(kept) + len(dropped)
    assert {e["id"] for e in dropped} == {"2", "3"}
    assert any(e["id"] == "4" and e["action"] == FIX for e in log)


def test_dedup_groups_near_copies_and_drops_exact_duplicates(cfg):
    base = clean.prepare_row(GOOD)
    near = dict(base, id="2", kk=base["kk"].replace("2020", "2021"), tr="X " + base["tr"])
    exact_test = dict(base, id="3", official_split="test")
    other = dict(base, id="4", kk="Осы Заң алғашқы ресми жарияланған күнінен кейін қолданысқа енгізіледі.",
                 tr="Bu Kanun ilk resmi yayımı tarihinden sonra yürürlüğe girer.")
    kept, log, report = dedup.apply([base, near, exact_test, other], cfg)
    ids = {r["id"]: r for r in kept}
    assert set(ids) == {"3", "4"}
    # "1" is an exact copy of the test row "3", "2" a near copy of it
    assert [(e["id"], e["rule"]) for e in log] == [("1", "8_dedup"), ("2", "8_test_near_copy")]
    assert ids["3"]["group"] != ids["4"]["group"]
    assert ids["3"]["leaked_in_official_split"] is True
    assert ids["4"]["leaked_in_official_split"] is False
    assert report["exact_duplicates_dropped"] == 1
    assert report["test_near_copies_dropped"] == 1
    assert report["final"]["official_test_leaked"] == 1   # the one leak number, from the field


def test_lsh_finds_pairs_just_above_the_jaccard_threshold(cfg):
    """With LSH at the Jaccard threshold about half of these pairs are missed (PR #1 review)."""
    import random

    rng = random.Random(13)
    letters = "абвгдеждзийклмнопрстуфхцчшщыэюяәғқңөұүһі"
    d = cfg["dedup"]
    found = tried = 0
    while tried < 100:
        base = "".join(rng.choice(letters) for _ in range(400))
        sb = dedup.shingles(base, d["shingle_size"])
        other = list(base)
        while dedup.jaccard(sb, dedup.shingles("".join(other), d["shingle_size"])) >= 0.85:
            other[rng.randrange(len(other))] = rng.choice(letters)
        sets = [sb, dedup.shingles("".join(other), d["shingle_size"])]
        if dedup.jaccard(*sets) < 0.8:   # overshot below the threshold: try another pair
            continue
        tried += 1
        hashes = dedup.minhashes(sets, d["num_perm"], d["seed"])
        g = dedup.build_groups(sets, hashes, 0.8, d["num_perm"], dedup.lsh_threshold_for(0.8, d))
        found += g[0] == g[1]
    assert found >= 95


def test_jsonl_gz_round_trip_is_byte_identical(tmp_path):
    rows = [dict(GOOD, official_split=None), dict(GOOD, id="2", official_split="valid")]
    a, b = tmp_path / "a.jsonl.gz", tmp_path / "b.jsonl.gz"
    clean.write_jsonl(rows, a)
    clean.write_jsonl(rows, b)
    assert clean.read_jsonl(a) == rows
    assert a.read_bytes() == b.read_bytes()          # same SHA256 on every run


def test_null_official_split_is_kept_but_not_used_for_fitting(cfg):
    r = clean.prepare_row(dict(GOOD, official_split=None))
    assert r["official_split"] == ""
    assert r["official_split"] not in clean.TRAIN_SPLITS


@pytest.mark.parametrize("kk, tr", [
    ("VII бөлім", "Bölüm VII"),                                   # Roman numeral
    ("MICS 6 (ЮНИСЕФ, UNFPA) зерттеуі", "MICS 6 (UNICEF, UNFPA) araştırması"),  # acronyms
])
def test_rule_3_ignores_latin_acronyms_and_roman_numerals(kk, tr, cfg):
    assert clean.rule_3(row(kk=kk, tr=tr), cfg)[0] == KEEP


def test_rule_5_accepts_comma_separated_article_lists(cfg):
    kk = "Кодекстің 286-297-баптарында көзделген шарттар."
    tr = "Kanunun 286,297 maddelerinde öngörülen şartlar."
    assert clean.rule_5(row(kk=kk, tr=tr), cfg)[0] == KEEP
    assert clean.rule_5(row(kk=kk, tr=tr.replace("297", "298")), cfg)[0] == DROP
