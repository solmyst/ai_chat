"use client";

import { motion } from "framer-motion";
import { useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Reveal } from "@/components/wrapped/reveal";
import { asRecord } from "@/components/wrapped/utils";

interface Member {
  role?: string;
  communication_style?: string;
  personality?: string;
  contribution?: string;
  strengths?: string;
  weaknesses?: string;
  fun_observations?: string;
  signature_behavior?: string;
  favorite_emoji?: string;
  typical_reply_speed?: string;
  archetype?: string;
}

function CastCard({ name, member, delay }: { name: string; member: Member; delay: number }) {
  const [flipped, setFlipped] = useState(false);

  return (
    <Reveal delay={delay}>
      <button
        onClick={() => setFlipped((f) => !f)}
        className="relative h-80 w-full cursor-pointer text-left [perspective:1200px]"
        aria-label={`Toggle details for ${name}`}
      >
        <motion.div
          className="relative h-full w-full [transform-style:preserve-3d]"
          animate={{ rotateY: flipped ? 180 : 0 }}
          transition={{ duration: 0.5 }}
        >
          {/* Front */}
          <div className="absolute inset-0 flex flex-col justify-between rounded-xl border border-border bg-card p-5 [backface-visibility:hidden]">
            <div>
              <p className="text-2xl">{member.favorite_emoji || "💬"}</p>
              <h3 className="mt-3 text-xl font-bold">{name}</h3>
              {member.archetype && <Badge className="mt-2">{member.archetype}</Badge>}
            </div>
            <div>
              <p className="text-sm text-muted-foreground">{member.role}</p>
              <p className="mt-3 text-xs text-muted-foreground">Tap to flip</p>
            </div>
          </div>
          {/* Back */}
          <div className="absolute inset-0 flex flex-col gap-2 overflow-y-auto rounded-xl border border-border bg-card p-5 text-xs [backface-visibility:hidden] [transform:rotateY(180deg)]">
            <p className="text-sm font-bold">{name}</p>
            <Field label="Style" value={member.communication_style} />
            <Field label="Personality" value={member.personality} />
            <Field label="Strengths" value={member.strengths} />
            <Field label="Weaknesses" value={member.weaknesses} />
            <Field label="Signature move" value={member.signature_behavior} />
            <Field label="Reply speed" value={member.typical_reply_speed} />
            <Field label="Fun fact" value={member.fun_observations} />
          </div>
        </motion.div>
      </button>
    </Reveal>
  );
}

function Field({ label, value }: { label: string; value?: string }) {
  if (!value) return null;
  return (
    <p>
      <span className="font-semibold text-foreground">{label}:</span>{" "}
      <span className="text-muted-foreground">{value}</span>
    </p>
  );
}

export function WrappedCast({ data }: { data: unknown }) {
  const cast = asRecord(data);
  const entries = Object.entries(cast).filter(([, v]) => typeof v === "object" && v !== null);

  return (
    <section className="mx-auto max-w-5xl px-6 py-20">
      <Reveal>
        <h2 className="mb-2 text-3xl font-bold sm:text-4xl">Cast of Characters</h2>
        <p className="mb-8 text-sm text-muted-foreground">Tap a card to see the full profile.</p>
      </Reveal>
      <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {entries.map(([name, member], i) => (
          <CastCard key={name} name={name} member={member as Member} delay={i * 0.08} />
        ))}
      </div>
    </section>
  );
}
