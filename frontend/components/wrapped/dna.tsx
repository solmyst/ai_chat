"use client";

import { Reveal } from "@/components/wrapped/reveal";
import { Badge } from "@/components/ui/badge";
import { asArray, asRecord, asString } from "@/components/wrapped/utils";

export function WrappedDna({ data }: { data: unknown }) {
  const dna = asRecord(data);
  const name = asString(dna.name);
  const description = asString(dna.description);
  const traits = asArray<string>(dna.traits);

  return (
    <section className="mx-auto max-w-3xl px-6 py-20 text-center">
      <Reveal>
        <p className="mb-3 text-sm font-semibold uppercase tracking-wide text-[#c2547a]">
          If This Chat Were a Person
        </p>
      </Reveal>
      <Reveal delay={0.1}>
        <h2 className="mb-6 text-4xl font-bold sm:text-5xl">{name || "Conversation DNA"}</h2>
      </Reveal>
      {description && (
        <Reveal delay={0.2}>
          <p className="mx-auto mb-6 max-w-2xl text-lg leading-relaxed text-muted-foreground">{description}</p>
        </Reveal>
      )}
      {traits.length > 0 && (
        <Reveal delay={0.3}>
          <div className="flex flex-wrap justify-center gap-2">
            {traits.map((t, i) => (
              <Badge key={i}>
                {t}
              </Badge>
            ))}
          </div>
        </Reveal>
      )}
    </section>
  );
}
