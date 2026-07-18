// MSW server backed by the REAL captured backend responses in contract/examples/.
// Tests run against exactly what the live API returns.
import { http, HttpResponse } from "msw";
import { setupServer } from "msw/node";

import demoSeed from "../../../contract/examples/screen1_demo_seed.json";
import uploadAccepted from "../../../contract/examples/screen1_upload_accepted.json";
import uploadProgress from "../../../contract/examples/screen1_upload_progress.json";
import uploadDone from "../../../contract/examples/screen1_upload_done.json";
import aboutModel from "../../../contract/examples/screen2_about_model.json";
import askWhyDavid from "../../../contract/examples/screen2_ask_why_david.json";
import narrativeSarah from "../../../contract/examples/screen2_narrative_sarah.json";
import predictionsDavid from "../../../contract/examples/screen2_predictions_david_cardio_mobility.json";
import predictionsGreg from "../../../contract/examples/screen2_predictions_greg_lapse.json";
import predictionsPresenter from "../../../contract/examples/screen2_predictions_presenter_locked.json";
import predictionsSarah from "../../../contract/examples/screen2_predictions_sarah_illness.json";
import seriesDavidRhr from "../../../contract/examples/screen3_series_david_resting_hr.json";
import seriesSarahResp from "../../../contract/examples/screen3_series_sarah_resp_rate.json";
import planDavid from "../../../contract/examples/screen4_plan_david.json";
import callsSarah from "../../../contract/examples/screen5_calls_sarah.json";
import ordersDavid from "../../../contract/examples/screen5_orders_david.json";

// Not captured yet — built to the pinned GET /messages/{user_id} contract
// (app/api/messages.py): newest first, status sent|in_app|failed.
// The newest message is stamped "just now" so the fresh "New message from
// Darwin" strip renders deterministically in tests.
const messagesSarah = {
  user_id: 6,
  messages: [
    {
      id: 3,
      kind: "payment_link",
      body: "Darwin: your at-home HbA1c test kit is £39.00. Pay here when you're ready: https://example.test/l/AbCd1234",
      link: "https://example.test/l/AbCd1234",
      status: "sent",
      call_sid: "CA123",
      created_at: new Date(Date.now() - 30 * 60_000).toISOString(),
    },
    {
      id: 2,
      kind: "calendar_invite",
      body: "Darwin: here's your review call invite for Friday 24 July, 10:00am.",
      link: "https://example.test/l/IcSx5678",
      status: "in_app",
      call_sid: null,
      created_at: "2026-07-17T21:30:00+00:00",
    },
    {
      id: 1,
      kind: "gp_letter_link",
      body: "Darwin: your note for the doctor is ready.",
      link: null,
      status: "sent",
      call_sid: null,
      created_at: "2026-07-17T21:25:00+00:00",
    },
  ],
};

export const fixtures = {
  demoSeed,
  messagesSarah,
  uploadAccepted,
  uploadProgress,
  uploadDone,
  aboutModel,
  askWhyDavid,
  narrativeSarah,
  predictionsDavid,
  predictionsGreg,
  predictionsPresenter,
  predictionsSarah,
  seriesDavidRhr,
  seriesSarahResp,
  planDavid,
  callsSarah,
  ordersDavid,
};

const BASE = "http://localhost:8000";

/** Per-persona predictions keyed by the user_id inside each fixture. */
const predictionsByUser: Record<number, unknown> = {
  [predictionsDavid.user_id]: predictionsDavid,
  [predictionsSarah.user_id]: predictionsSarah,
  [predictionsGreg.user_id]: predictionsGreg,
  [predictionsPresenter.user_id]: predictionsPresenter,
};

export const handlers = [
  http.get(`${BASE}/users`, () =>
    HttpResponse.json(
      demoSeed.users.map((u) => ({
        user_id: u.user_id,
        name: u.name,
        phone_e164: u.phone,
        tz: "Europe/London",
        persona: u.persona,
      })),
    ),
  ),
  http.get(`${BASE}/users/:id`, ({ params }) => {
    const u = demoSeed.users.find((x) => x.user_id === Number(params.id));
    return u
      ? HttpResponse.json({
          user_id: u.user_id,
          name: u.name,
          phone_e164: u.phone,
          tz: "Europe/London",
          persona: u.persona,
        })
      : HttpResponse.json(
          { detail: "We couldn't find that person." },
          { status: 404 },
        );
  }),
  http.post(`${BASE}/users`, async ({ request }) => {
    const body = (await request.json()) as { name: string; phone_e164?: string };
    return HttpResponse.json(
      {
        user_id: 99,
        name: body.name,
        phone_e164: body.phone_e164 ?? null,
        tz: "Europe/London",
        persona: null,
      },
      { status: 201 },
    );
  }),
  http.post(`${BASE}/demo/seed`, () => HttpResponse.json(demoSeed)),
  http.post(`${BASE}/uploads/apple-export`, ({ request }) => {
    if (!request.headers.get("x-user-id")) {
      return HttpResponse.json({ detail: "x-user-id required" }, { status: 422 });
    }
    return HttpResponse.json(uploadAccepted, { status: 202 });
  }),
  http.post(`${BASE}/uploads/wearable`, ({ request }) => {
    if (!request.headers.get("x-user-id")) {
      return HttpResponse.json({ detail: "x-user-id required" }, { status: 422 });
    }
    const provider = new URL(request.url).searchParams.get("provider");
    if (provider !== "oura" && provider !== "whoop") {
      return HttpResponse.json(
        { detail: "We can only read Oura or Whoop files here." },
        { status: 400 },
      );
    }
    return HttpResponse.json(uploadAccepted, { status: 202 });
  }),
  http.get(`${BASE}/uploads/:id`, () => HttpResponse.json(uploadDone)),
  http.get(`${BASE}/predictions/:id`, ({ params }) => {
    const data = predictionsByUser[Number(params.id)];
    return data
      ? HttpResponse.json(data)
      : HttpResponse.json({ detail: "We couldn't find that person." }, { status: 404 });
  }),
  http.post(`${BASE}/predictions/:id/ask`, () => HttpResponse.json(askWhyDavid)),
  http.get(`${BASE}/metrics/:id/series`, ({ request }) => {
    const metric = new URL(request.url).searchParams.get("metric");
    return HttpResponse.json(metric === "resp_rate" ? seriesSarahResp : seriesDavidRhr);
  }),
  http.get(`${BASE}/plan/:id`, () => HttpResponse.json(planDavid)),
  http.post(`${BASE}/plan/:id/build-auto`, ({ params }) =>
    HttpResponse.json({
      user_id: Number(params.id),
      plan: { ...planDavid.plan, auto_drafted: true },
    }),
  ),
  http.patch(`${BASE}/plan/:id`, async ({ request }) => {
    const body = (await request.json()) as { plan: Record<string, unknown> };
    return HttpResponse.json({
      user_id: planDavid.user_id,
      plan: { ...planDavid.plan, ...body.plan },
    });
  }),
  http.post(`${BASE}/calls/now`, () =>
    HttpResponse.json({
      call_id: 12,
      status: "not_dialed",
      reason: "Set PUBLIC_BASE_URL to enable calling.",
      would_call: "+447700900123",
      kind: "now",
    }),
  ),
  http.get(`${BASE}/calls/:id`, () => HttpResponse.json(callsSarah)),
  http.get(`${BASE}/orders/:id`, () => HttpResponse.json(ordersDavid)),
  http.get(`${BASE}/messages/:id`, () => HttpResponse.json(messagesSarah)),
  http.get(`${BASE}/about/model`, () => HttpResponse.json(aboutModel)),
];

export const server = setupServer(...handlers);
