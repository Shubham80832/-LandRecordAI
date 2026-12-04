from app.pipeline.extraction import extract_fields
from app.pipeline.routing import route_record


def test_extracts_english_labels():
    text = "Owner: Ramesh Kumar\nKhasra No: 45/2\nKhata No: 118\nArea: 2.5"
    fields = extract_fields(text, 0.9)
    assert fields["owner_name"]["value"] == "Ramesh Kumar"
    assert fields["khasra_number"]["value"] == "45/2"
    assert fields["khata_number"]["value"] == "118"
    assert fields["plot_area"]["value"] == "2.5"


def test_missing_field_is_none_and_goes_to_review():
    fields = extract_fields("Owner: Ramesh", 0.95)
    assert fields["khasra_number"]["value"] is None
    confidences = {name: f["confidence"] for name, f in fields.items()}
    assert route_record(confidences, 0.85) == "review"


def test_auto_accept_when_all_confident():
    assert route_record({"owner": 0.95, "khasra": 0.9}, threshold=0.85) == "auto_accept"


def test_review_when_rules_fail():
    assert route_record({"owner": 0.99}, threshold=0.85, rules_passed=False) == "review"


def test_empty_field_does_not_capture_label_no():
    fields = extract_fields("Khata No:\nArea: 0.8", 0.9)
    assert fields["khata_number"]["value"] is None
    assert fields["plot_area"]["value"] == "0.8"


def test_adhikar_form_detection():
    from app.pipeline.table import looks_like_adhikar_form
    assert looks_like_adhikar_form("मध्यप्रदेश कम्प्यूटरीकृत भू-अभिलेख\nअधिकार अभिलेख\nप्ररूप तीन")
    assert not looks_like_adhikar_form("Owner: Ramesh Kumar\nKhasra No: 45/2")
