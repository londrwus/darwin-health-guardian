// Intro · Welcome — 1:1 from design-assets/exports/welcome-v3.jsx (Paper artboard Z7-0).
// Outside AppShell: renders its own paper root. The iOS status bar + home
// indicator in the artboard are OS chrome and are not rendered here.
import { useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { api, ApiError } from "../lib/api";
import { useSession } from "../store/useSession";
import { font, PillButton } from "../components/kit";
import { EASE_OUT, Reveal } from "../components/motion";
import heroBg from "../assets/gradients/timeline.webp";

/** 3-slide hero carousel content. Slide 1 copy verbatim from the artboard. */
const SLIDES = [
  {
    headline: "We see it coming, before you feel it.",
    body: "Darwin watches your sleep, heart and breathing every night — and tells you early when something looks off.",
  },
  {
    headline: "A real call when something drifts.",
    body: "Your guardian rings you for a quick chat when your numbers slip — and you can ring it any time, day or night.",
  },
  {
    headline: "Backed by research, honest about limits.",
    body: "Every alert shows the study behind it. Darwin never diagnoses — if something is serious, it tells you who to call.",
  },
] as const;

/** Value rows under the hero — icons + copy verbatim from the artboard. */
function ValueRow({ icon, children }: { icon: React.ReactNode; children: string }) {
  return (
    <div style={{ alignItems: "center", boxSizing: "border-box", display: "flex", gap: 12 }}>
      <div
        style={{
          alignItems: "center",
          boxSizing: "border-box",
          display: "flex",
          flexShrink: 0,
          height: 22,
          justifyContent: "center",
          width: 22,
        }}
      >
        {icon}
      </div>
      <div
        style={{
          boxSizing: "border-box",
          color: "#1D1D1F",
          display: "inline-block",
          fontFamily: font.body,
          fontSize: 13.5,
          lineHeight: "18px",
        }}
      >
        {children}
      </div>
    </div>
  );
}

const watchIcon = (
  <svg width="18" height="18" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style={{ flexShrink: 0 }}>
    <circle cx="12" cy="12" r="6.2" fill="none" stroke="#6B675F" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
    <path d="M12 9.8v2.4l1.6 1.6" fill="none" stroke="#6B675F" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
    <path
      d="M15.7 16.9l-.3 3.3a1.8 1.8 0 0 1-1.8 1.6h-3.2a1.8 1.8 0 0 1-1.8-1.6l-.3-3.3m.01-9.8l.3-3.3A1.8 1.8 0 0 1 10.4 2.2h3.2a1.8 1.8 0 0 1 1.8 1.6l.3 3.3"
      fill="none"
      stroke="#6B675F"
      strokeWidth="1.5"
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  </svg>
);

const phoneIcon = (
  <svg width="18" height="18" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style={{ flexShrink: 0 }}>
    <path
      d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"
      fill="none"
      stroke="#6B675F"
      strokeWidth="1.5"
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  </svg>
);

/** Directional crossfade for the hero carousel text (custom = swipe direction). */
const slideVariants = {
  enter: (d: number) => ({ x: 16 * d, opacity: 0 }),
  center: { x: 0, opacity: 1 },
  exit: (d: number) => ({ x: -16 * d, opacity: 0 }),
};

const bookIcon = (
  <svg width="18" height="18" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style={{ flexShrink: 0 }}>
    <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z" fill="none" stroke="#6B675F" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
    <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h6z" fill="none" stroke="#6B675F" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

export default function Welcome() {
  const navigate = useNavigate();
  const reduced = useReducedMotion();
  const [slide, setSlide] = useState(0);
  const [direction, setDirection] = useState(1);
  const touchStartX = useRef<number | null>(null);
  const setUser = useSession((s) => s.setUser);
  const finishOnboarding = useSession((s) => s.finishOnboarding);
  const [signInOpen, setSignInOpen] = useState(false);
  const [signInPhone, setSignInPhone] = useState("");
  const [signInError, setSignInError] = useState<string | null>(null);
  const [signingIn, setSigningIn] = useState(false);

  const signIn = async () => {
    if (!signInPhone.trim() || signingIn) return;
    setSigningIn(true);
    setSignInError(null);
    try {
      const u = await api.lookupUser(signInPhone.trim());
      setUser({ userId: u.user_id, name: u.name, phone: u.phone_e164 });
      finishOnboarding();
      navigate("/today");
    } catch (e) {
      setSignInError(e instanceof ApiError ? e.message : "That didn't work — try again.");
    } finally {
      setSigningIn(false);
    }
  };

  const goTo = (next: number) => {
    setDirection(next > slide ? 1 : -1);
    setSlide(next);
  };

  const onTouchStart = (e: React.TouchEvent) => {
    touchStartX.current = e.touches[0].clientX;
  };
  const onTouchEnd = (e: React.TouchEvent) => {
    if (touchStartX.current === null) return;
    const dx = e.changedTouches[0].clientX - touchStartX.current;
    touchStartX.current = null;
    if (dx < -40) goTo(Math.min(slide + 1, SLIDES.length - 1));
    else if (dx > 40) goTo(Math.max(slide - 1, 0));
  };

  // Headline + body swap together; styles verbatim from the artboard.
  const slideText = (
    <>
      <div
        style={{
          boxSizing: "border-box",
          color: "#FFFFFF",
          display: "inline-block",
          fontFamily: font.display,
          fontSize: 28,
          fontWeight: 700,
          letterSpacing: "-0.02em",
          lineHeight: "34px",
          maxWidth: 280,
          position: "relative",
        }}
      >
        {SLIDES[slide].headline}
      </div>
      <div
        style={{
          boxSizing: "border-box",
          color: "#FFFFFF",
          display: "inline-block",
          fontFamily: font.body,
          fontSize: 13,
          lineHeight: "19px",
          maxWidth: 274,
          position: "relative",
        }}
      >
        {SLIDES[slide].body}
      </div>
    </>
  );
  const slideGroupStyle = {
    boxSizing: "border-box",
    display: "flex",
    flexDirection: "column",
    gap: 8,
    position: "relative",
  } as const;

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
      {/* Wordmark row */}
      <Reveal
        order={0}
        style={{
          alignItems: "center",
          boxSizing: "border-box",
          display: "flex",
          gap: 8,
          paddingBottom: 14,
          paddingInline: 20,
          paddingTop: 10,
        }}
      >
        <svg width="18" height="18" viewBox="0 0 18 18" xmlns="http://www.w3.org/2000/svg" style={{ flexShrink: 0 }}>
          <circle cx="9" cy="11.5" r="3" fill="#1D1D1F" />
          <path d="M4.7 8.2 C5.8 7 7.3 6.3 9 6.3 C10.7 6.3 12.2 7 13.3 8.2" fill="none" stroke="#1D1D1F" strokeWidth="1.5" strokeLinecap="round" />
          <path
            d="M2.6 5.4 C4.2 3.7 6.5 2.6 9 2.6 C11.5 2.6 13.8 3.7 15.4 5.4"
            fill="none"
            stroke="#1D1D1F"
            strokeWidth="1.5"
            strokeLinecap="round"
            style={{ opacity: 0.45 }}
          />
        </svg>
        <div
          style={{
            boxSizing: "border-box",
            color: "#1D1D1F",
            display: "inline-block",
            fontFamily: font.display,
            fontSize: 17,
            fontWeight: 700,
            letterSpacing: "-0.01em",
            lineHeight: "22px",
          }}
        >
          Darwin
        </div>
      </Reveal>

      <div style={{ boxSizing: "border-box", flexShrink: 0, height: 28 }} />

      {/* Gradient hero — 3-slide carousel (swipe or tap a dot) */}
      <Reveal order={1} style={{ boxSizing: "border-box", display: "flex", flexDirection: "column", paddingInline: 20 }}>
        <div
          onTouchStart={onTouchStart}
          onTouchEnd={onTouchEnd}
          style={{
            backgroundColor: "#1D1D1F",
            borderRadius: 20,
            boxSizing: "border-box",
            display: "flex",
            flexDirection: "column",
            flexShrink: 0,
            gap: 8,
            height: 360,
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
              backgroundImage: `url(${heroBg})`,
              backgroundPosition: "50%",
              backgroundSize: "cover",
              boxSizing: "border-box",
              height: 560,
              left: -105,
              position: "absolute",
              top: -110,
              width: 560,
            }}
          />
          <div
            style={{
              boxSizing: "border-box",
              color: "#FFFFFFD9",
              display: "inline-block",
              fontFamily: font.mono,
              fontSize: 10,
              fontWeight: 600,
              letterSpacing: "0.12em",
              lineHeight: "12px",
              position: "relative",
            }}
          >
            YOUR HEALTH GUARDIAN
          </div>
          {reduced ? (
            <div style={slideGroupStyle}>{slideText}</div>
          ) : (
            <AnimatePresence mode="popLayout" custom={direction} initial={false}>
              <motion.div
                key={slide}
                custom={direction}
                variants={slideVariants}
                initial="enter"
                animate="center"
                exit="exit"
                transition={{ duration: 0.28, ease: EASE_OUT }}
                style={slideGroupStyle}
              >
                {slideText}
              </motion.div>
            </AnimatePresence>
          )}
        </div>
      </Reveal>

      {/* Value rows */}
      <div
        style={{
          boxSizing: "border-box",
          display: "flex",
          flexDirection: "column",
          gap: 16,
          paddingInline: 20,
          paddingTop: 28,
        }}
      >
        <Reveal order={2}>
          <ValueRow icon={watchIcon}>Your watch and phone already know</ValueRow>
        </Reveal>
        <Reveal order={3}>
          <ValueRow icon={phoneIcon}>A real call when something drifts</ValueRow>
        </Reveal>
        <Reveal order={4}>
          <ValueRow icon={bookIcon}>Every alert backed by research</ValueRow>
        </Reveal>
      </div>

      {/* Carousel dots */}
      <Reveal
        order={5}
        style={{
          alignItems: "center",
          boxSizing: "border-box",
          display: "flex",
          gap: 7,
          justifyContent: "center",
          paddingTop: 28,
        }}
      >
        {SLIDES.map((_, i) =>
          reduced ? (
            <button
              key={i}
              type="button"
              aria-label={`Go to slide ${i + 1}`}
              onClick={() => goTo(i)}
              style={{
                backgroundColor: i === slide ? "#1D1D1F" : "#D9D3C9",
                border: "none",
                borderRadius: 999,
                boxSizing: "border-box",
                cursor: "pointer",
                flexShrink: 0,
                height: 6,
                padding: 0,
                width: 6,
              }}
            />
          ) : (
            <motion.button
              key={i}
              type="button"
              aria-label={`Go to slide ${i + 1}`}
              onClick={() => goTo(i)}
              animate={{
                backgroundColor: i === slide ? "#1D1D1F" : "#D9D3C9",
                scale: i === slide ? 1.3 : 1,
              }}
              transition={{ type: "spring", stiffness: 420, damping: 28 }}
              style={{
                backgroundColor: i === slide ? "#1D1D1F" : "#D9D3C9",
                border: "none",
                borderRadius: 999,
                boxSizing: "border-box",
                cursor: "pointer",
                flexShrink: 0,
                height: 6,
                padding: 0,
                width: 6,
              }}
            />
          ),
        )}
      </Reveal>

      {/* CTAs */}
      <div
        style={{
          boxSizing: "border-box",
          display: "flex",
          flexDirection: "column",
          gap: 10,
          paddingBottom: 24,
          paddingInline: 20,
          paddingTop: 24,
        }}
      >
        <Reveal order={6}>
          <PillButton onClick={() => navigate("/signup")}>Get started</PillButton>
        </Reveal>
        <Reveal order={7}>
          <PillButton variant="secondary" onClick={() => navigate("/connect")}>
            Try a demo person
          </PillButton>
        </Reveal>
        <Reveal order={8}>
          {!signInOpen ? (
            <button
              onClick={() => setSignInOpen(true)}
              style={{ background: "none", border: 0, color: "#6B675F", cursor: "pointer",
                       fontSize: 13, padding: 8, textDecoration: "underline", width: "100%", ...font }}
            >
              Already with Darwin? Sign in with your number
            </button>
          ) : (
            <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
              <input
                type="tel"
                autoFocus
                placeholder="+44 7… your mobile number"
                value={signInPhone}
                onChange={(e) => setSignInPhone(e.target.value)}
                onKeyDown={(e) => { if (e.key === "Enter") void signIn(); }}
                style={{ border: "1px solid #DDD9D0", borderRadius: 999, boxSizing: "border-box",
                         fontSize: 15, outline: "none", padding: "13px 18px", width: "100%", ...font }}
              />
              <PillButton onClick={() => void signIn()}>
                {signingIn ? "Finding your account…" : "Sign in"}
              </PillButton>
              {signInError && (
                <div style={{ color: "#B4231F", fontSize: 12, textAlign: "center", ...font }}>{signInError}</div>
              )}
            </div>
          )}
        </Reveal>
      </div>
    </div>
  );
}
