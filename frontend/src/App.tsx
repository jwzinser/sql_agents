import { useEffect, useRef, useState } from "react";
import { askOrchestrator } from "./api";
import { parseTable } from "./parseTable";
import "./App.css";

type Role = "user" | "assistant" | "error";

interface Message {
  id: number;
  role: Role;
  content: string;
}

let nextId = 0;

function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const question = input.trim();
    if (!question || loading) return;

    setMessages((prev) => [...prev, { id: nextId++, role: "user", content: question }]);
    setInput("");
    setLoading(true);

    try {
      const answer = await askOrchestrator(question);
      setMessages((prev) => [...prev, { id: nextId++, role: "assistant", content: answer }]);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unknown error";
      setMessages((prev) => [...prev, { id: nextId++, role: "error", content: message }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="chat-app">
      <header className="chat-header">
        <h1>Agent Orchestrator Chat</h1>
        <p>Ask a question — the orchestrator routes it through the analytics and executor agents.</p>
      </header>

      <div className="chat-log">
        {messages.length === 0 && (
          <div className="chat-empty">
            Try: "What are the top 5 customers by total spend?"
          </div>
        )}
        {messages.map((m) => {
          const table = m.role === "assistant" ? parseTable(m.content) : null;
          return (
            <div key={m.id} className={`chat-bubble chat-bubble--${m.role}`}>
              {table ? (
                <table className="chat-table">
                  <thead>
                    <tr>
                      {table.columns.map((col, i) => (
                        <th key={i}>{col}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {table.rows.map((row, i) => (
                      <tr key={i}>
                        {row.map((cell, j) => (
                          <td key={j}>{cell}</td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <pre>{m.content}</pre>
              )}
            </div>
          );
        })}
        {loading && (
          <div className="chat-bubble chat-bubble--assistant chat-bubble--pending">
            Thinking…
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <form className="chat-input" onSubmit={handleSubmit}>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask the orchestrator a question…"
          disabled={loading}
          autoFocus
        />
        <button type="submit" disabled={loading || !input.trim()}>
          Send
        </button>
      </form>
    </div>
  );
}

export default App;
