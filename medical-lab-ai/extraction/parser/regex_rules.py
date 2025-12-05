# regex_rules.py
# Normalized test keys -> list of regex patterns (case-insensitive)
PATTERNS = {
    "hemoglobin": [
        r"\b(?:Hb|Hemoglobin)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*(g\/dL|g/dl|g dl)?\b"
    ],
    "hematocrit": [
        r"\b(?:Hematocrit|Hct)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*%?\b"
    ],
    "wbc": [
        r"\b(?:WBC|White Blood Cells?)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)\b"
    ],
    "platelets": [
        r"\b(?:Platelets|Plt)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)\b"
    ],
    "fasting_glucose": [
        r"\b(?:Fasting Glucose|FBS|Fasting Blood Sugar)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*(mg\/dL|mg\/dl)?\b"
    ],
    "creatinine": [
        r"\b(?:Creatinine|Cr)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*(mg\/dL|mg/dl)?\b"
    ],
    "urea": [
        r"\b(?:Urea|BUN)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)\b"
    ],
    "ldl": [
        r"\b(?:LDL(?:-C)?)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*(mg\/dL)?\b"
    ],
    "hdl": [
        r"\b(?:HDL)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*(mg\/dL)?\b"
    ],
    "total_cholesterol": [
        r"\b(?:Total Cholesterol|Cholesterol)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*(mg\/dL)?\b"
    ],
}
