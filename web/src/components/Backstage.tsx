// Hidden presenter panel ("Backstage") — long-press the page title to open.
// Demo controls only: seed personas, advance Sarah's day, reset, persona switch.
// Styled per the "Backstage v3" artboard.
import { useEffect, useRef, useState } from "react";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { api, ApiError } from "../lib/api";
import type { PersonaUser } from "../lib/types";
import { useSession } from "../store/useSession";
import { usePredictions } from "../store/usePredictions";
import Sheet from "./Sheet";
import { Pop, Reveal } from "./motion";
import { Divider, StatusTag, font } from "./kit";

const SARAH_PERSONA = "sarah";

export default function Backstage({
  open,
  onClose,
}: {
  open: boolean;
  onClose: () => void;
}) {
  const reduced = useReducedMotion();
  const setUser = useSession((s) => s.setUser);
  const finishOnboarding = useSession((s) => s.finishOnboarding);
  const [personas, setPersonas] = useState<PersonaUser[]>([]);
  const [status, setStatus] = useState<string | null>(null);
  const rewound = useRef(false);

  // Load the JUMP TO chips as soon as the sheet opens (never seeds).
  useEffect(() => {
    if (!open || personas.length) return;
    api.listPersonas().then(setPersonas).catch(() => {});
  }, [open, personas.length]);

  const run = async (label: string, fn: () => Promise<string>) => {
    setStatus(`${label}…`);
    try {
      setStatus(await fn());
    } catch (e) {
      // ApiError detail is already plain English; network errors are jargon.
      setStatus(
        e instanceof ApiError ? e.message : "That didn't work — is the backend awake?",
      );
    }
  };

  const seed = () =>
    run("Seeding", async () => {
      const res = await api.demoSeed();
      const users = res.users ?? [];
      setPersonas(users);
      return `Seeded ${res.seeded ?? users.length} people.`;
    });

  // Look up existing people — NEVER seeds (seeding rewrites all demo data).
  const loadPersonas = async (): Promise<PersonaUser[]> => {
    if (personas.length) return personas;
    const users = await api.listPersonas();
    setPersonas(users);
    return users;
  };

  const advanceSarah = () =>
    run("Advancing", async () => {
      const users = await loadPersonas();
      const sarah = users.find((u) => u.persona === SARAH_PERSONA);
      if (!sarah) return "No Sarah found — seed first.";
      // First press rewinds to the quiet days so the amber → red walk plays
      // forward on stage; later presses move her two days at a time.
      if (!rewound.current) {
        const res = await api.demoAdvance(sarah.user_id, 2, true);
        rewound.current = true;
        const quiet = (res.fired ?? []).length === 0;
        return `Sarah is back at ${res.as_of}${quiet ? ", before anything fired" : ""}. Press again to walk her forward.`;
      }
      const res = await api.demoAdvance(sarah.user_id, 2);
      const fired = (res.fired ?? [])
        .map((f) => `${f.area}:${f.risk_level}`)
        .join(", ");
      return `Sarah is now at ${res.as_of}. ${fired ? `Fired: ${fired}` : "Nothing fired yet."}`;
    });

  const resetDemo = () =>
    run("Resetting", async () => {
      const users = await loadPersonas();
      const sarah = users.find((u) => u.persona === SARAH_PERSONA);
      if (!sarah) return "No Sarah found.";
      await api.demoAdvanceReset(sarah.user_id);
      rewound.current = false;
      return "Sarah's clock is back to normal.";
    });

  const jumpTo = (u: PersonaUser) => {
    // Jumping to the person we're already viewing never re-runs the screens'
    // fetch effects (they key on userId) — refetch in place instead of
    // reset(), which would blank the screen for good.
    const sameUser = useSession.getState().userId === u.user_id;
    setUser({
      userId: u.user_id,
      name: u.name,
      phone: u.phone,
      persona: u.persona,
    });
    finishOnboarding();
    if (sameUser) void usePredictions.getState().fetch(u.user_id);
    else usePredictions.getState().reset();
    setStatus(`You are now ${u.name}.`);
  };

  const rows: { label: string; meta: string; onClick: () => void }[] = [
    {
      label: "Seed demo people",
      meta: "16 PERSONAS · 300 DAYS · REWRITES ALL DEMO DATA",
      onClick: seed,
    },
    {
      label: "Advance Sarah two days",
      meta: "WALKS AMBER → RED",
      onClick: advanceSarah,
    },
    { label: "Reset the demo", meta: "CLEARS EVENTS + CALLS", onClick: resetDemo },
  ];

  return (
    <Sheet open={open} onClose={onClose}>
      <Reveal
        order={0}
        style={{
          display: "flex",
          flexDirection: "column",
          gap: 8,
          paddingBottom: 18,
        }}
      >
        <div style={{ display: "flex" }}>
          <StatusTag neutral label="BACKSTAGE" />
        </div>
        <span
          style={{
            color: "#8A867E",
            fontFamily: font.body,
            fontSize: 12,
            lineHeight: "16px",
          }}
        >
          Demo controls — not for the audience.
        </span>
      </Reveal>

      <div style={{ display: "flex", flexDirection: "column" }}>
        {rows.map((r, i) => (
          <Reveal
            key={r.label}
            order={i}
            style={{ display: "flex", flexDirection: "column" }}
          >
            {i > 0 && <Divider />}
            <button
              type="button"
              onClick={r.onClick}
              style={{
                alignItems: "center",
                background: "none",
                border: "none",
                cursor: "pointer",
                display: "flex",
                gap: 12,
                minHeight: 48,
                padding: "8px 0",
                textAlign: "left",
              }}
            >
              <div
                style={{
                  display: "flex",
                  flexDirection: "column",
                  flexGrow: 1,
                  gap: 3,
                }}
              >
                <span
                  style={{
                    color: "#1D1D1F",
                    fontFamily: font.body,
                    fontSize: 13.5,
                    lineHeight: "18px",
                  }}
                >
                  {r.label}
                </span>
                <span
                  style={{
                    color: "#9A958B",
                    fontFamily: font.mono,
                    fontSize: 9.5,
                    fontWeight: 500,
                    letterSpacing: "0.08em",
                    lineHeight: "12px",
                  }}
                >
                  {r.meta}
                </span>
              </div>
              <div
                style={{
                  display: "flex",
                  flexShrink: 0,
                  justifyContent: "center",
                  width: 16,
                }}
              >
                <svg width="7" height="12" viewBox="0 0 7 12" style={{ flexShrink: 0 }}>
                  <path
                    d="M1 1L6 6L1 11"
                    fill="none"
                    stroke="#9A958B"
                    strokeWidth="1.5"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                </svg>
              </div>
            </button>
          </Reveal>
        ))}
      </div>

      {personas.length > 0 && (
        <Reveal
          order={0}
          style={{ display: "flex", flexDirection: "column", gap: 12, paddingTop: 18 }}
        >
          <span
            style={{
              color: "#9A958B",
              fontFamily: font.mono,
              fontSize: 9.5,
              fontWeight: 600,
              letterSpacing: "0.08em",
              lineHeight: "12px",
            }}
          >
            JUMP TO
          </span>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
            {personas.map((u, i) => (
              <Pop key={u.user_id} delay={0.1 + Math.min(i * 0.04, 0.5)}>
                <button
                  type="button"
                  onClick={() => jumpTo(u)}
                  style={{
                    backgroundColor: "#FBFAF8",
                    border: "1px solid #EFECE6",
                    borderRadius: 999,
                    color: "#1D1D1F",
                    cursor: "pointer",
                    fontFamily: font.body,
                    fontSize: 12,
                    fontWeight: 500,
                    lineHeight: "16px",
                    padding: "7px 14px",
                  }}
                >
                  {u.name}
                </button>
              </Pop>
            ))}
          </div>
        </Reveal>
      )}

      {status && (
        <AnimatePresence mode="wait">
          <motion.div
            key={status}
            initial={reduced ? false : { opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: reduced ? 0 : 0.2 }}
            style={{
              color: "#6B675F",
              fontFamily: font.mono,
              fontSize: 10,
              fontWeight: 500,
              letterSpacing: "0.04em",
              lineHeight: "14px",
              paddingTop: 14,
            }}
          >
            {status}
          </motion.div>
        </AnimatePresence>
      )}
    </Sheet>
  );
}
