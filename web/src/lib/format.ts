// Plain-English formatting helpers. All user-facing copy stays reading-age ~11.
import type { RiskLevel } from "./types";

/** v3 Litmus status colours — dot/accent colour (from the Paper design). */
export const RISK_COLOR: Record<RiskLevel, string> = {
  green: "#16A34A",
  amber: "#D97706",
  red: "#DC2626",
};

/** Tinted tag backgrounds (v3 Litmus status tags; hex+alpha verbatim from the design). */
export const RISK_TINT: Record<RiskLevel, string> = {
  green: "#16A34A1A",
  amber: "#F99C001F",
  red: "#DC26261A",
};

/** Darker ink used for the uppercase tag text next to the dot. */
export const RISK_TEXT: Record<RiskLevel, string> = {
  green: "#166534",
  amber: "#92580A",
  red: "#A61B1B",
};

export const RISK_LABEL: Record<RiskLevel, string> = {
  green: "ALL CLEAR",
  amber: "KEEPING WATCH",
  red: "NEEDS A LOOK",
};

/** "2026-07-17" → "17 Jul" */
export function shortDate(iso: string): string {
  const d = new Date(`${iso}T00:00:00`);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleDateString("en-GB", { day: "numeric", month: "short" });
}

/** "2026-07-17" → "Friday 17 July" */
export function longDate(iso: string): string {
  const d = new Date(`${iso}T00:00:00`);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleDateString("en-GB", {
    weekday: "long",
    day: "numeric",
    month: "long",
  });
}

/** ISO timestamp → "17 Jul, 3:06 pm" (empty string for null). */
export function dateTime(iso: string | null): string {
  if (!iso) return "";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  const date = d.toLocaleDateString("en-GB", { day: "numeric", month: "short" });
  const time = d
    .toLocaleTimeString("en-GB", { hour: "numeric", minute: "2-digit", hour12: true })
    .replace(" ", "");
  return `${date}, ${time}`;
}

/** Pence → "£39.00" (GBP, always two decimals). */
export function pounds(pence: number): string {
  return `£${(pence / 100).toFixed(2)}`;
}

/** Milliseconds → the big "ready in X.Xs" display value. */
export function readySeconds(ms: number): string {
  return `${(ms / 1000).toFixed(1)}s`;
}

/** Round a metric value for display (1 decimal unless it's big like steps). */
export function metricValue(value: number, metric: string): string {
  if (metric === "steps") return Math.round(value).toLocaleString("en-GB");
  return value.toFixed(1);
}

/** Friendly stage line for the upload progress screen. */
export function uploadStageLine(stage: string): string {
  switch (stage) {
    case "unzip":
      return "Opening your export…";
    case "parse":
      return "Reading months of your health data…";
    case "features":
      return "Learning your usual patterns…";
    case "done":
      return "All done.";
    default:
      return "Working…";
  }
}
