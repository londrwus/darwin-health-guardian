// Plan screen tests — run against the MSW server backed by real captured API responses.
import { beforeEach, describe, expect, it } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { delay, http, HttpResponse } from "msw";
import { server, fixtures } from "../test/server";
import { useSession } from "../store/useSession";
import { useCall } from "../store/useCall";
import Plan from "./Plan";

const BASE = "http://localhost:8000";

function renderPlan() {
  return render(
    <MemoryRouter>
      <Plan />
    </MemoryRouter>,
  );
}

beforeEach(() => {
  useSession.getState().setUser({ userId: 4, name: "David Okafor" });
  useCall.getState().reset();
});

describe("Plan screen", () => {
  it("renders goals, weekly actions and the check-in panel from the david fixture", async () => {
    renderPlan();

    // Goals card
    expect(await screen.findByText("Protect your heart health")).toBeInTheDocument();
    expect(screen.getByText("Keep walking regularly")).toBeInTheDocument();
    expect(screen.getByText("YOUR GOALS")).toBeInTheDocument();
    expect(screen.getByText("01")).toBeInTheDocument();
    expect(screen.getByText("02")).toBeInTheDocument();

    // Weekly checklist (all still to do — fixture has no done_actions)
    expect(screen.getByText("This week")).toBeInTheDocument();
    expect(screen.getByText("Walk for 10 minutes every day")).toBeInTheDocument();
    expect(
      screen.getByText("Check your resting heart rate once a week"),
    ).toBeInTheDocument();
    expect(screen.getByText("0/3")).toBeInTheDocument();

    // Bottom call panel: eyebrow from review_date (2026-07-25) + preferred_time
    expect(
      screen.getByText(/NEXT CHECK-IN CALL · SATURDAY 25 JULY · 18:00/),
    ).toBeInTheDocument();
    expect(screen.getByText("Anything on your mind? Don't wait.")).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /call my guardian now/i }),
    ).toBeInTheDocument();
    expect(screen.getByText("We stay quiet 21:00 – 08:00.")).toBeInTheDocument();

    // No step target in these goals — no invented progress bar
    expect(screen.queryByText(/TODAY/)).not.toBeInTheDocument();
  });

  it("checking an action fires PATCH with done_actions and strikes the row", async () => {
    let patchedBody: { plan?: { done_actions?: string[] } } | null = null;
    server.use(
      http.patch(`${BASE}/plan/:id`, async ({ request }) => {
        patchedBody = (await request.json()) as typeof patchedBody;
        return HttpResponse.json({
          user_id: 4,
          plan: { ...fixtures.planDavid.plan, ...patchedBody?.plan },
        });
      }),
    );

    renderPlan();
    const row = await screen.findByRole("button", {
      name: /walk for 10 minutes every day/i,
    });
    await userEvent.click(row);

    // Optimistic strike-through + ring update
    const label = screen.getByText("Walk for 10 minutes every day");
    expect(label.style.textDecoration).toContain("line-through");
    expect(screen.getByText("1/3")).toBeInTheDocument();

    await waitFor(() => expect(patchedBody).not.toBeNull());
    expect(patchedBody!.plan?.done_actions).toEqual([
      "Walk for 10 minutes every day",
    ]);
  });

  it("shows a real steps progress bar when a goal names a step target", async () => {
    server.use(
      http.get(`${BASE}/plan/:id`, () =>
        HttpResponse.json({
          user_id: 4,
          plan: { ...fixtures.planDavid.plan, goals: ["Walk 8,000 steps a day"] },
          updated_at: "2026-07-17T21:11:48+00:00",
        }),
      ),
      http.get(`${BASE}/metrics/:id/series`, () =>
        HttpResponse.json({
          metric: "steps",
          days: 7,
          points: [
            {
              date: "2026-07-16",
              value: 5400,
              baseline: null,
              baseline_low: null,
              baseline_high: null,
            },
            {
              date: "2026-07-17",
              value: null,
              baseline: null,
              baseline_low: null,
              baseline_high: null,
            },
          ],
          flags: [],
        }),
      ),
    );

    renderPlan();
    expect(await screen.findByText("5,400 / 8,000 TODAY")).toBeInTheDocument();
    expect(screen.getByText("68%")).toBeInTheDocument();
  });

  it("on 404 Darwin auto-drafts a plan from data (called once) and shows the drafted note", async () => {
    let buildCalls = 0;
    server.use(
      http.get(`${BASE}/plan/:id`, () =>
        HttpResponse.json({ detail: "No plan yet." }, { status: 404 }),
      ),
      http.post(`${BASE}/plan/:id/build-auto`, async () => {
        buildCalls += 1;
        await delay(150); // hold the response so the drafting state is visible
        return HttpResponse.json({
          user_id: 4,
          plan: { ...fixtures.planDavid.plan, auto_drafted: true },
        });
      }),
    );

    renderPlan();
    // Drafting message shows while build-auto runs
    expect(
      await screen.findByText("Darwin is drafting your plan from your data…"),
    ).toBeInTheDocument();
    // Then the drafted plan renders with the note
    expect(
      await screen.findByText("Protect your heart health"),
    ).toBeInTheDocument();
    expect(
      screen.getByText(
        "Drafted by Darwin from your health data — tweak anything on a call.",
      ),
    ).toBeInTheDocument();
    expect(buildCalls).toBe(1);
  });

  it("falls back to the friendly empty state when auto-draft fails, keeps the call panel", async () => {
    server.use(
      http.get(`${BASE}/plan/:id`, () =>
        HttpResponse.json({ detail: "No plan yet." }, { status: 404 }),
      ),
      http.post(`${BASE}/plan/:id/build-auto`, () =>
        HttpResponse.json(
          { detail: "No health data yet. Upload an export first." },
          { status: 404 },
        ),
      ),
    );

    renderPlan();
    expect(await screen.findByText("No plan yet")).toBeInTheDocument();
    expect(
      screen.getByText(
        "Your plan is written together on your welcome call. It takes about three minutes.",
      ),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /call my guardian now/i }),
    ).toBeInTheDocument();
  });

  it("call button starts a call — store lands on not_dialed in this environment", async () => {
    renderPlan();
    const btn = await screen.findByRole("button", {
      name: /call my guardian now/i,
    });
    await userEvent.click(btn);

    await waitFor(() => expect(useCall.getState().status).toBe("not_dialed"));
    expect(useCall.getState().wouldCall).toBe("+447700900123");
  });
});
