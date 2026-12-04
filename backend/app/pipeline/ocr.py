"""OCR with Tesseract. Tesseract software aur Hindi data (hin) installed hona chahiye."""
import numpy as np
import pytesseract
from PIL import Image

from app.core.config import settings

if settings.tesseract_cmd:
    pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd


def ocr_words(binary: np.ndarray, lang: str = "hin+eng") -> list[dict]:
    """Har word ka text, confidence (0-100) aur bounding box."""
    pil_img = Image.fromarray(binary)
    try:
        data = pytesseract.image_to_data(pil_img, lang=lang, output_type=pytesseract.Output.DICT)
    except pytesseract.TesseractError:
        data = pytesseract.image_to_data(pil_img, lang="eng", output_type=pytesseract.Output.DICT)

    words = []
    for i, text in enumerate(data["text"]):
        conf = float(data["conf"][i])
        if not text.strip() or conf < 0:
            continue
        words.append({
            "text": text.strip(),
            "conf": conf,
            "left": data["left"][i],
            "top": data["top"][i],
            "width": data["width"][i],
            "height": data["height"][i],
        })
    return words


def rows_from_words(words: list[dict]) -> list[list[dict]]:
    """Words ko Y-position se rows mein milata hai (Tesseract ka line_num use nahi karte)."""
    words = sorted(words, key=lambda w: (w["top"], w["left"]))
    rows: list[list[dict]] = []
    for w in words:
        if rows:
            row = rows[-1]
            mean_top = sum(x["top"] for x in row) / len(row)
            mean_h = sum(x["height"] for x in row) / len(row)
            if abs(w["top"] - mean_top) <= 0.5 * max(mean_h, 1):
                row.append(w)
                continue
        rows.append([w])
    return [sorted(r, key=lambda x: x["left"]) for r in rows]


def text_from_words(words: list[dict]) -> str:
    return "\n".join(" ".join(w["text"] for w in row) for row in rows_from_words(words))


def average_confidence(words: list[dict]) -> float:
    return round(sum(w["conf"] for w in words) / len(words) / 100.0, 3) if words else 0.0
