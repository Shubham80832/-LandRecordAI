"""Field extraction: pehle table (form ka structure), phir label-regex fallback.

Space aur tab use karte hain, newline nahi, taaki regex agli line par na chala jaye.
Negative lookahead se "No" ya "नं" label ko value samajhne se rokte hain.
"""
import re

_NOT_LABEL = r"(?!(?:No|नं|न)\b|नं)"

PATTERNS = {
    "owner_name": r"(?:Owner|Malik|Khatedar|मालिक|खातेदार)[ \t]*[:\-][ \t]*([^\n]+)",
    "khasra_number": r"(?:\bKhasra\b|खसरा)(?:[ \t]*(?:No\.?|नं\.?|न\.))?[ \t]*[:\-]?[ \t]*" + _NOT_LABEL + r"([\w/\-]+)",
    "khata_number": r"(?:\bKhata\b|खाता)(?:[ \t]*(?:No\.?|नं\.?|न\.))?[ \t]*[:\-]?[ \t]*" + _NOT_LABEL + r"([\w/\-]+)",
    "plot_area": r"(?:\bArea\b|\bRakba\b|रकबा)[ \t]*[:\-]?[ \t]*([\d.]+)",
}

CORE_FIELDS = ["owner_name", "khasra_number", "khata_number", "plot_area"]


def extract_fields(text: str, ocr_confidence: float, table_fields: dict | None = None) -> dict[str, dict]:
    """Har field ki value aur confidence. Table field ho to wahi use hoga, warna regex."""
    fields = {}
    for name in CORE_FIELDS:
        match = re.search(PATTERNS[name], text, flags=re.IGNORECASE)
        value = match.group(1).strip() if match else None
        if value:
            fields[name] = {"value": value, "confidence": round(ocr_confidence, 3)}
        else:
            fields[name] = {"value": None, "confidence": 0.0}

    if table_fields:
        for name, info in table_fields.items():
            if info["value"]:
                fields[name] = info
            elif name in CORE_FIELDS:
                fields[name] = {"value": None, "confidence": 0.0}
    return fields
