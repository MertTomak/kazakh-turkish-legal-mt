"""Turkish negation / obligation patterns and the Kazakh candidate cues."""
import pytest

from src.data import diagnostic_candidates as dc


@pytest.mark.parametrize("text", [
    "Sözleşme tarafların rızası olmadan değiştirilemez.",
    "Bu hüküm kamu görevlilerine uygulanmaz.",
    "Bu durumda ücret ödenmeyecek.",
    "Aday hiçbir siyasi partiye üye olamaz.",
    "İzin verilmeksizin işlem yapılamaz.",
    "Bu kişiler değildir.",
])
def test_tr_negation_detected(text):
    assert dc.tr_has_negation(text)


@pytest.mark.parametrize("text", [
    "Bu maddenin uygulanmasına ilişkin esaslar.",
    "Uygulama ve düzenleme yönetmelikle belirlenir.",
    "Madde 5. Kanun yürürlüğe girer.",
])
def test_tr_negation_not_detected(text):
    assert not dc.tr_has_negation(text)


@pytest.mark.parametrize("text", [
    "İşveren izin vermekle yükümlüdür.",
    "Başvuru yazılı olarak yapılmalıdır.",
    "Bu bilgilerin verilmesi zorunludur.",
    "Kurulun onayı gerekir.",
    "Noter onayı şarttır.",
])
def test_tr_obligation_detected(text):
    assert dc.tr_has_obligation(text)


@pytest.mark.parametrize("text", [
    "Kararın gerekçesi yazılır.",          # gerekçe = justification, not obligation
    "Gerekçeli karar taraflara tebliğ edilir.",
    "Kanunun temeli budur.",
    "Mali hükümler ayrıca düzenlenir.",
])
def test_tr_obligation_not_detected(text):
    assert not dc.tr_has_obligation(text)


def test_kk_cues():
    assert dc.kk_negation_cues("Шарт тараптардың келісімінсіз өзгертілмейді.") == ["өзгертілмейді"]
    assert dc.kk_negation_cues("Мемлекеттік органдар құқылы емес.") == ["емес"]
    assert dc.kk_negation_cues("Ол басқа органға жүгінеді.") == []
    assert dc.kk_obligation_cues("Жұмыс беруші демалыс беруге міндетті.") == ["міндетті"]


def test_numbers_column_matches_eval_reader_format():
    # src/eval/diagnostics.py splits the column on ";" and compares with numbers()
    assert dc.number_match("2020 жылғы 1 000 теңге", "1.000 tenge, 2020 yılı")
    assert not dc.number_match("5-бап", "Madde 6")
