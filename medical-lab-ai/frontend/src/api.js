import axios from "axios";

const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000";

export async function analyzeFile(file, meta={}) {
  const form = new FormData();
  form.append("file", file);
  if (meta.age) form.append("age", meta.age);
  if (meta.sex) form.append("sex", meta.sex);
  if (meta.fast) form.append("fast", meta.fast);

  const resp = await axios.post(`${API_BASE}/analyze`, form, {
    headers: { "Content-Type": "multipart/form-data" },
    timeout: 120000
  });
  return resp.data;
}

export async function analyzeText(text, meta={}) {
  const form = new URLSearchParams();
  form.append("text", text);
  if (meta.age) form.append("age", meta.age);
  if (meta.sex) form.append("sex", meta.sex);
  const resp = await axios.post(`${API_BASE}/analyze`, form.toString(), {
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    timeout: 120000
  });
  return resp.data;
}
