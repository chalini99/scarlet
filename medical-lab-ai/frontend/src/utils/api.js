export async function analyzeReport({ file, text, age, gender }) {
  const formData = new FormData();

  if (file) formData.append("file", file);
  if (text) formData.append("text", text);
  if (age) formData.append("age", age);
  if (gender) formData.append("gender", gender);

  const res = await fetch("http://127.0.0.1:8000/analyze", {
    method: "POST",
    body: formData,
  });

  if (!res.ok) {
    throw new Error("Failed to analyze report");
  }

  return await res.json();
}
