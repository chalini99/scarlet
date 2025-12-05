# pdf_extractor.py
from pdf2image import convert_from_path
from PIL import Image
import pytesseract
import tempfile
import os

def pdf_to_text(pdf_path, dpi=200, ocr_config="--psm 6"):
    texts = []
    images = convert_from_path(pdf_path, dpi=dpi)
    for i, page in enumerate(images):
        text = pytesseract.image_to_string(page, config=ocr_config)
        texts.append(text)
    return "\n\n".join(texts)

if __name__ == "__main__":
    import sys
    print(pdf_to_text(sys.argv[1]))
