import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { RelationshipGraph } from "@/lib/api";

export function RelationshipsSection({ graph }: { graph: RelationshipGraph }) {
  if (graph.edges.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Relationships</CardTitle>
        </CardHeader>
        <CardContent className="pt-0 text-sm text-muted-foreground">
          Not enough direct exchanges between participants yet to compute relationship metrics.
        </CardContent>
      </Card>
    );
  }

  const sorted = [...graph.edges].sort((a, b) => b.mutual_engagement_score - a.mutual_engagement_score);

  return (
    <div>
      <h2 className="mb-3 text-lg font-semibold">Relationships</h2>
      <div className="flex flex-col gap-4">
        {sorted.map((edge) => (
          <Card key={`${edge.participant_a}-${edge.participant_b}`}>
            <CardHeader>
              <CardTitle className="text-base">
                {edge.participant_a} ↔ {edge.participant_b}
              </CardTitle>
            </CardHeader>
            <CardContent className="grid grid-cols-2 gap-3 pt-0 text-sm sm:grid-cols-4">
              <Metric label="Mutual engagement" value={edge.mutual_engagement_score} />
              <Metric label="Shared sessions" value={edge.conversation_frequency} />
              <Metric label="Support score" value={`${edge.support_score}%`} />
              <Metric label="Conflict score" value={`${edge.conflict_score}%`} />
              <Metric
                label={`${edge.participant_a} → ${edge.participant_b} replies`}
                value={edge.reply_count_a_to_b}
              />
              <Metric
                label={`${edge.participant_b} → ${edge.participant_a} replies`}
                value={edge.reply_count_b_to_a}
              />
              <Metric label="Longest conversation" value={`${edge.longest_conversation_messages} msgs`} />
              <Metric
                label="Mentions"
                value={`${edge.mentions_a_to_b} / ${edge.mentions_b_to_a}`}
              />
              {edge.shared_topics.length > 0 && (
                <div className="col-span-2 sm:col-span-4">
                  <p className="mb-1 text-xs text-muted-foreground">Shared topics</p>
                  <div className="flex flex-wrap gap-1.5">
                    {edge.shared_topics.map((t) => (
                      <Badge key={t.topic}>{t.topic} ({t.count})</Badge>
                    ))}
                  </div>
                </div>
              )}
              {edge.inside_jokes.length > 0 && (
                <div className="col-span-2 sm:col-span-4">
                  <p className="mb-1 text-xs text-muted-foreground">
                    Possible inside jokes (repeated phrases, worth a manual look)
                  </p>
                  <ul className="list-inside list-disc text-xs text-muted-foreground">
                    {edge.inside_jokes.map((j) => (
                      <li key={j.phrase}>
                        &ldquo;{j.phrase}&rdquo; — mentioned {j.count}×
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}

function Metric({ label, value }: { label: string; value: string | number }) {
  return (
    <div>
      <p className="text-xs text-muted-foreground">{label}</p>
      <p className="font-medium">{value}</p>
    </div>
  );
}
