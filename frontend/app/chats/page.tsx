"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { listChats, type ChatSummary } from "@/lib/api";

export default function ChatsPage() {
  const [chats, setChats] = useState<ChatSummary[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listChats()
      .then(setChats)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load chats"));
  }, []);

  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col gap-4 px-6 py-16">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Your chats</h1>
        <Link href="/" className="text-sm text-muted-foreground underline">
          Upload another
        </Link>
      </div>

      {error && <p className="text-sm text-destructive">{error}</p>}
      {chats === null && !error && <p className="text-sm text-muted-foreground">Loading…</p>}
      {chats?.length === 0 && (
        <p className="text-sm text-muted-foreground">
          No chats uploaded yet. <Link href="/" className="underline">Upload one</Link>.
        </p>
      )}

      <div className="flex flex-col gap-3">
        {chats?.map((chat) => (
          <Link key={chat.chat_id} href={`/chats/${chat.chat_id}`}>
            <Card className="transition-colors hover:bg-secondary">
              <CardHeader>
                <CardTitle className="text-base">{chat.filename}</CardTitle>
              </CardHeader>
              <CardContent className="flex gap-6 pt-0 text-sm text-muted-foreground">
                <span>{chat.message_count} messages</span>
                <span>{chat.participants.join(", ")}</span>
              </CardContent>
            </Card>
          </Link>
        ))}
      </div>
    </main>
  );
}
