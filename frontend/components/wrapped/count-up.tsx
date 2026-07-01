"use client";

import { useEffect, useRef, useState } from "react";
import { useInView } from "framer-motion";

/** Animates from 0 to a target number once it scrolls into view. Non-numeric values render as-is. */
export function CountUp({ value, duration = 1.2 }: { value: string | number; duration?: number }) {
  const ref = useRef<HTMLSpanElement>(null);
  const inView = useInView(ref, { once: true, margin: "-40px" });
  const [display, setDisplay] = useState(0);

  const numeric = typeof value === "number" ? value : parseFloat(value);
  const isNumeric = !isNaN(numeric) && typeof value !== "boolean";

  useEffect(() => {
    if (!inView || !isNumeric) return;
    const start = performance.now();
    let frame: number;
    const tick = (now: number) => {
      const progress = Math.min((now - start) / (duration * 1000), 1);
      setDisplay(Math.round(numeric * progress));
      if (progress < 1) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [inView, isNumeric, numeric, duration]);

  return <span ref={ref}>{isNumeric ? display.toLocaleString() : String(value)}</span>;
}
