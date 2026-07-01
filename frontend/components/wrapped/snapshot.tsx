import { CountUp } from "@/components/wrapped/count-up";
import { Reveal } from "@/components/wrapped/reveal";
import { asArray, asRecord, asString } from "@/components/wrapped/utils";

interface Highlight {
  label?: string;
  value?: string | number;
  note?: string;
}

export function WrappedSnapshot({ data }: { data: unknown }) {
  const snapshot = asRecord(data);
  const highlights = asArray<Highlight>(snapshot.highlights);
  const narrative = asString(snapshot.narrative);

  return (
    <section className="mx-auto max-w-4xl px-6 py-20">
      <Reveal>
        <h2 className="mb-8 text-3xl font-bold sm:text-4xl">The Numbers</h2>
      </Reveal>
      <div className="grid gap-4 sm:grid-cols-2 md:grid-cols-3">
        {highlights.map((h, i) => (
          <Reveal key={i} delay={i * 0.06}>
            <div className="rounded-xl border border-border bg-card p-5">
              <p className="text-3xl font-bold sm:text-4xl">
                <CountUp value={h.value ?? ""} />
              </p>
              <p className="mt-1 text-sm font-medium text-muted-foreground">{h.label}</p>
              {h.note && <p className="mt-2 text-xs text-muted-foreground">{h.note}</p>}
            </div>
          </Reveal>
        ))}
      </div>
      {narrative && (
        <Reveal delay={0.2}>
          <p className="mt-8 text-base leading-relaxed text-muted-foreground">{narrative}</p>
        </Reveal>
      )}
    </section>
  );
}
