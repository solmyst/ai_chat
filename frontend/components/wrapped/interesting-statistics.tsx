"use client";

import { Reveal } from "@/components/wrapped/reveal";
import { CountUp } from "@/components/wrapped/count-up";
import { asArray, asRecord, asString } from "@/components/wrapped/utils";

export function WrappedInterestingStatistics({ data }: { data: unknown }) {
  const stats = asArray<unknown>(data).map((s) => asRecord(s));

  return (
    <section className="mx-auto max-w-4xl px-6 py-20">
      <Reveal>
        <h2 className="mb-8 text-3xl font-bold sm:text-4xl">Numbers Worth Knowing</h2>
      </Reveal>
      <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        {stats.map((s, i) => {
          const value = s.value as string | number | undefined;
          const label = asString(s.label);
          return (
            <Reveal key={i} delay={i * 0.06}>
              <div className="rounded-xl border border-border p-5">
                <p className="text-3xl font-bold text-[#8b3a62]">
                  {typeof value === "number" ? <CountUp value={value} /> : value}
                </p>
                <p className="mt-1 text-sm text-muted-foreground">{label}</p>
              </div>
            </Reveal>
          );
        })}
      </div>
    </section>
  );
}
