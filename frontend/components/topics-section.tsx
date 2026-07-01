import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { TopicsResult } from "@/lib/api";

export function TopicsSection({ topics }: { topics: TopicsResult }) {
  if (topics.topics.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Topics</CardTitle>
        </CardHeader>
        <CardContent className="pt-0 text-sm text-muted-foreground">
          No recurring topics detected from the built-in keyword list yet.
        </CardContent>
      </Card>
    );
  }

  const max = Math.max(...topics.topics.map((t) => t.count));

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">Topics</CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-2 pt-0">
        {topics.topics.map((t) => (
          <div key={t.topic} className="flex items-center gap-3">
            <span className="w-28 shrink-0 text-sm capitalize text-muted-foreground">{t.topic}</span>
            <div className="h-2 flex-1 rounded-full bg-secondary">
              <div
                className="h-2 rounded-full bg-primary"
                style={{ width: `${Math.max(4, (t.count / max) * 100)}%` }}
              />
            </div>
            <span className="w-8 shrink-0 text-right text-sm font-medium">{t.count}</span>
          </div>
        ))}
      </CardContent>
    </Card>
  );
}
