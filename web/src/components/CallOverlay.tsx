// Full-screen dark call state — shown while Darwin rings the user's phone.
// Styled per the "Call · Guardian v3" artboard (ink bg, white waveform, End call pill).
import { motion, useReducedMotion } from "framer-motion";
import { useEffect, useState } from "react";
import { useCall } from "../store/useCall";
import { font } from "./kit";

// Waveform bars verbatim from the artboard SVG: [x, y, height, opacity].
const WAVE_BARS: [number, number, number, number][] = [
  [0, 10, 8, 0.35],
  [8, 7, 14, 0.7],
  [16, 9, 10, 0.35],
  [24, 4, 20, 1],
  [32, 1, 26, 0.7],
  [40, 5, 18, 1],
  [48, 8, 12, 0.35],
  [56, 3, 22, 0.7],
  [64, 6, 16, 1],
  [72, 9.5, 9, 0.35],
  [80, 2, 24, 1],
  [88, 7, 14, 0.7],
  [96, 4.5, 19, 1],
  [104, 1, 26, 0.7],
  [112, 8.5, 11, 0.35],
  [120, 6, 16, 0.7],
  [128, 3, 22, 1],
  [136, 10, 8, 0.35],
  [144, 7.5, 13, 0.7],
  [152, 1.5, 25, 1],
  [160, 5.5, 17, 0.7],
  [168, 9, 10, 0.35],
  [176, 6.5, 15, 0.7],
  [184, 10.5, 7, 0.35],
];

export default function CallOverlay() {
  const status = useCall((s) => s.status);
  const wouldCall = useCall((s) => s.wouldCall);
  const message = useCall((s) => s.message);
  const reset = useCall((s) => s.reset);
  const [seconds, setSeconds] = useState(0);
  const reduced = useReducedMotion();

  const visible = status === "dialing" || status === "ringing";

  useEffect(() => {
    if (!visible) {
      setSeconds(0);
      return;
    }
    const t = setInterval(() => setSeconds((s) => s + 1), 1000);
    return () => clearInterval(t);
  }, [visible]);

  if (status === "not_dialed" || status === "error") {
    // Friendly demo state — calling isn't configured, or the backend said no.
    // The store already swaps raw network errors ("Failed to fetch") for plain
    // English, so whatever message it holds is safe to show.
    const fallback =
      status === "error"
        ? "We couldn't start the call just now. Please try again in a moment."
        : "Calling isn't set up in this environment yet.";
    const text = message || fallback;
    return (
      <div
        role="alert"
        style={{
          backgroundColor: "#1D1D1F",
          borderRadius: 16,
          bottom: "calc(96px + env(safe-area-inset-bottom))",
          color: "#F5F2EF",
          fontFamily: font.body,
          fontSize: 13,
          left: "50%",
          lineHeight: "18px",
          maxWidth: 350,
          padding: "14px 18px",
          position: "fixed",
          transform: "translateX(-50%)",
          width: "calc(100% - 40px)",
          zIndex: 50,
        }}
        onClick={reset}
      >
        {text}
        {wouldCall && (
          <div
            style={{
              color: "#FFFFFFD9",
              fontFamily: font.mono,
              fontSize: 10,
              fontWeight: 600,
              letterSpacing: "0.08em",
              paddingTop: 6,
            }}
          >
            WOULD RING {wouldCall}
          </div>
        )}
      </div>
    );
  }

  if (!visible) return null;

  const mm = String(Math.floor(seconds / 60)).padStart(2, "0");
  const ss = String(seconds % 60).padStart(2, "0");

  return (
    <div
      role="dialog"
      aria-modal="true"
      style={{
        alignItems: "center",
        backgroundColor: "#1D1D1F",
        boxSizing: "border-box",
        display: "flex",
        flexDirection: "column",
        inset: 0,
        paddingTop: "env(safe-area-inset-top)",
        position: "fixed",
        zIndex: 60,
      }}
    >
      <div
        style={{
          alignItems: "center",
          boxSizing: "border-box",
          display: "flex",
          flexDirection: "column",
          flexGrow: 1,
          justifyContent: "center",
          paddingBottom: 56,
          width: "100%",
        }}
      >
        <div
          style={{
            alignItems: "center",
            backgroundColor: "#F5F2EF",
            borderRadius: 999,
            boxSizing: "border-box",
            display: "flex",
            flexShrink: 0,
            height: 76,
            justifyContent: "center",
            width: 76,
          }}
        >
          <svg width="24" height="24" viewBox="0 0 24 24" style={{ flexShrink: 0 }}>
            <circle cx="12" cy="12" r="11" fill="none" stroke="#1D1D1F" strokeWidth="1.5" />
            <circle cx="12" cy="12" r="5" fill="#1D1D1F" />
          </svg>
        </div>
        <div
          style={{
            alignItems: "center",
            boxSizing: "border-box",
            display: "flex",
            flexDirection: "column",
            gap: 8,
            paddingTop: 22,
          }}
        >
          <div
            style={{
              color: "#FFFFFF",
              fontFamily: font.display,
              fontSize: 20,
              fontWeight: 600,
              letterSpacing: "-0.01em",
              lineHeight: "26px",
            }}
          >
            Your guardian
          </div>
          <div
            style={{
              color: "#FFFFFFD9",
              fontFamily: font.mono,
              fontSize: 10,
              fontWeight: 600,
              letterSpacing: "0.12em",
              lineHeight: "12px",
            }}
          >
            {status === "dialing" ? "STARTING THE CALL" : "CALLING YOUR PHONE"} · {mm}:{ss}
          </div>
        </div>
        <div
          style={{
            alignItems: "center",
            boxSizing: "border-box",
            display: "flex",
            justifyContent: "center",
            paddingTop: 30,
          }}
        >
          <svg width="187" height="28" viewBox="0 0 187 28" style={{ flexShrink: 0 }}>
            {WAVE_BARS.map(([x, y, h, o], i) =>
              reduced ? (
                <rect
                  key={x}
                  x={x}
                  y={y}
                  width="3"
                  height={h}
                  rx="1.5"
                  fill="#FFFFFF"
                  opacity={o}
                />
              ) : (
                <motion.rect
                  key={x}
                  x={x}
                  y={y}
                  width="3"
                  height={h}
                  rx="1.5"
                  fill="#FFFFFF"
                  opacity={o}
                  animate={{ scaleY: [1, 1.55, 0.65, 1] }}
                  transition={{
                    duration: 1.15,
                    repeat: Infinity,
                    ease: "easeInOut",
                    delay: (i % 6) * 0.12,
                  }}
                  style={{ originX: "50%", originY: "50%" }}
                />
              ),
            )}
          </svg>
        </div>
        <div
          style={{
            boxSizing: "border-box",
            display: "flex",
            justifyContent: "center",
            maxWidth: 260,
            paddingTop: 30,
          }}
        >
          <div
            style={{
              color: "#FFFFFF",
              fontFamily: font.body,
              fontSize: 13,
              lineHeight: "19px",
              textAlign: "center",
            }}
          >
            {status === "ringing"
              ? "Your phone is ringing — answer and chat."
              : "Pick up to talk it through — or just say hi."}
          </div>
        </div>
      </div>
      <div
        style={{
          boxSizing: "border-box",
          display: "flex",
          flexDirection: "column",
          gap: 18,
          maxWidth: 390,
          paddingBottom: "calc(20px + env(safe-area-inset-bottom))",
          paddingInline: 20,
          width: "100%",
        }}
      >
        <button
          type="button"
          onClick={reset}
          style={{
            alignItems: "center",
            backgroundColor: "#FFFFFF",
            border: "none",
            borderRadius: 999,
            color: "#1D1D1F",
            cursor: "pointer",
            display: "flex",
            flexShrink: 0,
            fontFamily: font.display,
            fontSize: 14.5,
            fontWeight: 600,
            height: 46,
            justifyContent: "center",
            lineHeight: "18px",
          }}
        >
          End call
        </button>
        {/* Visual affordance only — speaker routing isn't wired up in the web demo. */}
        <div
          aria-hidden
          style={{
            alignItems: "center",
            display: "flex",
            gap: 7,
            justifyContent: "center",
          }}
        >
          <svg width="14" height="14" viewBox="0 0 14 14" style={{ flexShrink: 0 }}>
            <path
              d="M2 5.2H4.2L7.3 2.6V11.4L4.2 8.8H2V5.2Z"
              fill="none"
              stroke="#FFFFFFD9"
              strokeWidth="1.4"
              strokeLinejoin="round"
            />
            <path
              d="M9.6 4.8C10.9 6 10.9 8 9.6 9.2"
              fill="none"
              stroke="#FFFFFFD9"
              strokeWidth="1.4"
              strokeLinecap="round"
            />
          </svg>
          <div
            style={{
              color: "#FFFFFFD9",
              fontFamily: font.body,
              fontSize: 12.5,
              lineHeight: "16px",
            }}
          >
            Switch to speaker
          </div>
        </div>
      </div>
    </div>
  );
}
