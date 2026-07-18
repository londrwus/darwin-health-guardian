// Intro · Sign up — 1:1 from design-assets/exports/signup-v3.jsx (Paper artboard Y2-0).
// Outside AppShell: renders its own paper root. The iOS status bar + home
// indicator in the artboard are OS chrome and are not rendered here.
import { useState } from "react";
import type { CSSProperties } from "react";
import { useNavigate } from "react-router-dom";
import { motion, useReducedMotion } from "framer-motion";
import { api } from "../lib/api";
import { useSession } from "../store/useSession";
import { font, PillButton } from "../components/kit";
import { EASE_OUT, Reveal } from "../components/motion";

const labelStyle: CSSProperties = {
  boxSizing: "border-box",
  color: "#6B675F",
  display: "inline-block",
  fontFamily: font.mono,
  fontSize: 10,
  fontWeight: 600,
  letterSpacing: "0.08em",
  lineHeight: "12px",
};

const inputStyle: CSSProperties = {
  backgroundColor: "#FFFFFF",
  border: "1px solid #DDD8CF",
  borderRadius: 12,
  boxSizing: "border-box",
  color: "#1D1D1F",
  flexShrink: 0,
  fontFamily: font.body,
  fontSize: 15,
  height: 48,
  lineHeight: "20px",
  outline: "none",
  paddingInline: 14,
  width: "100%",
};

export default function SignUp() {
  const navigate = useNavigate();
  const reduced = useReducedMotion();
  const setUser = useSession((s) => s.setUser);
  const finishOnboarding = useSession((s) => s.finishOnboarding);

  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const submit = async () => {
    if (!name.trim() || submitting) return;
    setSubmitting(true);
    setError(null);
    try {
      const user = await api.createUser({
        name: name.trim(),
        phone_e164: phone.trim() || null,
        tz: Intl.DateTimeFormat().resolvedOptions().timeZone,
      });
      setUser({ userId: user.user_id, name: user.name, phone: user.phone_e164 });
      finishOnboarding();
      navigate("/connect");
    } catch {
      setError("We couldn't set that up. Please try again.");
      setSubmitting(false);
    }
  };

  return (
    <div
      style={{
        backgroundColor: "#F5F2EF",
        boxSizing: "border-box",
        display: "flex",
        flexDirection: "column",
        fontSynthesis: "none",
        minHeight: "100svh",
        MozOsxFontSmoothing: "grayscale",
        paddingBottom: "env(safe-area-inset-bottom)",
        paddingTop: "env(safe-area-inset-top)",
        position: "relative",
        WebkitFontSmoothing: "antialiased",
        maxWidth: 430,
        width: "100%",
      }}
    >
      {/* placeholder colour to match the artboard's #9A958B */}
      <style>{`.beacon-input::placeholder { color: #9A958B; opacity: 1; }`}</style>

      {/* Back row */}
      <Reveal order={0} style={{ boxSizing: "border-box", display: "flex", paddingInline: 20, paddingTop: 12 }}>
        <button
          type="button"
          onClick={() => navigate(-1)}
          style={{
            alignItems: "center",
            background: "none",
            border: "none",
            boxSizing: "border-box",
            cursor: "pointer",
            display: "flex",
            gap: 4,
            padding: 0,
          }}
        >
          <svg width="18" height="18" viewBox="0 0 18 18" xmlns="http://www.w3.org/2000/svg" style={{ flexShrink: 0 }}>
            <path d="M11 4.5L6.5 9L11 13.5" fill="none" stroke="#6B675F" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
          <div
            style={{
              boxSizing: "border-box",
              color: "#6B675F",
              display: "inline-block",
              fontFamily: font.body,
              fontSize: 13,
              lineHeight: "16px",
            }}
          >
            Back
          </div>
        </button>
      </Reveal>

      {/* Title */}
      <Reveal
        order={1}
        style={{
          boxSizing: "border-box",
          display: "flex",
          flexDirection: "column",
          gap: 6,
          paddingBottom: 20,
          paddingInline: 20,
          paddingTop: 22,
        }}
      >
        <div
          style={{
            boxSizing: "border-box",
            color: "#1D1D1F",
            display: "inline-block",
            fontFamily: font.display,
            fontSize: 28,
            fontWeight: 700,
            letterSpacing: "-0.02em",
            lineHeight: "34px",
          }}
        >
          Set up your Darwin
        </div>
        <div
          style={{
            boxSizing: "border-box",
            color: "#6B675F",
            display: "inline-block",
            fontFamily: font.body,
            fontSize: 13,
            lineHeight: "19px",
          }}
        >
          So your guardian knows who to call.
        </div>
      </Reveal>

      {/* Form card */}
      <Reveal order={2} style={{ boxSizing: "border-box", display: "flex", flexDirection: "column", paddingInline: 20 }}>
        <div
          style={{
            backgroundColor: "#FFFFFF",
            border: "1px solid #E8E4DD",
            borderRadius: 20,
            boxSizing: "border-box",
            display: "flex",
            flexDirection: "column",
            gap: 18,
            padding: 20,
          }}
        >
          <div style={{ boxSizing: "border-box", display: "flex", flexDirection: "column", gap: 8 }}>
            <label htmlFor="signup-name" style={labelStyle}>
              YOUR NAME
            </label>
            <input
              id="signup-name"
              className="beacon-input"
              type="text"
              autoComplete="name"
              placeholder="Sarah"
              value={name}
              onChange={(e) => setName(e.target.value)}
              style={inputStyle}
            />
          </div>
          <div style={{ boxSizing: "border-box", display: "flex", flexDirection: "column", gap: 8 }}>
            <label htmlFor="signup-phone" style={labelStyle}>
              MOBILE NUMBER
            </label>
            <input
              id="signup-phone"
              className="beacon-input"
              type="tel"
              autoComplete="tel"
              placeholder="+44 7700 900123"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              style={inputStyle}
            />
            <div
              style={{
                boxSizing: "border-box",
                color: "#9A958B",
                display: "inline-block",
                fontFamily: font.body,
                fontSize: 11.5,
                lineHeight: "15px",
              }}
            >
              We only call to check on you — never to sell.
            </div>
          </div>
        </div>
      </Reveal>

      <div style={{ boxSizing: "border-box", display: "flex", flexGrow: 1 }} />

      {/* Reassurance row */}
      <Reveal
        order={3}
        style={{
          alignItems: "center",
          boxSizing: "border-box",
          display: "flex",
          gap: 7,
          justifyContent: "center",
          paddingBottom: 14,
          paddingInline: 20,
        }}
      >
        <svg width="12" height="13" viewBox="0 0 12 13" xmlns="http://www.w3.org/2000/svg" style={{ flexShrink: 0 }}>
          <path d="M6 1.2L10.4 2.9V6.1C10.4 8.9 8.6 10.9 6 11.8C3.4 10.9 1.6 8.9 1.6 6.1V2.9L6 1.2Z" fill="none" stroke="#6B675F" strokeWidth="1.4" strokeLinejoin="round" />
          <path d="M4.3 6.3L5.5 7.5L7.8 5.2" fill="none" stroke="#6B675F" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
        <div
          style={{
            boxSizing: "border-box",
            color: "#6B675F",
            display: "inline-block",
            fontFamily: font.mono,
            fontSize: 9.5,
            fontWeight: 600,
            letterSpacing: "0.08em",
            lineHeight: "12px",
          }}
        >
          YOUR DATA STAYS YOURS · DELETE ANY TIME
        </div>
      </Reveal>

      {/* CTA */}
      <Reveal
        order={4}
        style={{
          boxSizing: "border-box",
          display: "flex",
          flexDirection: "column",
          gap: 10,
          paddingBottom: 44,
          paddingInline: 20,
        }}
      >
        {error && (
          <motion.div
            initial={reduced ? false : { opacity: 0, y: -6 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, ease: EASE_OUT }}
            style={{
              boxSizing: "border-box",
              color: "#1D1D1F",
              fontFamily: font.body,
              fontSize: 12,
              fontWeight: 600,
              lineHeight: "16px",
              textAlign: "center",
            }}
          >
            {error}
          </motion.div>
        )}
        <PillButton
          disabled={!name.trim() || submitting}
          onClick={submit}
          style={{ transition: "opacity 0.25s ease" }}
        >
          Create my Darwin
        </PillButton>
      </Reveal>
    </div>
  );
}
