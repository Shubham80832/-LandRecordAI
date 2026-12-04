"""Layout detection using OpenCV: text blocks aur colored seals."""
import cv2
import numpy as np


def remove_long_lines(binary: np.ndarray) -> np.ndarray:
    """Page border, table aur heading ki lambi seedhi lines hatata hai (text nahi hain)."""
    inverted = cv2.bitwise_not(binary)
    h, w = inverted.shape
    horiz_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (max(w // 20, 20), 1))
    vert_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, max(h // 20, 20)))
    lines = cv2.bitwise_or(
        cv2.morphologyEx(inverted, cv2.MORPH_OPEN, horiz_kernel),
        cv2.morphologyEx(inverted, cv2.MORPH_OPEN, vert_kernel),
    )
    cleaned = cv2.bitwise_and(inverted, cv2.bitwise_not(lines))
    return cv2.bitwise_not(cleaned)


def find_text_blocks(binary: np.ndarray, min_area: int = 400) -> list[tuple[int, int, int, int]]:
    """Text blocks ke bounding boxes (x, y, w, h), top-to-bottom order mein."""
    h, w = binary.shape[:2]
    cleaned = remove_long_lines(binary)
    inverted = cv2.bitwise_not(cleaned)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (25, 5))
    merged = cv2.dilate(inverted, kernel, iterations=1)
    contours, _ = cv2.findContours(merged, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    boxes = [cv2.boundingRect(c) for c in contours]
    # Poore page jaisa ya bahut lamba box text block nahi hai
    boxes = [b for b in boxes if b[2] * b[3] >= min_area and b[2] < 0.95 * w and b[3] < 0.5 * h]
    return sorted(boxes, key=lambda b: (b[1], b[0]))


def find_seals(bgr: np.ndarray, min_area: int = 800) -> list[tuple[int, int, int, int]]:
    """Laal rang ke seal/stamp HSV thresholding se."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, np.array([0, 70, 50]), np.array([10, 255, 255])) | cv2.inRange(
        hsv, np.array([170, 70, 50]), np.array([180, 255, 255])
    )
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    boxes = [cv2.boundingRect(c) for c in contours]
    return [b for b in boxes if b[2] * b[3] >= min_area]
