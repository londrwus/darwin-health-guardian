// Plan — 1:1 implementation of design-assets/exports/plan-v3.jsx ("Plan v3 · Litmus").
// Live data from GET /plan/:id (+ steps series for goal progress bars).
import { useEffect, useRef, useState } from "react";
import type { CSSProperties } from "react";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { api, ApiError } from "../lib/api";
import type { Plan as PlanData } from "../lib/types";
import { longDate } from "../lib/format";
import { useSession } from "../store/useSession";
import { useCall } from "../store/useCall";
import { Screen, Header } from "../components/AppShell";
import Backstage from "../components/Backstage";
import { Card, Divider, PillButton, StatusTag, font } from "../components/kit";
import { GradientPanel, HeroEyebrow } from "../components/GradientPanel";
import { EASE_OUT, Reveal, revealDelay } from "../components/motion";

/** Backend PATCH merges top-level plan keys, so done-state persists in `done_actions`. */
type PlanWithDone = PlanData & { done_actions?: string[] };

const STEP_TARGET_RE = /([\d,]+)\s*steps/i;

type Phase = "loading" | "drafting" | "ready" | "empty" | "error";

export default function Plan() {
  const userId = useSession((s) => s.userId);
  const callNow = useCall((s) => s.callNow);

  const [backstageOpen, setBackstageOpen] = useState(false);
  const [phase, setPhase] = useState<Phase>("loading");
  const [plan, setPlan] = useState<PlanWithDone | null>(null);
  const [done, setDone] = useState<string[]>([]);
  const [stepsToday, setStepsToday] = useState<number | null>(null);
  const [attempt, setAttempt] = useState(0);
  // No plan yet → Darwin drafts one from data. Tried at most ONCE per user (no loops).
  const autoDraftTried = useRef<number | null>(null);

  useEffect(() => {
    if (!userId) return;
    let cancelled = false;
    setPhase("loading");
    setStepsToday(null);

    const showPlan = async (raw: PlanWithDone) => {
      // Normalise: a thin/odd plan payload must never crash the screen.
      const p: PlanWithDone = {
        ...raw,
        goals: Array.isArray(raw.goals) ? raw.goals : [],
        weekly_actions: Array.isArray(raw.weekly_actions)
          ? raw.weekly_actions
          : [],
      };
      setPlan(p);
      setDone(Array.isArray(p.done_actions) ? p.done_actions : []);
      setPhase("ready");
      // Only fetch steps when a goal actually names a step target — never invent progress.
      if (p.goals.some((g) => STEP_TARGET_RE.test(g))) {
        try {
          const s = await api.series(userId, "steps", 7);
          const latest = [...s.points].reverse().find((pt) => pt.value != null);
          if (!cancelled && latest?.value != null) {
            setStepsToday(Math.round(latest.value));
          }
        } catch {
          /* no series — show the goal without a bar */
        }
      }
    };

    api
      .plan(userId)
      .then((res) => {
        if (cancelled) return;
        void showPlan((res.plan ?? {}) as PlanWithDone);
      })
      .catch((e) => {
        if (cancelled) return;
        if (e instanceof ApiError && e.status === 404) {
          if (autoDraftTried.current === userId) {
            setPhase("empty");
            return;
          }
          autoDraftTried.current = userId;
          setPhase("drafting");
          api
            .buildPlanAuto(userId)
            .then((res) => {
              if (cancelled) return;
              void showPlan((res.plan ?? {}) as PlanWithDone);
            })
            .catch(() => {
              // Auto-draft failed (e.g. no data yet) — fall back to the manual empty state.
              if (!cancelled) setPhase("empty");
            });
        } else setPhase("error");
      });
    return () => {
      cancelled = true;
    };
  }, [userId, attempt]);

  const toggleAction = (action: string) => {
    if (!userId) return;
    const prev = done;
    const next = prev.includes(action)
      ? prev.filter((a) => a !== action)
      : [...prev, action];
    setDone(next); // optimistic
    api
      .patchPlan(userId, { done_actions: next } as Partial<PlanData>)
      .catch(() => setDone(prev));
  };

  return (
    <Screen>
      <Header title="Your plan" onTitleLongPress={() => setBackstageOpen(true)} />

      {phase === "error" && (
        <Reveal order={0}>
          <Card style={{ gap: 12 }}>
            <div
              style={{
                color: "#6B675F",
                fontFamily: font.body,
                fontSize: 13,
                lineHeight: "19px",
              }}
            >
              We couldn't load your plan. Please try again.
            </div>
            <PillButton variant="secondary" onClick={() => setAttempt((a) => a + 1)}>
              Try again
            </PillButton>
          </Card>
        </Reveal>
      )}

      {phase === "drafting" && (
        <Reveal order={0} style={{ paddingBottom: 10 }}>
          <Card style={{ gap: 8 }}>
            <div
              style={{
                color: "#1D1D1F",
                fontFamily: font.display,
                fontSize: 16,
                fontWeight: 600,
                letterSpacing: "-0.01em",
                lineHeight: "20px",
              }}
            >
              Darwin is drafting your plan from your data…
            </div>
            <div
              style={{
                color: "#6B675F",
                fontFamily: font.body,
                fontSize: 13,
                lineHeight: "19px",
              }}
            >
              This takes a few seconds.
            </div>
          </Card>
        </Reveal>
      )}

      {phase === "empty" && (
        <Reveal order={0} style={{ paddingBottom: 10 }}>
          <Card style={{ gap: 8 }}>
            <div
              style={{
                color: "#1D1D1F",
                fontFamily: font.display,
                fontSize: 16,
                fontWeight: 600,
                letterSpacing: "-0.01em",
                lineHeight: "20px",
              }}
            >
              No plan yet
            </div>
            <div
              style={{
                color: "#6B675F",
                fontFamily: font.body,
                fontSize: 13,
                lineHeight: "19px",
              }}
            >
              Your plan is written together on your welcome call. It takes about
              three minutes.
            </div>
          </Card>
        </Reveal>
      )}

      {phase === "ready" && plan && (
        <>
          {plan.auto_drafted && (
            <Reveal order={0} style={{ paddingBottom: 10 }}>
              <div
                style={{
                  color: "#9A958B",
                  fontFamily: font.body,
                  fontSize: 11.5,
                  lineHeight: "15px",
                }}
              >
                Drafted by Darwin from your health data — tweak anything on a
                call.
              </div>
            </Reveal>
          )}
          {plan.goals.length > 0 && (
            <Reveal order={0} style={{ paddingBottom: 10 }}>
              <Card style={{ gap: 10 }}>
                <div style={{ display: "flex" }}>
                  <StatusTag neutral label="YOUR GOALS" />
                </div>
                {plan.goals.map((goal, i) => (
                  <div key={goal} style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                    {i > 0 && <Divider />}
                    <GoalRow index={i} text={goal} stepsToday={stepsToday} />
                  </div>
                ))}
              </Card>
            </Reveal>
          )}

          {plan.weekly_actions.length > 0 && (
            <Reveal order={1} style={{ paddingBottom: 10 }}>
              <Card style={{ gap: 4, padding: "16px 20px" }}>
                <div
                  style={{
                    alignItems: "center",
                    display: "flex",
                    justifyContent: "space-between",
                  }}
                >
                  <div
                    style={{
                      color: "#1D1D1F",
                      fontFamily: font.display,
                      fontSize: 16,
                      fontWeight: 600,
                      letterSpacing: "-0.01em",
                      lineHeight: "20px",
                    }}
                  >
                    This week
                  </div>
                  <ProgressRing
                    done={plan.weekly_actions.filter((a) => done.includes(a)).length}
                    total={plan.weekly_actions.length}
                  />
                </div>
                {plan.weekly_actions.map((action) => (
                  <ChecklistRow
                    key={action}
                    label={action}
                    done={done.includes(action)}
                    onToggle={() => toggleAction(action)}
                  />
                ))}
              </Card>
            </Reveal>
          )}
        </>
      )}

      {(phase === "ready" || phase === "empty") && (
        <>
          <Reveal order={phase === "ready" ? 2 : 1} style={{ paddingBottom: 16 }}>
            <GradientPanel variant="plan" height={158} gap={8}>
              {plan && phase === "ready" && plan.review_date && (
                <HeroEyebrow>
                  NEXT CHECK-IN CALL · {longDate(plan.review_date).toUpperCase()}
                  {plan.call_prefs?.preferred_time
                    ? ` · ${plan.call_prefs.preferred_time}`
                    : ""}
                </HeroEyebrow>
              )}
              <div
                style={{
                  color: "#FFFFFF",
                  fontFamily: font.display,
                  fontSize: 18,
                  fontWeight: 600,
                  lineHeight: "23px",
                  position: "relative",
                }}
              >
                Anything on your mind? Don't wait.
              </div>
              <PillButton
                variant="onHero"
                height={44}
                onClick={() => userId && callNow(userId)}
                style={{ fontSize: 14, position: "relative" }}
              >
                <VoiceDotsIcon />
                Call my guardian now
              </PillButton>
            </GradientPanel>
          </Reveal>
          {plan &&
            phase === "ready" &&
            plan.call_prefs?.quiet_hours?.start &&
            plan.call_prefs.quiet_hours.end && (
              <Reveal
                order={3}
                style={{
                  color: "#9A958B",
                  fontFamily: font.body,
                  fontSize: 11.5,
                  lineHeight: "14px",
                  textAlign: "center",
                }}
              >
                We stay quiet {plan.call_prefs.quiet_hours.start} –{" "}
                {plan.call_prefs.quiet_hours.end}.
              </Reveal>
            )}
        </>
      )}

      <Backstage open={backstageOpen} onClose={() => setBackstageOpen(false)} />
    </Screen>
  );
}

/** One numbered goal row. Shows the steps progress bar only for goals with a real step target. */
function GoalRow({
  index,
  text,
  stepsToday,
}: {
  index: number;
  text: string;
  stepsToday: number | null;
}) {
  const reduced = useReducedMotion();
  const match = text.match(STEP_TARGET_RE);
  const target = match ? parseInt(match[1].replace(/,/g, ""), 10) : null;
  const showBar = target != null && target > 0 && stepsToday != null;
  const pct = showBar ? Math.round((stepsToday / target) * 100) : 0;

  const indexEl = (
    <div
      style={{
        color: "#9A958B",
        flexShrink: 0,
        fontFamily: font.mono,
        fontSize: 11,
        fontWeight: 600,
        lineHeight: "14px",
        width: 22,
      }}
    >
      {String(index + 1).padStart(2, "0")}
    </div>
  );
  const titleStyle = {
    color: "#1D1D1F",
    fontFamily: font.display,
    fontSize: 14.5,
    fontWeight: 600,
    lineHeight: "18px",
  } as const;

  if (!showBar) {
    return (
      <div style={{ alignItems: "center", display: "flex", gap: 12, width: "100%" }}>
        {indexEl}
        <div style={{ ...titleStyle, flexBasis: "0%", flexGrow: 1 }}>{text}</div>
      </div>
    );
  }

  const caption = {
    color: "#6B675F",
    fontFamily: font.mono,
    fontSize: 10,
    fontWeight: 500,
    letterSpacing: "0.08em",
    lineHeight: "12px",
  } as const;

  return (
    <div style={{ display: "flex", gap: 12, width: "100%" }}>
      {indexEl}
      <div
        style={{
          display: "flex",
          flexBasis: "0%",
          flexDirection: "column",
          flexGrow: 1,
          gap: 8,
        }}
      >
        <div style={titleStyle}>{text}</div>
        <div
          style={{
            backgroundColor: "#EBE7E0",
            borderRadius: 999,
            display: "flex",
            flexShrink: 0,
            height: 8,
            width: "100%",
          }}
        >
          {reduced ? (
            <div
              style={{
                backgroundColor: "#1D1D1F",
                borderRadius: 999,
                height: 8,
                width: `${Math.min(pct, 100)}%`,
              }}
            />
          ) : (
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${Math.min(pct, 100)}%` }}
              transition={{
                duration: 0.7,
                ease: EASE_OUT,
                delay: revealDelay(0) + 0.25,
              }}
              style={{
                backgroundColor: "#1D1D1F",
                borderRadius: 999,
                height: 8,
              }}
            />
          )}
        </div>
        <div style={{ display: "flex", justifyContent: "space-between", width: "100%" }}>
          <div style={caption}>
            {stepsToday.toLocaleString("en-GB")} / {target.toLocaleString("en-GB")}{" "}
            TODAY
          </div>
          <div style={caption}>{pct}%</div>
        </div>
      </div>
    </div>
  );
}

/** 46×46 progress ring — r=19, strokeWidth 5, circumference 119.4, -90° start.
 *  On mount the arc sweeps in after its card lands; later toggles retarget instantly. */
function ProgressRing({ done, total }: { done: number; total: number }) {
  const reduced = useReducedMotion();
  const settled = useRef(false);
  useEffect(() => {
    settled.current = true;
  }, []);
  const C = 119.4;
  const arc = total > 0 ? (done / total) * C : 0;
  if (reduced) {
    return (
      <svg width="46" height="46" viewBox="0 0 46 46" style={{ flexShrink: 0 }}>
        <circle cx="23" cy="23" r="19" fill="none" stroke="#EBE7E0" strokeWidth="5" />
        <circle
          cx="23"
          cy="23"
          r="19"
          transform="rotate(-90 23 23)"
          fill="none"
          stroke="#1D1D1F"
          strokeWidth="5"
          strokeLinecap="round"
          strokeDasharray={`${arc} ${C}`}
        />
        <text
          x="23"
          y="27"
          fontFamily="JetBrains Mono"
          fontSize="10"
          fontWeight="600"
          textAnchor="middle"
          fill="#1D1D1F"
        >
          {done}/{total}
        </text>
      </svg>
    );
  }
  const enterDelay = settled.current ? 0 : revealDelay(1) + 0.25;
  return (
    <svg width="46" height="46" viewBox="0 0 46 46" style={{ flexShrink: 0 }}>
      <circle cx="23" cy="23" r="19" fill="none" stroke="#EBE7E0" strokeWidth="5" />
      <motion.circle
        cx="23"
        cy="23"
        r="19"
        transform="rotate(-90 23 23)"
        fill="none"
        stroke="#1D1D1F"
        strokeWidth="5"
        strokeLinecap="round"
        strokeDasharray={`${C} ${C}`}
        initial={{ strokeDashoffset: C }}
        animate={{ strokeDashoffset: C - arc }}
        transition={{ duration: 0.7, ease: EASE_OUT, delay: enterDelay }}
      />
      <motion.text
        x="23"
        y="27"
        fontFamily="JetBrains Mono"
        fontSize="10"
        fontWeight="600"
        textAnchor="middle"
        fill="#1D1D1F"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.4, ease: EASE_OUT, delay: enterDelay }}
      >
        {done}/{total}
      </motion.text>
    </svg>
  );
}

/** Checklist row: 22px circle checkbox + Inter 13.5 label (struck grey when done). */
function ChecklistRow({
  label,
  done,
  onToggle,
}: {
  label: string;
  done: boolean;
  onToggle: () => void;
}) {
  const reduced = useReducedMotion();
  const labelStyle: CSSProperties = done
    ? {
        color: "#9A958B",
        fontFamily: font.body,
        fontSize: 13.5,
        lineHeight: "18px",
        textDecoration: "line-through 1px",
        textUnderlinePosition: "from-font",
      }
    : {
        color: "#1D1D1F",
        fontFamily: font.body,
        fontSize: 13.5,
        lineHeight: "18px",
      };
  return (
    <button
      type="button"
      aria-pressed={done}
      onClick={onToggle}
      style={{
        alignItems: "center",
        background: "none",
        border: "none",
        cursor: "pointer",
        display: "flex",
        gap: 12,
        minHeight: 40,
        padding: 0,
        textAlign: "left",
        width: "100%",
      }}
    >
      {done ? (
        <div
          style={{
            alignItems: "center",
            backgroundColor: "#1D1D1F",
            borderRadius: 999,
            display: "flex",
            flexShrink: 0,
            height: 22,
            justifyContent: "center",
            width: 22,
          }}
        >
          {reduced ? (
            <svg width="11" height="9" viewBox="0 0 11 9" style={{ flexShrink: 0 }}>
              <path
                d="M1.5 4.5 L4 7 L9.5 1.5"
                fill="none"
                stroke="#FFFFFF"
                strokeWidth="1.6"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
          ) : (
            <AnimatePresence>
              <motion.svg
                key="check"
                width="11"
                height="9"
                viewBox="0 0 11 9"
                style={{ flexShrink: 0 }}
                initial={{ opacity: 0, scale: 0.5 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.5 }}
                transition={{ type: "spring", stiffness: 420, damping: 24 }}
              >
                <path
                  d="M1.5 4.5 L4 7 L9.5 1.5"
                  fill="none"
                  stroke="#FFFFFF"
                  strokeWidth="1.6"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </motion.svg>
            </AnimatePresence>
          )}
        </div>
      ) : (
        <div
          style={{
            backgroundColor: "#FFFFFF",
            border: "1.5px solid #CFC9BF",
            borderRadius: 999,
            boxSizing: "border-box",
            flexShrink: 0,
            height: 22,
            width: 22,
          }}
        />
      )}
      {reduced ? (
        <span style={labelStyle}>{label}</span>
      ) : (
        <motion.span
          key={done ? "done" : "todo"}
          initial={{ opacity: 0.35 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.35, ease: EASE_OUT }}
          style={labelStyle}
        >
          {label}
        </motion.span>
      )}
    </button>
  );
}

/** Small voice-dots icon on the white hero CTA (16×12, viewBox 18×14). */
function VoiceDotsIcon() {
  return (
    <svg width="16" height="12" viewBox="0 0 18 14" style={{ flexShrink: 0 }}>
      <circle cx="9" cy="7" r="2" fill="#1D1D1F" />
      <path
        d="M5.8 3.8 a4.6 4.6 0 0 0 0 6.4"
        fill="none"
        stroke="#1D1D1F"
        strokeWidth="1.3"
        strokeLinecap="round"
        style={{ opacity: 0.75 }}
      />
      <path
        d="M12.2 3.8 a4.6 4.6 0 0 1 0 6.4"
        fill="none"
        stroke="#1D1D1F"
        strokeWidth="1.3"
        strokeLinecap="round"
        style={{ opacity: 0.75 }}
      />
    </svg>
  );
}
