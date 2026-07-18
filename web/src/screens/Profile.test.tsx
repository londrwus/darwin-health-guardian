// Profile screen tests — run against the MSW server backed by real captured API responses.
import { beforeEach, describe, expect, it } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { http, HttpResponse } from "msw";
import { server, fixtures } from "../test/server";
import { useSession } from "../store/useSession";
import { usePredictions } from "../store/usePredictions";
import type { Predictions } from "../lib/types";
import Profile from "./Profile";

const BASE = "http://localhost:8000";

function renderProfile() {
  return render(
    <MemoryRouter initialEntries={["/profile"]}>
      <Routes>
        <Route path="/profile" element={<Profile />} />
        <Route path="/welcome" element={<div>welcome page</div>} />
      </Routes>
    </MemoryRouter>,
  );
}

beforeEach(() => {
  useSession.getState().setUser({
    userId: 2,
    name: "Sarah Chen",
    phone: "+44 7700 900123",
    persona: "sarah",
  });
  usePredictions.getState().reset();
  // The shared server has no GET /users/:id handler — add one per test run.
  server.use(
    http.get(`${BASE}/users/:id`, ({ params }) =>
      HttpResponse.json({
        user_id: Number(params.id),
        name: "Sarah Chen",
        phone_e164: "+44 7700 900123",
        tz: "Europe/London",
        persona: "sarah",
      }),
    ),
  );
});

describe("Profile screen", () => {
  it("renders identity from the session and call prefs from the plan fixture", async () => {
    renderProfile();

    // Identity card
    expect(screen.getByText("Sarah Chen")).toBeInTheDocument();
    expect(screen.getByText("+44 7700 900123")).toBeInTheDocument();
    expect(screen.getByText("DEMO PERSON")).toBeInTheDocument();

    // Call prefs from the david plan fixture (weekly / 18:00 / 21:00–08:00)
    expect(await screen.findByText("WEEKLY")).toBeInTheDocument();
    expect(screen.getByText("18:00")).toBeInTheDocument();
    expect(screen.getByText("21:00 – 08:00")).toBeInTheDocument();
    expect(
      screen.getByText("We never call during your quiet hours."),
    ).toBeInTheDocument();

    // Footer
    expect(
      screen.getByText("DARWIN · HACKATHON BUILD · JULY 2026"),
    ).toBeInTheDocument();
  });

  it("shows YOUR ACCOUNT tag when the session has no persona", async () => {
    useSession.getState().setUser({
      userId: 99,
      name: "Amy Real",
      phone: null,
      persona: null,
    });
    server.use(
      http.get(`${BASE}/users/:id`, () =>
        HttpResponse.json({
          user_id: 99,
          name: "Amy Real",
          phone_e164: null,
          tz: "Europe/London",
          persona: null,
        }),
      ),
    );

    renderProfile();
    expect(screen.getByText("YOUR ACCOUNT")).toBeInTheDocument();
    expect(await screen.findByText("WEEKLY")).toBeInTheDocument();
  });

  it("shows dashes and the welcome-call helper when the plan is missing (404)", async () => {
    server.use(
      http.get(`${BASE}/plan/:id`, () =>
        HttpResponse.json({ detail: "No plan yet." }, { status: 404 }),
      ),
    );

    renderProfile();
    expect(
      await screen.findByText("Your welcome call sets this up."),
    ).toBeInTheDocument();
    expect(screen.getAllByText("—")).toHaveLength(3);
  });

  it("saving quiet hours PATCHes the WHOLE call_prefs object", async () => {
    let patchedBody: { plan?: { call_prefs?: unknown } } | null = null;
    server.use(
      http.patch(`${BASE}/plan/:id`, async ({ request }) => {
        patchedBody = (await request.json()) as typeof patchedBody;
        return HttpResponse.json({
          user_id: 4,
          plan: { ...fixtures.planDavid.plan, ...patchedBody?.plan },
        });
      }),
    );

    renderProfile();
    await userEvent.click(
      await screen.findByRole("button", { name: /quiet hours/i }),
    );

    const start = screen.getByLabelText("Quiet hours start");
    const end = screen.getByLabelText("Quiet hours end");
    fireEvent.change(start, { target: { value: "22:00" } });
    fireEvent.change(end, { target: { value: "07:00" } });
    await userEvent.click(screen.getByRole("button", { name: "Save" }));

    await waitFor(() => expect(patchedBody).not.toBeNull());
    expect(patchedBody!.plan?.call_prefs).toEqual({
      frequency: "weekly",
      preferred_time: "18:00",
      quiet_hours: { start: "22:00", end: "07:00" },
    });

    // Row shows the new value straight away
    expect(screen.getByText("22:00 – 07:00")).toBeInTheDocument();
  });

  it("tapping check-in calls cycles weekly → fortnightly with a whole-object PATCH", async () => {
    let patchedBody: { plan?: { call_prefs?: { frequency?: string } } } | null =
      null;
    server.use(
      http.patch(`${BASE}/plan/:id`, async ({ request }) => {
        patchedBody = (await request.json()) as typeof patchedBody;
        return HttpResponse.json({
          user_id: 4,
          plan: { ...fixtures.planDavid.plan, ...patchedBody?.plan },
        });
      }),
    );

    renderProfile();
    await userEvent.click(
      await screen.findByRole("button", { name: /check-in calls/i }),
    );

    expect(screen.getByText("FORTNIGHTLY")).toBeInTheDocument();
    await waitFor(() => expect(patchedBody).not.toBeNull());
    expect(patchedBody!.plan?.call_prefs).toEqual({
      frequency: "fortnightly",
      preferred_time: "18:00",
      quiet_hours: { start: "21:00", end: "08:00" },
    });
  });

  it("renders the model scorecard rows in 95 / 100 style from /about/model", async () => {
    renderProfile();

    expect(await screen.findByText("ILLNESS SIGNAL")).toBeInTheDocument();
    // auc_mean 0.9535 / 0.9755 / 0.7528 → 95 / 98 / 75
    expect(screen.getByText("95 / 100")).toBeInTheDocument();
    expect(screen.getByText("HEART DRIFT")).toBeInTheDocument();
    expect(screen.getByText("98 / 100")).toBeInTheDocument();
    expect(screen.getByText("SLEEP")).toBeInTheDocument();
    expect(screen.getByText("75 / 100")).toBeInTheDocument();
  });

  it("the full scorecard sheet lists every target plus training sources", async () => {
    renderProfile();
    await userEvent.click(
      await screen.findByRole("button", { name: /see the full scorecard/i }),
    );

    expect(screen.getByText("RECOVERY")).toBeInTheDocument();
    expect(screen.getByText("MOVEMENT")).toBeInTheDocument();
    expect(screen.getByText("MONTHLY RHYTHM")).toBeInTheDocument();
    // raw sources are demoted to the mono "FOR THE CURIOUS" technical block
    expect(screen.getByText("FOR THE CURIOUS")).toBeInTheDocument();
    for (const src of fixtures.aboutModel.training_sources) {
      expect(screen.getByText(src)).toBeInTheDocument();
    }
    expect(
      screen.getByText((t) =>
        t.includes("Scores come from testing on days the model had never seen"),
      ),
    ).toBeInTheDocument();
  });

  it("shows the rules-only line when no model is loaded", async () => {
    server.use(
      http.get(`${BASE}/about/model`, () =>
        HttpResponse.json({
          status: "rules-only",
          message: "No trained model on disk — predictions use research rules.",
          targets: [],
          training_sources: [],
        }),
      ),
    );

    renderProfile();
    expect(
      await screen.findByText("RULES ONLY — NO MODEL LOADED"),
    ).toBeInTheDocument();
    expect(screen.queryByText(/SEE THE FULL SCORECARD/)).not.toBeInTheDocument();
  });

  it("sign out clears the session, resets predictions and navigates to /welcome", async () => {
    usePredictions.setState({
      data: fixtures.predictionsSarah as unknown as Predictions,
    });

    renderProfile();
    await userEvent.click(screen.getByRole("button", { name: "Sign out" }));

    expect(await screen.findByText("welcome page")).toBeInTheDocument();
    expect(useSession.getState().userId).toBeNull();
    expect(useSession.getState().onboarded).toBe(false);
    expect(usePredictions.getState().data).toBeNull();
  });
});
