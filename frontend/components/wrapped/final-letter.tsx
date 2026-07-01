"use client";

import { Reveal } from "@/components/wrapped/reveal";
import { asString } from "@/components/wrapped/utils";

export function WrappedFinalLetter({ data }: { data: unknown }) {
  const text = asString(data);
  const paragraphs = text.split(/\n{2,}/).filter(Boolean);

  return (
    <section className="mx-auto max-w-2xl px-6 py-24 text-center">
      <Reveal>
        <p className="mb-6 text-sm font-semibold uppercase tracking-wide text-[#c2547a]">One Last Thing</p>
      </Reveal>
      <div className="flex flex-col gap-5">
        {paragraphs.map((p, i) => (
          <Reveal key={i} delay={i * 0.1}>
            <p className="text-lg leading-relaxed italic text-foreground/90">{p}</p>
          </Reveal>
        ))}
      </div>
    </section>
  );
}
