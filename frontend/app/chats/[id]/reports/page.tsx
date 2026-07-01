"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { ReportView } from "@/components/report-view";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import {
  generateReport,
  getReport,
  getReportModes,
  isPromptResponse,
  listReports,
  submitManualReport,
  type Report,
  type ReportModeInfo,
  type ReportSummary,
} from "@/lib/api";

export default function ReportsPage() {
  const params = useParams<{ id: string }>();
  const chatId = Number(params.id);

  const [modes, setModes] = useState<ReportModeInfo[] | null>(null);
  const [pastReports, setPastReports] = useState<ReportSummary[] | null>(null);
  const [selectedMode, setSelectedMode] = useState<string | null>(null);
  const [activeReport, setActiveReport] = useState<Report | null>(null);
  const [manualPrompt, setManualPrompt] = useState<string | null>(null);
  const [manualResponseText, setManualResponseText] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!Number.isFinite(chatId)) return;
    getReportModes().then(setModes).catch((err) => setError(String(err)));
    listReports(chatId).then(setPastReports).catch(() => {});
  }, [chatId]);

  async function refreshPastReports() {
    listReports(chatId).then(setPastReports).catch(() => {});
  }

  async function handleGenerateGemini() {
    if (!selectedMode) return;
    setBusy(true);
    setError(null);
    setManualPrompt(null);
    try {
      const result = await generateReport(chatId, selectedMode, "gemini");
      if (!isPromptResponse(result)) {
        setActiveReport(result);
        refreshPastReports();
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to generate report");
    } finally {
      setBusy(false);
    }
  }

  async function handleGetPrompt() {
    if (!selectedMode) return;
    setBusy(true);
    setError(null);
    setActiveReport(null);
    try {
      const result = await generateReport(chatId, selectedMode, "manual");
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
    if (!selectedMode || !manualResponseText.trim()) return;
    setBusy(true);
    setError(null);
    try {
      const report = await submitManualReport(chatId, selectedMode, manualResponseText);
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

  async function loadPastReport(id: number) {
    setBusy(true);
    setError(null);
    try {
      const report = await getReport(id);
      setActiveReport(report);
      setManualPrompt(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load report");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-4xl flex-col gap-6 px-6 py-16">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Reports</h1>
        <Link href={`/chats/${chatId}`} className="text-sm text-muted-foreground underline">
          Back to overview
        </Link>
      </div>

      {error && <p className="text-sm text-destructive">{error}</p>}

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Pick a report mode</CardTitle>
        </CardHeader>
        <CardContent className="grid gap-2 pt-0 sm:grid-cols-2">
          {modes?.map((m) => (
            <button
              key={m.id}
              onClick={() => {
                setSelectedMode(m.id);
                setActiveReport(null);
                setManualPrompt(null);
              }}
              className={`rounded-md border p-3 text-left text-sm transition-colors ${
                selectedMode === m.id ? "border-primary bg-secondary" : "border-border hover:bg-secondary"
              }`}
            >
              <p className="font-medium">{m.name}</p>
              <p className="text-xs text-muted-foreground">{m.description}</p>
            </button>
          ))}
        </CardContent>
      </Card>

      {selectedMode && (
        <div className="flex gap-3">
          <Button onClick={handleGenerateGemini} disabled={busy}>
            {busy ? "Working…" : "Generate with Gemini"}
          </Button>
          <Button variant="outline" onClick={handleGetPrompt} disabled={busy}>
            Copy prompt for Claude
          </Button>
        </div>
      )}

      {manualPrompt && (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">
              1. Copy this, paste into <span className="underline">claude.ai</span>, then paste the reply below
            </CardTitle>
          </CardHeader>
          <CardContent className="flex flex-col gap-3 pt-0">
            <Textarea value={manualPrompt} readOnly rows={8} />
            <Button
              variant="outline"
              onClick={() => navigator.clipboard.writeText(manualPrompt)}
              className="w-fit"
            >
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

      {activeReport && (
        <div>
          <div className="mb-3 flex items-center gap-2">
            <h2 className="text-lg font-semibold">Report</h2>
            <Badge>{activeReport.provider}</Badge>
          </div>
          <ReportView report={activeReport} />
        </div>
      )}

      {pastReports && pastReports.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Past reports</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-col gap-2 pt-0">
            {pastReports.map((r) => (
              <button
                key={r.id}
                onClick={() => loadPastReport(r.id)}
                className="flex items-center justify-between rounded-md border border-border p-2 text-left text-sm hover:bg-secondary"
              >
                <span>{r.mode.replace(/_/g, " ")}</span>
                <span className="text-xs text-muted-foreground">
                  {r.provider} · {new Date(r.created_at).toLocaleString()}
                </span>
              </button>
            ))}
          </CardContent>
        </Card>
      )}
    </main>
  );
}
