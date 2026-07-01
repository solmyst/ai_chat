import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { Report } from "@/lib/api";

const SECTION_ORDER = [
  "overview",
  "conversation_summary",
  "participant_profiles",
  "awards",
  "funniest_moments",
  "relationship_map",
  "interesting_statistics",
  "hidden_patterns",
  "topic_analysis",
  "timeline",
  "predictions",
  "conclusion",
];

function humanize(key: string) {
  return key.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}

// LLM output shape varies by design (see ARCHITECTURE.md) -- this renders
// whatever comes back reasonably instead of assuming an exact shape.
function SectionContent({ value }: { value: unknown }) {
  if (value === null || value === undefined) return null;

  if (typeof value === "string") {
    return <p className="whitespace-pre-wrap text-sm text-muted-foreground">{value}</p>;
  }

  if (Array.isArray(value)) {
    return (
      <ul className="flex flex-col gap-2">
        {value.map((item, i) => (
          <li key={i} className="text-sm text-muted-foreground">
            {typeof item === "string" ? (
              <span>• {item}</span>
            ) : typeof item === "object" && item !== null ? (
              <div className="rounded-md border border-border p-2">
                {Object.entries(item as Record<string, unknown>).map(([k, v]) => (
                  <p key={k}>
                    <span className="font-medium text-foreground">{humanize(k)}:</span> {String(v)}
                  </p>
                ))}
              </div>
            ) : (
              <span>• {String(item)}</span>
            )}
          </li>
        ))}
      </ul>
    );
  }

  if (typeof value === "object") {
    return (
      <div className="flex flex-col gap-2">
        {Object.entries(value as Record<string, unknown>).map(([k, v]) => (
          <div key={k}>
            <p className="text-sm font-medium">{humanize(k)}</p>
            {typeof v === "string" ? (
              <p className="whitespace-pre-wrap text-sm text-muted-foreground">{v}</p>
            ) : (
              <pre className="whitespace-pre-wrap text-xs text-muted-foreground">
                {JSON.stringify(v, null, 2)}
              </pre>
            )}
          </div>
        ))}
      </div>
    );
  }

  return <p className="text-sm text-muted-foreground">{String(value)}</p>;
}

export function ReportView({ report }: { report: Report }) {
  const keys = SECTION_ORDER.filter((k) => k in report.sections).concat(
    Object.keys(report.sections).filter((k) => !SECTION_ORDER.includes(k))
  );

  return (
    <div className="flex flex-col gap-4">
      {keys.map((key) => (
        <Card key={key}>
          <CardHeader>
            <CardTitle className="text-base">{humanize(key)}</CardTitle>
          </CardHeader>
          <CardContent className="pt-0">
            <SectionContent value={report.sections[key]} />
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
