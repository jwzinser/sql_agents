# Agent Orchestrator Chat (frontend)

A minimal React + TypeScript chat UI that sends questions to the
`sql_agents` orchestrator (`../server.py`) over HTTP and renders the
conversation as a chat log.

```
you type a question ──▶ POST /chat ──▶ orchestrator() ──▶ answer ──▶ chat bubble
```

## Run the backend

From `sql_agents/` (one level up):

```bash
source .venv/bin/activate   # or: python -m venv .venv && pip install -r requirements.txt
uvicorn server:app --reload --port 8000
```

## Run the frontend

```bash
npm install
npm run dev
```

Open the printed URL (default `http://localhost:5173`). The app calls the
backend at `http://localhost:8000` by default — override with a
`VITE_API_BASE` env var (see `.env.example`).

## Notes

- `src/api.ts` — thin fetch wrapper around `POST /chat`.
- `src/App.tsx` — chat state (messages, input, loading) and rendering.
- CORS on the backend (`../server.py`) is restricted to
  `http://localhost:5173`; update `allow_origins` there if you serve the
  frontend from elsewhere.
