"use client";

import { motion } from "framer-motion";
import { useState } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Reveal } from "@/components/wrapped/reveal";
import { asArray, asRecord, asString } from "@/components/wrapped/utils";

function AwardCard({ title, winner, basis, delay }: { title: string; winner: string; basis: string; delay: number }) {
  const [open, setOpen] = useState(false);
  return (
    <Reveal delay={delay}>
      <motion.button
        onClick={() => setOpen((o) => !o)}
        whileTap={{ scale: 0.97 }}
        className="w-full text-left"
        aria-label={`Reveal why ${winner} won ${title}`}
      >
        <Card className="border-[#8b3a62]/30 bg-gradient-to-br from-[#8b3a62]/10 to-transparent">
          <CardContent className="p-5">
            <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-[#c2547a]">{title}</p>
            <p className="mb-2 text-xl font-bold">{winner}</p>
            {open && basis && <p className="text-sm text-muted-foreground">{basis}</p>}
            {!open && <p className="text-xs text-muted-foreground">Tap to see why</p>}
          </CardContent>
        </Card>
      </motion.button>
    </Reveal>
  );
}

export function WrappedAwards({ data }: { data: unknown }) {
  const awards = asArray<unknown>(data).map((a) => asRecord(a));

  return (
    <section className="mx-auto max-w-5xl px-6 py-20">
      <Reveal>
        <h2 className="mb-8 text-3xl font-bold sm:text-4xl">The Awards</h2>
      </Reveal>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {awards.map((a, i) => (
          <AwardCard
            key={i}
            title={asString(a.title)}
            winner={asString(a.winner)}
            basis={asString(a.basis ?? a.reason)}
            delay={i * 0.06}
          />
        ))}
      </div>
    </section>
  );
}
