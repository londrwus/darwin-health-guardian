// Profile — 1:1 implementation of design-assets/exports/profile-v3.jsx ("Profile v3 · Litmus").
// Identity from the session (refreshed via GET /users/:id), call prefs from GET /plan/:id,
// model scorecard from GET /about/model. No nav tab is active here (pathname matches none).
import { useEffect, useState, type CSSProperties } from "react";
import { useNavigate } from "react-router-dom";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { api, ApiError } from "../lib/api";
import type { CallPrefs, ModelInfo, ModelMetaRulesOnly } from "../lib/types";
import { useSession } from "../store/useSession";
import { usePredictions } from "../store/usePredictions";
import { Screen, Header } from "../components/AppShell";
import Sheet from "../components/Sheet";
import { Card, Divider, PillButton, StatusTag, font } from "../components/kit";
import { EASE_OUT, Reveal, revealDelay } from "../components/motion";

/** Friendly names for the trained model targets (reading age ~11). */
const TARGET_LABELS: Record<string, string> = {
  illness_risk: "ILLNESS SIGNAL",
  cardio_drift: "HEART DRIFT",
  sleep_degradation: "SLEEP",
  recovery_burnout: "RECOVERY",
  mobility_decline: "MOVEMENT",
  cycle_phase_shift: "MONTHLY RHYTHM",
};

/** The three headline targets shown on the card itself. */
const CARD_TARGETS = ["illness_risk", "cardio_drift", "sleep_degradation"];

const NEXT_FREQUENCY: Record<string, string> = {
  weekly: "fortnightly",
  fortnightly: "monthly",
  monthly: "weekly",
};

function isRulesOnly(m: ModelInfo): m is ModelMetaRulesOnly {
  return "status" in m && m.status === "rules-only";
}

function targetLabel(key: string): string {
  return TARGET_LABELS[key] ?? key.replace(/_/g, " ").toUpperCase();
}

function score(auc: number): string {
  if (!Number.isFinite(auc)) return "—";
  return `${Math.round(auc * 100)} / 100`;
}

// ---- shared styles (values verbatim from the artboard JSX) ----

const rowLabelStyle: CSSProperties = {
  color: "#1D1D1F",
  fontFamily: font.body,
  fontSize: 13.5,
  lineHeight: "18px",
};

const rowValueStyle: CSSProperties = {
  color: "#6B675F",
  fontFamily: font.mono,
  fontSize: 12,
  fontWeight: 500,
  lineHeight: "16px",
};

const scoreLabelStyle: CSSProperties = {
  color: "#6B675F",
  fontFamily: font.mono,
  fontSize: 10,
  fontWeight: 500,
  letterSpacing: "0.08em",
  lineHeight: "12px",
};

const scoreValueStyle: CSSProperties = {
  color: "#1D1D1F",
  fontFamily: font.mono,
  fontSize: 10,
  fontWeight: 600,
  letterSpacing: "0.08em",
  lineHeight: "12px",
};

const cardTitleStyle: CSSProperties = {
  color: "#1D1D1F",
  fontFamily: font.display,
  fontSize: 16,
  fontWeight: 600,
  letterSpacing: "-0.01em",
  lineHeight: "21px",
};

const timeInputStyle: CSSProperties = {
  backgroundColor: "#FBFAF8",
  border: "1px solid #E3DED5",
  borderRadius: 12,
  boxSizing: "border-box",
  color: "#1D1D1F",
  fontFamily: font.mono,
  fontSize: 16,
  fontWeight: 500,
  lineHeight: "22px",
  padding: "10px 12px",
  width: "100%",
};

const timeInputLabelStyle: CSSProperties = {
  ...scoreLabelStyle,
  display: "block",
  paddingBottom: 6,
};

function Chevron() {
  return (
    <svg width="14" height="14" viewBox="0 0 14 14" style={{ flexShrink: 0 }}>
      <path
        d="M5.2 3.5 L8.7 7 L5.2 10.5"
        fill="none"
        stroke="#9A958B"
        strokeWidth="1.5"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

type Editor = "frequency-none" | "best" | "quiet" | "scorecard" | null;

export default function Profile() {
  const navigate = useNavigate();
  const reduced = useReducedMotion();
  const userId = useSession((s) => s.userId);
  const name = useSession((s) => s.name);
  const phone = useSession((s) => s.phone);
  const persona = useSession((s) => s.persona);
  const setUser = useSession((s) => s.setUser);
  const signOut = useSession((s) => s.signOut);
  const resetPredictions = usePredictions((s) => s.reset);

  const [prefs, setPrefs] = useState<CallPrefs | null>(null);
  const [planMissing, setPlanMissing] = useState(false);
  const [model, setModel] = useState<ModelInfo | null>(null);
  const [editor, setEditor] = useState<Editor>(null);
  const [bestTime, setBestTime] = useState("18:00");
  const [quietStart, setQuietStart] = useState("21:00");
  const [quietEnd, setQuietEnd] = useState("08:00");

  // Refresh name/phone/persona on mount — handles landing on /profile directly.
  useEffect(() => {
    if (!userId) return;
    let cancelled = false;
    api
      .getUser(userId)
      .then((u) => {
        if (cancelled) return;
        setUser({
          userId: u.user_id,
          name: u.name,
          phone: u.phone_e164,
          persona: u.persona,
        });
      })
      .catch(() => {
        /* keep the session copy */
      });
    return () => {
      cancelled = true;
    };
  }, [userId, setUser]);

  useEffect(() => {
    if (!userId) return;
    let cancelled = false;
    api
      .plan(userId)
      .then((res) => {
        if (cancelled) return;
        setPrefs(res.plan?.call_prefs ?? null);
        setPlanMissing(false);
      })
      .catch((e) => {
        if (cancelled) return;
        if (e instanceof ApiError && e.status === 404) setPlanMissing(true);
      });
    api
      .aboutModel()
      .then((m) => {
        if (!cancelled) setModel(m);
      })
      .catch(() => {
        /* card still shows its body copy */
      });
    return () => {
      cancelled = true;
    };
  }, [userId]);

  /** PATCH sends the WHOLE call_prefs object — backend merge is top-level only. */
  const savePrefs = (next: CallPrefs) => {
    if (!userId) return;
    const prev = prefs;
    setPrefs(next); // optimistic
    setEditor(null);
    api.patchPlan(userId, { call_prefs: next }).catch(() => setPrefs(prev));
  };

  const cycleFrequency = () => {
    if (!prefs) return;
    const next = NEXT_FREQUENCY[prefs.frequency] ?? "weekly";
    savePrefs({ ...prefs, frequency: next });
  };

  const openBestTime = () => {
    if (!prefs) return;
    setBestTime(prefs.preferred_time || "18:00");
    setEditor("best");
  };

  const openQuietHours = () => {
    if (!prefs) return;
    setQuietStart(prefs.quiet_hours?.start || "21:00");
    setQuietEnd(prefs.quiet_hours?.end || "08:00");
    setEditor("quiet");
  };

  const onSignOut = () => {
    resetPredictions();
    signOut();
    navigate("/welcome");
  };

  const initial = (name || "B").trim().charAt(0).toUpperCase() || "B";
  const trained = model && !isRulesOnly(model) ? model : null;
  // Guard: a thin/odd model payload must never crash the scorecard.
  const targets = trained ? (trained.targets ?? {}) : {};
  const trainingSources = trained ? (trained.training_sources ?? []) : [];

  return (
    <Screen>
      <Header title="Profile" />

      <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
        {/* Identity card */}
        <Reveal order={0}>
        <Card
          style={{
            alignItems: "center",
            flexDirection: "row",
            gap: 14,
            padding: "16px 20px",
          }}
        >
          <div
            style={{
              alignItems: "center",
              backgroundColor: "#1D1D1F",
              borderRadius: 999,
              display: "flex",
              flexShrink: 0,
              height: 44,
              justifyContent: "center",
              width: 44,
            }}
          >
            <div
              style={{
                color: "#F5F2EF",
                fontFamily: font.display,
                fontSize: 17,
                fontWeight: 600,
                lineHeight: "22px",
              }}
            >
              {initial}
            </div>
          </div>
          <div
            style={{
              display: "flex",
              flexDirection: "column",
              flexGrow: 1,
              gap: 3,
              minWidth: 0,
            }}
          >
            <div style={cardTitleStyle}>{name}</div>
            {phone && <div style={rowValueStyle}>{phone}</div>}
          </div>
          <StatusTag neutral label={persona ? "DEMO PERSON" : "YOUR ACCOUNT"} />
        </Card>
        </Reveal>

        {/* When we call */}
        <Reveal order={1}>
        <Card style={{ padding: "16px 20px" }}>
          <div style={{ paddingBottom: 4 }}>
            <div style={cardTitleStyle}>When we call</div>
          </div>
          <PrefRow
            label="Check-in calls"
            value={prefs?.frequency ? prefs.frequency.toUpperCase() : "—"}
            onClick={prefs ? cycleFrequency : undefined}
          />
          <Divider />
          <PrefRow
            label="Best time"
            value={prefs?.preferred_time || "—"}
            onClick={prefs ? openBestTime : undefined}
          />
          <Divider />
          <PrefRow
            label="Quiet hours"
            value={
              prefs?.quiet_hours?.start && prefs.quiet_hours.end
                ? `${prefs.quiet_hours.start} – ${prefs.quiet_hours.end}`
                : "—"
            }
            onClick={prefs ? openQuietHours : undefined}
          />
          <div style={{ paddingTop: 6 }}>
            <div
              style={{
                color: "#9A958B",
                fontFamily: font.body,
                fontSize: 11.5,
                lineHeight: "14px",
              }}
            >
              {planMissing || !prefs
                ? "Your welcome call sets this up."
                : "We never call during your quiet hours."}
            </div>
          </div>
        </Card>
        </Reveal>

        {/* How Darwin thinks */}
        <Reveal order={2}>
        <Card style={{ gap: 8, padding: "16px 20px 18px" }}>
          <div style={cardTitleStyle}>How Darwin thinks</div>
          <div
            style={{
              color: "#6B675F",
              fontFamily: font.body,
              fontSize: 13,
              lineHeight: "19px",
            }}
          >
            Predictions come from published research and a model we trained on
            practice data. Honest about both.
          </div>
          {trained && (
            <div
              style={{
                display: "flex",
                flexDirection: "column",
                gap: 7,
                paddingTop: 4,
              }}
            >
              {CARD_TARGETS.filter((k) => targets[k]).map((k, i) => (
                <motion.div
                  key={k}
                  initial={reduced ? false : { opacity: 0, y: -4 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{
                    duration: 0.35,
                    ease: EASE_OUT,
                    delay: revealDelay(i) + 0.05,
                  }}
                  style={{
                    alignItems: "center",
                    display: "flex",
                    justifyContent: "space-between",
                  }}
                >
                  <div style={scoreLabelStyle}>{targetLabel(k)}</div>
                  <div style={scoreValueStyle}>{score(targets[k].auc_mean)}</div>
                </motion.div>
              ))}
            </div>
          )}
          {model && isRulesOnly(model) && (
            <div style={{ paddingTop: 4 }}>
              <div style={{ ...scoreLabelStyle, fontWeight: 600 }}>
                RULES ONLY — NO MODEL LOADED
              </div>
            </div>
          )}
          {trained && (
            <button
              type="button"
              onClick={() => setEditor("scorecard")}
              style={{
                alignItems: "center",
                background: "none",
                border: "none",
                cursor: "pointer",
                display: "flex",
                gap: 6,
                padding: 0,
                paddingTop: 6,
                width: "fit-content",
              }}
            >
              <div
                style={{
                  ...scoreLabelStyle,
                  textDecoration: "underline 1px",
                  textUnderlinePosition: "from-font",
                }}
              >
                SEE THE FULL SCORECARD
              </div>
              <svg width="10" height="10" viewBox="0 0 10 10" style={{ flexShrink: 0 }}>
                <path
                  d="M2.5 7.5 L7.5 2.5 M4 2.5 H7.5 V6"
                  fill="none"
                  stroke="#6B675F"
                  strokeWidth="1.2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
            </button>
          )}
        </Card>
        </Reveal>

        {/* Sign out */}
        <Reveal order={3}>
        <button
          type="button"
          onClick={onSignOut}
          style={{
            alignItems: "center",
            backgroundColor: "#FFFFFF",
            border: "1px solid #E8E4DD",
            borderRadius: 20,
            boxSizing: "border-box",
            cursor: "pointer",
            display: "flex",
            justifyContent: "space-between",
            padding: "14px 20px",
            textAlign: "left",
            width: "100%",
          }}
        >
          <div style={rowLabelStyle}>Sign out</div>
          <svg width="16" height="16" viewBox="0 0 16 16" style={{ flexShrink: 0 }}>
            <path
              d="M6.5 2.5 H3.5 V13.5 H6.5 M10.5 5 L13.5 8 L10.5 11 M13.5 8 H6.5"
              fill="none"
              stroke="#9A958B"
              strokeWidth="1.4"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </button>
        </Reveal>

        {/* Footer */}
        <Reveal
          order={4}
          style={{ display: "flex", justifyContent: "center", paddingTop: 6 }}
        >
          <div
            style={{
              color: "#9A958B",
              fontFamily: font.mono,
              fontSize: 9.5,
              fontWeight: 500,
              letterSpacing: "0.08em",
              lineHeight: "12px",
            }}
          >
            DARWIN · HACKATHON BUILD · JULY 2026
          </div>
        </Reveal>
      </div>

      {/* Best time editor */}
      <Sheet open={editor === "best"} onClose={() => setEditor(null)}>
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          <div style={cardTitleStyle}>Best time</div>
          <div>
            <label htmlFor="best-time-input" style={timeInputLabelStyle}>
              BEST TIME
            </label>
            <input
              id="best-time-input"
              type="time"
              aria-label="Best time"
              value={bestTime}
              onChange={(e) => setBestTime(e.target.value)}
              style={timeInputStyle}
            />
          </div>
          <PillButton
            onClick={() =>
              prefs && savePrefs({ ...prefs, preferred_time: bestTime })
            }
          >
            Save
          </PillButton>
        </div>
      </Sheet>

      {/* Quiet hours editor */}
      <Sheet open={editor === "quiet"} onClose={() => setEditor(null)}>
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          <div style={cardTitleStyle}>Quiet hours</div>
          <div style={{ display: "flex", gap: 10 }}>
            <div style={{ flexBasis: "0%", flexGrow: 1 }}>
              <label htmlFor="quiet-start-input" style={timeInputLabelStyle}>
                FROM
              </label>
              <input
                id="quiet-start-input"
                type="time"
                aria-label="Quiet hours start"
                value={quietStart}
                onChange={(e) => setQuietStart(e.target.value)}
                style={timeInputStyle}
              />
            </div>
            <div style={{ flexBasis: "0%", flexGrow: 1 }}>
              <label htmlFor="quiet-end-input" style={timeInputLabelStyle}>
                UNTIL
              </label>
              <input
                id="quiet-end-input"
                type="time"
                aria-label="Quiet hours end"
                value={quietEnd}
                onChange={(e) => setQuietEnd(e.target.value)}
                style={timeInputStyle}
              />
            </div>
          </div>
          <div
            style={{
              color: "#9A958B",
              fontFamily: font.body,
              fontSize: 11.5,
              lineHeight: "14px",
            }}
          >
            We never call during your quiet hours.
          </div>
          <PillButton
            onClick={() =>
              prefs &&
              savePrefs({
                ...prefs,
                quiet_hours: { start: quietStart, end: quietEnd },
              })
            }
          >
            Save
          </PillButton>
        </div>
      </Sheet>

      {/* Full scorecard */}
      <Sheet open={editor === "scorecard"} onClose={() => setEditor(null)}>
        {trained && (
          <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            <div style={cardTitleStyle}>The full scorecard</div>
            <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              {Object.entries(targets).map(([key, t]) => (
                <div
                  key={key}
                  style={{
                    alignItems: "center",
                    display: "flex",
                    justifyContent: "space-between",
                  }}
                >
                  <div style={scoreLabelStyle}>{targetLabel(key)}</div>
                  <div style={scoreValueStyle}>{score(t.auc_mean)}</div>
                </div>
              ))}
            </div>
            <Divider />
            <div
              style={{
                color: "#6B675F",
                fontFamily: font.body,
                fontSize: 12,
                lineHeight: "16px",
              }}
            >
              Trained on practice days shaped by real research. Scores come
              from testing on days the model had never seen.
            </div>
            {trainingSources.length > 0 && (
              <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                <div style={scoreLabelStyle}>FOR THE CURIOUS</div>
                {trainingSources.map((src) => (
                  <div
                    key={src}
                    style={{
                      color: "#9A958B",
                      fontFamily: font.mono,
                      fontSize: 9.5,
                      fontWeight: 500,
                      lineHeight: "14px",
                    }}
                  >
                    {src}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </Sheet>
    </Screen>
  );
}

/** One tappable prefs row: Inter 13.5 label | mono 12 value + chevron. */
function PrefRow({
  label,
  value,
  onClick,
}: {
  label: string;
  value: string;
  onClick?: () => void;
}) {
  const reduced = useReducedMotion();
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={!onClick}
      style={{
        alignItems: "center",
        background: "none",
        border: "none",
        cursor: onClick ? "pointer" : "default",
        display: "flex",
        justifyContent: "space-between",
        minHeight: 44,
        padding: 0,
        textAlign: "left",
        width: "100%",
      }}
    >
      <div style={rowLabelStyle}>{label}</div>
      <div style={{ alignItems: "center", display: "flex", flexShrink: 0, gap: 6 }}>
        {reduced ? (
          <div style={rowValueStyle}>{value}</div>
        ) : (
          // Value crossfades when it changes (frequency cycle, saved times).
          <AnimatePresence mode="popLayout" initial={false}>
            <motion.div
              key={value}
              initial={{ opacity: 0, y: -4 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 4 }}
              transition={{ duration: 0.2, ease: EASE_OUT }}
              style={rowValueStyle}
            >
              {value}
            </motion.div>
          </AnimatePresence>
        )}
        <Chevron />
      </div>
    </button>
  );
}
