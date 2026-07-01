"use client";

import { Reveal } from "@/components/wrapped/reveal";
import { asArray, asRecord, asString } from "@/components/wrapped/utils";

export function WrappedAiInsights({ data }: { data: unknown }) {
  const insights = asArray<unknown>(data).map((s) => asRecord(s));

  return (
    <section className="mx-auto max-w-3xl px-6 py-20">
      <Reveal>
        <p className="mb-2 text-sm font-semibold uppercase tracking-wide text-[#c2547a]">The Why, Not Just the What</p>
        <h2 className="mb-8 text-3xl font-bold sm:text-4xl">AI Insights</h2>
      </Reveal>
      <div className="flex flex-col gap-6">
        {insights.map((s, i) => {
          const title = asString(s.title);
          const explanation = asString(s.explanation ?? s.detail);
          return (
            <Reveal key={i} delay={i * 0.07}>
              <div>
                {title && <p className="mb-1 text-lg font-semibold">{title}</p>}
                <p className="text-sm leading-relaxed text-muted-foreground">{explanation}</p>
              </div>
            </Reveal>
          );
        })}
      </div>
    </section>
  );
}
