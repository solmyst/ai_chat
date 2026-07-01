"use client";

import { Reveal } from "@/components/wrapped/reveal";
import { Card, CardContent } from "@/components/ui/card";
import { asArray, asRecord, asString } from "@/components/wrapped/utils";

export function WrappedFunniestMoments({ data }: { data: unknown }) {
  const moments = asArray<unknown>(data).map((m) => asRecord(m));

  return (
    <section className="mx-auto max-w-3xl px-6 py-20">
      <Reveal>
        <p className="mb-2 text-sm font-semibold uppercase tracking-wide text-[#c2547a]">Peak Comedy</p>
        <h2 className="mb-8 text-3xl font-bold sm:text-4xl">Funniest Moments</h2>
      </Reveal>
      <div className="flex flex-col gap-4">
        {moments.map((m, i) => {
          const setup = asString(m.setup ?? m.context);
          const punchline = asString(m.punchline ?? m.quote ?? m.moment);
          return (
            <Reveal key={i} delay={i * 0.07}>
              <Card>
                <CardContent className="p-5">
                  {setup && <p className="mb-2 text-sm text-muted-foreground">{setup}</p>}
                  <p className="text-lg font-medium">&ldquo;{punchline}&rdquo;</p>
                </CardContent>
              </Card>
            </Reveal>
          );
        })}
      </div>
    </section>
  );
}
