import { Reveal } from "@/components/wrapped/reveal";

export function WrappedExecutiveSummary({ data }: { data: unknown }) {
  const text = typeof data === "string" ? data : "";
  const paragraphs = text.split(/\n{2,}/).filter(Boolean);

  return (
    <section className="mx-auto max-w-2xl px-6 py-20">
      <Reveal>
        <p className="mb-6 text-xs font-semibold uppercase tracking-[0.25em] text-muted-foreground">
          The Read
        </p>
      </Reveal>
      <div className="flex flex-col gap-6">
        {paragraphs.map((p, i) => (
          <Reveal key={i} delay={i * 0.05}>
            <p
              className={
                i === 0
                  ? "text-2xl font-medium leading-snug sm:text-3xl"
                  : "text-base leading-relaxed text-muted-foreground sm:text-lg"
              }
            >
              {p}
            </p>
          </Reveal>
        ))}
      </div>
    </section>
  );
}
