// Overlay component tests (AskSheet / Backstage / CallOverlay) against the real MSW fixtures.
import { beforeEach, describe, expect, it } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { http, HttpResponse } from "msw";

import AskSheet from "./AskSheet";
import Backstage from "./Backstage";
import CallOverlay from "./CallOverlay";
import { server, fixtures } from "../test/server";
import { useSession } from "../store/useSession";
import { usePredictions } from "../store/usePredictions";
import { useCall } from "../store/useCall";
import type { Predictions } from "../lib/types";

const BASE = "http://localhost:8000";

beforeEach(() => {
  useSession.getState().setUser({ userId: 4, name: "David" });
  useCall.getState().reset();
});

describe("AskSheet", () => {
  const renderAsk = () =>
    render(
      <MemoryRouter>
        <AskSheet open onClose={() => {}} />
      </MemoryRouter>,
    );

  it("sends a question and renders the grounded answer card", async () => {
    renderAsk();

    fireEvent.change(screen.getByPlaceholderText("Ask about your results…"), {
      target: { value: "Why did you flag my heart?" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Send" }));

    // question bubble echoes immediately
    expect(screen.getByText("Why did you flag my heart?")).toBeInTheDocument();

    // answer card from the real captured fixture, tagged as grounded
    expect(await screen.findByText(fixtures.askWhyDavid.answer)).toBeInTheDocument();
    expect(screen.getByText("FROM YOUR OWN DATA")).toBeInTheDocument();
    expect(screen.queryByText("OUT OF MY LANE")).not.toBeInTheDocument();
  });

  it("renders the refusal tag and redirect chip when the guardian declines", async () => {
    server.use(
      http.post(`${BASE}/predictions/:id/ask`, () =>
        HttpResponse.json({
          answer:
            "I can't diagnose anything — that question needs a person. Your GP is the right first stop.",
          grounded: false,
          refused: true,
          redirect: "GP",
        }),
      ),
    );
    renderAsk();

    fireEvent.change(screen.getByPlaceholderText("Ask about your results…"), {
      target: { value: "Do I have diabetes?" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Send" }));

    expect(await screen.findByText("OUT OF MY LANE")).toBeInTheDocument();
    expect(screen.getByText("See your GP")).toBeInTheDocument();
    expect(screen.queryByText("FROM YOUR OWN DATA")).not.toBeInTheDocument();
  });
});

describe("Backstage", () => {
  it("seeds demo people and renders one chip per persona from the fixture", async () => {
    render(
      <MemoryRouter>
        <Backstage open onClose={() => {}} />
      </MemoryRouter>,
    );

    expect(screen.getByText("BACKSTAGE")).toBeInTheDocument();
    expect(
      screen.getByText("Demo controls — not for the audience."),
    ).toBeInTheDocument();

    fireEvent.click(screen.getByText("Seed demo people"));

    expect(await screen.findByText("JUMP TO")).toBeInTheDocument();
    for (const u of fixtures.demoSeed.users) {
      expect(screen.getByRole("button", { name: u.name })).toBeInTheDocument();
    }
    expect(fixtures.demoSeed.users).toHaveLength(8);
  });

  it("jump-to chip switches the session to that persona", async () => {
    render(
      <MemoryRouter>
        <Backstage open onClose={() => {}} />
      </MemoryRouter>,
    );

    fireEvent.click(screen.getByText("Seed demo people"));
    fireEvent.click(await screen.findByRole("button", { name: "Sarah" }));

    const sarah = fixtures.demoSeed.users.find((u) => u.persona === "sarah")!;
    expect(useSession.getState().userId).toBe(sarah.user_id);
    expect(useSession.getState().name).toBe("Sarah");
    expect(useSession.getState().persona).toBe("sarah");
    expect(useSession.getState().onboarded).toBe(true);
  });

  it("jump-to the persona you're already viewing keeps the data (no blank screen)", async () => {
    const sarah = fixtures.demoSeed.users.find((u) => u.persona === "sarah")!;
    useSession
      .getState()
      .setUser({ userId: sarah.user_id, name: "Sarah", persona: "sarah" });
    usePredictions.setState({
      data: fixtures.predictionsSarah as unknown as Predictions,
    });
    render(
      <MemoryRouter>
        <Backstage open onClose={() => {}} />
      </MemoryRouter>,
    );

    fireEvent.click(screen.getByText("Seed demo people"));
    fireEvent.click(await screen.findByRole("button", { name: "Sarah" }));

    // reset() would null the data and Today's fetch effect (keyed on userId)
    // would never re-run — the fix refetches in place instead.
    expect(usePredictions.getState().data).not.toBeNull();
  });
});

describe("CallOverlay", () => {
  it("shows the friendly toast with the WOULD RING number when calling isn't configured", () => {
    useCall.setState({
      status: "not_dialed",
      wouldCall: "+447700900123",
      message: "Calling isn't set up in this environment yet.",
    });
    render(
      <MemoryRouter>
        <CallOverlay />
      </MemoryRouter>,
    );

    expect(
      screen.getByText(/Calling isn't set up in this environment yet\./),
    ).toBeInTheDocument();
    expect(screen.getByText("WOULD RING +447700900123")).toBeInTheDocument();
  });

  it("renders the full dark call screen while ringing", () => {
    useCall.setState({ status: "ringing", message: null, wouldCall: null });
    render(
      <MemoryRouter>
        <CallOverlay />
      </MemoryRouter>,
    );

    expect(screen.getByText("Your guardian")).toBeInTheDocument();
    expect(screen.getByText(/CALLING YOUR PHONE · 00:00/)).toBeInTheDocument();
    expect(
      screen.getByText("Your phone is ringing — answer and chat."),
    ).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "End call" })).toBeInTheDocument();
    expect(screen.getByText("Switch to speaker")).toBeInTheDocument();
  });

  it("shows the backend's plain-English message on a refused dial", () => {
    useCall.setState({
      status: "error",
      wouldCall: null,
      message:
        "This demo person has a pretend phone number, so we can't really ring it. Add your real mobile in sign-up to get calls.",
    });
    render(
      <MemoryRouter>
        <CallOverlay />
      </MemoryRouter>,
    );

    expect(screen.getByText(/Add your real mobile in sign-up/)).toBeInTheDocument();
  });
});
