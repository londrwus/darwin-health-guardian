// Timeline screen tests — run against the REAL captured API fixtures via MSW.
import { beforeEach, describe, expect, it } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { http, HttpResponse } from "msw";

import Timeline from "./Timeline";
import { server, fixtures } from "../test/server";
import { useSession } from "../store/useSession";
import { usePredictions } from "../store/usePredictions";

const BASE = "http://localhost:8000";

function renderTimeline() {
  return render(
    <MemoryRouter>
      <Timeline />
    </MemoryRouter>,
  );
}

function signInAs(userId: number, name: string) {
  useSession.getState().setUser({ userId, name });
}

beforeEach(() => {
  usePredictions.getState().reset();
  server.events.removeAllListeners();
});

describe("Timeline", () => {
  it("renders David's fired metrics with flag, insight, citation and red delta", async () => {
    signInAs(fixtures.predictionsDavid.user_id, "David");
    renderTimeline();

    // hero — two fired areas (cardio red + mobility red)
    expect(
      await screen.findByText("2 things need your eyes today, David."),
    ).toBeInTheDocument();
    expect(screen.getByText(/GUARDIAN · CHECKED/)).toBeInTheDocument();

    // expanded card = resting_hr (cardio fired red first)
    expect(await screen.findByText("Resting heart rate")).toBeInTheDocument();
    expect(screen.getByText("your heart at rest, each night")).toBeInTheDocument();

    // series fixture: latest value 64.0, latest baseline 65.1889 → delta 1.2 down, red
    expect(await screen.findByText("64.0")).toBeInTheDocument();
    expect(screen.getByText("beats a minute last night")).toBeInTheDocument();
    const delta = screen.getByText("1.2");
    expect(delta).toHaveStyle({ color: "#DC2626" });

    // red flag dot label + insight headline from series flags
    expect(screen.getByText("FLAGGED")).toBeInTheDocument();
    expect(
      screen.getByText(
        "Resting heart rate averaging +6 bpm higher than three months ago.",
      ),
    ).toBeInTheDocument();

    // chart furniture from real data
    expect(screen.getByText("your usual range")).toBeInTheDocument();
    expect(screen.getByText("YESTERDAY")).toBeInTheDocument();
    expect(screen.getByText("2 WEEKS AGO")).toBeInTheDocument();

    // citation from the fired cardio card
    expect(screen.getByText(/BASED ON: PARIS PROSPECTIVE/)).toBeInTheDocument();
    expect(screen.getByText("Ask why we flagged this")).toBeInTheDocument();

    // second fired metric renders collapsed (mobility → walking_speed)
    expect(screen.getByText("Walking speed")).toBeInTheDocument();

    // status tags: two fired red areas → two "NEEDS A LOOK"
    expect(screen.getAllByText("NEEDS A LOOK").length).toBe(2);

    // healthy green cards fill the screen to 5 metric cards total
    expect(screen.getByText("Daily steps")).toBeInTheDocument();
    expect(screen.getByText("Sleep length")).toBeInTheDocument();
    expect(screen.getByText("Heart rhythm variety")).toBeInTheDocument();
    expect(screen.getAllByText("ALL CLEAR").length).toBe(3);
  });

  it("keeps fired cards on top and lazy-loads a green filler card's chart on tap", async () => {
    signInAs(fixtures.predictionsDavid.user_id, "David");
    const urls: string[] = [];
    server.events.on("request:start", ({ request }) => {
      urls.push(request.url);
    });
    renderTimeline();

    await screen.findByText("Daily steps");
    await screen.findByText("64.0"); // expanded resting_hr chart loaded

    // only the expanded metric's series was fetched — greens stay lazy
    const seriesUrls = () => urls.filter((u) => u.includes("/series"));
    expect(seriesUrls().every((u) => u.includes("metric=resting_hr"))).toBe(true);

    // fired metrics render before the green fillers
    const titles = screen
      .getAllByText(
        /^(Resting heart rate|Walking speed|Daily steps|Sleep length|Heart rhythm variety)$/,
      )
      .map((el) => el.textContent);
    expect(titles.slice(0, 2)).toEqual(["Resting heart rate", "Walking speed"]);

    // expanding a green card fetches + draws its chart, with no flagged extras
    fireEvent.click(screen.getByText("Daily steps"));
    expect(await screen.findByText("steps yesterday")).toBeInTheDocument();
    await waitFor(() =>
      expect(seriesUrls().some((u) => u.includes("metric=steps"))).toBe(true),
    );
    expect(screen.queryByText("Ask why we flagged this")).not.toBeInTheDocument();
  });

  it("renders Sarah's breathing rate with the illness flag", async () => {
    signInAs(fixtures.predictionsSarah.user_id, "Sarah");
    renderTimeline();

    // sarah: illness red (resp_rate) + sleep amber (sleep_duration)
    expect(
      await screen.findByText("2 things need your eyes today, Sarah."),
    ).toBeInTheDocument();

    expect(await screen.findByText("Breathing rate")).toBeInTheDocument();
    expect(
      screen.getByText("each night, while you sleep"),
    ).toBeInTheDocument();

    // resp_rate series fixture flags render
    expect(await screen.findByText("FLAGGED")).toBeInTheDocument();
    expect(
      screen.getByText("Night-time breathing up 1.9/min vs your normal."),
    ).toBeInTheDocument();

    // amber sleep card collapsed
    expect(screen.getByText("Sleep length")).toBeInTheDocument();
    expect(screen.getByText("KEEPING WATCH")).toBeInTheDocument();
    expect(screen.getByText("NEEDS A LOOK")).toBeInTheDocument();

    // green fillers bring the screen to 5 metric cards
    expect(screen.getByText("Resting heart rate")).toBeInTheDocument();
    expect(screen.getByText("Daily steps")).toBeInTheDocument();
    expect(screen.getByText("Heart rhythm variety")).toBeInTheDocument();
    expect(screen.getAllByText("ALL CLEAR").length).toBe(3);
  });

  it("shows the calm hero and green tags when nothing fired", async () => {
    signInAs(fixtures.predictionsDavid.user_id, "David");
    const allGreen = {
      ...fixtures.predictionsDavid,
      cards: fixtures.predictionsDavid.cards.map((c) => ({
        ...c,
        risk_level: "green",
        citation: null,
      })),
    };
    server.use(
      http.get(`${BASE}/predictions/:id`, () => HttpResponse.json(allGreen)),
    );
    renderTimeline();

    expect(
      await screen.findByText("All quiet today, David."),
    ).toBeInTheDocument();

    // calm metrics — 5 green cards, from David's unlocked areas
    expect(await screen.findByText("Resting heart rate")).toBeInTheDocument();
    expect(screen.getByText("Daily steps")).toBeInTheDocument();
    expect(screen.getByText("Sleep length")).toBeInTheDocument();
    expect(screen.getByText("Heart rhythm variety")).toBeInTheDocument();
    expect(screen.getByText("Breathing rate")).toBeInTheDocument();
    expect(screen.getAllByText("ALL CLEAR").length).toBe(5);

    // no flag insight / CTA on a calm card
    expect(screen.queryByText("Ask why we flagged this")).not.toBeInTheDocument();
  });

  it("refetches the series with the new days param when the range changes", async () => {
    signInAs(fixtures.predictionsDavid.user_id, "David");
    const urls: string[] = [];
    server.events.on("request:start", ({ request }) => {
      urls.push(request.url);
    });
    renderTimeline();

    await screen.findByText("Resting heart rate");
    await waitFor(() =>
      expect(
        urls.some((u) => u.includes("metric=resting_hr") && u.includes("days=14")),
      ).toBe(true),
    );

    fireEvent.click(screen.getByText("3 months"));
    await waitFor(() =>
      expect(
        urls.some((u) => u.includes("metric=resting_hr") && u.includes("days=90")),
      ).toBe(true),
    );
    expect(await screen.findByText("3 MONTHS AGO")).toBeInTheDocument();

    fireEvent.click(screen.getByText("This year"));
    await waitFor(() =>
      expect(
        urls.some((u) => u.includes("metric=resting_hr") && u.includes("days=365")),
      ).toBe(true),
    );
  });

  it("expands a collapsed metric card on tap", async () => {
    signInAs(fixtures.predictionsSarah.user_id, "Sarah");
    renderTimeline();

    await screen.findByText("Breathing rate");
    fireEvent.click(screen.getByText("Sleep length"));

    // sleep card is now the expanded one — its chart fetches and renders
    expect(await screen.findByText("hours of sleep last night")).toBeInTheDocument();
  });

  it("shows a plain error with retry when predictions fail", async () => {
    signInAs(fixtures.predictionsDavid.user_id, "David");
    server.use(
      http.get(`${BASE}/predictions/:id`, () =>
        HttpResponse.json({ detail: "boom" }, { status: 500 }),
      ),
    );
    renderTimeline();

    expect(
      await screen.findByText("We couldn't load your timeline. Please try again."),
    ).toBeInTheDocument();

    // retry succeeds once the API recovers
    server.resetHandlers();
    fireEvent.click(screen.getByText("Try again"));
    expect(
      await screen.findByText("2 things need your eyes today, David."),
    ).toBeInTheDocument();
  });
});

describe("Timeline — no-data user (fresh sign-up, regression)", () => {
  // Real contract: GET /predictions/{id} with zero health data returns
  // {user_id, cards: [], message} (no timing/as_of) and the series endpoint
  // 404s with a plain-English detail. Neither may crash the screen.
  beforeEach(() => {
    signInAs(42, "Nova");
    server.use(
      http.get(`${BASE}/predictions/:id`, () =>
        HttpResponse.json({
          user_id: 42,
          cards: [],
          message: "No health data yet. Upload an export to begin.",
        }),
      ),
      http.get(`${BASE}/metrics/:id/series`, () =>
        HttpResponse.json(
          { detail: "No health data for this person yet. Upload an export first." },
          { status: 404 },
        ),
      ),
    );
  });

  function renderTimelineWithConnect() {
    return render(
      <MemoryRouter initialEntries={["/timeline"]}>
        <Routes>
          <Route path="/timeline" element={<Timeline />} />
          <Route path="/connect" element={<div>CONNECT SCREEN</div>} />
        </Routes>
      </MemoryRouter>,
    );
  }

  it("shows the waiting hero and empty card — no crash, no metric cards", async () => {
    renderTimelineWithConnect();

    // hero swaps to the waiting-for-data eyebrow + story headline
    expect(
      await screen.findByText("GUARDIAN · WAITING FOR DATA"),
    ).toBeInTheDocument();
    expect(
      screen.getByText("Once your data is in, your story starts here, Nova."),
    ).toBeInTheDocument();
    expect(screen.queryByText(/GUARDIAN · CHECKED/)).not.toBeInTheDocument();

    // friendly empty card
    expect(screen.getByText("No story to draw yet")).toBeInTheDocument();
    expect(
      screen.getByText(
        "Bring in your health data and this page becomes a picture of how you're doing over time.",
      ),
    ).toBeInTheDocument();
    expect(screen.getByText("Bring in my data")).toBeInTheDocument();

    // no metric cards, tags or chart furniture without data
    expect(screen.queryByText("ALL CLEAR")).not.toBeInTheDocument();
    expect(screen.queryByText("Resting heart rate")).not.toBeInTheDocument();
    expect(screen.queryByText("Daily steps")).not.toBeInTheDocument();
    expect(screen.queryByText("2 weeks")).not.toBeInTheDocument();
    expect(
      screen.queryByText("We couldn't load your timeline. Please try again."),
    ).not.toBeInTheDocument();
  });

  it("'Bring in my data' navigates to /connect", async () => {
    renderTimelineWithConnect();

    fireEvent.click(await screen.findByText("Bring in my data"));
    expect(await screen.findByText("CONNECT SCREEN")).toBeInTheDocument();
  });
});

describe("Timeline — expanded prediction areas (R10-R17)", () => {
  // New backend areas: sleep_apnea (R13, red) + metabolic (R10, amber) fired,
  // fitness green. The screen must map them to their new metrics and render.
  const predictionsNigel = {
    user_id: 78,
    as_of: "2026-07-17",
    timing: { fetch_ms: 5, rules_ms: 1, model_ms: 2, total_ms: 8 },
    cards: [
      {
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
      },
      {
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
      },
      {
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
      },
    ],
  };

  it("renders sleep apnea expanded (spo2) with metabolic collapsed (resting_hr)", async () => {
    signInAs(78, "Nigel");
    server.use(
      http.get(`${BASE}/predictions/:id`, () =>
        HttpResponse.json(predictionsNigel),
      ),
    );
    renderTimeline();

    // hero — two fired areas (sleep_apnea red + metabolic amber)
    expect(
      await screen.findByText("2 things need your eyes today, Nigel."),
    ).toBeInTheDocument();

    // expanded card = red area's first metric: sleep_apnea → spo2
    expect(await screen.findByText("Overnight oxygen")).toBeInTheDocument();
    expect(screen.getByText("your oxygen while you sleep")).toBeInTheDocument();

    // chart renders (series handler returns the resting-HR fixture for spo2 too)
    expect(await screen.findByText("percent oxygen overnight")).toBeInTheDocument();
    expect(await screen.findByText("your usual range")).toBeInTheDocument();

    // citation + CTA from the fired sleep_apnea card
    expect(
      screen.getByText(/BASED ON: HAYANO ET AL., PLOS ONE 2020/),
    ).toBeInTheDocument();
    expect(screen.getByText("Ask why we flagged this")).toBeInTheDocument();

    // metabolic slot collapsed: metabolic → resting_hr
    expect(screen.getByText("Resting heart rate")).toBeInTheDocument();

    // green fillers are gated by data: Nigel's only unlocked areas are
    // sleep_apnea / metabolic / fitness, so no steps/sleep/HRV cards appear
    expect(screen.queryByText("Daily steps")).not.toBeInTheDocument();
    expect(screen.queryByText("Sleep length")).not.toBeInTheDocument();
    expect(screen.queryByText("Heart rhythm variety")).not.toBeInTheDocument();
    expect(screen.queryByText("ALL CLEAR")).not.toBeInTheDocument();
  });
});
