import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { ParticipantStats } from "@/lib/api";

function StatRow({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="flex justify-between border-b border-border py-1.5 text-sm last:border-0">
      <span className="text-muted-foreground">{label}</span>
      <span className="font-medium">{value}</span>
    </div>
  );
}

const HOUR_LABEL = (h: number | null) => (h === null ? "—" : `${h}:00`);

export function ParticipantCard({ stats }: { stats: ParticipantStats }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>{stats.name}</CardTitle>
        <div className="flex flex-wrap gap-1.5">
          {stats.typing_style.map((tag) => (
            <Badge key={tag}>{tag}</Badge>
          ))}
        </div>
      </CardHeader>
      <CardContent className="pt-0">
        <StatRow label="Messages" value={stats.total_messages} />
        <StatRow label="Avg. message length" value={`${stats.avg_message_length_chars} chars`} />
        <StatRow
          label="Avg. reply time"
          value={stats.avg_reply_time_minutes !== null ? `${stats.avg_reply_time_minutes} min` : "—"}
        />
        <StatRow label="Messages / day" value={stats.messages_per_day} />
        <StatRow label="Most active hour" value={HOUR_LABEL(stats.active_hour)} />
        <StatRow label="Most active day" value={stats.active_weekday ?? "—"} />
        <StatRow label="Questions asked" value={stats.questions_asked} />
        <StatRow label="Questions answered" value={stats.questions_answered} />
        <StatRow label="Conversation starts" value={stats.conversation_starts} />
        <StatRow label="Emojis used" value={stats.emoji_count} />
        <StatRow label="Links shared" value={stats.links_shared} />
        <StatRow label="Images / GIFs / voice notes" value={`${stats.image_count} / ${stats.gif_count} / ${stats.voice_note_count}`} />
        <StatRow label="Sentiment score" value={stats.sentiment_score} />
        <StatRow label="Longest streak" value={`${stats.longest_streak_days} days`} />
        <StatRow
          label="Longest silence"
          value={stats.longest_silence_hours !== null ? `${stats.longest_silence_hours} hrs` : "—"}
        />
      </CardContent>
    </Card>
  );
}
