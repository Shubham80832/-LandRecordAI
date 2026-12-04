"""Page preprocessing using OpenCV only (no deep learning)."""
import cv2
import numpy as np


def load_image(path: str) -> np.ndarray:
    img = cv2.imread(path, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"Image load nahi ho payi: {path}")
    return img


def to_grayscale(img: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img


def denoise(gray: np.ndarray) -> np.ndarray:
    return cv2.medianBlur(gray, 3)


def binarize(gray: np.ndarray) -> np.ndarray:
    """Adaptive threshold: faded aur uneven lighting wale scans ke liye."""
    return cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 15
    )


def remove_specks(binary: np.ndarray) -> np.ndarray:
    return cv2.morphologyEx(binary, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))


def deskew(binary: np.ndarray) -> np.ndarray:
    """Dark (text) pixels ke minimum area rectangle se angle nikal kar seedha karta hai."""
    ys, xs = np.where(binary == 0)
    if len(xs) < 50:
        return binary
    points = np.column_stack((xs, ys)).astype(np.float32)
    angle = cv2.minAreaRect(points)[-1]
    # OpenCV >= 4.5 angle 0 se 90 ke beech deta hai. Seedhe page par ~89 aata hai,
    # isliye use -90 to +45 ki range mein laate hain.
    if angle > 45:
        angle -= 90
    # Sirf chhota skew sudharte hain (bade angle ka matlab rect ka galat fit hai)
    if abs(angle) < 0.1 or abs(angle) > 15:
        return binary
    h, w = binary.shape[:2]
    matrix = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
    return cv2.warpAffine(
        binary, matrix, (w, h), flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_CONSTANT, borderValue=255,
    )


MIN_WIDTH = 2000  # is se chhoti scans ko upscale karte hain, taaki chhote text par OCR theek chale


def upscale_if_small(gray: np.ndarray) -> np.ndarray:
    h, w = gray.shape[:2]
    if w >= MIN_WIDTH:
        return gray
    scale = min(MIN_WIDTH / w, 3.0)
    return cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)


def preprocess_page(path: str) -> np.ndarray:
    """load -> grayscale -> upscale -> denoise -> binarize -> clean -> deskew"""
    img = load_image(path)
    gray = denoise(upscale_if_small(to_grayscale(img)))
    binary = remove_specks(binarize(gray))
    return deskew(binary)
