"use client";

import { Reveal } from "@/components/wrapped/reveal";
import { Card, CardContent } from "@/components/ui/card";
import { asArray, asRecord, asString } from "@/components/wrapped/utils";

export function WrappedPredictions({ data }: { data: unknown }) {
  const predictions = asArray<unknown>(data).map((p) => asRecord(p));

  return (
    <section className="mx-auto max-w-3xl px-6 py-20">
      <Reveal>
        <p className="mb-2 text-sm font-semibold uppercase tracking-wide text-[#c2547a]">Take With a Grain of Salt</p>
        <h2 className="mb-8 text-3xl font-bold sm:text-4xl">Predictions</h2>
      </Reveal>
      <div className="flex flex-col gap-4">
        {predictions.map((p, i) => {
          const text = asString(p.prediction ?? p.text);
          return (
            <Reveal key={i} delay={i * 0.07}>
              <Card>
                <CardContent className="p-5 text-sm leading-relaxed">{text}</CardContent>
              </Card>
            </Reveal>
          );
        })}
      </div>
    </section>
  );
}
