"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { ParticipantCard } from "@/components/participant-card";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { getAnalytics, type ChatAnalytics } from "@/lib/api";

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
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!Number.isFinite(chatId)) return;
    getAnalytics(chatId)
      .then(setAnalytics)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load analytics"));
  }, [chatId]);

  return (
    <main className="mx-auto flex min-h-screen max-w-5xl flex-col gap-6 px-6 py-16">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Chat overview</h1>
        <Link href="/chats" className="text-sm text-muted-foreground underline">
          All chats
        </Link>
      </div>

      {error && <p className="text-sm text-destructive">{error}</p>}
      {!analytics && !error && <p className="text-sm text-muted-foreground">Crunching numbers…</p>}

      {analytics && (
        <>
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

          <div>
            <h2 className="mb-3 text-lg font-semibold">Participants</h2>
            <div className="grid gap-4 sm:grid-cols-2">
              {analytics.participants.map((p) => (
                <ParticipantCard key={p.name} stats={p} />
              ))}
            </div>
          </div>
        </>
      )}
    </main>
  );
}
