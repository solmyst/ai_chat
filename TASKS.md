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

## Phase 3 — Relationship graph, topic extraction, timeline ✅

- [x] `topics/`: keyword-lexicon topic tagging (13 categories) + monthly frequency timeseries
- [x] `timeline/`: milestone keyword detection (birthday/exam/placement/festival/trip/
      achievement/breakup), deduplicated per day+category
- [x] `relationships/engine.py`: pairwise metrics using NetworkX —
      reply counts + speed (direction-aware), mentions, conversation frequency,
      longest conversation, mutual engagement score, support/conflict score,
      shared topics, candidate inside-joke phrases (repeated trigrams across
      ≥2 distinct days), weighted-degree centrality per participant
- [x] `GET /api/chats/{id}/{relationships,topics,timeline}` endpoints
- [x] 23 new backend tests (6 topics, 7 timeline, 10 relationships) — caught and fixed
      2 real bugs before shipping (see ARCHITECTURE.md "Phase 3 additions")
- [x] Dashboard sections: Relationships (per-pair cards), Topics (ranked bars), Timeline
      (chronological list)
- [x] Frontend build/typecheck/lint all clean

## Phase 4 — AI providers, prompt modes, reports ✅

- [x] `ai/context.py`: assembles the compact structured context (stats + relationships +
      topics + timeline + capped representative samples) — never the raw chat
- [x] `ai/samples.py`: picks up to 60 representative messages (laughter, sentiment
      extremes, milestone-adjacent, one per participant), truncated to 200 chars each
- [x] `ai/prompts/modes.py`: all 12 spec'd report modes (funny, deep analysis, relationship
      analysis, psychology report, roast, therapist, executive summary, detective, story,
      product manager, sociologist, friendship) — same JSON section schema, different persona
- [x] `ai/prompt_builder.py`: combines persona + context into the final prompt
- [x] `ai/providers/gemini.py`: real Gemini free-tier REST integration (generateContent
      endpoint, verified against live docs), clear errors for missing key/rate limit/blocked
- [x] `ai/parse_manual.py`: parses pasted-back Claude responses (strips code fences)
- [x] `POST /api/chats/{id}/reports/generate` (gemini or manual), `POST .../reports/manual`,
      `GET .../reports`, `GET /api/reports/{id}`, `GET /api/reports/modes`
- [x] Reports persisted to SQLite (new `Report` table)
- [x] 27 new backend tests — caught and fixed 1 real bug before shipping (see
      ARCHITECTURE.md "Phase 4 additions")
- [x] Frontend: mode picker, "Generate with Gemini" / "Copy prompt for Claude" flows,
      generic section renderer (`report-view.tsx`), past-reports list
- [x] Frontend build/typecheck/lint all clean

## Phase 5 — Interactive AI chat, charts, polish ✅

- [x] `ai/retrieval.py`: keyword-based message search (not embeddings — see ARCHITECTURE.md),
      falls back to most-recent messages if nothing matches
- [x] `ai/qa_prompt.py` + `ai/qa_service.py`: per-question prompt scoped to the same compact
      stats/relationships/topics context plus a small keyword-retrieved message set and
      recent conversation history — never a full reprocessing of the chat
- [x] `POST /api/chats/{id}/ask` (gemini or manual), `POST .../ask/manual`, `GET .../ask/history`
- [x] Q&A history persisted to SQLite (new `QAExchange` table)
- [x] 12 new backend tests — caught and fixed 1 real gap before shipping (see
      ARCHITECTURE.md "Phase 5 additions")
- [x] Recharts: messages-per-participant bar chart, activity-by-hour line chart, topics-over-time
      line chart — built from data the dashboard already loads, no new backend calls
- [x] Ask AI page (`/chats/[id]/ask`) — conversational UI, same Gemini/manual-bridge choice as Reports
- [x] Dark mode: flash-avoidance inline script + toggle, respects OS preference by default
- [x] Frontend build/typecheck/lint all clean

## Phase 6 — "Wrapped": Spotify-Wrapped-style AI chat report ✅

- [x] `wrapped/signals.py`: per-participant raw signals (laughter/sarcasm/profanity ratios,
      night fraction, chaos index, top emoji) — 7 tests
- [x] `wrapped/archetypes.py`: rank-normalized classifier into 8 fixed archetypes + wildcard
      fallback, each with a factual `basis` string — 6 tests
- [x] `wrapped/awards.py`: 12 deterministic awards (max/min over existing metrics) — 7 tests
- [x] `wrapped/eras.py`: monthly activity eras, peak/silence/longest-conversation snapshot,
      topic rising/fading/returning labels — 6 tests
- [x] `wrapped/patterns.py`: silence-breaker + weekday-vs-weekend patterns — 5 tests
- [x] `wrapped/engine.py`: `build_wrapped_context()` combining everything above with the
      existing Phase 2/3 analytics/relationships/topics/timeline — 6 tests
- [x] `ai/prompts/voice_guide.py`: full Wrapped voice guide + shorter Ask Anything variant
- [x] `ai/prompts/modes.py`: generalized `ReportMode` schema (`section_keys` /
      `section_guidance` / `voice_guide`, all optional, default to the original 12-key
      schema); registered `"wrapped"` as a 13th mode alongside the existing 12
- [x] `ai/prompt_builder.py` / `ai/report_service.py` / `api/reports.py`: route `"wrapped"`
      through `build_wrapped_context()` and its own section schema, transparently to callers
- [x] `ai/qa_prompt.py`: Ask Anything now uses the same voice guide (shorter variant)
- [x] 6 new prompt-schema tests, mode-count assertion updated 12 → 13
- [x] **133 backend tests passing total** (43 of which are new Phase 6 tests — see
      individual module counts above; run `pytest -q` in `backend/` to reproduce)
- [x] Frontend: 16 section components under `components/wrapped/` (cover, executive summary,
      group snapshot, conversation story, cast of characters flip-cards, relationship map
      with hand-rolled circular SVG graph, conversation DNA, hidden patterns, timeline, topic
      evolution, funniest moments, awards with tap-to-reveal reasons, interesting statistics,
      AI insights, predictions, final letter) + shared helpers (`reveal.tsx`, `count-up.tsx`,
      `utils.ts`)
- [x] `wrapped-report.tsx` assembles all 16 sections in spec order
- [x] `/chats/[id]/wrapped` route — same Gemini/manual-bridge generation flow as Reports
- [x] Flagship CTA card added to `/chats/[id]` dashboard promoting Wrapped (added alongside
      Reports/Ask AI, not replacing them, per explicit decision)
- [x] Frontend build/typecheck/lint all clean

**All 6 phases complete.** See ARCHITECTURE.md "Phase 6 additions" for the full design
rationale and the one honestly-unverified piece (actual LLM prose tone/quality — untestable
without a live Gemini key or a real manual-bridge round trip).
