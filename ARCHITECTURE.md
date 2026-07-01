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

## Phase 3 additions

- `backend/app/topics/`: keyword-lexicon tagging (`lexicon.py` + `engine.py`), same
  zero-cost/offline philosophy as cleaning detectors — this runs *before* the AI step
  in Phase 4, per the pipeline diagram, so it has to be cheap and local.
- `backend/app/timeline/`: same pattern for milestone detection, with same-day+same-category
  deduplication so a birthday thread doesn't produce twenty separate events.
- `backend/app/relationships/engine.py`: pairwise metrics + a NetworkX `Graph` used for
  weighted-degree centrality (not just storage — `nx.Graph.degree(weight="weight")` is
  the one non-trivial use of the library so far; community detection is a natural Phase 5+
  extension once there's a UI that can show it).
- `backend/app/analytics/sessions.py`: extracted the "conversation session" splitter
  (gap > 6h = new session) so the relationship engine could reuse the same concept as
  Phase 2's `conversation_starts`/`avg_reply_time` without touching already-tested code.

**Two real bugs found via testing, both fixed before shipping:**

1. A "shared session" was originally defined as "both participants sent *any* message in
   the same session," which meant in a group chat, someone who never talked to a given
   person could still show up as having a relationship with them (they just happened to
   both be online). Fixed: a session only counts as shared between A and B if they had at
   least one direct sender-switch between exactly those two.
2. Even after that fix, group chats have a residual limitation worth knowing about: reply
   detection is adjacency-based (whoever's message comes immediately after yours, in the
   raw sequence), not true reply-threading — WhatsApp's `.txt` export doesn't have reply
   metadata. In a 3+ person chat, if C's message happens to follow B's turn even though C
   was actually replying to A, that shows up as one B→C "reply." This inflates
   `conversation_frequency` slightly for incidental adjacency. `mutual_engagement_score`
   (which requires *reciprocal* replies, not just one adjacency hit) is the more reliable
   signal for "do these two actually talk to each other" in group chats — see
   `test_charlie_bob_adjacency_artifact_but_zero_mutual_engagement` in
   `test_relationships_engine.py` for a concrete example. Not fixed further: there's no
   heuristic that reliably solves this without real reply metadata, and this is a known,
   accepted tradeoff of the input format.

**Other known heuristic tradeoffs:**

- Inside-joke detection uses overlapping word-trigrams, so a single repeated 4+ word phrase
  can surface as two or three highly similar candidate entries (e.g. "the great X" and
  "great X incident"). Framed in the UI as "candidates worth a manual look," not a clean
  final list — deduping overlapping n-grams is a reasonable future polish item, not done yet.
- Support/conflict scores and topic/milestone keywords are short, curated, English-centric
  lexicons. They'll under-detect anything outside that list (other languages, slang not
  included) — extend the lexicon files directly if you notice systematic misses.

## Phase 4 additions

- `backend/app/ai/`: context builder, message sampler, prompt builder, provider interface,
  Gemini implementation, manual-response parser — all pieces of the
  "Statistics -> Relationships -> Topics -> Summary -> Samples -> Prompt -> AI -> JSON"
  pipeline from the top-level spec.
- **One JSON schema, twelve personas.** Every report mode returns the same 12 top-level
  section keys (`overview`, `conversation_summary`, `participant_profiles`, `awards`,
  `funniest_moments`, `relationship_map`, `interesting_statistics`, `hidden_patterns`,
  `topic_analysis`, `timeline`, `predictions`, `conclusion`); only the persona/tone
  instruction changes per mode (`ai/prompts/modes.py`). Keeps the frontend renderer
  (`report-view.tsx`) generic instead of needing 12 different layouts.
- **Gemini integration specifics** (verified against Google's live docs at build time,
  not against a real key — see below): legacy `generateContent` REST endpoint (not the
  newer Interactions API), `x-goog-api-key` header auth, `generationConfig.responseMimeType:
  "application/json"` for guaranteed-valid JSON without a strict schema (kept loose
  deliberately, matching the loose `sections: dict` report shape). Default model is
  `gemini-2.5-flash`; `gemini-3.5-flash` is newer/current per Google's docs but its
  free-tier availability wasn't independently confirmed, so 2.5-flash (confirmed free)
  is the safer default. Override with `GEMINI_MODEL` in `backend/.env` if you've checked
  https://aistudio.google.com/rate-limit and confirmed a newer model is free on your account.
- **Not tested against a live Gemini key** — this project has none. The provider is unit
  tested against a mocked HTTP transport (`httpx.MockTransport`), covering success, 401,
  429, blocked/no-candidates, and invalid-JSON-despite-responseMimeType cases. Test it for
  real the first time you add a key; if Google has changed the API shape since, the error
  messages in `ai/providers/gemini.py` are written to be specific enough to debug from.
- **Manual bridge**: `POST .../reports/generate` with `provider: "manual"` returns the built
  prompt instead of calling anything — $0, uses your existing Claude subscription by hand.
  `POST .../reports/manual` accepts the pasted-back response; Claude often wraps JSON in a
  ` ```json ` fence even when told not to, so `parse_manual.py` strips that before parsing.

**One real bug found via testing, fixed before shipping:** `GeminiProvider`'s default
`httpx.Client()` inherits system/VPN proxy environment variables. In this build's sandbox, a
`socks5h://` proxy var (a scheme older httpx releases don't recognize) crashed client
*construction* entirely — before any request, before the "no API key" check even ran. Fixed
by setting `trust_env=False` on the default client: this is a personal tool talking directly
to Google's public API, so there's no legitimate reason to inherit a proxy, and doing so
turned an unrelated environment quirk into a hard crash instead of a clean error. Regression
test: `test_default_client_ignores_broken_system_proxy_env`.

## Phase 5 additions

- `backend/app/ai/retrieval.py`: keyword-based (not embedding-based) message search.
  Deliberate choice: personal WhatsApp-scale chats don't need vector search, and adding one
  would mean either a paid embeddings API (contradicts the whole point of this project) or a
  local sentence-transformers model (heavy dependency, slow cold start, questionable payoff
  at this scale). Falls back to the most recent N messages if no keywords match, so the model
  always has *something* concrete to ground an answer in rather than an empty context.
- Ask Anything reuses `ai/context.py` from Phase 4 (same stats/relationships/topics context
  every report gets) plus a per-question retrieval slice plus recent conversation history —
  this is what "retrieval over the processed data, not reprocessing the whole conversation"
  means in practice here.
- Same Gemini-or-manual-bridge choice as Reports, but manual is a much worse fit for a live
  Q&A UI (copy/paste per message). It's still offered for consistency and to keep the $0
  option available, but Gemini is clearly the intended primary path for this feature.
- Charts: added entirely in the frontend using data the dashboard page already fetches
  (`ChatAnalytics`, `TopicsResult`) — no new backend endpoints needed. Recharts, matching
  the original tech-stack request.
- Dark mode: a small inline script in `app/layout.tsx` sets the `dark` class before hydration
  (checks `localStorage`, falls back to OS preference) to avoid a flash of the wrong theme —
  the standard pattern for manual (non-`next-themes`) dark mode in Next.js. `<html>` has
  `suppressHydrationWarning` because the script intentionally mutates the DOM before React
  hydrates; this is the documented tradeoff of that pattern, not an oversight.

**One real gap found via testing, fixed before shipping:** the keyword extractor for
retrieval didn't have "about" in its stopword list, so `"find every joke about Goa"` would
treat "about" as a search keyword, diluting relevance ranking for genuinely distinctive words
like "goa" and "joke". Added "about" and a handful of other filler words
(`can`, `could`, `please`, `tell`, `know`, `there`, `any`, `some`) to the stopword list.

## Phase 6 additions — "Wrapped" (Spotify-Wrapped-style report)

Added as a 13th report mode, alongside the original 12 (Funny, Roast, Therapist, Deep
Analysis, etc.), not a replacement — existing modes are unchanged.

**Backend decides the facts, the LLM only writes the story.** This was the explicit,
non-negotiable requirement for this phase, so every "fun fact" a Wrapped report can contain
is computed deterministically in Python before the prompt is built, and the prompt tells the
model to reuse these values verbatim rather than invent or re-derive them:

- `app/wrapped/signals.py` — per-participant raw signals (laughter ratio, sarcasm ratio,
  profanity rate, night-owl fraction, a composite "chaos index", top emoji) computed straight
  from cleaned messages, independent of the Phase 2/3 analytics/relationship engines.
- `app/wrapped/archetypes.py` — classifies each participant into one of 8 fixed archetypes
  (The Comedian, The Therapist, The Ghost, The Night Owl, The Chaos Machine, The Planner,
  The Listener, The Main Character) plus a "Wildcard" fallback. Signals are rank-normalized
  (0–1 percentile within the group, not absolute thresholds) so this generalizes across chat
  sizes, then greedily assigned highest-score-first so archetypes don't collide. Each
  assignment carries a `basis` string — the concrete number/behavior that earned it — so the
  LLM has something factual to narrate rather than a bare label.
- `app/wrapped/awards.py` — 12 deterministic awards (Main Character, Fastest Replier, Emoji
  Champion, Professional Ghost, Conversation Starter, The Therapist, Drama Diffuser, Most
  Wholesome, Chaos Creator, Night Owl Award, Plot Twist Generator, Question Master), each a
  simple max/min over an existing analytics/relationship/signal metric.
- `app/wrapped/eras.py` — buckets messages by month into quiet/warming-up/active/peak eras
  relative to the group's own peak month; computes a "snapshot" (peak month, longest silence,
  longest single conversation) and labels each topic as rising/fading/returning by comparing
  first-half vs second-half frequency.
- `app/wrapped/patterns.py` — "who breaks the silence" and weekday-vs-weekend activity ratio,
  feeding the Hidden Patterns section.
- `app/wrapped/engine.py` — `build_wrapped_context()` combines all of the above plus the
  existing Phase 2/3 analytics, relationships, topics, and timeline into one context dict.

**Generalized prompt schema, not a special case.** `ReportMode` (in `ai/prompts/modes.py`)
now optionally carries `section_keys` / `section_guidance` / `voice_guide`, defaulting to the
original Phase 4 12-key schema when unset. This let "wrapped" define its own 16-section
schema (cover, executive_summary, group_snapshot, conversation_story, cast_of_characters,
relationship_map, conversation_dna, hidden_patterns, timeline, topic_evolution,
funniest_moments, awards, interesting_statistics, ai_insights, predictions, final_letter)
without touching the other 12 modes' prompts or breaking `prompt_builder.py`'s existing
callers. `report_service.build_context_for_mode()` routes to `build_wrapped_context()` only
for `mode_id == "wrapped"`; every other mode is untouched.

**Voice guide is its own module** (`ai/prompts/voice_guide.py`) because the style spec was
large and specific enough (Hinglish usage rules, humor-from-observation-not-jokes rule, a
list of forbidden robotic phrases like "Based on the provided data...") that inlining it in
the prompt builder would have made that file unreadable. `QA_VOICE_GUIDE` is a shorter
version reused by Ask Anything (`ai/qa_prompt.py`) so that feature's tone matches Wrapped's
without duplicating the full guide.

**Frontend:** `frontend/components/wrapped/` holds one component per section (16 total) plus
shared helpers (`reveal.tsx` for scroll-triggered framer-motion reveals, `count-up.tsx` for
animated big numbers, `utils.ts` for defensive `asString`/`asArray`/`asRecord` parsing, since
LLM JSON output shape varies more than a fixed backend response would). `wrapped-report.tsx`
assembles all 16 in the fixed spec order. The Relationship Map section renders a hand-rolled
circular SVG layout (nodes placed evenly around a circle, edge thickness/opacity from
`mutual_engagement_score`, node size from centrality) fed by the *existing* Phase 3
`/api/chats/{id}/relationships` endpoint — deliberately not a new heavy graph-viz dependency,
since personal chat group sizes are small enough that a manual layout is both simpler and
better-looking than a force-directed library would be at this scale. The LLM's
`relationship_map` narrative text is rendered alongside the real graph, not instead of it.

The route lives at `/chats/[id]/wrapped`, follows the same Gemini/manual-bridge generation
pattern as `/chats/[id]/reports`, and is promoted with a prominent gradient CTA card on the
chat dashboard (`/chats/[id]`) — Wrapped is the flagship option, Reports/Ask AI remain as
secondary links, per the "add alongside, don't replace" decision.

**Known limitation:** the actual generated prose (tone, Hinglish usage, joke quality) can't
be verified in this environment without a live Gemini key or a real manual-bridge round-trip
through claude.ai — the prompt/voice-guide engineering is a best-effort translation of a very
detailed style spec, not something that's been observed working end-to-end yet. Everything
upstream of the LLM call (signals, archetypes, awards, eras, patterns, context assembly,
prompt schema) is fully unit-tested and deterministic; the writing quality itself is the one
piece of this phase that's unverified.

## Known limitations (Phase 1)

- WhatsApp reply detection: WhatsApp's `.txt` export has no native reply
  marker, so `reply_to_id` is currently always `None`. Left as a hook on
  `ParsedMessage` for a future heuristic (quoted-text matching) if needed.
- Date parsing tries multiple locale formats (DD/MM vs MM/DD) but can't
  disambiguate genuinely ambiguous dates (e.g. `01/02/23`) without knowing the
  exporting phone's region. Not currently surfaced as a warning — worth adding
  if it causes visible issues with real exports.
