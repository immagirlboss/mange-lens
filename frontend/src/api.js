const API = "http://localhost:5001/api";

export async function checkHealth() {
  const res = await fetch(`${API}/health`);
  return res.json();
}

export async function runOCR(imageBase64) {
  const res = await fetch(`${API}/ocr`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ image: imageBase64 }),
  });
  return res.json();
}

export async function runContext(text, character = "", scene = "") {
  const res = await fetch(`${API}/context`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, character, scene }),
  });
  return res.json();
}

export async function runTranslation(text, context, character = "", scene = "") {
  const res = await fetch(`${API}/translate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, context, character, scene }),
  });
  return res.json();
}
