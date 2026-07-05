# SQL Agents Demo

A minimal 3-agent system: an **orchestrator** coordinates an **analytics agent**
(writes SQL from a natural-language question) and an **executor agent**
(safely runs the SQL against a sample SQLite database).

```
question ──▶ orchestrator ──▶ analytics_agent ──▶ SQL draft
                  │                                   │
                  └──▶ executor_agent ◀───────────────┘
                            │
                    rows / error ──▶ (on error, feedback loops back
                                       to analytics_agent, up to 3 tries)
```

## Files

- `setup_db.py` — creates `shop.db` (customers, products, orders, order_items)
- `analytics_agent.py` — LLM call that turns a question into a SELECT query
- `executor_agent.py` — validates (SELECT-only) and runs the query against `shop.db`
- `orchestrator.py` — wires the two agents together with a retry-on-error loop
- `llm.py` — shared Anthropic client helper
- `server.py` — FastAPI wrapper exposing the orchestrator as `POST /chat`
- `frontend/` — React + TypeScript chat UI that calls `server.py` (see `frontend/README.md`)

## Setup

This project's `.venv` was created with `uv` and has no `pip` inside it —
install with `uv pip install --python .venv/bin/python ...`, and always
invoke the venv's own `python`/`uvicorn` explicitly. Relying on `source
.venv/bin/activate` isn't enough if your shell profile auto-activates a
*different* venv on startup (e.g. `job_applier/.venv`) — check `which
python` if something imports from the wrong place.

```bash
uv pip install --python .venv/bin/python -r requirements.txt
export ANTHROPIC_API_KEY=...   # or reuse the one in ../.env
.venv/bin/python setup_db.py
```

## Run

```bash
.venv/bin/python orchestrator.py "What are the top 5 customers by total spend?"
.venv/bin/python orchestrator.py "How many orders were cancelled in each city?"
```

## Run the chat UI

`server.py` defaults to the local Ollama backend (`LLM_BACKEND=ollama`), so
it runs without an `ANTHROPIC_API_KEY` — just make sure `ollama serve` is
running and `qwen2.5-coder:3b` is pulled (see below). Set
`LLM_BACKEND=anthropic` to use Claude instead.

```bash
# terminal 1: backend (uses Ollama by default)
.venv/bin/python -m uvicorn server:app --reload --port 8000

# terminal 2: frontend
cd frontend
npm install
npm run dev
```

Then open the URL printed by Vite (default `http://localhost:5173`).

## Notes

- The executor agent only allows a single `SELECT` statement (no DDL/DML,
  no stacked statements) and opens the database read-only.
- Models used: `claude-haiku-4-5` for both agents (cheap, fast, sufficient
  for SQL generation over a small schema).

## Using an open-source local model instead

`llm.py` supports Ollama as a drop-in backend — no code changes needed in
`analytics_agent.py`, `executor_agent.py`, or `orchestrator.py`.

```bash
brew install ollama
ollama serve                       # in a separate terminal
ollama pull qwen2.5-coder:3b       # small, coding-tuned, good for SQL

export LLM_BACKEND=ollama
export OLLAMA_MODEL=qwen2.5-coder:3b   # optional, this is the default
python orchestrator.py "How many orders were cancelled in each city?"
```

Other light options worth trying: `llama3.2:3b` (general-purpose, very
fast) or `sqlcoder:7b` (SQL-specialized, more accurate but slower).
