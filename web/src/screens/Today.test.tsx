// Today screen — MSW-backed tests against the REAL captured API fixtures.
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { http, HttpResponse } from "msw";
import Today from "./Today";
import { server, fixtures } from "../test/server";
import { useSession } from "../store/useSession";
import { usePredictions } from "../store/usePredictions";

const narrativeFixture = fixtures.narrativeSarah;

/** Minimal EventSource stub: fires the captured `complete` narrative event. */
class FakeEventSource {
  url: string;
  onerror: ((ev: Event) => void) | null = null;
  private listeners: Record<string, ((ev: MessageEvent) => void)[]> = {};
  constructor(url: string) {
    this.url = url;
    setTimeout(() => {
      for (const fn of this.listeners["complete"] ?? []) {
        fn(
          new MessageEvent("complete", {
            data: JSON.stringify(narrativeFixture),
          }),
        );
      }
    }, 0);
  }
  addEventListener(type: string, fn: (ev: MessageEvent) => void) {
    (this.listeners[type] ??= []).push(fn);
  }
  close() {}
}

function renderToday() {
  return render(
    <MemoryRouter initialEntries={["/today"]}>
      <Routes>
        <Route path="/today" element={<Today />} />
        <Route path="/connect" element={<div>CONNECT SCREEN</div>} />
        <Route path="/profile" element={<div>PROFILE SCREEN</div>} />
      </Routes>
    </MemoryRouter>,
  );
}

function signInAs(userId: number, name: string) {
  useSession.getState().setUser({ userId, name });
}

beforeEach(() => {
  vi.stubGlobal("EventSource", FakeEventSource);
  usePredictions.getState().reset();
  useSession.getState().signOut();
});

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("Today — Sarah (illness red)", () => {
  beforeEach(() => {
    signInAs(fixtures.predictionsSarah.user_id, "Sarah");
  });

  it("shows the ready line with real timing and all 8 cards", async () => {
    renderToday();

    // timing.total_ms = 21.2 → 0.0 seconds
    expect(await screen.findByText("READY IN 0.0 SECONDS")).toBeInTheDocument();
    expect(screen.getByText("fresh from last night's data")).toBeInTheDocument();

    // fired red card (headline as title) + fired amber sleep card
    expect(
      screen.getByText("Night-time breathing up 1.9/min vs your normal."),
    ).toBeInTheDocument();
    expect(screen.getByText("NEEDS A LOOK")).toBeInTheDocument();
    expect(screen.getByText("KEEPING WATCH")).toBeInTheDocument();
    expect(
      screen.getAllByText(
        "Our model sees an early adverse trend in your recent data.",
      ).length,
    ).toBeGreaterThan(0);

    // six green cards
    for (const title of [
      "Heart trend",
      "Cycle & temperature",
      "Staying connected",
      "Steadiness & falls",
      "Walking & strength",
      "Recovery & energy",
    ]) {
      expect(screen.getByText(title)).toBeInTheDocument();
    }
    expect(screen.getAllByText("ALL CLEAR")).toHaveLength(6);
  });

  it("green cards are compact by default and expand a chart on tap", async () => {
    renderToday();

    const title = await screen.findByText("Heart trend");
    // compact: no chart until tapped
    expect(
      screen.queryByText("RESTING HEART RATE — LAST 14 DAYS"),
    ).not.toBeInTheDocument();

    // tap → the metric chart (cardio → resting_hr) lazy-loads and shows
    await userEvent.click(title);
    expect(
      await screen.findByText("RESTING HEART RATE — LAST 14 DAYS"),
    ).toBeInTheDocument();

    // tap again → collapses
    await userEvent.click(title);
    await waitFor(
      () =>
        expect(
          screen.queryByText("RESTING HEART RATE — LAST 14 DAYS"),
        ).not.toBeInTheDocument(),
      { timeout: 2000 },
    );
  });

  it("expanding one green card leaves the others compact", async () => {
    renderToday();

    await userEvent.click(await screen.findByText("Recovery & energy"));
    // recovery → hrv_sdnn
    expect(
      await screen.findByText("HEART RHYTHM VARIETY — LAST 14 DAYS"),
    ).toBeInTheDocument();
    expect(
      screen.queryByText("RESTING HEART RATE — LAST 14 DAYS"),
    ).not.toBeInTheDocument();
  });

  it("parses technical_detail into the stat row + meter", async () => {
    renderToday();

    // Resp 16.1 (baseline 14.2) → stat 16.1 (also the meter's NOW scale label)
    expect((await screen.findAllByText("16.1")).length).toBeGreaterThan(0);
    expect(screen.getByText("1.9 ABOVE YOUR USUAL")).toBeInTheDocument();
    expect(screen.getByText("YOUR USUAL")).toBeInTheDocument();
    expect(screen.getByText("NOW")).toBeInTheDocument();
  });

  it("streams Darwin's take and reveals the clinician note when done", async () => {
    renderToday();

    expect(await screen.findByText("DARWIN'S TAKE")).toBeInTheDocument();
    expect(
      await screen.findByText((t) =>
        t.includes("We noticed a few small changes"),
      ),
    ).toBeInTheDocument();

    const noteRow = await screen.findByText("Note for your doctor");
    await userEvent.click(noteRow);
    expect(
      screen.getByText((t) => t.includes("SBAR: Situation")),
    ).toBeInTheDocument();
  });

  it("'See what to do' toggles the action, technical detail and model score", async () => {
    renderToday();

    const ctas = await screen.findAllByText("See what to do");
    await userEvent.click(ctas[0]);
    expect(
      screen.getByText(
        "Rest, drink fluids, and keep an eye on how you feel. If it worsens, contact NHS 111.",
      ),
    ).toBeInTheDocument();
    expect(
      screen.getByText((t) => t.includes("Resp 16.1/min (baseline 14.2")),
    ).toBeInTheDocument();
    expect(screen.getByText("MODEL SCORE 1.00")).toBeInTheDocument();

    // citation shown verbatim from the API
    expect(
      screen.getByText((t) => t.includes("MILLER ET AL., PLOS ONE 2020")),
    ).toBeInTheDocument();
  });

  it("footer link opens the honest model sheet", async () => {
    renderToday();

    await userEvent.click(await screen.findByText("HOW THIS WORKS ↗"));
    expect(await screen.findByText("ILLNESS SIGNAL")).toBeInTheDocument();
    expect(screen.getByText("95 / 100")).toBeInTheDocument();
    expect(
      screen.getByText((t) =>
        t.includes("Trained on synthetic days shaped by real research"),
      ),
    ).toBeInTheDocument();
  });
});

describe("Today — presenter (locked cards)", () => {
  beforeEach(() => {
    signInAs(fixtures.predictionsPresenter.user_id, "Presenter");
  });

  it("locked cards show reason + LOCKED tag, no action CTA", async () => {
    renderToday();

    expect(await screen.findAllByText("LOCKED")).toHaveLength(5);
    expect(
      screen.getByText("Connect a wearable to track your sleep rhythm."),
    ).toBeInTheDocument();
    expect(
      screen.getByText(
        "Connect a wearable (watch or ring) to watch for early illness signs.",
      ),
    ).toBeInTheDocument();
    // nothing fired → no "See what to do" anywhere
    expect(screen.queryByText("See what to do")).not.toBeInTheDocument();
  });

  it("'Connect a wearable' navigates to /connect", async () => {
    renderToday();

    const buttons = await screen.findAllByText("Connect a wearable");
    await userEvent.click(buttons[0]);
    expect(await screen.findByText("CONNECT SCREEN")).toBeInTheDocument();
  });
});

describe("Today — Greg (engagement lapse)", () => {
  beforeEach(() => {
    signInAs(fixtures.predictionsGreg.user_id, "Greg");
  });

  it("shows the amber engagement card with its evidence line", async () => {
    renderToday();

    expect(
      await screen.findByText("No new health data for 10 days."),
    ).toBeInTheDocument();
    expect(screen.getByText("KEEPING WATCH")).toBeInTheDocument();
    // the evidence line that just repeats the headline is deduped away
    expect(
      screen.queryByText("No new health data for 10 days"),
    ).not.toBeInTheDocument();
    // greg also has a red model-only sleep card
    expect(screen.getByText("NEEDS A LOOK")).toBeInTheDocument();
  });
});

describe("Today — Nigel (expanded areas R10-R17)", () => {
  const BASE = "http://localhost:8000";

  const sleepApneaCard = {
    area: "sleep_apnea",
    title: "Breathing in your sleep",
    locked: false,
    risk_level: "red",
    trend: "worsening",
    headline: "Your overnight breathing looks disturbed.",
    action:
      "This can be a sign of sleep apnea — common and very treatable. The next step is a proper sleep test; we can help you arrange one. Not a diagnosis.",
    citation: {
      short: "Hayano et al., PLoS ONE 2020",
      url: "https://doi.org/10.1371/journal.pone.0241702",
      finding:
        "Cyclic variation of heart rate and SpO2 dips during sleep identify sleep apnea risk.",
    },
    evidence: [
      "Your sleep is more broken than usual",
      "Overnight oxygen averaging about 92%",
      "Oxygen keeps dipping and recovering through the night",
    ],
    technical_detail: "sleep_eff 28d 82.1%; spo2 28d 92.4%; spo2 std28 1.82.",
    source_rule: "R13",
  };

  const metabolicCard = {
    area: "metabolic",
    title: "Blood sugar & metabolic health",
    locked: false,
    risk_level: "amber",
    trend: "worsening",
    headline: "Your heart and weight signals are drifting together.",
    action:
      "This isn't a diagnosis. Ask your GP for a simple HbA1c or fasting-glucose blood test, and rebuild daily activity — caught early this often reverses.",
    citation: {
      short: "Lee et al., Diabetes Care 2020",
      url: "https://doi.org/10.2337/dc19-1223",
      finding: "Resting heart rate trajectory predicts type 2 diabetes risk.",
    },
    evidence: [
      "Resting heart rate up +8 bpm over three months",
      "Weight up about 3%",
    ],
    technical_detail:
      "RHR +8.2bpm/90d; HRV rel90 -17%; VO2max d90 None; weight rel90 3.1%.",
    source_rule: "R10",
  };

  const fitnessCard = {
    area: "fitness",
    title: "Fitness & stamina",
    locked: false,
    risk_level: "green",
    trend: "stable",
    headline: "Your fitness score and activity are holding up well.",
    action: "Keep up the walks and workouts.",
    citation: null,
    evidence: [],
    technical_detail: null,
    source_rule: null,
  };

  beforeEach(() => {
    signInAs(77, "Nigel");
    server.use(
      http.get(`${BASE}/predictions/:id`, () =>
        HttpResponse.json({
          user_id: 77,
          as_of: "2026-07-17",
          timing: { fetch_ms: 5, rules_ms: 1, model_ms: 2, total_ms: 8 },
          cards: [sleepApneaCard, metabolicCard, fitnessCard],
        }),
      ),
    );
  });

  it("renders both fired new-area cards, red before amber, plus the green fitness card", async () => {
    renderToday();

    const redHeadline = await screen.findByText(
      "Your overnight breathing looks disturbed.",
    );
    const amberHeadline = screen.getByText(
      "Your heart and weight signals are drifting together.",
    );
    expect(screen.getByText("NEEDS A LOOK")).toBeInTheDocument();
    expect(screen.getByText("KEEPING WATCH")).toBeInTheDocument();

    // red card sorts above the amber one
    expect(
      redHeadline.compareDocumentPosition(amberHeadline) &
        Node.DOCUMENT_POSITION_FOLLOWING,
    ).toBeTruthy();

    // green fitness card
    expect(screen.getByText("Fitness & stamina")).toBeInTheDocument();
    expect(screen.getByText("ALL CLEAR")).toBeInTheDocument();
  });

  it("'See what to do' on the sleep-apnea card reveals action, technical detail and citation", async () => {
    renderToday();

    const ctas = await screen.findAllByText("See what to do");
    await userEvent.click(ctas[0]);

    expect(
      screen.getByText((t) =>
        t.includes("This can be a sign of sleep apnea"),
      ),
    ).toBeInTheDocument();
    expect(
      screen.getByText((t) => t.includes("sleep_eff 28d 82.1%")),
    ).toBeInTheDocument();
    expect(
      screen.getByText((t) => t.includes("HAYANO ET AL., PLOS ONE 2020")),
    ).toBeInTheDocument();
  });
});

describe("Today — no-data user (fresh sign-up, regression)", () => {
  // Real contract: GET /predictions/{id} with zero health data returns
  // {user_id, cards: [], message} — NO timing, NO as_of. This crashed Today.
  const BASE = "http://localhost:8000";
  const NO_DATA_MESSAGE = "No health data yet. Upload an export to begin.";

  beforeEach(() => {
    signInAs(42, "Nova");
    server.use(
      http.get(`${BASE}/predictions/:id`, () =>
        HttpResponse.json({
          user_id: 42,
          cards: [],
          message: NO_DATA_MESSAGE,
        }),
      ),
    );
  });

  it("renders the friendly empty card with the API message verbatim — no crash", async () => {
    renderToday();

    expect(await screen.findByText("Nothing to show yet")).toBeInTheDocument();
    // the plain-English message from the API, shown verbatim
    expect(screen.getByText(NO_DATA_MESSAGE)).toBeInTheDocument();
    expect(screen.getByText("Bring in my data")).toBeInTheDocument();

    // no ready line / results furniture without timing data
    expect(screen.queryByText(/READY IN/)).not.toBeInTheDocument();
    expect(
      screen.queryByText("fresh from last night's data"),
    ).not.toBeInTheDocument();
    expect(screen.queryByText("ALL CLEAR")).not.toBeInTheDocument();
    expect(screen.queryByText("HOW THIS WORKS ↗")).not.toBeInTheDocument();

    // and it is the empty state, not the error state
    expect(
      screen.queryByText("We couldn't load your results. Please try again."),
    ).not.toBeInTheDocument();
  });

  it("'Bring in my data' navigates to /connect", async () => {
    renderToday();

    await userEvent.click(await screen.findByText("Bring in my data"));
    expect(await screen.findByText("CONNECT SCREEN")).toBeInTheDocument();
  });
});
