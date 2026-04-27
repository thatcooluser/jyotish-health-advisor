"""
Extracts text from the scanned Jyotish Rog Upchar PDF using OCR.
Run once to produce book_chunks.json, then re-run knowledge_base.py.
"""

import json
import re
from pathlib import Path

import pytesseract
from pdf2image import convert_from_path

PDF_PATH = Path(__file__).parent.parent.parent / (
    "PycharmProjects/Books Hindi Chikitsa/Hindi ज्योतिष द्वारा रोग उपचार.pdf"
)
OUTPUT_PATH = Path(__file__).parent / "book_chunks.json"

CHUNK_SIZE = 400
CHUNK_OVERLAP = 80
# OCR with Hindi + English — book mixes both scripts
TESSERACT_LANG = "hin+eng"


def ocr_page(image) -> str:
    """Run Tesseract OCR on a single PIL image and return the text."""
    text = pytesseract.image_to_string(image, lang=TESSERACT_LANG)
    return text.strip()


def clean(text: str) -> str:
    """Remove common OCR noise from Hindi scans."""
    # Collapse whitespace
    text = re.sub(r"[ \t]+", " ", text)
    # Remove lone single characters on their own line (OCR artifacts)
    text = re.sub(r"(?m)^.{1,2}$", "", text)
    # Remove lines with no Devanagari or Latin letters at all
    text = re.sub(r"(?m)^[^ऀ-ॿa-zA-Z]+$", "", text)
    # Collapse blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def chunk_text(page_num: int, text: str) -> list[dict]:
    """Split page text into overlapping chunks."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + CHUNK_SIZE
        chunk = text[start:end].strip()
        if len(chunk) > 30:  # skip tiny fragments
            chunks.append({
                "id": f"p{page_num}_c{len(chunks)}",
                "page": page_num,
                "text": chunk,
            })
        start += CHUNK_SIZE - CHUNK_OVERLAP
    return chunks


def main():
    print(f"PDF: {PDF_PATH}")
    if not PDF_PATH.exists():
        raise FileNotFoundError(f"PDF not found: {PDF_PATH}")

    print("Converting PDF pages to images (this takes a moment)...")
    images = convert_from_path(str(PDF_PATH), dpi=200)
    print(f"Total pages: {len(images)}")

    all_chunks = []
    good_pages = 0

    for i, image in enumerate(images, start=1):
        raw = ocr_page(image)
        text = clean(raw)

        if len(text) < 30:
            print(f"  Page {i:3d}: [skipped — too little text]")
            continue

        chunks = chunk_text(i, text)
        all_chunks.extend(chunks)
        good_pages += 1
        print(f"  Page {i:3d}: {len(text):4d} chars → {len(chunks)} chunks")

    print(f"\nDone. {good_pages} pages with content, {len(all_chunks)} total chunks.")
    OUTPUT_PATH.write_text(
        json.dumps(all_chunks, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Saved → {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
