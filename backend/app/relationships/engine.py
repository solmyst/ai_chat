"""
Relationship engine: pairwise interaction metrics between every pair of
participants, plus a NetworkX weighted graph over the same data.

Metric definitions (heuristic, documented so they're easy to revisit):

- reply_count_a_to_b / avg_reply_speed: built from direct sender-switches
  within a session (see analytics/sessions.py) — same SESSION_GAP_HOURS
  philosophy as the per-participant avg_reply_time in analytics/engine.py.
- conversation_frequency / longest_conversation: scoped to sessions where
  BOTH participants sent at least one message.
- mutual_engagement_score = total pairwise exchanges * reciprocity balance
  (1.0 = perfectly even back-and-forth, near 0 = one-sided). Rewards both
  volume and balance, not just raw message count.
- support_score / conflict_score: rate (per 100 shared messages) of
  supportive/conflict phrases from a short curated lexicon — same
  "rough signal, not ground truth" caveat as sarcasm detection elsewhere.
- shared_topics: topic tags (from topics/engine.py) across their shared
  sessions, ranked by frequency.
- inside_jokes: word trigrams repeated >=3 times across >=2 distinct days
  within their shared sessions — a candidate list to skim, not a guarantee.
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations

import networkx as nx

from app.analytics.sessions import DEFAULT_SESSION_GAP_HOURS, split_into_sessions
from app.analytics.types import AnalyzableMessage
from app.models.relationships import InsideJoke, RelationshipEdge, RelationshipGraph, SharedTopic
from app.relationships.lexicon import CONFLICT_PHRASES, SUPPORT_PHRASES
from app.topics.engine import tag_topics

_STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "to", "of", "in", "on", "for",
    "and", "or", "but", "i", "you", "it", "this", "that", "im", "i'm", "do", "did",
    "so", "at", "be", "am", "with", "we", "my", "your", "me", "not", "just",
}
_WORD_RE = re.compile(r"[a-z0-9']+")


def _trigrams(text: str) -> list[str]:
    words = _WORD_RE.findall(text.lower())
    grams = []
    for i in range(len(words) - 2):
        tri = words[i : i + 3]
        if all(w in _STOPWORDS for w in tri):
            continue
        grams.append(" ".join(tri))
    return grams


def _phrase_rate(messages: list[AnalyzableMessage], phrases: list[str]) -> float:
    if not messages:
        return 0.0
    text_msgs = [m for m in messages if m.text.strip()]
    if not text_msgs:
        return 0.0
    hits = sum(1 for m in text_msgs if any(p in m.text.lower() for p in phrases))
    return round(hits / len(text_msgs) * 100, 2)


def _mentions_count(messages: list[AnalyzableMessage], target: str) -> int:
    target_lower = target.lower()
    count = 0
    for m in messages:
        for mention in m.mentions:
            if mention.lower() in target_lower or target_lower in mention.lower():
                count += 1
    return count


def compute_relationship_graph(messages: list[AnalyzableMessage]) -> RelationshipGraph:
    ordered = sorted((m for m in messages if m.message_type != "system"), key=lambda m: m.timestamp)
    participants = sorted({m.sender for m in ordered})

    graph = nx.Graph()
    graph.add_nodes_from(participants)

    if len(participants) < 2 or not ordered:
        return RelationshipGraph(nodes=participants, edges=[], centrality={p: 0.0 for p in participants})

    sessions = split_into_sessions(ordered, DEFAULT_SESSION_GAP_HOURS)

    # Direct sender-switch reply pairs, scoped within a session (mirrors
    # analytics/engine.py's per-participant reply-time logic, but pairwise).
    reply_counts: defaultdict[tuple[str, str], int] = defaultdict(int)
    reply_speeds: defaultdict[tuple[str, str], list[float]] = defaultdict(list)
    for session in sessions:
        for prev, cur in zip(session, session[1:]):
            if cur.sender != prev.sender:
                gap_minutes = (cur.timestamp - prev.timestamp).total_seconds() / 60.0
                reply_counts[(prev.sender, cur.sender)] += 1
                reply_speeds[(prev.sender, cur.sender)].append(gap_minutes)

    def _has_direct_exchange(session: list[AnalyzableMessage], a: str, b: str) -> bool:
        # A session counts as "shared" between A and B only if they actually
        # exchanged turns in it — not just both being present in a group
        # chat where each only talked to a third person.
        return any({prev.sender, cur.sender} == {a, b} for prev, cur in zip(session, session[1:]))

    edges: list[RelationshipEdge] = []
    for a, b in combinations(participants, 2):
        co_sessions = [s for s in sessions if _has_direct_exchange(s, a, b)]
        shared_messages = [m for s in co_sessions for m in s if m.sender in (a, b)]

        conversation_frequency = len(co_sessions)
        longest_msgs = max((len(s) for s in co_sessions), default=0)
        longest_hours = max(
            ((s[-1].timestamp - s[0].timestamp).total_seconds() / 3600.0 for s in co_sessions),
            default=0.0,
        )

        a_to_b = reply_counts.get((a, b), 0)
        b_to_a = reply_counts.get((b, a), 0)
        speeds_a_to_b = reply_speeds.get((a, b), [])
        speeds_b_to_a = reply_speeds.get((b, a), [])

        total_interactions = a_to_b + b_to_a
        balance = (min(a_to_b, b_to_a) / max(a_to_b, b_to_a)) if max(a_to_b, b_to_a) > 0 else 0.0
        mutual_engagement = round(total_interactions * balance, 1)

        support_score = _phrase_rate(shared_messages, SUPPORT_PHRASES)
        conflict_score = _phrase_rate(shared_messages, CONFLICT_PHRASES)

        a_messages = [m for m in messages if m.sender == a]
        b_messages = [m for m in messages if m.sender == b]
        mentions_a_to_b = _mentions_count(a_messages, b)
        mentions_b_to_a = _mentions_count(b_messages, a)

        topic_counter: Counter[str] = Counter()
        for m in shared_messages:
            if m.message_type == "text" and m.text.strip():
                for topic in tag_topics(m.text):
                    topic_counter[topic] += 1
        shared_topics = [SharedTopic(topic=t, count=c) for t, c in topic_counter.most_common(5)]

        gram_counts: Counter[str] = Counter()
        gram_dates: defaultdict[str, set] = defaultdict(set)
        gram_first: dict[str, datetime] = {}
        gram_last: dict[str, datetime] = {}
        for m in shared_messages:
            if m.message_type != "text" or not m.text.strip():
                continue
            for gram in _trigrams(m.text):
                gram_counts[gram] += 1
                gram_dates[gram].add(m.timestamp.date())
                if gram not in gram_first or m.timestamp < gram_first[gram]:
                    gram_first[gram] = m.timestamp
                if gram not in gram_last or m.timestamp > gram_last[gram]:
                    gram_last[gram] = m.timestamp

        inside_jokes = [
            InsideJoke(
                phrase=gram,
                count=count,
                first_seen=gram_first[gram],
                last_seen=gram_last[gram],
            )
            for gram, count in gram_counts.most_common()
            if count >= 3 and len(gram_dates[gram]) >= 2
        ][:5]

        edge = RelationshipEdge(
            participant_a=a,
            participant_b=b,
            reply_count_a_to_b=a_to_b,
            reply_count_b_to_a=b_to_a,
            avg_reply_speed_a_to_b_minutes=round(sum(speeds_a_to_b) / len(speeds_a_to_b), 1) if speeds_a_to_b else None,
            avg_reply_speed_b_to_a_minutes=round(sum(speeds_b_to_a) / len(speeds_b_to_a), 1) if speeds_b_to_a else None,
            mentions_a_to_b=mentions_a_to_b,
            mentions_b_to_a=mentions_b_to_a,
            conversation_frequency=conversation_frequency,
            longest_conversation_messages=longest_msgs,
            longest_conversation_duration_hours=round(longest_hours, 1),
            mutual_engagement_score=mutual_engagement,
            support_score=support_score,
            conflict_score=conflict_score,
            shared_topics=shared_topics,
            inside_jokes=inside_jokes,
        )
        edges.append(edge)

        if total_interactions > 0 or conversation_frequency > 0:
            graph.add_edge(a, b, weight=total_interactions or conversation_frequency)

    weighted_degree = dict(graph.degree(weight="weight"))
    max_degree = max(weighted_degree.values(), default=0)
    centrality = {
        p: round(weighted_degree.get(p, 0) / max_degree, 3) if max_degree else 0.0 for p in participants
    }

    return RelationshipGraph(nodes=participants, edges=edges, centrality=centrality)
