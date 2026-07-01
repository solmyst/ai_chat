import { Reveal } from "@/components/wrapped/reveal";

export function WrappedStory({ data }: { data: unknown }) {
  const text = typeof data === "string" ? data : "";
  const paragraphs = text.split(/\n{2,}/).filter(Boolean);

  return (
    <section className="mx-auto max-w-2xl px-6 py-20">
      <Reveal>
        <p className="mb-6 text-xs font-semibold uppercase tracking-[0.25em] text-muted-foreground">
          The Story So Far
        </p>
      </Reveal>
      <div className="flex flex-col gap-5">
        {paragraphs.map((p, i) => (
          <Reveal key={i} delay={i * 0.05}>
            <p className="text-base leading-relaxed sm:text-lg">{p}</p>
          </Reveal>
        ))}
      </div>
    </section>
  );
}
