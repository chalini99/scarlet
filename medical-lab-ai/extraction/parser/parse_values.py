# parse_values.py
"""
Advanced Parser 2.0
- parse_report_text(text, patient_meta) -> list of test dicts
- Recognizes ~50 common lab tests and returns structured output:
  { test_name, value, unit, raw, reference_range, flag }
Notes:
- Reference ranges are approximate adult defaults (customize for production).
- Handles values, comparators (<, >, <=, >=), ranges, scientific-style counts (x10^3).
"""

import re
from typing import List, Dict, Tuple, Optional

# -----------------------
# Reference ranges (approximate adult defaults)
# Format: (low, high) or None
# Tune these for your target population and labs.
# -----------------------
DEFAULT_RANGES = {
    # CBC
    "hemoglobin": (13.0, 17.0),        # g/dL adult male general
    "hemoglobin_female": (12.0, 15.0), # g/dL adult female
    "wbc": (4.0, 11.0),                # x10^3/uL
    "rbc": (4.5, 5.9),                 # million/µL
    "hematocrit": (40.0, 52.0),        # %
    "hct_female": (36.0, 46.0),
    "mcv": (80.0, 100.0),              # fL
    "mch": (27.0, 33.0),               # pg
    "mchc": (31.0, 36.0),              # g/dL
    "platelets": (150, 450),           # x10^3/uL

    # Differential (percent or absolute)
    "neutrophils": (40, 75),           # %
    "lymphocytes": (20, 45),           # %
    "eosinophils": (0, 6),             # %
    "monocytes": (2, 10),              # %
    "basophils": (0, 1),               # %

    # Lipid
    "total_cholesterol": (0, 200),     # mg/dL desirable <200
    "ldl": (0, 130),                   # mg/dL (optimal <100)
    "hdl": (40, 60),                   # mg/dL low <40
    "triglycerides": (0, 150),         # mg/dL

    # Kidney
    "creatinine": (0.6, 1.3),          # mg/dL (adult)
    "urea": (7, 20),                   # mg/dL (BUN in mg/dL approx)
    "bun": (7, 20),                    # mg/dL

    # Liver
    "alt": (7, 56),                    # U/L
    "ast": (10, 40),                   # U/L
    "alkaline_phosphatase": (44, 147), # U/L
    "bilirubin_total": (0.1, 1.2),     # mg/dL

    # Thyroid
    "tsh": (0.4, 4.0),                 # µIU/mL
    "t3": (0.8, 2.0),                  # ng/mL approx
    "t4": (4.5, 12.0),                 # µg/dL

    # Vitamins / others
    "vitamin_d": (20, 50),             # ng/mL (20-50 sufficient)
    "vitamin_b12": (200, 900),         # pg/mL
    "hba1c": (4.0, 5.6),               # %
    "fasting_glucose": (70, 99),       # mg/dL
    "random_glucose": (70, 140),       # mg/dL

    # Inflammation / others
    "crp": (0, 5),                     # mg/L
    "esr": (0, 20),                    # mm/hr (adult male baseline)

    # Electrolytes
    "sodium": (135, 145),              # mmol/L
    "potassium": (3.5, 5.0),           # mmol/L
    "chloride": (98, 107),             # mmol/L
    "calcium": (8.6, 10.2),            # mg/dL
    "phosphorus": (2.5, 4.5),          # mg/dL
    "albumin": (3.5, 5.5),             # g/dL
    "total_protein": (6.0, 8.3),       # g/dL
    "uric_acid": (3.5, 7.2),           # mg/dL

    # Cardio markers
    "troponin_i": (0, 0.04),           # ng/mL (varies with assay)
}

# -----------------------
# Test name variants mapping -> canonical name
# Each canonical name should match a DEFAULT_RANGES key where possible.
# -----------------------
TEST_VARIANTS = {
    # CBC
    "hemoglobin": ["hemoglobin", r"\bhb\b", r"\bhgb\b", "haemoglobin"],
    "wbc": ["wbc", r"\bwhite blood cells?\b", r"\bwhite cell count\b", r"\btotal leucocyte\b", r"\btotal leukocyte\b"],
    "rbc": ["rbc", r"\bred blood cells?\b"],
    "hematocrit": ["hematocrit", r"\bhct\b"],
    "mcv": ["mcv"],
    "mch": ["mch"],
    "mchc": ["mchc"],
    "platelets": ["platelets", "plt", r"\bplatelet count\b"],

    "neutrophils": ["neutrophils", r"\bneutro\b"],
    "lymphocytes": ["lymphocytes", r"\blympho\b"],
    "eosinophils": ["eosinophils", "eosin"],
    "monocytes": ["monocytes", "mono"],
    "basophils": ["basophils", "baso"],

    # Lipid
    "total_cholesterol": ["cholesterol", r"\btotal cholesterol\b"],
    "ldl": ["ldl", r"\bbad cholesterol\b"],
    "hdl": ["hdl", r"\bgood cholesterol\b"],
    "triglycerides": ["triglycerides", r"\btriglyceride\b", r"\btrig\b"],

    # Kidney
    "creatinine": ["creatinine", r"\bcreat\b"],
    "urea": ["urea", "bun"],

    # Liver
    "alt": ["alt", r"\bsgpt\b"],
    "ast": ["ast", r"\bsgot\b"],
    "alkaline_phosphatase": ["alp", "alkaline phosphatase", "alk phos"],
    "bilirubin_total": ["bilirubin", "total bilirubin", r"\btbili\b"],

    # Thyroid
    "tsh": ["tsh"],
    "t3": [r"\bt3\b", "triiodothyronine"],
    "t4": [r"\bt4\b", "thyroxine"],

    # Vitamins / diabetes
    "vitamin_d": [r"\bvitamin d\b", r"\b25-?ohd\b", r"25-hydroxyvitamin d"],
    "vitamin_b12": [r"\bb12\b", r"\bvitamin b12\b"],
    "hba1c": [r"hba1c", r"hb a1c", r"hb1c", r"ha1c"],
    "fasting_glucose": [r"fasting blood sugar", r"fbsl", r"fasting glucose", r"fasting sugar"],
    "random_glucose": [r"random blood sugar", r"rbs", r"random glucose"],

    # Inflammation
    "crp": [r"\bcrp\b", r"c-reactive protein"],
    "esr": [r"\besr\b", r"erythrocyte sedimentation rate"],

    # Electrolytes
    "sodium": [r"\bsodium\b", r"\bna\b"],
    "potassium": [r"\bpotassium\b", r"\bk\b"],
    "chloride": [r"\bchloride\b", r"\bcl\b"],
    "calcium": [r"\bcalcium\b", r"\bca\b"],
    "phosphorus": [r"\bphosphorus\b", r"\bphosphate\b"],
    "albumin": [r"\balbumin\b"],
    "total_protein": [r"\btotal protein\b"],

    # Others
    "uric_acid": [r"uric acid", r"urate"],
    "troponin_i": [r"troponin", r"troponin-i", r"troponin i"],
    "cr": ["cr"],  # fallback
}

# Create compiled regex for variants
COMPILED_VARIANTS = {}
for canon, pats in TEST_VARIANTS.items():
    COMPILED_VARIANTS[canon] = re.compile("|".join(pats), re.IGNORECASE)

# -----------------------
# Helpers: number parsing, normalization
# -----------------------
NUM_RE = r"(?P<comp>[<>]=?|≈|~)?\s*(?P<val>\d{1,3}(?:[.,]\d+)?(?:e[+\-]?\d+)?)"
# also support x10^3 or x10*3 notation: capture expansions
SCI_RE = re.compile(r"(?P<num>\d+(\.\d+)?)\s*[x×*]\s*10\^?(?P<pow>-?\d+)", re.IGNORECASE)

def _to_float(s: str) -> Optional[float]:
    if s is None:
        return None
    s = s.strip().replace(",", "")
    try:
        return float(s)
    except:
        try:
            # scientific style
            return float(s.lower().replace("e", "e"))
        except:
            return None

def _expand_scientific_notation(match_str: str) -> Optional[float]:
    m = SCI_RE.search(match_str)
    if m:
        num = float(m.group("num"))
        pow10 = int(m.group("pow"))
        return num * (10 ** pow10)
    return None

def _choose_ref(canon: str, patient_meta: Dict) -> Optional[Tuple[float, float]]:
    sex = (patient_meta.get("sex") or "").lower()
    if canon == "hemoglobin" and sex == "female":
        return DEFAULT_RANGES.get("hemoglobin_female")
    if canon == "hematocrit" and sex == "female":
        return DEFAULT_RANGES.get("hct_female")
    return DEFAULT_RANGES.get(canon)

def _flag_value(value: float, ref: Optional[Tuple[float, float]]) -> str:
    if value is None or ref is None:
        return "unknown"
    low, high = ref
    # If ref missing or zero logic:
    try:
        if low is None or high is None:
            return "unknown"
        # critical thresholds: extreme values
        if value < (low * 0.5) or value > (high * 2):
            return "critical"
        if value < low:
            return "low"
        if value > high:
            return "high"
        return "normal"
    except Exception:
        return "unknown"

# -----------------------
# Main extraction routine
# -----------------------
def parse_report_text(text: str, patient_meta: Dict = None) -> List[Dict]:
    """
    Parse report text, return list of tests found.
    patient_meta: optional dict with keys 'age', 'sex' (male/female)
    """
    if patient_meta is None:
        patient_meta = {}
    results = []
    raw = text or ""
    # normalize some unicode
    raw_l = raw.replace("\xa0", " ").replace("–", "-").lower()

    # 1) Try to find explicit patterns like "TestName: value unit"
    # generic regex: name, optional separator, comparator/number, optional unit, optional note
    # We'll scan line by line for stability.
    lines = [ln.strip() for ln in re.split(r"[\r\n]+", raw) if ln.strip()]

    for ln in lines:
        # quick pass: detect range like "3.5 - 5.5 x10^3/uL" -> treat as values (take mean)
        rng_match = re.search(r"(?P<a>\d{1,3}(?:[.,]\d+)?)\s*[-–]\s*(?P<b>\d{1,3}(?:[.,]\d+)?)(?:\s*(?P<unit>[a-zA-Z/%\^0-9\*\s\._-]+))?", ln)
        if rng_match:
            a = _to_float(rng_match.group("a"))
            b = _to_float(rng_match.group("b"))
            unit = (rng_match.group("unit") or "").strip()
            # Try to guess the test name in same line
            for canon, cre in COMPILED_VARIANTS.items():
                if cre.search(ln):
                    val = (a + b) / 2 if a is not None and b is not None else a or b
                    ref = _choose_ref(canon, patient_meta)
                    flag = _flag_value(val, ref) if val is not None else "unknown"
                    results.append({
                        "test_name": canon,
                        "value": val,
                        "unit": unit,
                        "raw": ln,
                        "reference_range": list(ref) if ref else None,
                        "flag": flag
                    })
                    break
            # continue checking next line
        # Look for explicit "Name : value unit" or "Name value unit"
        # We'll try to find any known test in this line
        for canon, cre in COMPILED_VARIANTS.items():
            if cre.search(ln):
                # search a number pattern in the line
                # try scientific expansion
                sci_val = _expand_scientific_notation(ln)
                if sci_val is not None:
                    val = sci_val
                    unit = ""
                    comp = None
                else:
                    m = re.search(NUM_RE + r"\s*(?P<unit>[a-zA-Z/%\^\d\*\s\._-]+)?", ln)
                    comp = None
                    val = None
                    unit = ""
                    if m:
                        comp = m.group("comp")
                        val = _to_float(m.group("val"))
                        unit = (m.group("unit") or "").strip()
                    else:
                        # maybe the value is at the end separated by space
                        m2 = re.search(r"(\d{1,3}(?:[.,]\d+)?)(?:\s*([a-zA-Z/%\^\d\*\s\._-]+))?$", ln)
                        if m2:
                            val = _to_float(m2.group(1))
                            unit = (m2.group(2) or "").strip()
                # if still no val, try to capture patterns like "<5" or ">200"
                if val is None:
                    m3 = re.search(r"([<>]=?|≈|~)\s*(\d{1,3}(?:[.,]\d+)?)", ln)
                    if m3:
                        val = _to_float(m3.group(2))
                        comp = m3.group(1)
                # If we got a number, record it
                if val is not None:
                    ref = _choose_ref(canon, patient_meta)
                    flag = _flag_value(val, ref) if ref else "unknown"
                    results.append({
                        "test_name": canon,
                        "value": val,
                        "unit": unit,
                        "raw": ln,
                        "reference_range": list(ref) if ref else None,
                        "flag": flag
                    })
                else:
                    # If no numeric value but the line contains words like 'elevated' or 'low'
                    if re.search(r"\b(high|elevated|raised|above|low|decreased|reduced|below)\b", ln):
                        # mark with unknown value but flag
                        word = re.search(r"\b(high|elevated|raised|above|low|decreased|reduced|below)\b", ln).group(1)
                        fl = "high" if word in ("high", "elevated", "raised", "above") else "low"
                        results.append({
                            "test_name": canon,
                            "value": None,
                            "unit": None,
                            "raw": ln,
                            "reference_range": list(_choose_ref(canon, patient_meta)) if _choose_ref(canon, patient_meta) else None,
                            "flag": fl
                        })
                # proceed to next line (avoid duplicate detection)
                break

    # 2) Secondary pass: free numeric tokens without explicit label (rare)
    # find any small patterns like "Hemoglobin 13.5 g/dL" already captured; check if any known tests not captured by line scan
    # 3) Deduplicate: if same test_name appears multiple times, keep the most explicit numeric one
    final = {}
    for item in results:
        name = item["test_name"]
        # prefer numeric values, prefer latest occurrence
        if name not in final:
            final[name] = item
        else:
            prev = final[name]
            # If previous has no value and current has a value -> replace
            if (prev.get("value") is None or prev.get("value") == "") and item.get("value") is not None:
                final[name] = item
            else:
                # choose the one with numeric value if present
                if item.get("value") is not None and prev.get("value") is not None:
                    # choose the later one (assume latest line more correct)
                    final[name] = item

    # Convert to list preserving a reasonable order (sort by known order in DEFAULT_RANGES)
    ordered_names = []
    # names to prioritize
    prefer_order = [
        "hemoglobin","hematocrit","wbc","rbc","platelets","mcv","mch","mchc",
        "neutrophils","lymphocytes","eosinophils",
        "total_cholesterol","ldl","hdl","triglycerides",
        "creatinine","urea","bun",
        "alt","ast","bilirubin_total","alkaline_phosphatase",
        "tsh","t3","t4",
        "vitamin_d","vitamin_b12","hba1c","fasting_glucose","random_glucose",
        "crp","esr",
        "sodium","potassium","chloride","calcium","phosphorus","albumin","total_protein","uric_acid","troponin_i"
    ]
    for n in prefer_order:
        if n in final:
            ordered_names.append(final[n])
            del final[n]
    # append any remaining
    for _, v in final.items():
        ordered_names.append(v)

    # final sanitization: convert reference_range to two-floats or None
    clean_list = []
    for it in ordered_names:
        rr = it.get("reference_range")
        if rr:
            try:
                rr = [float(rr[0]), float(rr[1])]
            except:
                rr = rr
        clean_list.append({
            "test_name": it.get("test_name"),
            "value": it.get("value"),
            "unit": it.get("unit") or "",
            "raw": it.get("raw"),
            "reference_range": rr,
            "flag": it.get("flag", "unknown")
        })
    return clean_list

# -----------------------
# Quick test (run as script)
# -----------------------
if __name__ == "__main__":
    sample_text = """
    Patient Name: John Doe
    Hemoglobin: 13.5 g/dL
    WBC Count: 6.2 x10^3/uL
    Platelets: 250 x10^3/uL
    Cholesterol: 180 mg/dL
    LDL: 160 mg/dL
    HDL: 45 mg/dL
    Triglycerides: 140 mg/dL
    Creatinine: 1.0 mg/dL
    ALT: 45 U/L
    AST: 32 U/L
    TSH: 2.5 µIU/mL
    Vitamin D: 18 ng/mL
    HbA1c: 6.2 %
    Fasting Blood Sugar: 130 mg/dL
    """
    out = parse_report_text(sample_text, {"age": 45, "sex": "male"})
    import json
    print(json.dumps(out, indent=2))
