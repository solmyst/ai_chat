"use client";

import { Reveal } from "@/components/wrapped/reveal";
import { asArray, asRecord, asString } from "@/components/wrapped/utils";

export function WrappedTimeline({ data }: { data: unknown }) {
  const events = asArray<unknown>(data).map((e) => asRecord(e));

  return (
    <section className="mx-auto max-w-3xl px-6 py-20">
      <Reveal>
        <h2 className="mb-8 text-3xl font-bold sm:text-4xl">The Timeline</h2>
      </Reveal>
      <div className="relative border-l border-border pl-6">
        {events.map((e, i) => {
          const period = asString(e.period ?? e.date);
          const title = asString(e.title);
          const narrative = asString(e.narrative ?? e.description);
          return (
            <Reveal key={i} delay={i * 0.06}>
              <div className="relative mb-8 last:mb-0">
                <span className="absolute -left-[29px] top-1.5 h-3 w-3 rounded-full bg-[#c2547a]" />
                {period && (
                  <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-muted-foreground">
                    {period}
                  </p>
                )}
                {title && <p className="mb-1 text-lg font-semibold">{title}</p>}
                <p className="text-sm leading-relaxed text-muted-foreground">{narrative}</p>
              </div>
            </Reveal>
          );
        })}
      </div>
    </section>
  );
}
