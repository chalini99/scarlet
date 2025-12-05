import React, { useState } from "react";
import UploadPanel from "./components/UploadPanel";
import SummaryCard from "./components/SummaryCard";
import TestsTable from "./components/TestsTable";
import AlertsCard from "./components/AlertsCard";
import TrendCard from "./components/TrendCard";
import { analyzeFile, analyzeText } from "./api";

export default function App() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [analysis, setAnalysis] = useState(null);
  <UploadPanel onResult={setAnalysis} />

{analysis && (
  <ReportSummary data={analysis} />
)}
  async function handleSubmit({file, text, age, sex}) {
    setLoading(true);
    try {
      let data;
      if (file) {
        data = await analyzeFile(file, {age, sex});
      } else {
        data = await analyzeText(text, {age, sex});
      }
      setResult(data);
    } catch (err) {
      console.error(err);
      alert("Error analyzing report: " + (err?.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen p-6">
      <div className="max-w-6xl mx-auto">
        <header className="flex items-center justify-between mb-6">
          <h1 className="text-3xl font-bold">Medical Lab AI — Dashboard</h1>
          <div className="text-sm text-slate-500">Hospital Dashboard • Prototype</div>
        </header>

        <div className="grid grid-cols-12 gap-6">
          <div className="col-span-5">
            <UploadPanel onSubmit={handleSubmit} />
            <div className="mt-4">
              <TrendCard />
            </div>
          </div>

          <div className="col-span-7 space-y-4">
            {result ? (
              <>
                <SummaryCard patientSummary={result.ai_output?.patient_summary} doctorSummary={result.ai_output?.doctor_summary} />
                <TestsTable tests={result.extracted_tests} />
                <AlertsCard alerts={result.ai_output?.alerts} />
              </>
            ) : (
              <div className="card">
                <h3 className="text-lg font-semibold">No results yet</h3>
                <p className="text-slate-500">Upload a report or paste text to analyze. Results will appear here.</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
