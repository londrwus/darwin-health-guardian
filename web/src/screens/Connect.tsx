// Connect — 1:1 from design-assets/exports/connect-v3.jsx ("Connect v3", YK-0)
// and connect-uploading-v3.jsx ("Connect · Uploading v3", 1AD-0).
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { api } from "../lib/api";
import type { PersonaUser } from "../lib/types";
import { uploadStageLine } from "../lib/format";
import { useSession } from "../store/useSession";
import { useUpload, type UploadSource } from "../store/useUpload";
import { usePredictions } from "../store/usePredictions";
import { Header, Screen } from "../components/AppShell";
import { Card, PillButton, StatusTag, font } from "../components/kit";
import {
  GradientPanel,
  HeroEyebrow,
  HeroHeadline,
} from "../components/GradientPanel";
import Sheet from "../components/Sheet";
import Backstage from "../components/Backstage";
import { EASE_OUT, Reveal, revealDelay } from "../components/motion";

/** Apple Health icon — heart in a rounded square (verbatim from the artboard). */
function AppleHealthIcon() {
  return (
    <svg width="22" height="22" viewBox="0 0 22 22" style={{ flexShrink: 0 }}>
      <rect
        x="1.5"
        y="1.5"
        width="19"
        height="19"
        rx="5.5"
        fill="none"
        stroke="#6B675F"
        strokeWidth="1.5"
      />
      <path
        d="M11 15.6C11 15.6 6 12.8 6 9.4C6 7.9 7.2 6.7 8.7 6.7C9.7 6.7 10.6 7.3 11 8.1C11.4 7.3 12.3 6.7 13.3 6.7C14.8 6.7 16 7.9 16 9.4C16 12.8 11 15.6 11 15.6Z"
        fill="none"
        stroke="#6B675F"
        strokeWidth="1.5"
        strokeLinejoin="round"
      />
    </svg>
  );
}

/** Oura icon — two rings (verbatim from the artboard). */
function OuraIcon() {
  return (
    <svg width="22" height="22" viewBox="0 0 22 22" style={{ flexShrink: 0 }}>
      <circle cx="11" cy="11" r="8.2" fill="none" stroke="#6B675F" strokeWidth="1.5" />
      <circle cx="11" cy="11" r="4.6" fill="none" stroke="#6B675F" strokeWidth="1.4" />
    </svg>
  );
}

/** Whoop icon — band shape (verbatim from the artboard). */
function WhoopIcon() {
  return (
    <svg width="22" height="22" viewBox="0 0 22 22" style={{ flexShrink: 0 }}>
      <rect
        x="6.5"
        y="1.5"
        width="9"
        height="19"
        rx="4.5"
        fill="none"
        stroke="#6B675F"
        strokeWidth="1.5"
      />
      <rect
        x="4"
        y="7.8"
        width="14"
        height="6.4"
        rx="3.2"
        fill="none"
        stroke="#6B675F"
        strokeWidth="1.4"
      />
    </svg>
  );
}

/** Oura/Whoop source card — same chrome as the artboard tiles, opens a .json picker. */
function WearableTile({
  icon,
  title,
  hint,
  onFile,
}: {
  icon: React.ReactNode;
  title: string;
  hint: string;
  onFile: (file: File) => void;
}) {
  return (
    <Card style={{ padding: 0 }}>
      <label
        style={{
          alignItems: "center",
          cursor: "pointer",
          display: "flex",
          flexDirection: "row",
          gap: 12,
          padding: 20,
        }}
      >
        <input
          type="file"
          accept=".json,application/json"
          style={{ display: "none" }}
          onChange={(e) => {
            const file = e.target.files?.[0];
            e.target.value = "";
            if (file) onFile(file);
          }}
        />
        <IconSlot>{icon}</IconSlot>
        <div style={{ display: "flex", flexDirection: "column", flexGrow: 1, gap: 3 }}>
          <div
            style={{
              color: "#1D1D1F",
              fontFamily: font.display,
              fontSize: 16,
              fontWeight: 600,
              letterSpacing: "-0.01em",
              lineHeight: "21px",
            }}
          >
            {title}
          </div>
          <div
            style={{
              color: "#8A867E",
              fontFamily: font.body,
              fontSize: 12,
              lineHeight: "16px",
            }}
          >
            {hint}
          </div>
        </div>
        <svg width="14" height="14" viewBox="0 0 14 14" style={{ flexShrink: 0 }}>
          <path
            d="M5 3 L10 7 L5 11"
            fill="none"
            stroke="#9A958B"
            strokeWidth="1.5"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      </label>
    </Card>
  );
}

/** 22px icon slot from the artboard source cards. */
function IconSlot({ children }: { children: React.ReactNode }) {
  return (
    <div
      style={{
        alignItems: "center",
        display: "flex",
        flexShrink: 0,
        height: 22,
        justifyContent: "center",
        width: 22,
      }}
    >
      {children}
    </div>
  );
}

export default function Connect() {
  const navigate = useNavigate();
  const reduced = useReducedMotion();
  const userId = useSession((s) => s.userId);
  const setUser = useSession((s) => s.setUser);
  const finishOnboarding = useSession((s) => s.finishOnboarding);

  const active = useUpload((s) => s.active);
  const progress = useUpload((s) => s.progress);
  const uploadSource = useUpload((s) => s.source);
  const uploadError = useUpload((s) => s.error);
  const startUpload = useUpload((s) => s.start);
  const resetUpload = useUpload((s) => s.reset);

  const [backstageOpen, setBackstageOpen] = useState(false);
  const [pickerOpen, setPickerOpen] = useState(false);
  const [personas, setPersonas] = useState<PersonaUser[]>([]);
  const [seeding, setSeeding] = useState(false);
  const [seedHint, setSeedHint] = useState("Waking the demo people…");
  const [seedError, setSeedError] = useState<string | null>(null);
  const [localError, setLocalError] = useState<string | null>(null);

  // Upload finished → Today (its fetch timing shows the ready-in proof).
  useEffect(() => {
    if (progress?.status === "done") {
      resetUpload();
      navigate("/today");
    }
  }, [progress?.status, resetUpload, navigate]);

  const onFileChosen = async (file: File, source: UploadSource = "apple") => {
    setLocalError(null);
    try {
      let uid = userId;
      if (!uid) {
        // Guest (came in via "Try a demo person") — create a real user first.
        const tz = Intl.DateTimeFormat().resolvedOptions().timeZone;
        const created = await api.createUser({ name: "You", tz });
        setUser({ userId: created.user_id, name: created.name });
        finishOnboarding();
        uid = created.user_id;
      }
      await startUpload(uid, file, source);
    } catch {
      setLocalError("We couldn't start the upload. Please try again.");
    }
  };

  const openPicker = () => {
    setPickerOpen(true);
    setSeedError(null);
    if (personas.length > 0 || seeding) return;
    setSeeding(true);
    setSeedHint("Waking the demo people…");
    (async () => {
      // Use the people already in the backend — seeding is slow (~1 min)
      // and REWRITES all demo data, so it's a last resort only.
      const existing = await api.listPersonas();
      if (existing.length > 0) {
        setPersonas(existing);
        return;
      }
      setSeedHint("Creating the demo people — this can take a minute…");
      const res = await api.demoSeed();
      setPersonas(res.users ?? []);
    })()
      .catch(() =>
        setSeedError(
          "We couldn't wake the demo people just now. Please try again.",
        ),
      )
      .finally(() => setSeeding(false));
  };

  const pickPersona = (u: PersonaUser) => {
    setUser({ userId: u.user_id, name: u.name, phone: u.phone, persona: u.persona });
    finishOnboarding();
    usePredictions.getState().reset();
    navigate("/today");
  };

  const errorText = uploadError ?? localError;
  const uploading = active || progress !== null || errorText !== null;
  const sourceLabel =
    uploadSource === "oura"
      ? "your Oura ring"
      : uploadSource === "whoop"
        ? "your Whoop band"
        : "your iPhone";

  const months = progress?.days ? Math.max(1, Math.round(progress.days / 30)) : null;
  // Clamp so an odd pct value can never break the bar width or show "NaN%".
  const rawPct = progress?.pct ?? 0;
  const pct = Number.isFinite(rawPct)
    ? Math.min(100, Math.max(0, Math.round(rawPct)))
    : 0;

  return (
    <Screen>
      <Header title="Connect" onTitleLongPress={() => setBackstageOpen(true)} />

      {/* NOTE: no initial={false} here — it would propagate through
          PresenceContext and suppress every Reveal's mount cascade. */}
      <AnimatePresence mode="wait">
      {!uploading && (
        <motion.div
          key="sources"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.25, ease: "easeOut" }}
        >
          {/* Lead line */}
          <Reveal
            order={0}
            style={{ display: "flex", flexDirection: "column", paddingBottom: 16 }}
          >
            <div
              style={{
                color: "#6B675F",
                fontFamily: font.body,
                fontSize: 13,
                lineHeight: "19px",
              }}
            >
              Bring in your health data. More sources, sharper predictions.
            </div>
          </Reveal>

          {/* Apple Health export card */}
          <Reveal
            order={1}
            style={{ display: "flex", flexDirection: "column", paddingBottom: 12 }}
          >
            <Card style={{ gap: 14 }}>
              <div style={{ alignItems: "flex-start", display: "flex", gap: 12 }}>
                <IconSlot>
                  <AppleHealthIcon />
                </IconSlot>
                <div style={{ display: "flex", flexDirection: "column", gap: 3 }}>
                  <div
                    style={{
                      color: "#1D1D1F",
                      fontFamily: font.display,
                      fontSize: 16,
                      fontWeight: 600,
                      letterSpacing: "-0.01em",
                      lineHeight: "21px",
                    }}
                  >
                    Upload from this iPhone
                  </div>
                  <div
                    style={{
                      color: "#8A867E",
                      fontFamily: font.body,
                      fontSize: 12,
                      lineHeight: "16px",
                    }}
                  >
                    Health app → your picture → Export all health data
                  </div>
                </div>
              </div>
              <label
                style={{
                  alignItems: "center",
                  backgroundColor: "#1D1D1F",
                  borderRadius: 999,
                  boxSizing: "border-box",
                  cursor: "pointer",
                  display: "flex",
                  flexShrink: 0,
                  height: 46,
                  justifyContent: "center",
                }}
              >
                <input
                  type="file"
                  accept=".zip,application/zip"
                  style={{ display: "none" }}
                  onChange={(e) => {
                    const file = e.target.files?.[0];
                    e.target.value = "";
                    if (file) void onFileChosen(file);
                  }}
                />
                <span
                  style={{
                    color: "#FFFFFF",
                    fontFamily: font.display,
                    fontSize: 14.5,
                    fontWeight: 600,
                    lineHeight: "18px",
                  }}
                >
                  Choose my export file
                </span>
              </label>
            </Card>
          </Reveal>

          {/* Oura — JSON export upload */}
          <Reveal
            order={2}
            style={{ display: "flex", flexDirection: "column", paddingBottom: 12 }}
          >
            <WearableTile
              icon={<OuraIcon />}
              title="Connect Oura"
              hint="Choose your Oura export (.json)"
              onFile={(file) => void onFileChosen(file, "oura")}
            />
          </Reveal>

          {/* Whoop — JSON export upload */}
          <Reveal
            order={3}
            style={{ display: "flex", flexDirection: "column", paddingBottom: 16 }}
          >
            <WearableTile
              icon={<WhoopIcon />}
              title="Connect Whoop"
              hint="Choose your Whoop export (.json)"
              onFile={(file) => void onFileChosen(file, "whoop")}
            />
          </Reveal>

          {/* Demo people gradient panel */}
          <Reveal
            order={4}
            style={{ display: "flex", flexDirection: "column", paddingBottom: 16 }}
          >
            <GradientPanel variant="today" height={112} onClick={openPicker}>
              <HeroEyebrow>JUST LOOKING?</HeroEyebrow>
              <HeroHeadline size={18}>
                Meet Sarah, David and friends — real-feel demo people.
              </HeroHeadline>
            </GradientPanel>
          </Reveal>
        </motion.div>
      )}

      {uploading && !errorText && (
        <motion.div
          key="uploading"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.25, ease: "easeOut" }}
        >
          {/* Progress card — connect-uploading-v3.jsx */}
          <Reveal
            order={0}
            style={{ display: "flex", flexDirection: "column", paddingBottom: 14 }}
          >
            <Card style={{ gap: 14 }}>
              <div style={{ display: "flex", flexDirection: "column", gap: 3 }}>
                <div
                  style={{
                    color: "#1D1D1F",
                    fontFamily: font.display,
                    fontSize: 16,
                    fontWeight: 600,
                    letterSpacing: "-0.01em",
                    lineHeight: "21px",
                  }}
                >
                  Reading your health data
                </div>
                <div
                  style={{
                    color: "#8A867E",
                    fontFamily: font.body,
                    fontSize: 12,
                    lineHeight: "16px",
                  }}
                >
                  {months
                    ? `${months} ${months === 1 ? "month" : "months"} from ${sourceLabel}`
                    : `from ${sourceLabel}`}
                </div>
              </div>
              <div
                style={{
                  backgroundColor: "#EBE7E0",
                  borderRadius: 999,
                  display: "flex",
                  flexShrink: 0,
                  height: 8,
                  overflow: "clip",
                }}
              >
                {reduced ? (
                  <div
                    style={{
                      backgroundColor: "#1D1D1F",
                      borderRadius: 999,
                      height: 8,
                      transition: "width 300ms ease",
                      width: `${pct}%`,
                    }}
                  />
                ) : (
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${pct}%` }}
                    transition={{ type: "spring", stiffness: 120, damping: 28 }}
                    style={{
                      backgroundColor: "#1D1D1F",
                      borderRadius: 999,
                      height: 8,
                    }}
                  />
                )}
              </div>
              <div
                style={{
                  alignItems: "center",
                  display: "flex",
                  gap: 12,
                  justifyContent: "space-between",
                }}
              >
                <div
                  style={{
                    color: "#6B675F",
                    fontFamily: font.body,
                    fontSize: 13,
                    lineHeight: "19px",
                  }}
                >
                  {uploadStageLine(progress?.stage ?? "")}
                </div>
                <div
                  style={{
                    color: "#1D1D1F",
                    flexShrink: 0,
                    fontFamily: font.mono,
                    fontSize: 13,
                    fontWeight: 600,
                    lineHeight: "16px",
                  }}
                >
                  {pct}%
                </div>
              </div>
              <div style={{ display: "flex", flexDirection: "column" }}>
                <div
                  style={{
                    color: "#9A958B",
                    fontFamily: font.body,
                    fontSize: 11.5,
                    lineHeight: "14px",
                  }}
                >
                  Keep this page open — nearly there.
                </div>
              </div>
            </Card>
          </Reveal>
          <motion.div
            initial={reduced ? false : { opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{
              duration: 0.45,
              ease: EASE_OUT,
              delay: revealDelay(1) + 0.15,
            }}
            style={{
              alignItems: "center",
              display: "flex",
              gap: 8,
              paddingBottom: 16,
            }}
          >
            <div
              style={{
                backgroundColor: "#16A34A",
                borderRadius: 999,
                flexShrink: 0,
                height: 7,
                width: 7,
              }}
            />
            <div
              style={{
                color: "#166534",
                fontFamily: font.mono,
                fontSize: 10,
                fontWeight: 600,
                letterSpacing: "0.08em",
                lineHeight: "12px",
              }}
            >
              PRIVATE · PROCESSED ON YOUR DARWIN
            </div>
          </motion.div>
        </motion.div>
      )}

      {uploading && errorText && (
        <motion.div
          key="upload-error"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.25, ease: "easeOut" }}
        >
          <Reveal
            order={0}
            style={{ display: "flex", flexDirection: "column", paddingBottom: 16 }}
          >
          <Card style={{ gap: 14 }}>
            <div
              style={{
                color: "#1D1D1F",
                fontFamily: font.display,
                fontSize: 16,
                fontWeight: 600,
                letterSpacing: "-0.01em",
                lineHeight: "21px",
              }}
            >
              That didn't work
            </div>
            <div
              style={{
                color: "#6B675F",
                fontFamily: font.body,
                fontSize: 13,
                lineHeight: "19px",
              }}
            >
              {errorText}
            </div>
            <PillButton
              variant="secondary"
              onClick={() => {
                setLocalError(null);
                resetUpload();
              }}
            >
              Try again
            </PillButton>
          </Card>
          </Reveal>
        </motion.div>
      )}
      </AnimatePresence>

      {/* Demo persona picker */}
      <Sheet open={pickerOpen} onClose={() => setPickerOpen(false)}>
        <div style={{ alignItems: "center", display: "flex", gap: 10 }}>
          <StatusTag neutral label="DEMO PEOPLE" />
          <span
            style={{
              color: "#8A867E",
              fontFamily: font.body,
              fontSize: 12,
              lineHeight: "16px",
            }}
          >
            Pick someone to look around as.
          </span>
        </div>
        {seeding && (
          <div
            style={{
              color: "#6B675F",
              fontFamily: font.mono,
              fontSize: 10,
              fontWeight: 500,
              letterSpacing: "0.08em",
              lineHeight: "12px",
              paddingTop: 14,
            }}
          >
            {seedHint}
          </div>
        )}
        {seedError && !seeding && personas.length === 0 && (
          <div
            style={{
              color: "#6B675F",
              fontFamily: font.body,
              fontSize: 13,
              lineHeight: "19px",
              paddingTop: 14,
            }}
          >
            {seedError}
          </div>
        )}
        <div style={{ display: "flex", flexDirection: "column", paddingTop: 10 }}>
          {personas.map((u, i) => (
            <Reveal
              key={u.user_id}
              order={Math.min(i, 6)}
              style={{ display: "flex", flexDirection: "column" }}
            >
              {i > 0 && (
                <div style={{ backgroundColor: "#F0EDE7", height: 1, width: "100%" }} />
              )}
              <button
                type="button"
                onClick={() => pickPersona(u)}
                style={{
                  alignItems: "center",
                  background: "none",
                  border: "none",
                  cursor: "pointer",
                  display: "flex",
                  justifyContent: "space-between",
                  minHeight: 48,
                  padding: 0,
                  textAlign: "left",
                }}
              >
                <div style={{ display: "flex", flexDirection: "column", gap: 3 }}>
                  <span
                    style={{
                      color: "#1D1D1F",
                      fontFamily: font.body,
                      fontSize: 13.5,
                      lineHeight: "18px",
                    }}
                  >
                    {u.name}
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
                    {[
                      u.provider ? u.provider.toUpperCase() : null,
                      u.days ? `${u.days} DAYS` : null,
                    ]
                      .filter(Boolean)
                      .join(" · ") || "DEMO"}
                  </span>
                </div>
                <svg width="14" height="14" viewBox="0 0 14 14" style={{ flexShrink: 0 }}>
                  <path
                    d="M5 3 L10 7 L5 11"
                    fill="none"
                    stroke="#9A958B"
                    strokeWidth="1.5"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                </svg>
              </button>
            </Reveal>
          ))}
        </div>
      </Sheet>

      <Backstage open={backstageOpen} onClose={() => setBackstageOpen(false)} />
    </Screen>
  );
}
