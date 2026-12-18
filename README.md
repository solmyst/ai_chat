# AI Chat Analyzer

Personal, local-first AI conversation intelligence. No accounts, no payments,
no cloud — everything runs on your machine. See `ARCHITECTURE.md` for design
and `TASKS.md` for build progress.

Upload a WhatsApp export and get message analytics, a relationship graph, topics
and a timeline, sentiment, 12 AI report modes, Ask AI, and a Spotify-Wrapped
style story computed from your real numbers.

**Stack:** FastAPI, SQLAlchemy + SQLite, networkx, VADER, Gemini (free tier, or a
copy-paste prompt for any chat model) · Next.js + Recharts.

## Run it (two terminals)

**Backend**
```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend**
```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000, upload a WhatsApp `.txt` export (Chat → ⋮ → Export
chat → Without media), and you'll see it parsed.

## Run backend tests
```bash
cd backend && source .venv/bin/activate && python -m pytest tests/ -v
```

## Your Chat, Wrapped

A cinematic, Spotify-Wrapped-style story of a chat -- cover, cast of characters, relationship
map, awards, funniest moments, predictions, and a closing letter -- built from real backend
analytics (not invented by the LLM) and narrated in a conversational, funny, occasionally
Hinglish voice. Find it at `/chats/{id}/wrapped`, promoted from the chat dashboard. Sits
alongside the 12 other report modes below, not a replacement for them.

## AI reports (optional, $0)

Reports work two ways -- pick whichever you want per report:

- **Manual (uses your existing Claude subscription):** click "Copy prompt for Claude" in
  the Reports tab, paste it into claude.ai, paste the response back. No setup needed.
- **Gemini free tier (automated):** get a free key at https://aistudio.google.com/apikey
  (no card, just don't enable billing on that project), then:
  ```bash
  cp backend/.env.example backend/.env
  # edit backend/.env and set GEMINI_API_KEY
  ```
  Restart the backend after adding the key.

## Status

All 6 phases complete: upload/parser, analytics, relationships/topics/timeline, AI reports
(12 modes + the "Wrapped" flagship), interactive Ask AI, charts, and dark mode. See
`TASKS.md` for the full checklist and `ARCHITECTURE.md` for known limitations and heuristic
tradeoffs -- there are several, documented deliberately rather than hidden.
