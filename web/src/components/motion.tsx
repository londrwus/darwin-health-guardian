// Darwin motion language — calm, purposeful, top-to-bottom.
// Every screen section enters in reading order: fade + small slide down from
// above (y -14 → 0), 0.45s ease-out, 70ms stagger per `order` step.
// Respect prefers-reduced-motion everywhere.
import { motion, useReducedMotion } from "framer-motion";
import type { CSSProperties, ReactNode } from "react";

/** Seconds of delay for the n-th section — reuse inside charts so sub-elements
 *  land right after their section arrives. */
export function revealDelay(order: number): number {
  return order * 0.07;
}

export const EASE_OUT = [0.22, 1, 0.36, 1] as const;

/** Section entrance: fade + slide down-from-above, cascading top → bottom. */
export function Reveal({
  order = 0,
  children,
  style,
}: {
  order?: number;
  children: ReactNode;
  style?: CSSProperties;
}) {
  const reduced = useReducedMotion();
  if (reduced) return <div style={style}>{children}</div>;
  return (
    <motion.div
      initial={{ opacity: 0, y: -14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.45, ease: EASE_OUT, delay: revealDelay(order) }}
      style={style}
    >
      {children}
    </motion.div>
  );
}

/** Gentle pop for small elements (dots, tags, chips) after their section lands. */
export function Pop({
  delay = 0,
  children,
  style,
}: {
  delay?: number;
  children: ReactNode;
  style?: CSSProperties;
}) {
  const reduced = useReducedMotion();
  if (reduced) return <div style={style}>{children}</div>;
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.6 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ type: "spring", stiffness: 420, damping: 24, delay }}
      style={style}
    >
      {children}
    </motion.div>
  );
}
