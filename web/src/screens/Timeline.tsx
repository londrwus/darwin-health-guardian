// Timeline — 1:1 from design-assets/exports/timeline-v3.jsx ("Timeline v3 · Litmus").
// Gradient hero → range picker → expanded metric card (chart) → collapsed metric cards.
import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { Screen, Header } from "../components/AppShell";
import { EASE_OUT, Reveal, revealDelay } from "../components/motion";
import {
  GradientPanel,
  HeroEyebrow,
  HeroHeadline,
} from "../components/GradientPanel";
import {
  Card,
  CitationLink,
  PillButton,
  SegmentedPicker,
  StatusTag,
  font,
} from "../components/kit";
import Backstage from "../components/Backstage";
import AskSheet from "../components/AskSheet";
import { api } from "../lib/api";
import {
  RISK_COLOR,
  RISK_LABEL,
  metricValue,
} from "../lib/format";
import type {
  Area,
  Card as PredictionCard,
  RiskLevel,
  Series,
  SeriesPoint,
} from "../lib/types";
import { AREA_METRICS, METRIC_LABELS } from "../lib/types";
import { useSession } from "../store/useSession";
import { usePredictions } from "../store/usePredictions";

/** Friendly one-line subtitles (reading age ~11). */
const METRIC_SUBTITLES: Record<string, string> = {
  resting_hr: "your heart at rest, each night",
  resp_rate: "each night, while you sleep",
  steps: "how much you move",
  hrv_sdnn: "your body's recovery signal",
  walking_speed: "how fast you walk",
  walking_steadiness: "how steady you are on your feet",
  walking_double_support: "how you balance as you walk",
  recovery_score: "how well your body bounced back",
  sleep_duration: "how long you sleep",
  sleep_onset_hour: "when you go to sleep",
  temp_deviation: "your warmth compared to usual",
  spo2: "your oxygen while you sleep",
  sleep_efficiency: "how unbroken your sleep is",
  vo2max: "your heart and lung fitness",
  weight: "your morning weigh-ins",
};

/** Plain phrase after the big number ("17.1 breaths a minute last night"). */
const METRIC_UNIT_PHRASES: Record<string, string> = {
  resting_hr: "beats a minute last night",
  resp_rate: "breaths a minute last night",
  steps: "steps yesterday",
  hrv_sdnn: "milliseconds of variation last night",
  walking_speed: "metres a second, walking",
  walking_steadiness: "percent steady on your feet",
  walking_double_support: "percent of each step on both feet",
  recovery_score: "percent recovered this morning",
  sleep_duration: "hours of sleep last night",
  sleep_onset_hour: "was your bedtime hour",
  temp_deviation: "degrees away from your usual",
  spo2: "percent oxygen overnight",
  sleep_efficiency: "percent of the night asleep",
  vo2max: "was your fitness score",
  weight: "kilograms at your last weigh-in",
};

type RangeValue = "14" | "90" | "365";

const RANGE_OPTIONS: { value: RangeValue; label: string }[] = [
  { value: "14", label: "2 weeks" },
  { value: "90", label: "3 months" },
  { value: "365", label: "This year" },
];

const RANGE_LEFT_LABEL: Record<RangeValue, string> = {
  "14": "2 WEEKS AGO",
  "90": "3 MONTHS AGO",
  "365": "A YEAR AGO",
};

interface MetricSlot {
  metric: string;
  level: RiskLevel;
  /** the fired prediction card behind this metric — null when all is calm */
  card: PredictionCard | null;
}

/** Healthy filler metrics in priority order → areas whose UNLOCKED card proves
 *  the user has that metric (mirror of backend AREA_REQUIRES). No extra fetch:
 *  the predictions response alone tells us which data channels exist.
 *  (hrv_sdnn transparently serves hrv_rmssd server-side.) */
const GREEN_METRIC_AREAS: [string, Area[]][] = [
  ["resting_hr", ["cardio", "metabolic", "hypertension", "afib"]],
  ["steps", ["engagement"]],
  ["sleep_duration", ["sleep", "mood"]],
  ["hrv_sdnn", ["recovery"]],
  ["resp_rate", ["illness", "respiratory"]],
  ["spo2", ["sleep_apnea"]],
  ["weight", ["weight"]],
  ["walking_speed", ["mobility"]],
];

/** Always show at least this many metric cards (fired + healthy greens). */
const MIN_METRIC_CARDS = 5;

/** One metric per fired area (first metric of the area), red areas first,
 *  then healthy green metrics the user has data for, up to MIN_METRIC_CARDS. */
function computeSlots(cards: PredictionCard[]): MetricSlot[] {
  const fired = cards.filter((c) => !c.locked && c.risk_level !== "green");
  const ordered = [
    ...fired.filter((c) => c.risk_level === "red"),
    ...fired.filter((c) => c.risk_level === "amber"),
  ];
  const slots: MetricSlot[] = [];
  for (const card of ordered) {
    const metric = AREA_METRICS[card.area]?.[0];
    if (metric && !slots.some((s) => s.metric === metric)) {
      slots.push({ metric, level: card.risk_level, card });
    }
  }
  // fill with calm green metrics — only ones the user's data unlocks
  const unlocked = new Set(cards.filter((c) => !c.locked).map((c) => c.area));
  for (const [metric, areas] of GREEN_METRIC_AREAS) {
    if (slots.length >= MIN_METRIC_CARDS) break;
    if (slots.some((s) => s.metric === metric)) continue;
    if (!areas.some((a) => unlocked.has(a))) continue;
    slots.push({ metric, level: "green", card: null });
  }
  if (slots.length === 0) {
    return [
      { metric: "resting_hr", level: "green", card: null },
      { metric: "steps", level: "green", card: null },
    ];
  }
  return slots;
}

// ---------------------------------------------------------------- chart

const CHART_W = 310;
const CHART_H = 170;
const Y_TOP = 20;
const Y_BOT = 150;
const X_LEFT = 4;
const X_RIGHT = 306.9;

/** ≤120 x-positions for path sanity (API already caps at ~400 points). */
function downsample(pts: SeriesPoint[], max = 120): SeriesPoint[] {
  if (pts.length <= max) return pts;
  const stride = Math.ceil(pts.length / max);
  const out = pts.filter((_, i) => i % stride === 0);
  if (out[out.length - 1] !== pts[pts.length - 1]) out.push(pts[pts.length - 1]);
  return out;
}

function axisLabel(v: number, range: number): string {
  if (range >= 8) return Math.round(v).toLocaleString("en-GB");
  return v.toFixed(1);
}

function TimelineChart({
  series,
  range,
  drawDelay,
}: {
  series: Series;
  range: RangeValue;
  /** seconds before the line starts drawing (after the card lands) */
  drawDelay: number;
}) {
  const reduced = useReducedMotion();
  const bandDelay = Math.max(drawDelay - 0.15, 0);
  const popDelay = drawDelay + 0.9;
  const sample = downsample(series.points);
  const nums: number[] = [];
  for (const p of sample) {
    if (p.value != null) nums.push(p.value);
    if (p.baseline_low != null) nums.push(p.baseline_low);
    if (p.baseline_high != null) nums.push(p.baseline_high);
  }
  if (nums.length === 0) {
    return (
      <div
        style={{
          color: "#6B675F",
          fontFamily: font.body,
          fontSize: 13,
          lineHeight: "19px",
        }}
      >
        Watching — not enough data yet.
      </div>
    );
  }

  let lo = Math.min(...nums);
  let hi = Math.max(...nums);
  if (hi === lo) {
    hi = lo + 1;
    lo = lo - 1;
  }
  const n = sample.length;
  const x = (i: number) =>
    n <= 1 ? X_RIGHT : X_LEFT + (i / (n - 1)) * (X_RIGHT - X_LEFT);
  const y = (v: number) => Y_BOT - ((v - lo) / (hi - lo)) * (Y_BOT - Y_TOP);
  const range_ = hi - lo;

  // data path, broken at null values
  const segs: string[] = [];
  let cur = "";
  sample.forEach((p, i) => {
    if (p.value == null) {
      if (cur) segs.push(cur);
      cur = "";
    } else {
      cur += `${cur ? " L" : "M"}${x(i).toFixed(1)},${y(p.value).toFixed(1)}`;
    }
  });
  if (cur) segs.push(cur);

  // baseline band — contiguous runs where low & high are known
  const bands: string[] = [];
  let run: number[] = [];
  const flushRun = () => {
    if (run.length >= 2) {
      const top = run.map(
        (i) => `${x(i).toFixed(1)},${y(sample[i].baseline_high as number).toFixed(1)}`,
      );
      const bottom = [...run]
        .reverse()
        .map(
          (i) => `${x(i).toFixed(1)},${y(sample[i].baseline_low as number).toFixed(1)}`,
        );
      bands.push([...top, ...bottom].join(" "));
    }
    run = [];
  };
  sample.forEach((p, i) => {
    if (p.baseline_low != null && p.baseline_high != null) run.push(i);
    else flushRun();
  });
  flushRun();

  // caption sits just above the band's bottom edge at its right end
  let bandCaptionY: number | null = null;
  for (let i = sample.length - 1; i >= 0; i--) {
    const p = sample[i];
    if (p.baseline_low != null) {
      bandCaptionY = Math.min(Math.max(y(p.baseline_low) - 5, Y_TOP + 10), 164);
      break;
    }
  }

  // end dot on the last real reading
  let endDot: { cx: number; cy: number } | null = null;
  for (let i = sample.length - 1; i >= 0; i--) {
    if (sample[i].value != null) {
      endDot = { cx: x(i), cy: y(sample[i].value as number) };
      break;
    }
  }

  // flag dots — nearest sample to each flag date, on the data line
  const flagDots: { cx: number; cy: number; level: "amber" | "red" }[] = [];
  for (const flag of series.flags) {
    let idx = sample.findIndex((p) => p.date >= flag.date);
    if (idx === -1) idx = sample.length - 1;
    let vi = -1;
    for (let d = 0; d < sample.length; d++) {
      if (sample[idx - d]?.value != null) {
        vi = idx - d;
        break;
      }
      if (sample[idx + d]?.value != null) {
        vi = idx + d;
        break;
      }
    }
    if (vi === -1) continue;
    flagDots.push({
      cx: x(vi),
      cy: y(sample[vi].value as number),
      level: flag.risk_level,
    });
  }
  const lastRed = [...flagDots].reverse().find((d) => d.level === "red") ?? null;

  const mid = (hi + lo) / 2;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
      <svg
        width="310"
        height="170"
        viewBox={`0 0 ${CHART_W} ${CHART_H}`}
        style={{ flexShrink: 0, maxWidth: "100%" }}
      >
        <line x1="0" y1={Y_TOP} x2={CHART_W} y2={Y_TOP} stroke="#EFECE6" />
        <line x1="0" y1="85" x2={CHART_W} y2="85" stroke="#EFECE6" />
        <line x1="0" y1={Y_BOT} x2={CHART_W} y2={Y_BOT} stroke="#EFECE6" />
        {bands.map((pts, i) => (
          <motion.polygon
            key={i}
            points={pts}
            fill="#1D1D1F0D"
            initial={reduced ? false : { opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.4, ease: EASE_OUT, delay: bandDelay }}
          />
        ))}
        {bandCaptionY != null && (
          <motion.text
            x="298"
            y={bandCaptionY}
            fontFamily="JetBrains Mono"
            fontSize="9"
            fontWeight="500"
            textAnchor="end"
            fill="#9A958B"
            initial={reduced ? false : { opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.4, ease: EASE_OUT, delay: bandDelay + 0.1 }}
          >
            your usual range
          </motion.text>
        )}
        {segs.map((d, i) => (
          <motion.path
            key={i}
            d={d}
            fill="none"
            stroke="#1D1D1F"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
            initial={reduced ? false : { pathLength: 0 }}
            animate={{ pathLength: 1 }}
            transition={{
              duration: 0.9,
              ease: EASE_OUT,
              delay: drawDelay + i * 0.08,
            }}
          />
        ))}
        {/* axis labels AFTER the line so their white halo keeps them readable
            when the data hugs the top/bottom edge */}
        <text x="0" y="16" fontFamily="JetBrains Mono" fontSize="9.5" fontWeight="500" fill="#A8A399" stroke="#FFFFFF" strokeWidth="3" paintOrder="stroke">
          {axisLabel(hi, range_)}
        </text>
        <text x="0" y="81" fontFamily="JetBrains Mono" fontSize="9.5" fontWeight="500" fill="#A8A399" stroke="#FFFFFF" strokeWidth="3" paintOrder="stroke">
          {axisLabel(mid, range_)}
        </text>
        <text x="0" y="146" fontFamily="JetBrains Mono" fontSize="9.5" fontWeight="500" fill="#A8A399" stroke="#FFFFFF" strokeWidth="3" paintOrder="stroke">
          {axisLabel(lo, range_)}
        </text>
        {endDot && (
          <motion.circle
            cx={endDot.cx}
            cy={endDot.cy}
            fill="#1D1D1F"
            stroke="#FFFFFF"
            strokeWidth="2"
            initial={reduced ? false : { r: 0, opacity: 0 }}
            animate={{ r: 4, opacity: 1 }}
            transition={{
              type: "spring",
              stiffness: 420,
              damping: 24,
              delay: popDelay,
            }}
          />
        )}
        {flagDots.map((d, i) => (
          <motion.circle
            key={i}
            cx={d.cx}
            cy={d.cy}
            fill={d.level === "red" ? "#DC2626" : "#D97706"}
            stroke="#FFFFFF"
            strokeWidth="2"
            initial={reduced ? false : { r: 0, opacity: 0 }}
            animate={{ r: d.level === "red" ? 5.5 : 5, opacity: 1 }}
            transition={{
              type: "spring",
              stiffness: 420,
              damping: 24,
              delay:
                popDelay +
                (d.level === "red" ? 0.15 : 0) +
                Math.min(i * 0.05, 0.3),
            }}
          />
        ))}
        {lastRed && (
          <motion.text
            x={Math.min(Math.max(lastRed.cx, 30), 280)}
            y={Math.max(lastRed.cy - 18, 10)}
            fontFamily="JetBrains Mono"
            fontSize="9"
            fontWeight="600"
            letterSpacing="0.08em"
            textAnchor="middle"
            fill="#A61B1B"
            initial={reduced ? false : { opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.35, ease: EASE_OUT, delay: popDelay + 0.3 }}
          >
            FLAGGED
          </motion.text>
        )}
      </svg>
      <div
        style={{
          alignItems: "center",
          display: "flex",
          justifyContent: "space-between",
        }}
      >
        <div
          style={{
            color: "#A8A399",
            fontFamily: font.mono,
            fontSize: 9.5,
            fontWeight: 500,
            lineHeight: "12px",
          }}
        >
          {RANGE_LEFT_LABEL[range]}
        </div>
        <div
          style={{
            color: "#A8A399",
            fontFamily: font.mono,
            fontSize: 9.5,
            fontWeight: 500,
            lineHeight: "12px",
          }}
        >
          YESTERDAY
        </div>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------- cards

function MetricHeader({ slot }: { slot: MetricSlot }) {
  return (
    <div
      style={{
        alignItems: "flex-start",
        display: "flex",
        justifyContent: "space-between",
      }}
    >
      <div style={{ display: "flex", flexDirection: "column", gap: 2 }}>
        <div
          style={{
            color: "#1D1D1F",
            fontFamily: font.display,
            fontSize: 17,
            fontWeight: 600,
            letterSpacing: "-0.01em",
            lineHeight: "22px",
          }}
        >
          {METRIC_LABELS[slot.metric] ?? slot.metric}
        </div>
        <div
          style={{
            color: "#8A867E",
            fontFamily: font.body,
            fontSize: 12,
            lineHeight: "16px",
          }}
        >
          {METRIC_SUBTITLES[slot.metric] ?? "from your wearable"}
        </div>
      </div>
      <StatusTag level={slot.level} label={RISK_LABEL[slot.level]} />
    </div>
  );
}

function DeltaArrow({ up, color }: { up: boolean; color: string }) {
  const d = up
    ? "M6 2.5 L6 9.5 M6 2.5 L3 5.5 M6 2.5 L9 5.5"
    : "M6 9.5 L6 2.5 M6 9.5 L3 6.5 M6 9.5 L9 6.5";
  return (
    <svg width="11" height="11" viewBox="0 0 12 12" style={{ flexShrink: 0 }}>
      <path
        d={d}
        fill="none"
        stroke={color}
        strokeWidth="1.7"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

function ExpandedMetricCard({
  slot,
  range,
  series,
  order,
  onRetry,
  onAsk,
}: {
  slot: MetricSlot;
  range: RangeValue;
  series: Series | "error" | undefined;
  /** Reveal order of this card's section — times the chart + delta entrances */
  order: number;
  onRetry: () => void;
  onAsk: () => void;
}) {
  const reduced = useReducedMotion();
  const fired = slot.level !== "green";

  let latest: number | null = null;
  let baseline: number | null = null;
  if (series && series !== "error") {
    for (let i = series.points.length - 1; i >= 0; i--) {
      const p = series.points[i];
      if (latest == null && p.value != null) latest = p.value;
      if (baseline == null && p.baseline != null) baseline = p.baseline;
      if (latest != null && baseline != null) break;
    }
  }
  const delta = latest != null && baseline != null ? latest - baseline : null;
  const lastFlag =
    series && series !== "error" && series.flags.length > 0
      ? series.flags[series.flags.length - 1]
      : null;

  return (
    <Card style={{ gap: 15 }}>
      <MetricHeader slot={slot} />

      {series === "error" && (
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <div
            style={{
              color: "#6B675F",
              fontFamily: font.body,
              fontSize: 13,
              lineHeight: "19px",
            }}
          >
            We couldn't load this chart. Please try again.
          </div>
          <PillButton variant="secondary" onClick={onRetry}>
            Try again
          </PillButton>
        </div>
      )}

      {series && series !== "error" && (
        <>
          {latest != null ? (
            <div style={{ alignItems: "flex-end", display: "flex", gap: 10 }}>
              <div
                style={{
                  color: "#1D1D1F",
                  fontFamily: font.mono,
                  fontSize: 33,
                  fontWeight: 500,
                  letterSpacing: "-0.04em",
                  lineHeight: "36px",
                }}
              >
                {metricValue(latest, slot.metric)}
              </div>
              <div
                style={{
                  color: "#8A867E",
                  fontFamily: font.body,
                  fontSize: 13,
                  lineHeight: "20px",
                }}
              >
                {METRIC_UNIT_PHRASES[slot.metric] ?? ""}
              </div>
              {fired && delta != null && (
                <motion.div
                  initial={reduced ? false : { opacity: 0, x: -6 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{
                    duration: 0.35,
                    ease: EASE_OUT,
                    delay: revealDelay(order) + 0.2,
                  }}
                  style={{
                    alignItems: "center",
                    display: "flex",
                    gap: 3,
                    paddingBottom: 2,
                  }}
                >
                  <DeltaArrow up={delta >= 0} color={RISK_COLOR[slot.level]} />
                  <div
                    style={{
                      color: RISK_COLOR[slot.level],
                      fontFamily: font.mono,
                      fontSize: 13,
                      fontWeight: 600,
                      lineHeight: "16px",
                    }}
                  >
                    {Math.abs(delta).toFixed(1)}
                  </div>
                </motion.div>
              )}
            </div>
          ) : (
            <div
              style={{
                color: "#6B675F",
                fontFamily: font.body,
                fontSize: 13,
                lineHeight: "19px",
              }}
            >
              Watching — not enough data yet.
            </div>
          )}

          {latest != null && (
            <TimelineChart
              key={`${slot.metric}:${range}`}
              series={series}
              range={range}
              drawDelay={revealDelay(order) + 0.25}
            />
          )}

          {fired && (
            <div style={{ display: "flex", flexDirection: "column", gap: 13 }}>
              {lastFlag && (
                <div
                  style={{
                    color: "#1D1D1F",
                    fontFamily: font.body,
                    fontSize: 13,
                    fontWeight: 500,
                    lineHeight: "19px",
                  }}
                >
                  {lastFlag.headline}
                </div>
              )}
              {slot.card?.citation && (
                <CitationLink
                  short={slot.card.citation.short}
                  url={slot.card.citation.url}
                />
              )}
              <PillButton onClick={onAsk}>Ask why we flagged this</PillButton>
            </div>
          )}
        </>
      )}
    </Card>
  );
}

// ---------------------------------------------------------------- screen

export default function Timeline() {
  const navigate = useNavigate();
  const reduced = useReducedMotion();
  const userId = useSession((s) => s.userId);
  const name = useSession((s) => s.name);
  const { data, loading, error, fetch: fetchPredictions } = usePredictions();

  const [backstageOpen, setBackstageOpen] = useState(false);
  const [askOpen, setAskOpen] = useState(false);
  const [range, setRange] = useState<RangeValue>("14");
  const [expanded, setExpanded] = useState<string | null>(null);
  const [seriesMap, setSeriesMap] = useState<
    Record<string, Series | "error" | undefined>
  >({});

  // predictions — fetch once per user
  useEffect(() => {
    if (!userId || loading || error) return;
    if (data && data.user_id === userId) return;
    fetchPredictions(userId);
  }, [userId, data, loading, error, fetchPredictions]);

  // no metric slots (and no series fetches) until the user has data
  const slots = data && data.cards.length > 0 ? computeSlots(data.cards) : [];
  const expandedMetric =
    expanded && slots.some((s) => s.metric === expanded)
      ? expanded
      : slots[0]?.metric ?? null;
  const seriesKey = expandedMetric ? `${expandedMetric}:${range}` : null;

  // series — fetch the expanded metric for the chosen range
  useEffect(() => {
    if (!userId || !expandedMetric || !seriesKey) return;
    if (seriesMap[seriesKey] !== undefined) return;
    let cancelled = false;
    api
      .series(userId, expandedMetric, Number(range))
      .then((s) => {
        if (!cancelled) setSeriesMap((m) => ({ ...m, [seriesKey]: s }));
      })
      .catch(() => {
        if (!cancelled) setSeriesMap((m) => ({ ...m, [seriesKey]: "error" }));
      });
    return () => {
      cancelled = true;
    };
  }, [userId, expandedMetric, range, seriesKey, seriesMap]);

  // reset cached series when the user changes (skip the initial mount)
  const seenUser = useRef(userId);
  useEffect(() => {
    if (seenUser.current === userId) return;
    seenUser.current = userId;
    setSeriesMap({});
    setExpanded(null);
  }, [userId]);

  const firedCount = data
    ? data.cards.filter((c) => !c.locked && c.risk_level !== "green").length
    : 0;
  const firstName = (name || "").trim().split(/\s+/)[0] || "";
  const headline =
    firedCount === 0
      ? firstName
        ? `All quiet today, ${firstName}.`
        : "All quiet today."
      : firedCount === 1
        ? firstName
          ? `One thing needs your eyes today, ${firstName}.`
          : "One thing needs your eyes today."
        : firstName
          ? `${firedCount} things need your eyes today, ${firstName}.`
          : `${firedCount} things need your eyes today.`;

  const checkedAt = new Date().toLocaleTimeString("en-US", {
    hour: "numeric",
    minute: "2-digit",
    hour12: true,
  });

  const expandedSlot = slots.find((s) => s.metric === expandedMetric) ?? null;

  return (
    <Screen>
      <Header title="Timeline" onTitleLongPress={() => setBackstageOpen(true)} />

      {data && data.cards.length === 0 && (
        <>
          <Reveal order={0} style={{ display: "flex", paddingBottom: 16 }}>
            <GradientPanel variant="timeline" height={128}>
              <HeroEyebrow>GUARDIAN · WAITING FOR DATA</HeroEyebrow>
              <HeroHeadline>
                {firstName
                  ? `Once your data is in, your story starts here, ${firstName}.`
                  : "Once your data is in, your story starts here."}
              </HeroHeadline>
            </GradientPanel>
          </Reveal>
          <Reveal order={1}>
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
              No story to draw yet
            </div>
            <div
              style={{
                color: "#6B675F",
                fontFamily: font.body,
                fontSize: 13,
                lineHeight: "19px",
              }}
            >
              Bring in your health data and this page becomes a picture of how
              you're doing over time.
            </div>
            <PillButton variant="secondary" onClick={() => navigate("/connect")}>
              Bring in my data
            </PillButton>
          </Card>
          </Reveal>
        </>
      )}

      {data && data.cards.length > 0 && (
        <>
          <Reveal order={0} style={{ display: "flex", paddingBottom: 16 }}>
            <GradientPanel variant="timeline" height={128}>
              <HeroEyebrow>GUARDIAN · CHECKED {checkedAt}</HeroEyebrow>
              <HeroHeadline>{headline}</HeroHeadline>
            </GradientPanel>
          </Reveal>

          <Reveal order={1} style={{ display: "flex", paddingBottom: 16 }}>
            <SegmentedPicker
              options={RANGE_OPTIONS}
              value={range}
              onChange={setRange}
            />
          </Reveal>

          <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            {slots.map((slot, i) => {
              const order = 2 + Math.min(i, 7);
              return (
                <Reveal key={slot.metric} order={order}>
                  {/* no initial={false}: PresenceContext would suppress the
                      chart's first line-draw; the mount unfold fits the cascade */}
                  <AnimatePresence mode="wait">
                    {slot.metric === expandedMetric ? (
                      <motion.div
                        key="expanded"
                        initial={reduced ? false : { height: 0, opacity: 0 }}
                        animate={{ height: "auto", opacity: 1 }}
                        exit={reduced ? undefined : { height: 0, opacity: 0 }}
                        transition={{ duration: 0.32, ease: EASE_OUT }}
                        style={{ overflow: "hidden" }}
                      >
                        <ExpandedMetricCard
                          slot={slot}
                          range={range}
                          series={seriesKey ? seriesMap[seriesKey] : undefined}
                          order={order}
                          onRetry={() =>
                            seriesKey &&
                            setSeriesMap((m) => ({
                              ...m,
                              [seriesKey]: undefined,
                            }))
                          }
                          onAsk={() => setAskOpen(true)}
                        />
                      </motion.div>
                    ) : (
                      <motion.div
                        key="collapsed"
                        initial={reduced ? false : { height: 0, opacity: 0 }}
                        animate={{ height: "auto", opacity: 1 }}
                        exit={reduced ? undefined : { height: 0, opacity: 0 }}
                        transition={{ duration: 0.32, ease: EASE_OUT }}
                        style={{ overflow: "hidden" }}
                      >
                        <Card
                          style={{ gap: 4, cursor: "pointer" }}
                          onClick={() => setExpanded(slot.metric)}
                        >
                          <MetricHeader slot={slot} />
                        </Card>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </Reveal>
              );
            })}
          </div>
        </>
      )}

      {!data && error && (
        <Reveal order={0}>
        <Card style={{ gap: 14 }}>
          <div
            style={{
              color: "#1D1D1F",
              fontFamily: font.body,
              fontSize: 13,
              lineHeight: "19px",
            }}
          >
            We couldn't load your timeline. Please try again.
          </div>
          <PillButton onClick={() => userId && fetchPredictions(userId)}>
            Try again
          </PillButton>
        </Card>
        </Reveal>
      )}

      <Backstage open={backstageOpen} onClose={() => setBackstageOpen(false)} />
      <AskSheet
        key={expandedMetric ?? "ask"}
        open={askOpen}
        onClose={() => setAskOpen(false)}
        seedQuestion={
          expandedSlot && expandedSlot.card
            ? `Why did you flag my ${(
                METRIC_LABELS[expandedSlot.metric] ?? "results"
              ).toLowerCase()}?`
            : undefined
        }
      />
    </Screen>
  );
}
