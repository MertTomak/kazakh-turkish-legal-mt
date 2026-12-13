import pytest

from src.eval.pivot_ai_report import summarize


def sheets():
    source = [{"id": "one", "en_human": "compulsory insurance"},
              {"id": "two", "en_human": "voter register"}]
    common = dict(source_evidence="witness", note="explanation",
                  annotation_origin="ai", annotation_model="test model", human_reviewed="false")
    rows = [dict(source[0], **common, error_type="term,omission", severity="major", pivot_step="tr"),
            dict(source[1], **common, error_type="none", severity="", pivot_step="none")]
    return rows, source


def test_counts_overlap_without_inflating_item_count():
    report = summarize(*sheets())
    assert report["n_items"] == 2 and report["n_with_error"] == 1
    assert report["error_type"] == {"none": 1, "omission": 1, "term": 1}
    assert report["severity"] == {"major": 1}
    assert report["eligible_for_human_kappa"] is False


@pytest.mark.parametrize("change", ["duplicate", "missing", "text", "provenance", "model",
                                    "none_mixed", "none_step", "duplicate_type", "severity", "evidence"])
def test_rejects_inconsistent_annotations(change):
    rows, source = sheets()
    if change == "duplicate":
        rows.append(rows[0])
    elif change == "missing":
        rows.pop()
    elif change == "text":
        rows[0]["en_human"] = "different witness"
    elif change == "provenance":
        rows[0]["annotation_origin"] = "human"
    elif change == "model":
        rows[0]["annotation_model"] = ""
    elif change == "none_mixed":
        rows[0]["error_type"] = "none,term"
    elif change == "none_step":
        rows[1]["pivot_step"] = "tr"
    elif change == "duplicate_type":
        rows[0]["error_type"] = "term,term"
    elif change == "severity":
        rows[0]["severity"] = ""
    elif change == "evidence":
        rows[0]["source_evidence"] = ""
    with pytest.raises(ValueError):
        summarize(rows, source)
