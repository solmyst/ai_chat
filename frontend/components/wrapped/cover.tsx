"use client";

import { motion } from "framer-motion";
import { asArray, asRecord, asString } from "@/components/wrapped/utils";

export function WrappedCover({ data }: { data: unknown }) {
  const cover = asRecord(data);
  const title = asString(cover.title, "Your Chat, Wrapped");
  const tagline = asString(cover.tagline);
  const participants = asArray<string>(cover.participants);
  const period = asString(cover.period);

  return (
    <section className="relative flex min-h-[90vh] flex-col items-center justify-center overflow-hidden rounded-2xl bg-gradient-to-br from-[#1a1a2e] via-[#3d2b56] to-[#8b3a62] px-6 py-24 text-center text-white">
      <motion.div
        className="absolute inset-0 opacity-40"
        style={{
          backgroundImage:
            "radial-gradient(circle at 20% 20%, rgba(255,255,255,0.15), transparent 40%), radial-gradient(circle at 80% 70%, rgba(255,255,255,0.12), transparent 40%)",
        }}
        animate={{ opacity: [0.3, 0.5, 0.3] }}
        transition={{ duration: 6, repeat: Infinity, ease: "easeInOut" }}
      />
      <motion.p
        initial={{ opacity: 0 }}
        animate={{ opacity: 0.8 }}
        transition={{ delay: 0.2, duration: 0.6 }}
        className="relative z-10 text-sm font-medium uppercase tracking-[0.3em] text-white/70"
      >
        Wrapped
      </motion.p>
      <motion.h1
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.4, duration: 0.7 }}
        className="relative z-10 mt-4 max-w-3xl text-4xl font-bold leading-tight sm:text-6xl"
      >
        {title}
      </motion.h1>
      {tagline && (
        <motion.p
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.7, duration: 0.7 }}
          className="relative z-10 mt-6 max-w-xl text-lg text-white/85 sm:text-xl"
        >
          &ldquo;{tagline}&rdquo;
        </motion.p>
      )}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 1, duration: 0.7 }}
        className="relative z-10 mt-10 flex flex-wrap items-center justify-center gap-2"
      >
        {participants.map((name) => (
          <span key={name} className="rounded-full bg-white/15 px-4 py-1.5 text-sm font-medium backdrop-blur-sm">
            {name}
          </span>
        ))}
      </motion.div>
      {period && <p className="relative z-10 mt-4 text-sm text-white/60">{period}</p>}
    </section>
  );
}
