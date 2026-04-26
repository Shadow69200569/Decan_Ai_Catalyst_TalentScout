/**
 * API client for the AI Talent Scout backend.
 */

const API_BASE = "http://127.0.0.1:8000/api";

export async function runFullPipeline(rawText) {
  const res = await fetch(`${API_BASE}/full-pipeline`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ raw_text: rawText }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Pipeline request failed");
  }
  return res.json();
}

export async function runDemo() {
  const res = await fetch(`${API_BASE}/demo`);
  if (!res.ok) throw new Error("Demo request failed");
  return res.json();
}

export async function healthCheck() {
  const res = await fetch(`${API_BASE}/health`);
  return res.json();
}
