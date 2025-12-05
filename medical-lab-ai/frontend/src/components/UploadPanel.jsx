import React, { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";
import { analyzeReport } from "../utils/api";

async function handleAnalyze() {
  try {
    setLoading(true);

    const result = await analyzeReport({
      file: selectedFile,
      text: inputText,
      age,
      gender,
    });

    onResult(result);
  } catch (err) {
    console.error(err);
    alert("Analysis failed!");
  } finally {
    setLoading(false);
  }
}

export default function UploadPanel({ onSubmit }) {
  const [age, setAge] = useState("");
  const [sex, setSex] = useState("male");
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(false);

  const onDrop = useCallback(
    (acceptedFiles) => {
      if (acceptedFiles.length > 0) {
        const file = acceptedFiles[0];
        setLoading(true);
        onSubmit({ file, age: age ? Number(age) : undefined, sex })
          .finally(() => setLoading(false));
      }
    },
    [age, sex, onSubmit]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    multiple: false,
    accept: { "application/pdf": [".pdf"], "image/*": [] }
  });

  return (
    <div className="card">
      <h2 className="text-xl font-semibold mb-3">Upload Lab Report</h2>

      <div {...getRootProps()} className="border-2 border-dashed border-slate-200 rounded p-6 mb-4 text-center cursor-pointer">
        <input {...getInputProps()} />
        {isDragActive ? <p>Drop the file here ...</p> : <p>Drag & drop a PDF / image here, or click to browse</p>}
      </div>

      <div className="flex gap-3 mb-4">
        <input placeholder="Age" value={age} onChange={e => setAge(e.target.value)} className="p-2 rounded border w-24"/>
        <select value={sex} onChange={e => setSex(e.target.value)} className="p-2 rounded border">
          <option value="male">Male</option>
          <option value="female">Female</option>
        </select>
        <button className="btn-primary" disabled={loading} onClick={() => {
          // trigger text analyze only if text provided
          if (text.trim().length === 0) return alert("Paste text in the box to submit text input");
          setLoading(true);
          onSubmit({ text, age: age ? Number(age) : undefined, sex })
            .finally(() => setLoading(false));
        }}>
          {loading ? "Processing..." : "Analyze Text"}
        </button>
      </div>

      <textarea value={text} onChange={e => setText(e.target.value)} rows={6} className="w-full p-2 border rounded" placeholder="Or paste raw report text here to analyze"></textarea>
    </div>
  );
}
