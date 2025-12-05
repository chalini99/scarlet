# ocr_extractor.py
from PIL import Image, ImageFilter, ImageOps
import pytesseract
import numpy as np
import cv2

# Optional: path to tesseract binary if needed (Windows)
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def preprocess_image_pil(img_path):
    img = Image.open(img_path).convert("L")  # grayscale
    img = ImageOps.autocontrast(img)
    img = img.filter(ImageFilter.MedianFilter(size=3))
    return img

def ocr_image_to_text(img_path, config="--psm 6"):
    img = preprocess_image_pil(img_path)
    text = pytesseract.image_to_string(img, config=config)
    return text

if __name__ == "__main__":
    import sys
    path = sys.argv[1]
    print(ocr_image_to_text(path))
