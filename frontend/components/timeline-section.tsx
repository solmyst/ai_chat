import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { TimelineEvent } from "@/lib/api";

function formatDate(iso: string) {
  return new Date(iso).toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" });
}

export function TimelineSection({ events }: { events: TimelineEvent[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">Timeline</CardTitle>
      </CardHeader>
      <CardContent className="pt-0">
        {events.length === 0 ? (
          <p className="text-sm text-muted-foreground">
            No milestones detected from the built-in keyword list yet.
          </p>
        ) : (
          <ul className="flex flex-col gap-4">
            {events.map((e, i) => (
              <li key={i} className="flex gap-3 border-b border-border pb-3 last:border-0 last:pb-0">
                <span className="w-24 shrink-0 text-xs text-muted-foreground">{formatDate(e.date)}</span>
                <div className="flex flex-col gap-1">
                  <Badge className="w-fit capitalize">{e.category.replace("_", " ")}</Badge>
                  <p className="text-sm text-muted-foreground">{e.snippet}</p>
                  <p className="text-xs text-muted-foreground">{e.participants.join(", ")}</p>
                </div>
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}
