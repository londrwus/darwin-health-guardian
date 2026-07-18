// API types — derived from contract/openapi.json + contract/examples/ (real captured responses)
// and app/api/* router sources. Do not invent fields; the backend is the source of truth.

export type RiskLevel = "green" | "amber" | "red";
export type Trend = "stable" | "worsening" | "unknown";

export type Area =
  | "cardio"
  | "mobility"
  | "cycle"
  | "engagement"
  | "fall_risk"
  | "illness"
  | "recovery"
  | "sleep"
  // expanded areas R10-R17 (docs/05b)
  | "metabolic"
  | "hypertension"
  | "afib"
  | "sleep_apnea"
  | "respiratory"
  | "fitness"
  | "weight"
  | "mood";

export interface User {
  user_id: number;
  name: string;
  phone_e164: string | null;
  tz: string;
  persona: string | null;
}

export interface UserIn {
  name: string;
  phone_e164?: string | null;
  tz?: string;
}

export interface Citation {
  short: string;
  url: string;
  finding: string;
}

export interface Card {
  area: Area;
  title: string;
  locked: boolean;
  risk_level: RiskLevel;
  trend: Trend;
  headline: string;
  action: string | null;
  /** only present on locked cards */
  reason?: string;
  citation: Citation | null;
  evidence: string[];
  technical_detail: string | null;
  source_rule: string | null;
  /** optional — absent on engagement/fall_risk and some green cards */
  model_score?: number;
}

export interface PredictionTiming {
  fetch_ms: number;
  rules_ms: number;
  model_ms: number;
  total_ms: number;
}

export interface Predictions {
  user_id: number;
  /** absent when the user has no health data yet */
  as_of?: string; // YYYY-MM-DD
  cards: Card[]; // one card per unlocked/locked area (16 areas), or [] before any upload
  /** absent when the user has no health data yet */
  timing?: PredictionTiming;
  /** plain-English note, only on the no-data response */
  message?: string;
}

export interface Narrative {
  headline: string;
  action: string;
  narrative: string;
  clinician_note: string; // flat SBAR paragraph string
}

export type NarrativeField = keyof Narrative;

export interface AskResponse {
  answer: string;
  grounded: boolean;
  refused: boolean;
  redirect: string; // "" when answered
}

export interface SeriesPoint {
  date: string; // YYYY-MM-DD
  value: number | null; // null = gap — render a line break, not zero
  baseline: number | null;
  baseline_low: number | null;
  baseline_high: number | null;
}

export interface SeriesFlag {
  date: string;
  area: string;
  risk_level: "amber" | "red";
  headline: string;
}

export interface Series {
  metric: string;
  days: number;
  points: SeriesPoint[];
  flags: SeriesFlag[];
}

export interface UploadAccepted {
  upload_id: string;
  message: string;
}

export type UploadStage = "unzip" | "parse" | "features" | "done" | "error";

export interface UploadProgress {
  status: "queued" | "running" | "done" | "error";
  stage: UploadStage;
  pct: number;
  user_id: number;
  counts?: Record<string, number>;
  days?: number;
  message?: string;
}

export interface CallPrefs {
  frequency: string;
  quiet_hours: { start: string; end: string };
  preferred_time: string;
}

export interface Plan {
  goals: string[];
  summary: string;
  call_prefs: CallPrefs;
  focus_areas: string[];
  review_date: string;
  weekly_actions: string[];
  /** app-added key (PATCH /plan merges top-level keys): actions checked off this week */
  done_actions?: string[];
  /** true when Darwin drafted this plan from data (no onboarding call yet) */
  auto_drafted?: boolean;
}

export interface PlanResponse {
  user_id: number;
  plan: Plan;
  updated_at?: string; // present on GET, absent on PATCH response
}

export type CallKind = "onboarding" | "verify" | "now";

export interface ClinicianSummary {
  situation: string;
  background: string;
  assessment: string;
  recommendation: string;
}

export interface CallLogEntry {
  call_id: number;
  kind: string;
  status: string; // queued | initiated | completed | failed | not_dialed
  summary: string | null;
  clinician_summary: ClinicianSummary | null;
  /** full conversation text — lines like "Agent: …" / "User: …" (null when nothing was recorded) */
  transcript: string | null;
  started_at: string | null;
}

export interface CallLog {
  user_id: number;
  calls: CallLogEntry[];
}

export type CallStart =
  | { call_id: number; call_sid: string; status: "initiated"; to: string }
  | {
      call_id: number;
      status: "not_dialed";
      reason: string;
      would_call: string;
      kind: string;
    };

export interface Order {
  order_id: number;
  item: string;
  status: string; // pending | confirmed | paid | ...
  confirmation: string; // "BX-XXXXXX"
  created_at: string | null;
  /** optional — present once the shop backend lands (nullable on old rows) */
  product_key?: string | null;
  price_pence?: number | null;
  payment_link?: string | null;
  paid_at?: string | null;
}

export interface OrdersResponse {
  user_id: number;
  orders: Order[];
}

/** One SMS the guardian sent (or tried to send) — GET /messages/{user_id}. */
export type MessageKind =
  | "payment_link"
  | "gp_letter_link"
  | "calendar_invite"
  | "evidence_link"
  | "recap";

export interface Message {
  id: number;
  kind: string; // MessageKind, kept open for new kinds
  body: string;
  link: string | null;
  status: string; // sent | in_app (delivered inside the app) | failed
  call_sid: string | null;
  created_at: string;
}

export interface MessagesResponse {
  user_id: number;
  messages: Message[];
}

export interface SeedUser {
  user_id: number;
  persona: string;
  name: string;
  phone: string;
  provider: "apple" | "oura" | "whoop";
  days: number;
  metrics: Record<string, number>;
}

/** A demo person for pickers — satisfied by SeedUser and by GET /users rows
 *  (which lack provider/days). Junk fixture users (persona null) are filtered out. */
export interface PersonaUser {
  user_id: number;
  persona: string;
  name: string;
  phone: string | null;
  provider?: string;
  days?: number;
}

export interface SeedResponse {
  seeded: number;
  users: SeedUser[];
}

export interface AdvanceResponse {
  user_id: number;
  as_of: string;
  latest: string;
  fired: { area: string; risk_level: RiskLevel }[];
}

export interface ModelTarget {
  status: string;
  positives: number;
  prevalence: number;
  auc_mean: number;
  auc_std: number;
  pr_auc_mean: number;
  artifact_kb: number;
}

export interface ModelMeta {
  version: string;
  feature_order: string[];
  n_samples: number;
  n_features: number;
  training_sources: string[];
  targets: Record<string, ModelTarget>;
  trained_on: string;
}

export interface ModelMetaRulesOnly {
  status: "rules-only";
  message: string;
  targets: [];
  training_sources: [];
}

export type ModelInfo = ModelMeta | ModelMetaRulesOnly;

/** Which metric series a flagged area appears on (mirror of backend AREA_METRICS). */
export const AREA_METRICS: Record<Area, string[]> = {
  illness: ["resp_rate", "resting_hr"],
  cardio: ["resting_hr", "hrv_sdnn"],
  mobility: ["walking_speed", "walking_steadiness"],
  recovery: ["hrv_sdnn", "recovery_score"],
  sleep: ["sleep_duration", "sleep_onset_hour"],
  cycle: ["temp_deviation"],
  fall_risk: ["walking_double_support", "walking_steadiness"],
  engagement: ["steps"],
  // expanded areas R10-R17 (docs/05b)
  metabolic: ["resting_hr", "weight"],
  hypertension: ["resting_hr", "hrv_sdnn"],
  afib: ["resting_hr"],
  sleep_apnea: ["spo2", "sleep_efficiency"],
  respiratory: ["resp_rate", "spo2"],
  fitness: ["vo2max", "steps"],
  weight: ["weight", "steps"],
  mood: ["steps", "sleep_duration"],
};

/** Plain-English metric names (reading age ~11 — CLAUDE.md rule 9). */
export const METRIC_LABELS: Record<string, string> = {
  resting_hr: "Resting heart rate",
  resp_rate: "Breathing rate",
  hrv_sdnn: "Heart rhythm variety",
  walking_speed: "Walking speed",
  walking_steadiness: "Walking steadiness",
  walking_double_support: "Walking balance",
  recovery_score: "Recovery score",
  sleep_duration: "Sleep length",
  sleep_onset_hour: "Bedtime",
  temp_deviation: "Body temperature",
  steps: "Daily steps",
  spo2: "Overnight oxygen",
  sleep_efficiency: "Sleep quality",
  vo2max: "Fitness score",
  weight: "Weight",
};

export const METRIC_UNITS: Record<string, string> = {
  resting_hr: "bpm",
  resp_rate: "/min",
  hrv_sdnn: "ms",
  walking_speed: "m/s",
  walking_steadiness: "%",
  walking_double_support: "%",
  recovery_score: "%",
  sleep_duration: "h",
  sleep_onset_hour: "h",
  temp_deviation: "°C",
  steps: "steps",
  spo2: "%",
  sleep_efficiency: "%",
  vo2max: "mL/kg/min",
  weight: "kg",
};
