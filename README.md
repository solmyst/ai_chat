# AI Chat Analyzer

Personal, local-first AI conversation intelligence. No accounts, no payments,
no cloud — everything runs on your machine. See `ARCHITECTURE.md` for design
and `TASKS.md` for build progress.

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

## Status

Phase 1 complete (upload + WhatsApp parser). See `TASKS.md` for what's next.
