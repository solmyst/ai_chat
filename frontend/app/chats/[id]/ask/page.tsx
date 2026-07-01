"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import {
  askQuestion,
  getAskHistory,
  isAskPromptResponse,
  submitManualAnswer,
  type AskAnswerResponse,
  type HistoryTurn,
} from "@/lib/api";

function toHistoryTurns(exchanges: AskAnswerResponse[]): HistoryTurn[] {
  return exchanges.flatMap((e) => [
    { role: "user" as const, content: e.question },
    { role: "assistant" as const, content: e.answer },
  ]);
}

export default function AskPage() {
  const params = useParams<{ id: string }>();
  const chatId = Number(params.id);

  const [history, setHistory] = useState<AskAnswerResponse[]>([]);
  const [question, setQuestion] = useState("");
  const [manualPrompt, setManualPrompt] = useState<string | null>(null);
  const [pendingQuestion, setPendingQuestion] = useState<string | null>(null);
  const [manualResponseText, setManualResponseText] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!Number.isFinite(chatId)) return;
    getAskHistory(chatId).then(setHistory).catch(() => {});
  }, [chatId]);

  async function handleAsk(provider: "gemini" | "manual") {
    if (!question.trim()) return;
    setBusy(true);
    setError(null);
    try {
      const result = await askQuestion(chatId, question, provider, toHistoryTurns(history));
      if (isAskPromptResponse(result)) {
        setManualPrompt(result.prompt);
        setPendingQuestion(question);
      } else {
        setHistory((h) => [...h, result]);
        setQuestion("");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to get an answer");
    } finally {
      setBusy(false);
    }
  }

  async function handleSubmitManual() {
    if (!pendingQuestion || !manualResponseText.trim()) return;
    setBusy(true);
    setError(null);
    try {
      const result = await submitManualAnswer(chatId, pendingQuestion, manualResponseText);
      setHistory((h) => [...h, result]);
      setManualPrompt(null);
      setPendingQuestion(null);
      setManualResponseText("");
      setQuestion("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not parse that response");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col gap-6 px-6 py-16">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Ask AI</h1>
        <Link href={`/chats/${chatId}`} className="text-sm text-muted-foreground underline">
          Back to overview
        </Link>
      </div>

      <p className="text-sm text-muted-foreground">
        Ask things like &ldquo;who replies to me the fastest?&rdquo;, &ldquo;find every joke about
        Goa&rdquo;, or &ldquo;summarize December&rdquo;. Answers are grounded in the pre-computed
        stats and a small set of messages retrieved for each question — not the full chat.
      </p>

      {error && <p className="text-sm text-destructive">{error}</p>}

      <div className="flex flex-col gap-3">
        {history.map((exchange) => (
          <div key={exchange.id} className="flex flex-col gap-2">
            <Card className="bg-secondary">
              <CardContent className="p-3 text-sm">{exchange.question}</CardContent>
            </Card>
            <Card>
              <CardContent className="p-3 text-sm text-muted-foreground">{exchange.answer}</CardContent>
            </Card>
          </div>
        ))}
      </div>

      {manualPrompt && (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">
              1. Copy this, paste into <span className="underline">claude.ai</span>, then paste the reply below
            </CardTitle>
          </CardHeader>
          <CardContent className="flex flex-col gap-3 pt-0">
            <Textarea value={manualPrompt} readOnly rows={6} />
            <Button variant="outline" onClick={() => navigator.clipboard.writeText(manualPrompt)} className="w-fit">
              Copy prompt
            </Button>
            <p className="text-sm font-medium">2. Paste Claude&rsquo;s response here</p>
            <Textarea
              value={manualResponseText}
              onChange={(e) => setManualResponseText(e.target.value)}
              rows={4}
              placeholder="Paste the JSON response here…"
            />
            <Button onClick={handleSubmitManual} disabled={busy || !manualResponseText.trim()} className="w-fit">
              {busy ? "Parsing…" : "Submit"}
            </Button>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardContent className="flex flex-col gap-3 p-4">
          <Textarea
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            rows={2}
            placeholder="Ask anything about this chat…"
          />
          <div className="flex gap-3">
            <Button onClick={() => handleAsk("gemini")} disabled={busy || !question.trim()}>
              {busy ? "Thinking…" : "Ask (Gemini)"}
            </Button>
            <Button variant="outline" onClick={() => handleAsk("manual")} disabled={busy || !question.trim()}>
              Copy prompt for Claude
            </Button>
          </div>
        </CardContent>
      </Card>
    </main>
  );
}
