# full_pipeline.py

import sys
import json
import os

# Import modules
from extraction.pdf_extractor import pdf_to_text
from extraction.ocr_extractor import ocr_image_to_text
from extraction.parser.parse_values import parse_report_text
from ai.ai_summary import summarize_report


def extract_text(path: str):
    """
    Extracts text from PDF or image automatically.
    """
    ext = os.path.splitext(path)[1].lower()

    if ext == ".pdf":
        print(" Extracting text from PDF using Poppler + OCR...")
        return pdf_to_text(path)

    elif ext in [".jpg", ".jpeg", ".png"]:
        print(" Extracting text from Image using Tesseract OCR...")
        return ocr_image_to_text(path)

    else:
        raise ValueError(f" Unsupported file type: {ext}")


def run_pipeline(path: str):
  

    # STEP 1 — Extract text
    text = extract_text(path)
    print("✔ Step 1: Text extraction complete.\n")

    # STEP 2 — Parse values using Advanced Parser 2.0
    parsed_tests = parse_report_text(text, {"age": 30, "sex": "male"})
    print("✔ Step 2: Medical value parsing complete.\n")

    # STEP 3 — Build JSON structure
    report_json = {
        "patient": {"age": 30, "sex": "male"},
        "source": {"filename": os.path.basename(path)},
        "tests": parsed_tests,
        "raw_text_snippet": text[:500]  # store preview
    }

    print("✔ Step 3: JSON structured report built.\n")

    # STEP 4 — Generate AI summaries
    print("Generating medical AI summaries (patient + doctor versions)...")
    summary_output = summarize_report(report_json)
    print("✔ Step 4: AI summary generated successfully.\n")

    # FINAL OUTPUT
    final_output = {
        "extracted_tests": parsed_tests,
        "ai_summary": summary_output,
        "source_file": os.path.basename(path)
    }

    print(json.dumps(final_output, indent=2))

    # Save output to JSON
    with open("report_summary_output.json", "w") as f:
        json.dump(final_output, f, indent=2)

    print("\n Output saved to: report_summary_output.json\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python full_pipeline.py <path_to_report>")
        sys.exit(1)

    run_pipeline(sys.argv[1])
