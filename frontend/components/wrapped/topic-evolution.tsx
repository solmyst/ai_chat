"use client";

import { Reveal } from "@/components/wrapped/reveal";
import { Badge } from "@/components/ui/badge";
import { asArray, asRecord, asString } from "@/components/wrapped/utils";

function Column({ title, items, tone }: { title: string; items: string[]; tone: string }) {
  if (items.length === 0) return null;
  return (
    <div>
      <p className="mb-2 text-sm font-semibold text-muted-foreground">{title}</p>
      <div className="flex flex-wrap gap-2">
        {items.map((t, i) => (
          <Badge key={i} className={tone}>
            {t}
          </Badge>
        ))}
      </div>
    </div>
  );
}

export function WrappedTopicEvolution({ data }: { data: unknown }) {
  const t = asRecord(data);
  const rising = asArray<string>(t.rising ?? t.became_dominant);
  const fading = asArray<string>(t.fading ?? t.disappeared);
  const returning = asArray<string>(t.returning);
  const narrative = asString(t.narrative);

  return (
    <section className="mx-auto max-w-4xl px-6 py-20">
      <Reveal>
        <h2 className="mb-2 text-3xl font-bold sm:text-4xl">What You Talked About (and Stopped)</h2>
      </Reveal>
      {narrative && (
        <Reveal delay={0.05}>
          <p className="mb-8 max-w-2xl text-sm leading-relaxed text-muted-foreground">{narrative}</p>
        </Reveal>
      )}
      <Reveal delay={0.1}>
        <div className="grid gap-6 sm:grid-cols-3">
          <Column title="Took Over" items={rising} tone="bg-[#8b3a62]/15 text-[#8b3a62] border-transparent" />
          <Column title="Faded Out" items={fading} tone="bg-muted text-muted-foreground border-transparent" />
          <Column title="Made a Comeback" items={returning} tone="bg-[#3d2b56]/15 text-[#3d2b56] border-transparent" />
        </div>
      </Reveal>
    </section>
  );
}
