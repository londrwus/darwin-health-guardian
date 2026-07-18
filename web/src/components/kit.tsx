// v3 "Litmus" shared kit — values verbatim from design-assets/exports/STYLE-GUIDE.md.
// Inline styles mirror the Paper JSX exactly (1:1 export fidelity beats utility classes here).
import { motion } from "framer-motion";
import type { CSSProperties, ReactNode } from "react";
import type { RiskLevel } from "../lib/types";
import { RISK_COLOR, RISK_TEXT, RISK_TINT } from "../lib/format";

export const font = {
  display: '"Instrument Sans", system-ui, sans-serif',
  mono: '"JetBrains Mono", system-ui, sans-serif',
  body: '"Inter", system-ui, sans-serif',
};

/** Page title — Instrument Sans 28/34 700 -0.02em */
export function PageTitle({ children }: { children: ReactNode }) {
  return (
    <h1
      style={{
        margin: 0,
        color: "#1D1D1F",
        fontFamily: font.display,
        fontSize: 28,
        fontWeight: 700,
        letterSpacing: "-0.02em",
        lineHeight: "34px",
      }}
    >
      {children}
    </h1>
  );
}

/** White card: radius 20, 1px #E8E4DD, padding 20 (350px column width comes from the screen). */
export function Card({
  children,
  style,
  onClick,
  subdued = false,
}: {
  children: ReactNode;
  style?: CSSProperties;
  onClick?: () => void;
  subdued?: boolean;
}) {
  return (
    <div
      onClick={onClick}
      style={{
        backgroundColor: subdued ? "#FBFAF8" : "#FFFFFF",
        border: `1px solid ${subdued ? "#DDD8CF" : "#E8E4DD"}`,
        borderRadius: 20,
        boxSizing: "border-box",
        display: "flex",
        flexDirection: "column",
        padding: 20,
        width: "100%",
        ...style,
      }}
    >
      {children}
    </div>
  );
}

/** Status tag: 6px dot + JetBrains Mono 9.5/600 0.08em uppercase on a 10% tint. */
export function StatusTag({
  level,
  label,
  neutral = false,
}: {
  level?: RiskLevel;
  label: string;
  neutral?: boolean;
}) {
  const bg = neutral ? "#EBE7E0" : level ? RISK_TINT[level] : "#EBE7E0";
  const color = neutral ? "#6B675F" : level ? RISK_TEXT[level] : "#6B675F";
  return (
    <div
      style={{
        alignItems: "center",
        backgroundColor: bg,
        borderRadius: 7,
        boxSizing: "border-box",
        display: "flex",
        flexShrink: 0,
        gap: 6,
        padding: "5px 9px",
      }}
    >
      {!neutral && level && (
        <div
          style={{
            backgroundColor: RISK_COLOR[level],
            borderRadius: 999,
            flexShrink: 0,
            height: 6,
            width: 6,
          }}
        />
      )}
      <div
        style={{
          color,
          fontFamily: font.mono,
          fontSize: 9.5,
          fontWeight: 600,
          letterSpacing: "0.08em",
          lineHeight: "12px",
          whiteSpace: "nowrap",
        }}
      >
        {label}
      </div>
    </div>
  );
}

/** Black pill CTA (46px) / white secondary variant. */
export function PillButton({
  children,
  onClick,
  variant = "primary",
  disabled = false,
  height = 46,
  style,
}: {
  children: ReactNode;
  onClick?: () => void;
  variant?: "primary" | "secondary" | "onHero";
  disabled?: boolean;
  height?: number;
  style?: CSSProperties;
}) {
  const base: CSSProperties =
    variant === "primary"
      ? { backgroundColor: "#1D1D1F", color: "#FFFFFF", border: "none" }
      : variant === "onHero"
        ? { backgroundColor: "#FFFFFF", color: "#1D1D1F", border: "none" }
        : {
            backgroundColor: "#FFFFFF",
            color: "#1D1D1F",
            border: "1px solid #DDD8CF",
          };
  return (
    <motion.button
      type="button"
      onClick={onClick}
      disabled={disabled}
      whileTap={disabled ? undefined : { scale: 0.97 }}
      transition={{ type: "spring", stiffness: 500, damping: 30 }}
      style={{
        ...base,
        alignItems: "center",
        borderRadius: 999,
        cursor: disabled ? "default" : "pointer",
        display: "flex",
        flexShrink: 0,
        gap: 8,
        height,
        justifyContent: "center",
        fontFamily: font.display,
        fontSize: 14.5,
        fontWeight: 600,
        lineHeight: "18px",
        opacity: disabled ? 0.5 : 1,
        width: "100%",
        ...style,
      }}
    >
      {children}
    </motion.button>
  );
}

/** Segmented range picker on the warm-grey track. */
export function SegmentedPicker<T extends string>({
  options,
  value,
  onChange,
}: {
  options: { value: T; label: string }[];
  value: T;
  onChange: (v: T) => void;
}) {
  return (
    <div
      style={{
        alignItems: "center",
        backgroundColor: "#EBE7E0",
        borderRadius: 999,
        display: "flex",
        gap: 2,
        padding: 2,
        width: "fit-content",
      }}
    >
      {options.map((o) => {
        const active = o.value === value;
        return (
          <button
            key={o.value}
            type="button"
            onClick={() => onChange(o.value)}
            style={{
              alignItems: "center",
              backgroundColor: "transparent",
              border: "1px solid transparent",
              borderRadius: 999,
              color: active ? "#1D1D1F" : "#6B675F",
              cursor: "pointer",
              display: "flex",
              fontFamily: font.body,
              fontSize: 13,
              fontWeight: active ? 600 : 500,
              justifyContent: "center",
              lineHeight: "16px",
              padding: "7px 16px",
              position: "relative",
            }}
          >
            {active && (
              <motion.div
                layoutId="segment-active"
                transition={{ type: "spring", stiffness: 500, damping: 40 }}
                style={{
                  backgroundColor: "#FFFFFF",
                  border: "1px solid #E3DED5",
                  borderRadius: 999,
                  inset: -1,
                  position: "absolute",
                }}
              />
            )}
            <span style={{ position: "relative" }}>{o.label}</span>
          </button>
        );
      })}
    </div>
  );
}

/** Divider hairline inside cards. */
export function Divider() {
  return <div style={{ backgroundColor: "#F0EDE7", height: 1, width: "100%" }} />;
}

/** Mono citation link with external arrow — "BASED ON: …" */
export function CitationLink({ short, url }: { short: string; url: string }) {
  return (
    <a
      href={url}
      target="_blank"
      rel="noreferrer"
      style={{
        alignItems: "center",
        color: "#6B675F",
        display: "flex",
        gap: 6,
        textDecoration: "none",
        width: "fit-content",
      }}
    >
      <span
        style={{
          fontFamily: font.mono,
          fontSize: 10,
          fontWeight: 500,
          letterSpacing: "0.08em",
          lineHeight: "12px",
          textDecoration: "underline 1px",
          textUnderlinePosition: "from-font",
        }}
      >
        BASED ON: {(short ?? "").toUpperCase()}
      </span>
      <svg width="10" height="10" viewBox="0 0 10 10" style={{ flexShrink: 0 }}>
        <path
          d="M2.5 7.5 L7.5 2.5 M3.5 2.5 L7.5 2.5 L7.5 6.5"
          fill="none"
          stroke="#6B675F"
          strokeWidth="1.2"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    </a>
  );
}
