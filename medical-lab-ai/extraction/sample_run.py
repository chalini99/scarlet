# sample_run.py
from ocr_extractor import ocr_image_to_text
from pdf_extractor import pdf_to_text
from parser.parse_values import parse_report_text
import sys, json, os

def run(path, meta=None):
    ext = os.path.splitext(path)[1].lower()
    if ext in [".pdf"]:
        text = pdf_to_text(path)
    else:
        text = ocr_image_to_text(path)
    parsed = parse_report_text(text, meta or {"age":45, "sex":"male"})
    out = {
        "patient": meta or {},
        "source": {"filename": os.path.basename(path)},
        "tests": parsed,
        "raw_text_snippet": text[:2000]
    }
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    run(sys.argv[1])
