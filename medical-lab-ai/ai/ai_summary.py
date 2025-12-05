# ai_summary.py
import json
from openai import OpenAI
import os

# Initialize OpenAI client
client = OpenAI(api_key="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")


def generate_patient_summary(report_json):
    prompt = f"""
You are a friendly medical assistant. Explain this lab report in simple,
non-scary, patient-friendly language.

Here is the extracted lab data (JSON):

{json.dumps(report_json, indent=2)}

Instructions:
- Give a short positive overview.
- Explain abnormalities in simple words.
- If normal, say it's healthy.
- Give 3 lifestyle suggestions.
- Do NOT diagnose.
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content


def generate_doctor_summary(report_json):
    prompt = f"""
You are an experienced clinician providing a concise medical interpretation.

Here is the structured lab data (JSON):
{json.dumps(report_json, indent=2)}

Instructions:
- Provide a clinically accurate, concise summary (2–4 lines).
- Mention high/low values with possible implications.
- Suggest follow-up tests ONLY if clearly needed.
- Do NOT diagnose.
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content


def generate_alerts(report_json):
    alerts = []
    for test in report_json["tests"]:
        name = test["test_name"]
        value = test["value"]
        flag = test["flag"]

        if name == "hemoglobin" and flag == "low":
            alerts.append("Low hemoglobin — could indicate iron deficiency.")
        if name == "platelets" and value < 75000:
            alerts.append("⚠️ Critical: Platelets extremely low. Seek urgent care.")
        if name == "fasting_glucose" and value > 125:
            alerts.append("High fasting glucose — risk of diabetes (consider HbA1c).")
        if name == "ldl" and value > 160:
            alerts.append("High LDL cholesterol — increased cardiovascular risk.")

    return alerts


def summarize_report(report_json):
    patient = generate_patient_summary(report_json)
    doctor = generate_doctor_summary(report_json)
    alerts = generate_alerts(report_json)

    return {
        "patient_summary": patient,
        "doctor_summary": doctor,
        "alerts": alerts
    }


# Test script
if __name__ == "__main__":
    sample_json = {
        "tests": [
            {"test_name": "hemoglobin", "value": 13.5, "flag": "normal"},
            {"test_name": "platelets", "value": 250, "flag": "normal"},
            {"test_name": "fasting_glucose", "value": 95, "flag": "normal"},
            {"test_name": "ldl", "value": 180, "flag": "high"},
        ]
    }

    result = summarize_report(sample_json)
    print(json.dumps(result, indent=2))
