# AI Chat Analyzer — Architecture

Personal, local-first conversation intelligence tool. Single user, no auth, no
payments, no cloud service — everything runs on your machine. This document
is living: update it whenever a structural decision changes.

## Stack

| Layer | Choice | Why |
|---|---|---|
| Frontend | Next.js (App Router) + React + TypeScript + Tailwind v4 + hand-built shadcn/ui-style components | Fast local dev, component conventions match shadcn even though the CLI registry wasn't reachable during scaffolding |
| Backend | Python + FastAPI | Strong text-processing/NLP ecosystem, clean separation from UI, auto OpenAPI schema |
| DB | SQLite (`backend/data/app.db`) | Zero-ops, file-based, fits single-user local tool |
| Graph | NetworkX | Relationship graph (Phase 3): centrality, community detection |
| AI | Pluggable provider interface in `backend/app/ai/` — no provider hardcoded | User has no Anthropic API key; default providers are **Gemini free tier** (automated) and a **manual Claude bridge** (copy prompt → paste into claude.ai → paste JSON back), both $0. Anthropic API can be added later as a third provider with no pipeline changes. |
| Charts | Recharts (Phase 5) | |
| Storage | Local filesystem: `backend/data/uploads/` (raw exports), `backend/data/reports/` (generated reports) | |

## Why FastAPI + Next.js instead of one TypeScript app

Two processes locally (`uvicorn` :8000, `next dev` :3000) instead of one. Traded
for: Python's regex/heuristic text-processing ecosystem and NetworkX being
meaningfully stronger than JS graph libraries for the relationship-graph work
in Phase 3. Cross-boundary typing is kept strong by hand-maintained TypeScript
types in `frontend/lib/api.ts` mirroring the backend's Pydantic schemas
(can be automated later with `openapi-typescript` if the boundary grows).

## Folder structure

```
ai-chat-analyzer/
├── ARCHITECTURE.md          # this file — living
├── TASKS.md                 # phase checklist — living
├── README.md                # run instructions
├── frontend/                # Next.js app
│   ├── app/                 # pages (App Router)
│   ├── components/ui/       # hand-built shadcn-style primitives
│   └── lib/api.ts           # single source of truth for backend calls + types
└── backend/
    ├── app/
    │   ├── main.py           # FastAPI app, CORS, lifespan/init_db
    │   ├── parsers/          # base.py (interface) + one file per platform
    │   ├── cleaning/         # Phase 2
    │   ├── analytics/        # Phase 2
    │   ├── relationships/    # Phase 3
    │   ├── topics/           # Phase 3
    │   ├── timeline/         # Phase 3
    │   ├── personality/      # Phase 3/4
    │   ├── ai/               # Phase 4 — provider interface + prompts/
    │   ├── db/               # SQLAlchemy models + session
    │   ├── models/           # Pydantic schemas (ParsedMessage, ParsedChat, ...)
    │   └── api/               # FastAPI routers
    ├── data/                 # uploads/, reports/, app.db (gitignored except .gitkeep)
    └── tests/
```

## Extensibility seams (deliberate)

- **New chat platform** (iMessage, Telegram, Discord, Slack): implement
  `ChatParser` in `backend/app/parsers/<platform>.py`, register it in
  `parsers/registry.py`. Nothing downstream changes — analytics, relationship
  graph, AI pipeline all consume the platform-agnostic `ParsedChat`/`ParsedMessage`
  models in `app/models/message.py`.
- **New AI provider**: implement the provider interface in `backend/app/ai/`
  (Phase 4), register it. Report generation code never imports a specific
  vendor SDK directly.
- **New report mode** (Funny, Roast, Therapist, ...): one prompt template file
  under `backend/app/ai/prompts/`, no code changes elsewhere.

## Pipeline (per CHAT-ANALYZER spec)

```
Upload (.txt) → Parser → [SQLite] → Cleaning → Analytics Engine →
Relationship Engine → Topic Extraction → Timeline Builder →
Prompt Builder → AI Provider → Structured JSON → Report Renderer
```

Raw chat text is never sent directly to an LLM — only the structured,
pre-computed summary (stats + samples + graph + topics), per the spec's
token-efficiency requirement.

## Phase 2 additions

- `backend/app/cleaning/`: `normalize.py` (unicode/whitespace/URL/emoji extraction, never
  mutates stored text) and `detectors.py` (question/greeting/laughter/sarcasm heuristics +
  VADER sentiment — all offline, zero API cost, rule-based not ML).
- `backend/app/analytics/`: `types.py` (DB-agnostic `AnalyzableMessage`, keeps the engine
  unit-testable without a live DB) and `engine.py` (`compute_chat_analytics`) — per-participant
  stats plus a chat-wide overview. Computed on demand per request, not cached; revisit if
  chats get large enough for that to matter.
- Session-gap heuristic (`SESSION_GAP_HOURS = 6` in `engine.py`): a >6h gap between messages
  ends one "conversation" and starts another. This drives both `conversation_starts` and
  which gaps count toward `avg_reply_time_minutes` (overnight gaps aren't "slow replies").
- "Questions answered" is a heuristic: the next message from a *different* sender within
  30 minutes of a question counts as answering it. Not true reply-threading — WhatsApp's
  `.txt` export doesn't have one.
- Sarcasm detection is explicitly low-confidence (flagged in `detectors.py` and surfaced to
  the user as a caveated tag, e.g. "possibly sarcastic (low-confidence heuristic)"), because
  text-only heuristics can't reliably capture tone.

## Known limitations (Phase 1)

- WhatsApp reply detection: WhatsApp's `.txt` export has no native reply
  marker, so `reply_to_id` is currently always `None`. Left as a hook on
  `ParsedMessage` for a future heuristic (quoted-text matching) if needed.
- Date parsing tries multiple locale formats (DD/MM vs MM/DD) but can't
  disambiguate genuinely ambiguous dates (e.g. `01/02/23`) without knowing the
  exporting phone's region. Not currently surfaced as a warning — worth adding
  if it causes visible issues with real exports.
