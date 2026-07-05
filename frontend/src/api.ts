const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";

export async function askOrchestrator(question: string): Promise<string> {
  const res = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });

  if (!res.ok) {
    throw new Error(`Request failed (${res.status}): ${await res.text()}`);
  }

  const data: { answer: string } = await res.json();
  return data.answer;
}
