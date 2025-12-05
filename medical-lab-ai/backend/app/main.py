# backend/main.py
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import shutil
import sys
import tempfile
import json
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
# Import your existing modules (adjust imports if your layout differs)
from extraction.pdf_extractor import pdf_to_text
from extraction.ocr_extractor import ocr_image_to_text
from extraction.parser.parse_values import parse_report_text
from ai.ai_summary import summarize_report

app = FastAPI(title="Medical Lab AI - Analyzer", version="0.1")

# Allow CORS for local frontend (adjust origins for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change to your frontend origin in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "ok"}

def extract_text_from_file(path: str):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        return pdf_to_text(path)
    elif ext in [".jpg", ".jpeg", ".png", ".tiff", ".bmp"]:
        return ocr_image_to_text(path)
    else:
        raise ValueError("Unsupported file type")

@app.post("/analyze")
async def analyze_report(
    file: UploadFile | None = File(None),
    text: str | None = Form(None),
    age: int | None = Form(None),
    sex: str | None = Form(None),
    fast: bool | None = Form(False)
):
    """
    Analyze a lab report.
    - Accepts either a file (PDF/image) OR raw text via `text`.
    - Optional metadata: age (int), sex (male/female).
    Returns: extracted tests + ai summaries + alerts
    """
    if file is None and (text is None or text.strip() == ""):
        raise HTTPException(status_code=400, detail="Provide either 'file' or 'text' input.")

    patient_meta = {}
    if age:
        patient_meta["age"] = int(age)
    if sex:
        patient_meta["sex"] = sex.lower()

    # 1) If file provided, save to a temp file and extract text
    extracted_text = None
    tmp_path = None
    try:
        if file is not None:
            suffix = os.path.splitext(file.filename)[1]
            # security: restrict extensions
            allowed_ext = {".pdf", ".png", ".jpg", ".jpeg", ".tiff", ".bmp"}
            if suffix.lower() not in allowed_ext:
                raise HTTPException(status_code=400, detail="Unsupported file type.")
            fd, tmp_path = tempfile.mkstemp(suffix=suffix)
            os.close(fd)
            with open(tmp_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            extracted_text = extract_text_from_file(tmp_path)

        else:
            extracted_text = text

        if not extracted_text or len(extracted_text.strip()) == 0:
            raise HTTPException(status_code=422, detail="No text could be extracted from the input.")

        # 2) Parse tests
        parsed_tests = parse_report_text(extracted_text, patient_meta)

        # 3) Build report_json
        report_json = {
            "patient": patient_meta,
            "source": {"filename": file.filename if file else "text_input"},
            "tests": parsed_tests,
            "raw_text_snippet": extracted_text[:4000]
        }

        # 4) Generate AI summaries & alerts
        ai_out = summarize_report(report_json)

        response = {
            "extracted_tests": parsed_tests,
            "ai_output": ai_out
        }
        return JSONResponse(content=response)

    except HTTPException:
        raise
    except Exception as e:
        # in prod: log the exception rather than exposing it
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # cleanup
        try:
            if tmp_path and os.path.exists(tmp_path):
                os.remove(tmp_path)
        except:
            pass

if __name__ == "__main__":
    # run with: python backend/main.py
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
