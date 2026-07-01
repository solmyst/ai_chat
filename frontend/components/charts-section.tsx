"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { ChatAnalytics, TopicsResult } from "@/lib/api";

const COLORS = ["#171717", "#737373", "#a3a3a3", "#525252", "#0a0a0a", "#8a8a8a"];

export function ChartsSection({ analytics, topics }: { analytics: ChatAnalytics; topics: TopicsResult }) {
  const messageCountData = analytics.participants.map((p) => ({
    name: p.name,
    messages: p.total_messages,
  }));

  const hourlyData = Array.from({ length: 24 }, (_, hour) => {
    const entry: Record<string, number | string> = { hour: `${hour}:00` };
    for (const p of analytics.participants) {
      entry[p.name] = p.hourly_distribution[String(hour)] ?? 0;
    }
    return entry;
  });

  const topicTimeseries = topics.timeseries.map((point) => ({ month: point.month, ...point.counts }));
  const topTopicNames = topics.topics.slice(0, 5).map((t) => t.topic);

  return (
    <div className="grid gap-4 sm:grid-cols-2">
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Messages per participant</CardTitle>
        </CardHeader>
        <CardContent className="h-64 pt-0">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={messageCountData}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="messages" fill="var(--primary)" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Activity by hour</CardTitle>
        </CardHeader>
        <CardContent className="h-64 pt-0">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={hourlyData}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
              <XAxis dataKey="hour" tick={{ fontSize: 10 }} interval={2} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip />
              <Legend wrapperStyle={{ fontSize: 12 }} />
              {analytics.participants.map((p, i) => (
                <Line
                  key={p.name}
                  type="monotone"
                  dataKey={p.name}
                  stroke={COLORS[i % COLORS.length]}
                  strokeWidth={2}
                  dot={false}
                />
              ))}
            </LineChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      {topicTimeseries.length > 0 && (
        <Card className="sm:col-span-2">
          <CardHeader>
            <CardTitle className="text-base">Topics over time</CardTitle>
          </CardHeader>
          <CardContent className="h-64 pt-0">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={topicTimeseries}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                <XAxis dataKey="month" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} allowDecimals={false} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                {topTopicNames.map((topic, i) => (
                  <Line
                    key={topic}
                    type="monotone"
                    dataKey={topic}
                    stroke={COLORS[i % COLORS.length]}
                    strokeWidth={2}
                    dot={false}
                  />
                ))}
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
