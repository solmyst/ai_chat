"use client";

import { Reveal } from "@/components/wrapped/reveal";
import { Card, CardContent } from "@/components/ui/card";
import { asArray, asRecord, asString } from "@/components/wrapped/utils";

export function WrappedHiddenPatterns({ data }: { data: unknown }) {
  const patterns = asArray<unknown>(data).map((p) => asRecord(p));

  return (
    <section className="mx-auto max-w-4xl px-6 py-20">
      <Reveal>
        <p className="mb-2 text-sm font-semibold uppercase tracking-wide text-[#c2547a]">Things You Never Noticed</p>
        <h2 className="mb-8 text-3xl font-bold sm:text-4xl">Hidden Patterns</h2>
      </Reveal>
      <div className="grid gap-4 sm:grid-cols-2">
        {patterns.map((p, i) => {
          const title = asString(p.title);
          const detail = asString(p.detail ?? p.description);
          return (
            <Reveal key={i} delay={i * 0.08}>
              <Card>
                <CardContent className="p-5">
                  {title && <p className="mb-1 font-semibold">{title}</p>}
                  <p className="text-sm text-muted-foreground">{detail}</p>
                </CardContent>
              </Card>
            </Reveal>
          );
        })}
      </div>
    </section>
  );
}
