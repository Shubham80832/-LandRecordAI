"""Ek document ka poora pipeline: preprocess -> layout -> OCR -> table/regex -> route."""
from app.pipeline.extraction import extract_fields
from app.pipeline.layout import find_text_blocks, remove_long_lines
from app.pipeline.ocr import average_confidence, ocr_words, rows_from_words, text_from_words
from app.pipeline.preprocessing import preprocess_page
from app.pipeline.routing import route_record
from app.pipeline.table import extract_table_fields, looks_like_adhikar_form


def _ocr_page(page) -> tuple[list[dict], bool]:
    """Do passes: eng (English labels ke liye) aur hin+eng (Hindi form ke liye).

    Hin+eng ka text form pehchane (adhikar abhilekh) tabhi uska result lete hain.
    Warna English result. Sirf hin+eng se English labels kharab ho jaate the.
    """
    hin_words = ocr_words(page, lang="hin+eng")
    if looks_like_adhikar_form(text_from_words(hin_words)):
        return hin_words, True
    return ocr_words(page, lang="eng"), False


def process_document(path: str, threshold: float) -> dict:
    binary = preprocess_page(path)
    blocks = find_text_blocks(binary)  # layout info (Phase 3 mein fields se map hoga)

    page = remove_long_lines(binary)
    words, is_form = _ocr_page(page)
    rows = rows_from_words(words)
    text = text_from_words(words)
    conf = average_confidence(words)

    page_h, page_w = page.shape[:2]
    table_fields = extract_table_fields(rows, page_w, page_h) if is_form else None
    fields = extract_fields(text, conf, table_fields)
    confidences = {name: f["confidence"] for name, f in fields.items() if name in ("owner_name", "khasra_number", "khata_number", "plot_area")}
    return {
        "raw_text": text,
        "fields": fields,
        "status": route_record(confidences, threshold),
        "text_blocks": len(blocks),
        "layout": "table" if table_fields else "label",
    }
