// LLM output shape varies despite our schema guidance -- these helpers let
// every Wrapped section render *something* reasonable instead of crashing
// when a field is missing or a different shape than expected.

export function asString(v: unknown, fallback = ""): string {
  return typeof v === "string" ? v : fallback;
}

export function asArray<T = unknown>(v: unknown): T[] {
  return Array.isArray(v) ? (v as T[]) : [];
}

export function asRecord(v: unknown): Record<string, unknown> {
  return typeof v === "object" && v !== null && !Array.isArray(v) ? (v as Record<string, unknown>) : {};
}

export function asNumberOrString(v: unknown): string | number {
  if (typeof v === "number") return v;
  if (typeof v === "string") return v;
  return "";
}
