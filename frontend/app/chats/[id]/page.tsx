"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { ChartsSection } from "@/components/charts-section";
import { ParticipantCard } from "@/components/participant-card";
import { RelationshipsSection } from "@/components/relationships-section";
import { TimelineSection } from "@/components/timeline-section";
import { TopicsSection } from "@/components/topics-section";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  getAnalytics,
  getRelationships,
  getTimeline,
  getTopics,
  type ChatAnalytics,
  type RelationshipGraph,
  type TimelineEvent,
  type TopicsResult,
} from "@/lib/api";

function StatBox({ label, value }: { label: string; value: string | number }) {
  return (
    <div>
      <p className="text-xs text-muted-foreground">{label}</p>
      <p className="text-lg font-medium">{value}</p>
    </div>
  );
}

export default function ChatDashboardPage() {
  const params = useParams<{ id: string }>();
  const chatId = Number(params.id);

  const [analytics, setAnalytics] = useState<ChatAnalytics | null>(null);
  const [relationships, setRelationships] = useState<RelationshipGraph | null>(null);
  const [topics, setTopics] = useState<TopicsResult | null>(null);
  const [timeline, setTimeline] = useState<TimelineEvent[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!Number.isFinite(chatId)) return;
    Promise.all([
      getAnalytics(chatId),
      getRelationships(chatId),
      getTopics(chatId),
      getTimeline(chatId),
    ])
      .then(([a, r, t, tl]) => {
        setAnalytics(a);
        setRelationships(r);
        setTopics(t);
        setTimeline(tl);
      })
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load chat data"));
  }, [chatId]);

  const loaded = analytics && relationships && topics && timeline;

  return (
    <main className="mx-auto flex min-h-screen max-w-5xl flex-col gap-6 px-6 py-16">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Chat overview</h1>
        <div className="flex gap-4">
          <Link href={`/chats/${chatId}/ask`} className="text-sm text-muted-foreground underline">
            Ask AI
          </Link>
          <Link href={`/chats/${chatId}/reports`} className="text-sm text-muted-foreground underline">
            Reports
          </Link>
          <Link href="/chats" className="text-sm text-muted-foreground underline">
            All chats
          </Link>
        </div>
      </div>

      {error && <p className="text-sm text-destructive">{error}</p>}
      {!loaded && !error && <p className="text-sm text-muted-foreground">Crunching numbers…</p>}

      {loaded && (
        <>
          <Link
            href={`/chats/${chatId}/wrapped`}
            className="group relative overflow-hidden rounded-xl border border-[#8b3a62]/30 bg-gradient-to-br from-[#1a1a2e] via-[#3d2b56] to-[#8b3a62] p-6 text-white shadow-lg transition-transform hover:scale-[1.01]"
          >
            <p className="text-xs font-semibold uppercase tracking-wide text-white/70">New</p>
            <p className="mt-1 text-xl font-bold">Your Chat, Wrapped</p>
            <p className="mt-1 text-sm text-white/80">
              A cinematic, Spotify-Wrapped-style story of this conversation -- built from your analytics.
            </p>
            <span className="mt-3 inline-block text-sm font-medium underline">Generate it &rarr;</span>
          </Link>

          <Card>
            <CardHeader>
              <CardTitle className="text-base">Overview</CardTitle>
            </CardHeader>
            <CardContent className="grid grid-cols-2 gap-4 pt-0 sm:grid-cols-4">
              <StatBox label="Total messages" value={analytics.overview.total_messages} />
              <StatBox label="Participants" value={analytics.overview.participants.length} />
              <StatBox label="Span" value={`${analytics.overview.total_days} days`} />
              <StatBox label="Most active" value={analytics.overview.most_active_participant ?? "—"} />
              <StatBox label="Text messages" value={analytics.overview.total_text_messages} />
              <StatBox label="Media messages" value={analytics.overview.total_media_messages} />
              <StatBox label="Links shared" value={analytics.overview.total_links} />
              <StatBox label="Emojis used" value={analytics.overview.total_emojis} />
            </CardContent>
          </Card>

          <ChartsSection analytics={analytics} topics={topics} />

          <div>
            <h2 className="mb-3 text-lg font-semibold">Participants</h2>
            <div className="grid gap-4 sm:grid-cols-2">
              {analytics.participants.map((p) => (
                <ParticipantCard key={p.name} stats={p} />
              ))}
            </div>
          </div>

          <RelationshipsSection graph={relationships} />
          <TopicsSection topics={topics} />
          <TimelineSection events={timeline} />
        </>
      )}
    </main>
  );
}
