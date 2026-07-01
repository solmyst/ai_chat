"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { UploadPanel } from "@/components/upload-panel";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { UploadResult } from "@/lib/api";

export default function Home() {
  const router = useRouter();
  const [result, setResult] = useState<UploadResult | null>(null);

  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col gap-6 px-6 py-16">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">AI Chat Analyzer</h1>
          <p className="text-sm text-muted-foreground">
            Personal, local-first conversation intelligence. Nothing leaves your machine.
          </p>
        </div>
        <Link href="/chats" className="text-sm text-muted-foreground underline">
          View past chats
        </Link>
      </div>

      <UploadPanel onUploaded={setResult} />

      {result && (
        <Card>
          <CardHeader>
            <CardTitle>Parsed: {result.filename}</CardTitle>
          </CardHeader>
          <CardContent className="grid grid-cols-2 gap-4 text-sm sm:grid-cols-4">
            <Stat label="Messages" value={result.message_count} />
            <Stat label="Participants" value={result.participants.length} />
            <Stat label="Platform" value={result.source_platform} />
            <Stat label="Warnings" value={result.warning_count} />
            <div className="col-span-2 sm:col-span-4">
              <p className="text-muted-foreground">Participants</p>
              <p>{result.participants.join(", ")}</p>
            </div>
            {result.warning_count > 0 && (
              <div className="col-span-2 sm:col-span-4">
                <p className="text-muted-foreground">Sample warnings</p>
                <ul className="list-inside list-disc text-xs text-muted-foreground">
                  {result.warnings.slice(0, 5).map((w, i) => (
                    <li key={i}>{w}</li>
                  ))}
                </ul>
              </div>
            )}
            <div className="col-span-2 sm:col-span-4">
              <Button onClick={() => router.push(`/chats/${result.chat_id}`)}>View analysis</Button>
            </div>
          </CardContent>
        </Card>
      )}
    </main>
  );
}

function Stat({ label, value }: { label: string; value: string | number }) {
  return (
    <div>
      <p className="text-muted-foreground">{label}</p>
      <p className="text-lg font-medium">{value}</p>
    </div>
  );
}
