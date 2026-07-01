"use client";

import { useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { uploadChat, type UploadResult } from "@/lib/api";

export function UploadPanel({ onUploaded }: { onUploaded: (result: UploadResult) => void }) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleFile(file: File | undefined) {
    if (!file) return;
    setError(null);
    setIsUploading(true);
    try {
      const result = await uploadChat(file);
      onUploaded(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setIsUploading(false);
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Upload a WhatsApp export</CardTitle>
        <CardDescription>
          Open a chat in WhatsApp → More options → Export chat → Without media. Upload the .txt file here.
          Everything stays on your machine.
        </CardDescription>
      </CardHeader>
      <CardContent
        className="flex flex-col items-center justify-center gap-4 rounded-md border border-dashed border-border py-10 text-center"
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => {
          e.preventDefault();
          handleFile(e.dataTransfer.files?.[0]);
        }}
      >
        <p className="text-sm text-muted-foreground">Drag and drop your .txt export here, or</p>
        <Button onClick={() => inputRef.current?.click()} disabled={isUploading}>
          {isUploading ? "Parsing…" : "Choose file"}
        </Button>
        <input
          ref={inputRef}
          type="file"
          accept=".txt"
          className="hidden"
          onChange={(e) => handleFile(e.target.files?.[0])}
        />
        {error && <p className="text-sm text-destructive">{error}</p>}
      </CardContent>
    </Card>
  );
}
