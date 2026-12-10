import os

import pytesseract
from PIL import Image
from pypdf import PdfReader

WINDOWS_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if os.path.exists(WINDOWS_PATH):
    pytesseract.pytesseract.tesseract_cmd = WINDOWS_PATH

KEYWORDS = {
    "Blood test": ("haemoglobin", "hemoglobin", "glucose", "cholesterol", "platelet", "blood"),
    "Urine test": ("urine", "urinalysis"),
    "Imaging": ("x-ray", "mri", "ct scan", "ultrasound", "radiology"),
    "Heart": ("ecg", "electrocardiogram", "echocardiogram"),
}


def extract_text(path):
    try:
        if path.endswith(".pdf"):
            text = "\n".join(page.extract_text() or "" for page in PdfReader(path).pages[:20])
        else:
            with Image.open(path) as image:
                text = pytesseract.image_to_string(image, timeout=30)
        return text.strip()[:100000]
    except Exception:
        return ""  # The upload still works if the text cannot be read


def categorise(text):
    words = text.lower()
    scores = {name: sum(word in words for word in keys) for name, keys in KEYWORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] else "Other"
