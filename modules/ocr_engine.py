
from io import BytesIO
from pathlib import Path
from collections import defaultdict
import os
import logging

import pymupdf as fitz
import pytesseract

from PIL import (
    Image,
    ImageOps,
    ImageEnhance,
    ImageFilter
)

logger = logging.getLogger(__name__)


def configure_tesseract():
    """Configure the Tesseract OCR executable."""

    configured = os.getenv("TESSERACT_CMD")

    if configured:
        pytesseract.pytesseract.tesseract_cmd = configured

    elif os.name == "nt":
        windows_path = (
            r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        )

        if os.path.exists(windows_path):
            pytesseract.pytesseract.tesseract_cmd = windows_path


def preprocess_image(image):
    """Improve scanned invoice readability before OCR."""

    image = ImageOps.exif_transpose(image)

    if image.mode not in ("RGB", "L"):
        image = image.convert("RGB")

    image = ImageOps.grayscale(image)

    # Enlarge small scanned text.
    if image.width < 1800:
        ratio = 1800 / image.width
        new_size = (
            int(image.width * ratio),
            int(image.height * ratio)
        )

        image = image.resize(
            new_size,
            Image.Resampling.LANCZOS
        )

    # Improve contrast and sharpness.
    image = ImageOps.autocontrast(image)
    image = ImageEnhance.Contrast(image).enhance(1.7)
    image = ImageEnhance.Sharpness(image).enhance(1.5)

    # Reduce small image noise.
    image = image.filter(
        ImageFilter.MedianFilter(size=3)
    )

    return image


def run_ocr(image):
    """
    Run OCR with multiple page segmentation modes.

    Preserves original OCR line grouping instead of
    joining every recognized word into one long line.

    Returns:
        extracted_text, average_word_confidence
    """

    configs = [
        "--oem 3 --psm 6",
        "--oem 3 --psm 4",
        "--oem 3 --psm 11"
    ]

    best_text = ""
    best_score = -1

    for config in configs:
        try:
            data = pytesseract.image_to_data(
                image,
                config=config,
                output_type=pytesseract.Output.DICT
            )

            lines = defaultdict(list)
            confidences = []

            for index, word in enumerate(data["text"]):
                word = word.strip()

                if not word:
                    continue

                try:
                    confidence = float(
                        data["conf"][index]
                    )
                except (ValueError, TypeError):
                    confidence = -1

                if confidence >= 0:
                    confidences.append(confidence)

                # Preserve page, block, paragraph and line order.
                line_key = (
                    data["page_num"][index],
                    data["block_num"][index],
                    data["par_num"][index],
                    data["line_num"][index]
                )

                lines[line_key].append(word)

            # Rebuild the text using line breaks.
            ordered_lines = []

            for key in sorted(lines.keys()):
                line_text = " ".join(lines[key]).strip()

                if line_text:
                    ordered_lines.append(line_text)

            text = "\n".join(ordered_lines)

            score = (
                sum(confidences) / len(confidences)
                if confidences else 0
            )

            # Prefer the strongest OCR result.
            if text.strip() and score > best_score:
                best_score = score
                best_text = text

        except Exception:
            logger.exception(
                "OCR configuration failed: %s",
                config
            )

    return best_text, max(best_score, 0)


def extract_image_text(image_bytes):
    """Extract text from uploaded image invoices."""

    with Image.open(BytesIO(image_bytes)) as source:
        image = source.copy()

    processed = preprocess_image(image)

    text, confidence = run_ocr(processed)

    if not text.strip():
        logger.warning(
            "Primary image OCR failed. Trying fallback."
        )

        text = pytesseract.image_to_string(
            processed,
            config="--oem 3 --psm 3"
        )

    return text, confidence


def extract_pdf_text(file_bytes):
    """
    Extract digital PDF text first.

    For scanned PDFs, render pages and perform OCR.
    """

    document = fitz.open(
        stream=file_bytes,
        filetype="pdf"
    )

    page_results = []
    confidence_values = []

    try:
        for page_number, page in enumerate(
            document,
            start=1
        ):

            native_text = page.get_text("text").strip()

            # Use embedded text for digital PDFs.
            if len(native_text) >= 40:
                page_results.append(
                    f"\n--- PAGE {page_number} ---\n"
                    + native_text
                )
                continue

            # Render scanned pages at higher resolution.
            pixmap = page.get_pixmap(
                matrix=fitz.Matrix(3, 3),
                alpha=False
            )

            image = Image.open(
                BytesIO(pixmap.tobytes("png"))
            )

            processed = preprocess_image(image)

            ocr_text, confidence = run_ocr(processed)

            if not ocr_text.strip():
                ocr_text = pytesseract.image_to_string(
                    processed,
                    config="--oem 3 --psm 3"
                )

            confidence_values.append(confidence)

            page_results.append(
                f"\n--- PAGE {page_number} ---\n"
                + ocr_text
            )

    finally:
        document.close()

    text = "\n".join(page_results)

    average_confidence = (
        sum(confidence_values) / len(confidence_values)
        if confidence_values else None
    )

    return text, average_confidence


def extract_text(file_bytes: bytes, filename: str):
    """
    Main document extraction function.

    Returns:
        text, note

    Compatible with the existing app.py.
    """

    configure_tesseract()

    if not file_bytes:
        raise ValueError(
            "Uploaded document is empty."
        )

    extension = Path(filename).suffix.lower()

    if extension not in {
        ".pdf",
        ".png",
        ".jpg",
        ".jpeg"
    }:
        raise ValueError(
            "Unsupported document format."
        )

    if extension == ".pdf":
        text, confidence = extract_pdf_text(file_bytes)

    else:
        text, confidence = extract_image_text(file_bytes)

    if not text.strip():
        raise ValueError(
            "No readable text found. Try a clearer scan "
            "or a higher-resolution document."
        )

    if confidence is None:
        note = (
            "Digital PDF text extracted. Verify all fields "
            "against the original invoice."
        )

    else:
        note = (
            f"OCR average confidence: {confidence:.1f}%. "
            "This is an OCR quality estimate, not a guarantee "
            "that extracted invoice fields are correct. "
            "Verify important values manually."
        )

    return text, note
