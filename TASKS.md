# Tasks

Living checklist. One phase at a time; each phase ends runnable.

## Phase 1 — Setup, upload, WhatsApp parser ✅

- [x] Scaffold `frontend/` (Next.js + TS + Tailwind v4) and `backend/` (FastAPI)
- [x] `backend/app/models/message.py` — platform-agnostic `ParsedMessage`/`ParsedChat`
- [x] `backend/app/parsers/base.py` — `ChatParser` interface
- [x] `backend/app/parsers/whatsapp.py` — Android + iOS export formats, multi-line
      messages, media/deleted/system detection, @mentions
- [x] `backend/app/parsers/registry.py` — parser lookup, ready for more platforms
- [x] SQLite models (`Chat`, `Message`) + session setup
- [x] `POST /api/upload`, `GET /api/chats`, `GET /api/chats/{id}/messages`
- [x] Unit tests for the WhatsApp parser (9 cases: both export formats,
      multi-line merge, media, deleted, system messages, mentions)
- [x] End-to-end smoke test: upload → parse → persist → fetch, via FastAPI TestClient
- [x] Upload UI (`app/page.tsx`, `components/upload-panel.tsx`) — drag/drop or file picker,
      shows parsed message count, participants, warnings
- [x] `frontend/lib/api.ts` — typed backend client
- [x] Frontend build/typecheck/lint all clean

**Not done yet, by design:** cleaning/normalization, statistics, sentiment/sarcasm
detection — that's Phase 2. Parser only classifies (text/media/deleted/system),
it doesn't filter or clean.

## Phase 2 — Cleaning pipeline, analytics engine, participant profiles ✅

- [x] `cleaning/normalize.py`: unicode NFC normalization, whitespace collapse, URL/emoji extraction
- [x] `cleaning/detectors.py`: question/greeting/laughter/sarcasm heuristics + VADER sentiment
      (sarcasm is explicitly low-confidence — flagged in code and in ARCHITECTURE.md)
- [x] `analytics/engine.py`: per-participant stats — message counts by type, avg length,
      avg reply time (session-gap aware), messages/day, hourly + weekday distribution,
      emoji/GIF/voice-note/image/link counts, questions asked/answered, conversation starts,
      profanity rate, sentiment score, typing-style tags, longest streak, longest silence
- [x] Chat-wide overview stats alongside per-participant stats
- [x] `GET /api/chats/{id}/analytics` endpoint
- [x] 20 new backend unit tests (11 cleaning, 8 analytics engine, 1 fix found via smoke test:
      `is_question` missed "?" followed by trailing emoji — fixed)
- [x] Participant profile cards (`/chats/[id]`) + chat list page (`/chats`)
- [x] Frontend build/typecheck/lint all clean

**Known heuristic tradeoffs (documented in code):** sarcasm detection is low-confidence
by nature (needs tone/context text can't give); profanity list is short/mild by design —
this is for a vibe-check stat, not moderation; "questions answered" uses a 30-minute
different-sender heuristic, not true reply threading (WhatsApp `.txt` exports don't have one).

## Phase 3 — Relationship graph, topic extraction, timeline

- [ ] `relationships/`: pairwise metrics (reply frequency, mentions, support/conflict
      score, mutual engagement) → NetworkX weighted graph
- [ ] `topics/`: recurring topic detection + frequency over time
- [ ] `timeline/`: milestone detection (birthdays, trips, exams, etc.)
- [ ] Graph/topic/timeline UI views

## Phase 4 — AI providers, prompt modes, reports

- [ ] `ai/` provider interface (`generate(prompt) -> json`)
- [ ] Gemini free-tier provider (automated)
- [ ] Manual Claude-bridge flow (build prompt → copy → paste response back)
- [ ] Prompt templates per report mode (Funny, Deep Analysis, Roast, Therapist, etc.)
- [ ] Structured JSON → report renderer (cards, badges, charts)

## Phase 5 — Interactive AI chat, charts, polish

- [ ] Retrieval-based Q&A over processed data (not full reprocessing per question)
- [ ] Recharts visualizations across dashboard
- [ ] Dark mode, general UI polish
