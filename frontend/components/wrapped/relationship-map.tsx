"use client";

import { motion } from "framer-motion";
import { Card, CardContent } from "@/components/ui/card";
import { Reveal } from "@/components/wrapped/reveal";
import { asArray, asRecord, asString } from "@/components/wrapped/utils";
import type { RelationshipGraph } from "@/lib/api";

const NODE_COLORS = ["#8b3a62", "#3d2b56", "#1a1a2e", "#c2547a", "#5c3d7a", "#7a4a3d"];

function RelationshipGraphSvg({ graph }: { graph: RelationshipGraph }) {
  const size = 360;
  const center = size / 2;
  const radius = size * 0.36;
  const n = graph.nodes.length;
  if (n === 0) return null;

  const positions = graph.nodes.map((name, i) => {
    const angle = (i / n) * 2 * Math.PI - Math.PI / 2;
    return { name, x: center + radius * Math.cos(angle), y: center + radius * Math.sin(angle) };
  });
  const posByName = Object.fromEntries(positions.map((p) => [p.name, p]));

  const maxEngagement = Math.max(1, ...graph.edges.map((e) => e.mutual_engagement_score));

  return (
    <svg viewBox={`0 0 ${size} ${size}`} className="mx-auto h-auto w-full max-w-md">
      {graph.edges.map((e, i) => {
        const a = posByName[e.participant_a];
        const b = posByName[e.participant_b];
        if (!a || !b) return null;
        const strength = e.mutual_engagement_score / maxEngagement;
        return (
          <motion.line
            key={i}
            x1={a.x}
            y1={a.y}
            x2={b.x}
            y2={b.y}
            stroke="var(--muted-foreground)"
            strokeWidth={1 + strength * 4}
            strokeOpacity={0.15 + strength * 0.45}
            initial={{ pathLength: 0 }}
            whileInView={{ pathLength: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.8, delay: i * 0.05 }}
          />
        );
      })}
      {positions.map((p, i) => {
        const centrality = graph.centrality[p.name] ?? 0.5;
        const r = 10 + centrality * 14;
        return (
          <g key={p.name}>
            <circle cx={p.x} cy={p.y} r={r} fill={NODE_COLORS[i % NODE_COLORS.length]} />
            <text
              x={p.x}
              y={p.y + r + 14}
              textAnchor="middle"
              fontSize="11"
              fontWeight={600}
              fill="var(--foreground)"
            >
              {p.name}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

export function WrappedRelationshipMap({ data, graph }: { data: unknown; graph: RelationshipGraph | null }) {
  const rel = asRecord(data);
  const narrative = asString(rel.narrative);
  const pairs = asArray<{ pair?: [string, string]; description?: string }>(rel.pairs);

  return (
    <section className="mx-auto max-w-4xl px-6 py-20">
      <Reveal>
        <h2 className="mb-8 text-3xl font-bold sm:text-4xl">Who Talks to Who</h2>
      </Reveal>
      <div className="grid gap-8 sm:grid-cols-2">
        <Reveal>
          <Card>
            <CardContent className="p-4">{graph && <RelationshipGraphSvg graph={graph} />}</CardContent>
          </Card>
        </Reveal>
        <Reveal delay={0.1}>
          <div className="flex flex-col gap-4">
            {narrative && <p className="text-sm leading-relaxed text-muted-foreground">{narrative}</p>}
            {pairs.map((p, i) => (
              <div key={i} className="rounded-lg border border-border p-3">
                <p className="text-sm font-semibold">{p.pair?.join(" & ")}</p>
                <p className="mt-1 text-sm text-muted-foreground">{p.description}</p>
              </div>
            ))}
          </div>
        </Reveal>
      </div>
    </section>
  );
}
