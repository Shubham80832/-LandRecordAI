"""Table-aware extraction for MP 'Adhikar Abhilekh' (Form 3) records.

Ye form ka fixed template hai. Header OCR ke liye bahut noisy hai, isliye columns
ki X-range page width ke percentage mein di gayi hai (scan size badalne par bhi sahi rehti hai).
Har data word ko uske center X ke hisaab se column mein rakhte hain.

Note: Ye sirf is form layout ke liye hai. Doosre form ke liye alag template banega.
"""
import re

# (column ka naam, X start %, X end %, field jisme value jayegi)
# Values original scan (1635px wide) ke columns se nikali gayi hain.
TEMPLATE = [
    ("serial", 0.046, 0.084, "serial_no"),          # सरल क्रमांक
    ("survey", 0.084, 0.150, "survey_number"),      # सर्वेक्षण संख्यांक
    ("plot", 0.150, 0.204, "khasra_number"),        # भू-खण्ड संख्यांक (user ne khasra ke liye yahi chuna)
    ("area", 0.257, 0.327, "plot_area"),            # क्षेत्रफल
    ("owner", 0.410, 0.563, "owner_name"),          # भूमिस्वामी / सरकारी पट्टेदार का नाम
    ("right", 0.563, 0.636, "right_type"),          # अधिकार की प्रकृति
]

NUMERIC_COLUMNS = {"serial", "survey", "plot", "area"}
_INDEX_TOKEN = re.compile(r"^\d{1,2}$")


def _is_index_row(row: list[dict]) -> bool:
    """(1) (2) (3) jaisi column-number wali row skip karta hai."""
    tokens = [w["text"].strip("()[]|.,:;") for w in row]
    return all(_INDEX_TOKEN.match(t) or not t for t in tokens)


def looks_like_adhikar_form(text: str) -> bool:
    """Page is form ka hai ya nahi: title ke keywords se pehchanta hai."""
    return "अधिकार" in text and ("अभिलेख" in text or "प्ररूप" in text)


def _column_of(w: dict, page_width: int) -> str | None:
    cx = (w["left"] + w["width"] / 2) / page_width
    for name, x_start, x_end, _field in TEMPLATE:
        if x_start <= cx < x_end:
            return name
    return None


def _find_data_row(rows: list[list[dict]], page_width: int, page_height: int) -> list[dict] | None:
    """Data row = neeche wali row jisme sabse zyada template columns bhare hon.

    Tie hone par neeche wali row chuni jaati hai: data row table ke niche ke hisse mein hoti hai,
    aur uske upar wali header rows mein bhi kuch noisy words column mein aa jaate hain.
    """
    best, best_score = None, 0
    for row in rows:
        row_top = min(w["top"] for w in row)
        if row_top < 0.6 * page_height or _is_index_row(row):
            continue
        filled = {_column_of(w, page_width) for w in row} - {None}
        if len(filled) >= best_score:
            best, best_score = row, len(filled)
    return best if best_score >= 3 else None


def _clean(value: str, column: str) -> str:
    if column in NUMERIC_COLUMNS:
        return re.sub(r"[^\d/.\-]", "", value)
    return value


def extract_table_fields(rows: list[list[dict]], page_width: int, page_height: int) -> dict[str, dict] | None:
    """Form ke fields return karta hai. Data row na mile to None."""
    data_row = _find_data_row(rows, page_width, page_height)
    if data_row is None:
        return None

    assigned: dict[str, list[dict]] = {name: [] for name, *_ in TEMPLATE}
    for w in data_row:
        name = _column_of(w, page_width)
        if name:
            assigned[name].append(w)

    result = {}
    for name, _x0, _x1, field in TEMPLATE:
        words = assigned[name]
        if not words:
            result[field] = {"value": None, "confidence": 0.0}
            continue
        value = _clean(" ".join(w["text"] for w in words), name)
        conf = round(sum(w["conf"] for w in words) / len(words) / 100.0, 3)
        result[field] = {"value": value or None, "confidence": conf if value else 0.0}
    return result
