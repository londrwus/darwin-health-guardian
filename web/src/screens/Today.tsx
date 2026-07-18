// Today — v3 "Litmus", 1:1 from design-assets/exports/today-v3.jsx.
// Live data: GET /predictions/{id} (cards + timing) + SSE narrative stream.
import { Fragment, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { EASE_OUT, Reveal, revealDelay } from "../components/motion";
import { api } from "../lib/api";
import type { Card as PredictionCard, RiskLevel, Series } from "../lib/types";
import { AREA_METRICS, METRIC_LABELS } from "../lib/types";
import { RISK_COLOR, RISK_LABEL, RISK_TEXT, metricValue } from "../lib/format";
import { useSession } from "../store/useSession";
import { usePredictions } from "../store/usePredictions";
import { Screen, Header } from "../components/AppShell";
import { Card, CitationLink, PillButton, StatusTag, font } from "../components/kit";
import { HeroEyebrow } from "../components/GradientPanel";
import Backstage from "../components/Backstage";
import AskSheet from "../components/AskSheet";
import ModelSheet from "../components/ModelSheet";
import todayBg from "../assets/gradients/today.webp";

/* ---------------------------------------------------------------- helpers */

/** Pull "current + usual" out of technical_detail. Never invent numbers:
 *  if we can't parse both, the card shows its evidence lines instead. */
function parseMeter(
  detail: string | null,
): { now: number; usual: number } | null {
  if (!detail) return null;
  // e.g. "Resp 16.1/min (baseline 14.2, +1.9); …"
  let m = detail.match(/(-?\d+(?:\.\d+)?)[^()]*\(baseline\s+(-?\d+(?:\.\d+)?)/);
  if (m) {
    const now = Number(m[1]);
    const usual = Number(m[2]);
    return now > usual ? { now, usual } : null;
  }
  // e.g. "28d-mean RHR 65.2bpm, +6.1 vs 90d ago"
  m = detail.match(/(-?\d+(?:\.\d+)?)\s*[a-z%/]*\s*,\s*\+(\d+(?:\.\d+)?)\s*vs/i);
  if (m) {
    const now = Number(m[1]);
    const delta = Number(m[2]);
    return delta > 0 ? { now, usual: now - delta } : null;
  }
  return null;
}

/* ------------------------------------------------------ severity meter SVG */

/** 310×58 meter, geometry from the artboard, scaled from real values. */
function Meter({
  now,
  usual,
  metric,
  level,
  delay = 0,
}: {
  now: number;
  usual: number;
  metric: string;
  level: RiskLevel;
  delay?: number;
}) {
  const reduced = useReducedMotion();
  // Sequence after the card lands: zones fade → usual marker fades → NOW pops.
  const fade = (extra: number) =>
    reduced
      ? {}
      : {
          initial: { opacity: 0 },
          animate: { opacity: 1 },
          transition: {
            duration: 0.35,
            ease: EASE_OUT,
            delay: delay + extra,
          },
        };
  const span = Math.max(now - usual, 0.001);
  const lo = usual - 0.6 * span;
  const hi = now + 0.6 * span;
  const x = (v: number) => ((v - lo) / (hi - lo)) * 310;
  const usualX = x(usual);
  const bandL = Math.max(usualX - 26, 0);
  const redStart = x(usual + 0.68 * span);
  const nowX = Math.min(Math.max(x(now), 8), 302);
  const usualTextX = Math.min(Math.max(usualX, 35), 275);
  return (
    <svg
      width="310"
      height="58"
      viewBox="0 0 310 58"
      style={{ flexShrink: 0, maxWidth: "100%" }}
    >
      <motion.rect {...fade(0)} x="0" y="20" width="310" height="14" rx="7" fill="#EBE7E0" />
      <motion.rect
        {...fade(0)}
        x={bandL + 51}
        y="20"
        width={Math.max(redStart + 17 - (bandL + 51), 0)}
        height="14"
        fill="rgb(217 119 6 / 18%)"
      />
      <motion.rect
        {...fade(0)}
        x={redStart}
        y="20"
        width={Math.max(310 - redStart, 0)}
        height="14"
        rx="7"
        fill="rgb(220 38 38 / 14%)"
      />
      <motion.rect
        {...fade(0.15)}
        x={bandL}
        y="20"
        width="52"
        height="14"
        rx="3"
        fill="rgb(29 29 31 / 22%)"
      />
      <motion.text
        {...fade(0.15)}
        x={usualTextX}
        y="48"
        fontFamily="JetBrains Mono"
        fontSize="8.5"
        fontWeight="600"
        letterSpacing="0.08em"
        textAnchor="middle"
        fill="#6B675F"
      >
        YOUR USUAL
      </motion.text>
      <motion.text
        {...fade(0.3)}
        x={nowX}
        y="10"
        fontFamily="JetBrains Mono"
        fontSize="8.5"
        fontWeight="600"
        letterSpacing="0.08em"
        textAnchor="middle"
        fill={RISK_TEXT[level]}
      >
        NOW
      </motion.text>
      <motion.circle
        {...(reduced
          ? { r: 8 }
          : {
              initial: { r: 0, opacity: 0 },
              animate: { r: 8, opacity: 1 },
              transition: {
                type: "spring" as const,
                stiffness: 420,
                damping: 24,
                delay: delay + 0.3,
              },
            })}
        cx={nowX}
        cy="27"
        fill={RISK_COLOR[level]}
        stroke="#FFFFFF"
        strokeWidth="2.5"
      />
      <text x="0" y="52" fontFamily="JetBrains Mono" fontSize="9" fontWeight="500" fill="#A8A399">
        {Math.round(lo)}
      </text>
      <text
        x={nowX}
        y="52"
        fontFamily="JetBrains Mono"
        fontSize="9"
        fontWeight="500"
        textAnchor="middle"
        fill="#A8A399"
      >
        {metricValue(now, metric)}
      </text>
      <text
        x="310"
        y="52"
        fontFamily="JetBrains Mono"
        fontSize="9"
        fontWeight="500"
        textAnchor="end"
        fill="#A8A399"
      >
        {Math.round(hi)}
      </text>
    </svg>
  );
}

/* ------------------------------------------------------- full (fired) card */

function FiredCard({
  card,
  order = 0,
}: {
  card: PredictionCard;
  order?: number;
}) {
  const [open, setOpen] = useState(false);
  const reduced = useReducedMotion();
  const meter = parseMeter(card.technical_detail);
  const metric = AREA_METRICS[card.area]?.[0] ?? "";
  const metricLabel = (METRIC_LABELS[metric] ?? "").toLowerCase();
  const level = card.risk_level;
  const hasDisclosure = Boolean(
    card.action || card.technical_detail || typeof card.model_score === "number",
  );
  return (
    <Card style={{ gap: 14 }}>
      <div
        style={{
          alignItems: "flex-start",
          display: "flex",
          gap: 10,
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
            lineHeight: "21px",
            maxWidth: 200,
          }}
        >
          {card.headline}
        </div>
        <StatusTag level={level} label={RISK_LABEL[level]} />
      </div>

      {meter ? (
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <div style={{ alignItems: "center", display: "flex", gap: 12 }}>
            <div
              style={{
                color: "#1D1D1F",
                fontFamily: font.mono,
                fontSize: 30,
                fontWeight: 600,
                letterSpacing: "-0.04em",
                lineHeight: "32px",
              }}
            >
              {metricValue(meter.now, metric)}
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: 3 }}>
              {metricLabel && (
                <div
                  style={{
                    color: "#8A867E",
                    fontFamily: font.body,
                    fontSize: 12,
                    lineHeight: "16px",
                  }}
                >
                  {metricLabel}
                </div>
              )}
              <div style={{ alignItems: "center", display: "flex", gap: 4 }}>
                <svg width="10" height="10" viewBox="0 0 12 12" style={{ flexShrink: 0 }}>
                  <path
                    d="M6 2.5 L6 9.5 M6 2.5 L3 5.5 M6 2.5 L9 5.5"
                    fill="none"
                    stroke={RISK_COLOR[level]}
                    strokeWidth="1.8"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                </svg>
                <div
                  style={{
                    color: RISK_TEXT[level],
                    fontFamily: font.mono,
                    fontSize: 10,
                    fontWeight: 600,
                    letterSpacing: "0.08em",
                    lineHeight: "12px",
                  }}
                >
                  {(meter.now - meter.usual).toFixed(1)} ABOVE YOUR USUAL
                </div>
              </div>
            </div>
          </div>
          <Meter
            now={meter.now}
            usual={meter.usual}
            metric={metric}
            level={level}
            delay={revealDelay(order) + 0.25}
          />
        </div>
      ) : (
        // Skip evidence lines that just repeat the headline (e.g. Greg's lapse card).
        card.evidence.filter(
          (line) =>
            line.replace(/[.\s]+$/, "").toLowerCase() !==
            card.headline.replace(/[.\s]+$/, "").toLowerCase(),
        ).length > 0 && (
          <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
            {card.evidence
              .filter(
                (line) =>
                  line.replace(/[.\s]+$/, "").toLowerCase() !==
                  card.headline.replace(/[.\s]+$/, "").toLowerCase(),
              )
              .map((line) => (
              <div
                key={line}
                style={{
                  color: "#6B675F",
                  fontFamily: font.body,
                  fontSize: 13,
                  lineHeight: "19px",
                }}
              >
                {line}
              </div>
              ))}
          </div>
        )
      )}

      {hasDisclosure && (
        <PillButton onClick={() => setOpen((o) => !o)}>See what to do</PillButton>
      )}

      <AnimatePresence initial={false}>
      {open && (
        <motion.div
          key="disclosure"
          initial={reduced ? undefined : { height: 0, opacity: 0 }}
          animate={reduced ? undefined : { height: "auto", opacity: 1 }}
          exit={reduced ? undefined : { height: 0, opacity: 0 }}
          transition={{ duration: 0.3, ease: EASE_OUT }}
          style={{ overflow: "hidden" }}
        >
        <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          {card.action && (
            <div
              style={{
                color: "#1D1D1F",
                fontFamily: font.body,
                fontSize: 13,
                fontWeight: 500,
                lineHeight: "19px",
              }}
            >
              {card.action}
            </div>
          )}
          {card.technical_detail && (
            <div
              style={{
                color: "#6B675F",
                fontFamily: font.mono,
                fontSize: 10,
                fontWeight: 500,
                letterSpacing: "0.04em",
                lineHeight: "14px",
              }}
            >
              {card.technical_detail}
            </div>
          )}
          {typeof card.model_score === "number" && (
            <div
              style={{
                color: "#6B675F",
                fontFamily: font.mono,
                fontSize: 10,
                fontWeight: 600,
                letterSpacing: "0.08em",
                lineHeight: "12px",
              }}
            >
              MODEL SCORE {card.model_score.toFixed(2)}
            </div>
          )}
        </div>
        </motion.div>
      )}
      </AnimatePresence>

      {card.citation && (
        <CitationLink short={card.citation.short} url={card.citation.url} />
      )}
    </Card>
  );
}

/* ------------------------------------------------------ green compact card */

/** 310×56, 14 bars from real metric values (artboard "Card B bars" geometry). */
function MetricBars({ series, delay = 0 }: { series: Series; delay?: number }) {
  const reduced = useReducedMotion();
  const pts = series.points.slice(-14);
  const vals = pts
    .map((p) => p.value)
    .filter((v): v is number => v !== null);
  if (vals.length === 0) return null;
  const min = Math.min(...vals);
  const max = Math.max(...vals);
  let lastIdx = -1;
  pts.forEach((p, i) => {
    if (p.value !== null) lastIdx = i;
  });
  return (
    <svg
      width="310"
      height="56"
      viewBox="0 0 310 56"
      style={{ flexShrink: 0, maxWidth: "100%" }}
    >
      {pts.map((p, i) => {
        if (p.value === null) return null;
        const h =
          max === min ? 38 : 10 + ((p.value - min) / (max - min)) * 32;
        const fill = i === lastIdx ? "#16A34A" : "rgb(29 29 31 / 75%)";
        if (reduced) {
          return (
            <rect
              key={p.date}
              x={i * 22.77}
              y={52 - h}
              width="14"
              height={h}
              rx="4"
              fill={fill}
            />
          );
        }
        // Grow from the baseline: animate the height/y pair together.
        return (
          <motion.rect
            key={p.date}
            x={i * 22.77}
            width="14"
            rx="4"
            fill={fill}
            initial={{ height: 0, y: 52 }}
            animate={{ height: h, y: 52 - h }}
            transition={{
              duration: 0.4,
              ease: EASE_OUT,
              delay: delay + i * 0.025,
            }}
          />
        );
      })}
    </svg>
  );
}

/** Fetched-once series per user+metric so re-expanding a card is instant. */
const greenSeriesCache = new Map<string, Series>();

function GreenCard({ card }: { card: PredictionCard }) {
  const userId = useSession((s) => s.userId);
  const reduced = useReducedMotion();
  const [open, setOpen] = useState(false);
  const [series, setSeries] = useState<Series | null>(null);
  const metric = AREA_METRICS[card.area]?.[0] ?? "";
  const metricLabel = METRIC_LABELS[metric] ?? "";

  const toggle = () => {
    const next = !open;
    setOpen(next);
    if (next && !series && metric && userId) {
      const key = `${userId}:${metric}`;
      const cached = greenSeriesCache.get(key);
      if (cached) {
        setSeries(cached);
        return;
      }
      api
        .series(userId, metric, 14)
        .then((s) => {
          greenSeriesCache.set(key, s);
          setSeries(s);
        })
        .catch(() => {
          /* no chart — the card still reads honestly without it */
        });
    }
  };

  return (
    <Card onClick={toggle} style={{ cursor: "pointer", gap: 12 }}>
      <div
        style={{
          alignItems: "flex-start",
          display: "flex",
          gap: 10,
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
            lineHeight: "21px",
          }}
        >
          {card.title}
        </div>
        <div style={{ alignItems: "center", display: "flex", flexShrink: 0, gap: 8 }}>
          <StatusTag level="green" label="ALL CLEAR" />
          <svg width="10" height="10" viewBox="0 0 10 10" style={{ flexShrink: 0 }}>
            <path
              d={open ? "M2 6.5 L5 3.5 L8 6.5" : "M2 3.5 L5 6.5 L8 3.5"}
              fill="none"
              stroke="#A8A399"
              strokeWidth="1.2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </div>
      </div>
      <div
        style={{
          color: "#6B675F",
          fontFamily: font.body,
          fontSize: 13,
          lineHeight: "19px",
        }}
      >
        {card.headline}
      </div>
      <AnimatePresence initial={false}>
        {open && (
          <motion.div
            key="chart"
            initial={reduced ? undefined : { height: 0, opacity: 0 }}
            animate={reduced ? undefined : { height: "auto", opacity: 1 }}
            exit={reduced ? undefined : { height: 0, opacity: 0 }}
            transition={{ duration: 0.3, ease: EASE_OUT }}
            style={{ overflow: "hidden" }}
          >
            <div style={{ display: "flex", flexDirection: "column", gap: 8, paddingTop: 2 }}>
              {metricLabel && (
                <div
                  style={{
                    color: "#8A867E",
                    fontFamily: font.mono,
                    fontSize: 10,
                    fontWeight: 600,
                    letterSpacing: "0.08em",
                    lineHeight: "12px",
                  }}
                >
                  {metricLabel.toUpperCase()} — LAST 14 DAYS
                </div>
              )}
              {series && <MetricBars series={series} delay={0.05} />}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </Card>
  );
}

/* ------------------------------------------------------------- locked card */

function LockedCard({
  card,
  onConnect,
}: {
  card: PredictionCard;
  onConnect: () => void;
}) {
  return (
    <Card subdued style={{ gap: 12 }}>
      <div
        style={{
          alignItems: "center",
          display: "flex",
          justifyContent: "space-between",
        }}
      >
        <div style={{ alignItems: "center", display: "flex", gap: 8 }}>
          <svg width="18" height="18" viewBox="0 0 18 18" style={{ flexShrink: 0 }}>
            <rect
              x="3.5"
              y="8"
              width="11"
              height="7"
              rx="2"
              fill="none"
              stroke="#9A958B"
              strokeWidth="1.5"
            />
            <path
              d="M6 8V6a3 3 0 0 1 6 0v2"
              fill="none"
              stroke="#9A958B"
              strokeWidth="1.5"
              strokeLinecap="round"
            />
          </svg>
          <div
            style={{
              color: "#6B675F",
              fontFamily: font.display,
              fontSize: 16,
              fontWeight: 600,
              letterSpacing: "-0.01em",
              lineHeight: "21px",
            }}
          >
            {card.title}
          </div>
        </div>
        <StatusTag neutral label="LOCKED" />
      </div>
      {card.reason && (
        <div
          style={{
            color: "#6B675F",
            fontFamily: font.body,
            fontSize: 13,
            lineHeight: "19px",
          }}
        >
          {card.reason}
        </div>
      )}
      <PillButton variant="secondary" onClick={onConnect}>
        Connect a wearable
      </PillButton>
    </Card>
  );
}

/* --------------------------------------------------- Darwin's take (panel) */

/** Artboard panel is 112px and grows with the streaming text, so we mirror
 *  GradientPanel's exact geometry locally with minHeight instead of height
 *  (the shared kit only supports a fixed height). */
function TakePanel({ body, streaming }: { body: string; streaming: boolean }) {
  return (
    <div
      style={{
        backgroundColor: "#1D1D1F",
        borderRadius: 20,
        boxSizing: "border-box",
        display: "flex",
        flexDirection: "column",
        flexShrink: 0,
        gap: 6,
        justifyContent: "flex-end",
        minHeight: 112,
        overflow: "clip",
        padding: 18,
        position: "relative",
        width: "100%",
      }}
    >
      <div
        aria-hidden
        style={{
          aspectRatio: "1",
          backgroundImage: `url(${todayBg})`,
          backgroundPosition: "50%",
          backgroundRepeat: "no-repeat",
          backgroundSize: "cover",
          left: 0,
          minHeight: "calc(100% + 80px)",
          position: "absolute",
          top: -80,
          width: "100%",
        }}
      />
      <HeroEyebrow>DARWIN'S TAKE</HeroEyebrow>
      <div
        style={{
          color: "#FFFFFF",
          fontFamily: font.body,
          fontSize: 13,
          lineHeight: "19px",
          position: "relative",
        }}
      >
        {body}
        {streaming && "▏"}
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------ screen */

export default function Today() {
  const navigate = useNavigate();
  const userId = useSession((s) => s.userId);
  const data = usePredictions((s) => s.data);
  const error = usePredictions((s) => s.error);
  const narrative = usePredictions((s) => s.narrative);
  const streaming = usePredictions((s) => s.streaming);
  const narrativeDone = usePredictions((s) => s.narrativeDone);

  const [backstageOpen, setBackstageOpen] = useState(false);
  const [askOpen, setAskOpen] = useState(false);
  const [modelOpen, setModelOpen] = useState(false);
  const [noteOpen, setNoteOpen] = useState(false);
  const [attempt, setAttempt] = useState(0);

  // 1. predictions first (≤2s path), then the narrative streams in.
  useEffect(() => {
    if (!userId) return;
    let cancelled = false;
    (async () => {
      await usePredictions.getState().fetch(userId);
      const state = usePredictions.getState();
      // no narrative to stream for a user without health data
      if (!cancelled && !state.error && (state.data?.cards.length ?? 0) > 0) {
        state.openNarrative(userId);
      }
    })();
    return () => {
      cancelled = true;
      usePredictions.getState().closeNarrative();
    };
  }, [userId, attempt]);

  const groups = useMemo(() => {
    const cards = data?.cards ?? [];
    const fired = cards
      .filter((c) => !c.locked && c.risk_level !== "green")
      .sort((a, b) =>
        a.risk_level === b.risk_level ? 0 : a.risk_level === "red" ? -1 : 1,
      );
    const green = cards.filter((c) => !c.locked && c.risk_level === "green");
    const locked = cards.filter((c) => c.locked);
    return { fired, green, locked };
  }, [data]);

  // Section cascade: ready line 0 → first fired card 1 → take panel 2 →
  // remaining cards → note row → ask row → footer link. Cap late orders so
  // long lists never wait more than ~0.5s.
  const cap = (n: number) => Math.min(n, 7);
  const firedOrder = (i: number) => cap(i === 0 ? 1 : i + 2);
  const takeOrder = groups.fired.length === 0 ? 1 : 2;
  const greenBase = groups.fired.length === 0 ? 2 : groups.fired.length + 2;
  const lockedBase = greenBase + groups.green.length;
  const noteOrder = lockedBase + groups.locked.length;

  const showTake = streaming || narrative.narrative.length > 0;
  const take = showTake ? (
    <Reveal order={takeOrder}>
      <TakePanel body={narrative.narrative} streaming={streaming} />
    </Reveal>
  ) : null;

  return (
    <Screen>
      <Header title="Today" onTitleLongPress={() => setBackstageOpen(true)} />

      {error && !data && (
        <Reveal
          order={0}
          style={{ display: "flex", flexDirection: "column", gap: 14, paddingTop: 8 }}
        >
          <div
            style={{
              color: "#6B675F",
              fontFamily: font.body,
              fontSize: 13,
              lineHeight: "19px",
            }}
          >
            We couldn't load your results. Please try again.
          </div>
          <PillButton variant="secondary" onClick={() => setAttempt((n) => n + 1)}>
            Try again
          </PillButton>
        </Reveal>
      )}

      {data && data.cards.length === 0 && (
        <Reveal order={0}>
        <Card style={{ gap: 10 }}>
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
            Nothing to show yet
          </div>
          <div
            style={{
              color: "#6B675F",
              fontFamily: font.body,
              fontSize: 13,
              lineHeight: "19px",
            }}
          >
            {data.message ?? "No health data yet. Upload an export to begin."}
          </div>
          <PillButton variant="secondary" onClick={() => navigate("/connect")}>
            Bring in my data
          </PillButton>
        </Card>
        </Reveal>
      )}

      {data && data.cards.length > 0 && data.timing && (
        <>
          <Reveal
            order={0}
            style={{
              alignItems: "center",
              display: "flex",
              gap: 8,
              paddingBottom: 12,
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
              READY IN {(data.timing.total_ms / 1000).toFixed(1)} SECONDS
            </div>
            <div
              style={{
                color: "#8A867E",
                fontFamily: font.body,
                fontSize: 12,
                lineHeight: "16px",
              }}
            >
              fresh from last night's data
            </div>
          </Reveal>

          <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            {groups.fired.length === 0 && take}
            {groups.fired.map((c, i) => (
              <Fragment key={c.area}>
                <Reveal order={firedOrder(i)}>
                  <FiredCard card={c} order={firedOrder(i)} />
                </Reveal>
                {i === 0 && take}
              </Fragment>
            ))}
            {groups.green.map((c, i) => (
              <Reveal key={c.area} order={cap(greenBase + i)}>
                <GreenCard card={c} />
              </Reveal>
            ))}
            {groups.locked.map((c, i) => (
              <Reveal key={c.area} order={cap(lockedBase + i)}>
                <LockedCard
                  card={c}
                  onConnect={() => navigate("/connect")}
                />
              </Reveal>
            ))}

            {narrativeDone && narrative.clinician_note && (
              <Reveal
                order={cap(noteOrder)}
                style={{ display: "flex", flexDirection: "column", gap: 10 }}
              >
                <button
                  type="button"
                  onClick={() => setNoteOpen((o) => !o)}
                  style={{
                    alignItems: "center",
                    alignSelf: "flex-start",
                    background: "none",
                    border: "none",
                    color: "#6B675F",
                    cursor: "pointer",
                    display: "flex",
                    fontFamily: font.body,
                    fontSize: 12.5,
                    gap: 6,
                    lineHeight: "16px",
                    padding: 0,
                  }}
                >
                  Note for your doctor
                  <svg width="10" height="10" viewBox="0 0 10 10" style={{ flexShrink: 0 }}>
                    <path
                      d={noteOpen ? "M2 6.5 L5 3.5 L8 6.5" : "M2 3.5 L5 6.5 L8 3.5"}
                      fill="none"
                      stroke="#6B675F"
                      strokeWidth="1.2"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />
                  </svg>
                </button>
                {noteOpen && (
                  <Card>
                    <div
                      style={{
                        color: "#6B675F",
                        fontFamily: font.body,
                        fontSize: 13,
                        lineHeight: "19px",
                      }}
                    >
                      {narrative.clinician_note}
                    </div>
                  </Card>
                )}
              </Reveal>
            )}

            <Reveal order={cap(noteOrder + 1)}>
            <button
              type="button"
              onClick={() => setAskOpen(true)}
              style={{
                alignItems: "center",
                backgroundColor: "transparent",
                border: "1px solid #E3DED5",
                borderRadius: 999,
                boxSizing: "border-box",
                color: "#8A867E",
                cursor: "pointer",
                display: "flex",
                fontFamily: font.body,
                fontSize: 13.5,
                height: 46,
                lineHeight: "18px",
                paddingInline: 18,
                textAlign: "left",
                width: "100%",
              }}
            >
              Ask about your results…
            </button>
            </Reveal>

            {/* keep flex context so the button's alignSelf: center still applies */}
            <Reveal
              order={cap(noteOrder + 2)}
              style={{ display: "flex", flexDirection: "column" }}
            >
            <button
              type="button"
              onClick={() => setModelOpen(true)}
              style={{
                alignSelf: "center",
                background: "none",
                border: "none",
                color: "#6B675F",
                cursor: "pointer",
                fontFamily: font.mono,
                fontSize: 10,
                fontWeight: 500,
                letterSpacing: "0.08em",
                lineHeight: "12px",
                padding: 0,
                textDecoration: "underline 1px",
                textUnderlinePosition: "from-font",
              }}
            >
              HOW THIS WORKS ↗
            </button>
            </Reveal>
          </div>
        </>
      )}

      <Backstage open={backstageOpen} onClose={() => setBackstageOpen(false)} />
      <AskSheet open={askOpen} onClose={() => setAskOpen(false)} />
      <ModelSheet open={modelOpen} onClose={() => setModelOpen(false)} />
    </Screen>
  );
}
