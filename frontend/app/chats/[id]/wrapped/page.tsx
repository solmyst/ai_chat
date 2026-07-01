"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import { WrappedReportView } from "@/components/wrapped/wrapped-report";
import {
  generateReport,
  getRelationships,
  isPromptResponse,
  getReport,
  listReports,
  submitManualReport,
  type Report,
  type RelationshipGraph,
  type ReportSummary,
} from "@/lib/api";

const WRAPPED_MODE = "wrapped";

export default function WrappedPage() {
  const params = useParams<{ id: string }>();
  const chatId = Number(params.id);

  const [pastReports, setPastReports] = useState<ReportSummary[] | null>(null);
  const [graph, setGraph] = useState<RelationshipGraph | null>(null);
  const [activeReport, setActiveReport] = useState<Report | null>(null);
  const [manualPrompt, setManualPrompt] = useState<string | null>(null);
  const [manualResponseText, setManualResponseText] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!Number.isFinite(chatId)) return;
    listReports(chatId)
      .then((all) => setPastReports(all.filter((r) => r.mode === WRAPPED_MODE)))
      .catch(() => {});
    getRelationships(chatId).then(setGraph).catch(() => {});
  }, [chatId]);

  async function refreshPastReports() {
    listReports(chatId)
      .then((all) => setPastReports(all.filter((r) => r.mode === WRAPPED_MODE)))
      .catch(() => {});
  }

  async function handleGenerateGemini() {
    setBusy(true);
    setError(null);
    setManualPrompt(null);
    try {
      const result = await generateReport(chatId, WRAPPED_MODE, "gemini");
      if (!isPromptResponse(result)) {
        setActiveReport(result);
        refreshPastReports();
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to generate your Wrapped");
    } finally {
      setBusy(false);
    }
  }

  async function handleGetPrompt() {
    setBusy(true);
    setError(null);
    setActiveReport(null);
    try {
      const result = await generateReport(chatId, WRAPPED_MODE, "manual");
      if (isPromptResponse(result)) {
        setManualPrompt(result.prompt);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to build prompt");
    } finally {
      setBusy(false);
    }
  }

  async function handleSubmitManual() {
    if (!manualResponseText.trim()) return;
    setBusy(true);
    setError(null);
    try {
      const report = await submitManualReport(chatId, WRAPPED_MODE, manualResponseText);
      setActiveReport(report);
      setManualPrompt(null);
      setManualResponseText("");
      refreshPastReports();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not parse that response");
    } finally {
      setBusy(false);
    }
  }

  if (activeReport) {
    return (
      <div className="relative">
        <div className="fixed left-0 top-0 z-50 flex w-full items-center justify-between bg-background/80 px-6 py-3 backdrop-blur">
          <Link href={`/chats/${chatId}`} className="text-sm text-muted-foreground underline">
            Back to overview
          </Link>
          <Button variant="outline" size="sm" onClick={() => setActiveReport(null)}>
            Generate another
          </Button>
        </div>
        <div className="pt-12">
          <WrappedReportView report={activeReport} graph={graph} />
        </div>
      </div>
    );
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-2xl flex-col gap-6 px-6 py-16">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Your Chat, Wrapped</h1>
        <Link href={`/chats/${chatId}`} className="text-sm text-muted-foreground underline">
          Back to overview
        </Link>
      </div>
      <p className="text-sm text-muted-foreground">
        A cinematic, Spotify-Wrapped-style story of this conversation -- built from your actual analytics,
        narrated by AI.
      </p>

      {error && <p className="text-sm text-destructive">{error}</p>}

      <div className="flex gap-3">
        <Button onClick={handleGenerateGemini} disabled={busy}>
          {busy ? "Working…" : "Generate with Gemini"}
        </Button>
        <Button variant="outline" onClick={handleGetPrompt} disabled={busy}>
          Copy prompt for Claude
        </Button>
      </div>

      {manualPrompt && (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">
              1. Copy this, paste into <span className="underline">claude.ai</span>, then paste the reply below
            </CardTitle>
          </CardHeader>
          <CardContent className="flex flex-col gap-3 pt-0">
            <Textarea value={manualPrompt} readOnly rows={8} />
            <Button variant="outline" onClick={() => navigator.clipboard.writeText(manualPrompt)} className="w-fit">
              Copy prompt
            </Button>
            <p className="text-sm font-medium">2. Paste Claude&rsquo;s response here</p>
            <Textarea
              value={manualResponseText}
              onChange={(e) => setManualResponseText(e.target.value)}
              rows={8}
              placeholder="Paste the JSON response here…"
            />
            <Button onClick={handleSubmitManual} disabled={busy || !manualResponseText.trim()} className="w-fit">
              {busy ? "Parsing…" : "Submit"}
            </Button>
          </CardContent>
        </Card>
      )}

      {pastReports && pastReports.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Past Wrapped reports</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-col gap-2 pt-0">
            {pastReports.map((r) => (
              <button
                key={r.id}
                onClick={async () => {
                  setBusy(true);
                  try {
                    setActiveReport(await getReport(r.id));
                  } finally {
                    setBusy(false);
                  }
                }}
                className="flex items-center justify-between rounded-md border border-border p-2 text-left text-sm hover:bg-secondary"
              >
                <span>{r.provider}</span>
                <span className="text-xs text-muted-foreground">{new Date(r.created_at).toLocaleString()}</span>
              </button>
            ))}
          </CardContent>
        </Card>
      )}
    </main>
  );
}
