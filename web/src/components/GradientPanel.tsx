// Gradient hero panel — exact geometry from the Paper export: rounded 20 clip,
// oversized absolutely-positioned bg image, bottom-anchored relative children.
import type { CSSProperties, ReactNode } from "react";
import { font } from "./kit";
import timelineBg from "../assets/gradients/timeline.webp";
import todayBg from "../assets/gradients/today.webp";
import planBg from "../assets/gradients/plan.webp";
import callsBg from "../assets/gradients/calls.webp";

export type GradientVariant = "timeline" | "today" | "plan" | "calls";

/** Per-variant image placement — artboard geometry (350px panels) expressed
 *  relative to the panel width so wider panels (desktop phone column) stay
 *  fully covered with no tiling seam. */
const IMAGE: Record<
  GradientVariant,
  { src: string; style: CSSProperties; dark?: boolean }
> = {
  timeline: {
    src: timelineBg,
    style: { aspectRatio: "1", left: 0, top: -60, width: "100%" },
  },
  today: {
    src: todayBg,
    style: { aspectRatio: "1", left: 0, top: -80, width: "100%" },
  },
  plan: {
    src: planBg,
    style: { aspectRatio: "1", left: 0, top: -80, width: "100%" },
    dark: true,
  },
  calls: {
    // artboard: 560×560 at (-110, -180) on a 350 panel → 160% wide at -31.4%
    src: callsBg,
    style: { aspectRatio: "1", left: "-31.4%", top: -180, width: "160%" },
    dark: true,
  },
};

export function GradientPanel({
  variant,
  height,
  children,
  onClick,
  gap = 6,
}: {
  variant: GradientVariant;
  height: number;
  children: ReactNode;
  onClick?: () => void;
  gap?: number;
}) {
  const img = IMAGE[variant];
  return (
    <div
      onClick={onClick}
      style={{
        backgroundColor: img.dark ? "#1D1D1F" : undefined,
        borderRadius: 20,
        boxSizing: "border-box",
        cursor: onClick ? "pointer" : undefined,
        display: "flex",
        flexDirection: "column",
        flexShrink: 0,
        gap,
        height,
        justifyContent: "flex-end",
        overflow: "clip",
        padding: 18,
        position: "relative",
        width: "100%",
      }}
    >
      <div
        aria-hidden
        style={{
          backgroundImage: `url(${img.src})`,
          backgroundPosition: "50%",
          backgroundRepeat: "no-repeat",
          backgroundSize: "cover",
          position: "absolute",
          ...img.style,
        }}
      />
      {children}
    </div>
  );
}

/** Mono eyebrow line on a gradient panel. */
export function HeroEyebrow({ children }: { children: ReactNode }) {
  return (
    <div
      style={{
        color: "#FFFFFFD9",
        fontFamily: font.mono,
        fontSize: 10,
        fontWeight: 600,
        letterSpacing: "0.12em",
        lineHeight: "12px",
        position: "relative",
      }}
    >
      {children}
    </div>
  );
}

/** White headline on a gradient panel. */
export function HeroHeadline({
  children,
  size = 20,
}: {
  children: ReactNode;
  size?: number;
}) {
  return (
    <div
      style={{
        color: "#FFFFFF",
        fontFamily: font.display,
        fontSize: size,
        fontWeight: 600,
        letterSpacing: "-0.01em",
        lineHeight: `${Math.round(size * 1.3)}px`,
        position: "relative",
      }}
    >
      {children}
    </div>
  );
}
