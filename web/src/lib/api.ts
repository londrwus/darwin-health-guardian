// Thin typed fetch wrapper for the Darwin backend.
// Demo auth: X-User-Id header (only required by the upload endpoint).
import type {
  AdvanceResponse,
  AskResponse,
  CallKind,
  CallLog,
  CallStart,
  MessagesResponse,
  ModelInfo,
  OrdersResponse,
  PersonaUser,
  Plan,
  PlanResponse,
  Predictions,
  SeedResponse,
  Series,
  UploadAccepted,
  UploadProgress,
  User,
  UserIn,
} from "./types";

// Default: same host the page was loaded from, port 8000 — so opening the app
// via the PC's LAN IP on a phone reaches the backend without any config.
export const API_BASE: string =
  import.meta.env.VITE_API_BASE_URL ??
  `http://${window.location.hostname}:8000`;

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, init);
  if (!res.ok) {
    let detail = `Something went wrong (${res.status}).`;
    try {
      const body = await res.json();
      if (typeof body?.detail === "string") detail = body.detail;
    } catch {
      /* non-JSON error body — keep generic message */
    }
    throw new ApiError(res.status, detail);
  }
  return (await res.json()) as T;
}

function json(body: unknown): RequestInit {
  return {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  };
}

export const api = {
  // users
  listUsers: () => request<User[]>("/users"),
  /** Demo people already in the backend — never seeds, hides junk fixture users. */
  listPersonas: async (): Promise<PersonaUser[]> =>
    (await request<User[]>("/users"))
      .filter((u) => u.persona != null)
      .map((u) => ({
        user_id: u.user_id,
        persona: u.persona as string,
        name: u.name,
        phone: u.phone_e164,
      })),
  getUser: (id: number) => request<User>(`/users/${id}`),
  createUser: (body: UserIn) => request<User>("/users", json(body)),
  lookupUser: (phone: string) =>
    request<User>(`/users/lookup?phone=${encodeURIComponent(phone)}`),

  // uploads
  uploadAppleExport: (userId: number, file: File) => {
    const form = new FormData();
    form.append("file", file);
    return request<UploadAccepted>("/uploads/apple-export", {
      method: "POST",
      headers: { "X-User-Id": String(userId) },
      body: form,
    });
  },
  uploadWearable: (userId: number, provider: "oura" | "whoop", file: File) => {
    const form = new FormData();
    form.append("file", file);
    return request<UploadAccepted>(`/uploads/wearable?provider=${provider}`, {
      method: "POST",
      headers: { "X-User-Id": String(userId) },
      body: form,
    });
  },
  uploadProgress: (uploadId: string) =>
    request<UploadProgress>(`/uploads/${uploadId}`),

  // predictions
  predictions: (userId: number) => request<Predictions>(`/predictions/${userId}`),
  ask: (userId: number, question: string) =>
    request<AskResponse>(`/predictions/${userId}/ask`, json({ question })),
  narrativeUrl: (userId: number) => `${API_BASE}/predictions/${userId}/narrative`,

  // metrics
  series: (userId: number, metric: string, days = 365) =>
    request<Series>(
      `/metrics/${userId}/series?metric=${encodeURIComponent(metric)}&days=${days}`,
    ),

  // plan
  plan: (userId: number) => request<PlanResponse>(`/plan/${userId}`),
  /** Darwin drafts a first plan from the person's data (no onboarding call needed). */
  buildPlanAuto: (userId: number) =>
    request<PlanResponse>(`/plan/${userId}/build-auto`, { method: "POST" }),
  patchPlan: (userId: number, plan: Partial<Plan>) =>
    request<PlanResponse>(`/plan/${userId}`, {
      ...json({ plan }),
      method: "PATCH",
    }),

  // calls & orders
  startCall: (kind: CallKind, userId: number) =>
    request<CallStart>(`/calls/${kind}`, json({ user_id: userId })),
  calls: (userId: number) => request<CallLog>(`/calls/${userId}`),
  orders: (userId: number) => request<OrdersResponse>(`/orders/${userId}`),
  getMessages: (userId: number) =>
    request<MessagesResponse>(`/messages/${userId}`),
  /** Opens as a PDF in a new tab — plain URL, not a fetch. */
  gpLetterUrl: (userId: number) => `${API_BASE}/gp-letter/${userId}`,
  // NOTE: source registers /realtime/webrtc-token (openapi.json says /calls/webrtc-token — wrong)
  webrtcToken: (userId: number, kind = "concierge") =>
    request<Record<string, unknown>>(
      "/realtime/webrtc-token",
      json({ user_id: userId, kind }),
    ),

  // about
  aboutModel: () => request<ModelInfo>("/about/model"),

  // demo controls (presenter panel)
  demoSeed: (days = 300) =>
    request<SeedResponse>(`/demo/seed?days=${days}`, { method: "POST" }),
  demoAdvance: (userId: number, days = 2, toStart = false) =>
    request<AdvanceResponse>(
      `/demo/advance?user_id=${userId}&days=${days}&to_start=${toStart}`,
      { method: "POST" },
    ),
  demoAdvanceReset: (userId: number) =>
    request<{ user_id: number; reset: boolean }>(
      `/demo/advance/reset?user_id=${userId}`,
      { method: "POST" },
    ),
};
