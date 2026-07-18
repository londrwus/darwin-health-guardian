import { beforeEach, describe, expect, it } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { http, HttpResponse } from "msw";
import { server } from "../test/server";
import { useSession } from "../store/useSession";
import { useUpload } from "../store/useUpload";
import { usePredictions } from "../store/usePredictions";
import Connect from "./Connect";

function renderConnect() {
  return render(
    <MemoryRouter initialEntries={["/connect"]}>
      <Routes>
        <Route path="/connect" element={<Connect />} />
        <Route path="/today" element={<div>TODAY PROBE</div>} />
      </Routes>
    </MemoryRouter>,
  );
}

function chooseFile(name = "export.zip") {
  const input = screen.getByLabelText("Choose my export file");
  fireEvent.change(input, {
    target: { files: [new File(["x"], name, { type: "application/zip" })] },
  });
}

beforeEach(() => {
  localStorage.clear();
  useSession.getState().signOut();
  useUpload.getState().reset();
  usePredictions.getState().reset();
});

describe("Connect", () => {
  it("renders the three source cards and the demo panel", () => {
    renderConnect();
    expect(
      screen.getByText("Bring in your health data. More sources, sharper predictions."),
    ).toBeInTheDocument();
    expect(screen.getByText("Upload from this iPhone")).toBeInTheDocument();
    expect(
      screen.getByText("Health app → your picture → Export all health data"),
    ).toBeInTheDocument();
    expect(screen.getByText("Choose my export file")).toBeInTheDocument();
    expect(screen.getByText("Connect Oura")).toBeInTheDocument();
    expect(screen.getByText("Choose your Oura export (.json)")).toBeInTheDocument();
    expect(screen.getByText("Connect Whoop")).toBeInTheDocument();
    expect(screen.getByText("Choose your Whoop export (.json)")).toBeInTheDocument();
    expect(screen.queryByText("COMING SOON")).not.toBeInTheDocument();
    expect(screen.getByText("JUST LOOKING?")).toBeInTheDocument();
    expect(
      screen.getByText("Meet Sarah, David and friends — real-feel demo people."),
    ).toBeInTheDocument();
  });

  it("opens the picker from existing users — never seeds, hides junk users", async () => {
    let seedCalls = 0;
    server.use(
      http.post("http://localhost:8000/demo/seed", () => {
        seedCalls += 1;
        return HttpResponse.json({ seeded: 0, users: [] });
      }),
      http.get("http://localhost:8000/users", () =>
        HttpResponse.json([
          {
            user_id: 1,
            name: "Drill Upload",
            phone_e164: null,
            tz: "Europe/London",
            persona: null,
          },
          {
            user_id: 6,
            name: "Sarah",
            phone_e164: "+15550100004",
            tz: "Europe/London",
            persona: "sarah",
          },
        ]),
      ),
    );
    renderConnect();
    fireEvent.click(
      screen.getByText("Meet Sarah, David and friends — real-feel demo people."),
    );
    expect(await screen.findByText("Sarah")).toBeInTheDocument();
    // Junk fixture users (persona null) never appear in the picker.
    expect(screen.queryByText("Drill Upload")).not.toBeInTheDocument();
    // Seeding is slow and rewrites all demo data — must not fire here.
    expect(seedCalls).toBe(0);
  });

  it("picking a demo persona sets the session and navigates to /today", async () => {
    renderConnect();
    fireEvent.click(
      screen.getByText("Meet Sarah, David and friends — real-feel demo people."),
    );
    // Seeded list arrives from the demo seed fixture.
    const maya = await screen.findByText("Maya");
    fireEvent.click(maya);
    expect(useSession.getState().userId).toBe(3);
    expect(useSession.getState().persona).toBe("maya");
    expect(useSession.getState().onboarded).toBe(true);
    expect(await screen.findByText("TODAY PROBE")).toBeInTheDocument();
  });

  it("uploading a file as a guest creates a user, runs the upload and lands on /today", async () => {
    renderConnect();
    expect(useSession.getState().userId).toBeNull();
    chooseFile();
    // MSW: POST /users → user 99, POST /uploads/apple-export → accepted,
    // GET /uploads/:id → done fixture → navigate to /today.
    expect(await screen.findByText("TODAY PROBE")).toBeInTheDocument();
    expect(useSession.getState().userId).toBe(99);
    expect(useSession.getState().onboarded).toBe(true);
  });

  it("uploading an Oura export hits the wearable endpoint and lands on /today", async () => {
    let wearableUrl: string | null = null;
    server.use(
      http.post("http://localhost:8000/uploads/wearable", ({ request }) => {
        wearableUrl = request.url;
        return HttpResponse.json(
          { upload_id: "abc123", message: "Reading your health data." },
          { status: 202 },
        );
      }),
    );
    useSession.getState().setUser({ userId: 12, name: "Sarah", persona: "sarah" });
    renderConnect();
    const input = screen.getByLabelText(/Connect Oura/);
    fireEvent.change(input, {
      target: { files: [new File(["{}"], "oura.json", { type: "application/json" })] },
    });
    // GET /uploads/:id → done fixture → navigate to /today.
    expect(await screen.findByText("TODAY PROBE")).toBeInTheDocument();
    expect(wearableUrl).toContain("provider=oura");
  });

  it("shows the friendly error and a Try again pill when the upload fails", async () => {
    server.use(
      http.get("http://localhost:8000/uploads/:id", () =>
        HttpResponse.json({
          status: "error",
          stage: "error",
          pct: 100,
          user_id: 12,
          message:
            "We couldn't read that file. Please export again from the Health app and retry.",
        }),
      ),
    );
    useSession.getState().setUser({ userId: 12, name: "Sarah", persona: "sarah" });
    renderConnect();
    chooseFile("bad.zip");
    expect(
      await screen.findByText(/We couldn't read that file/),
    ).toBeInTheDocument();
    expect(screen.getByText("Try again")).toBeInTheDocument();
    // Try again resets back to the source cards.
    fireEvent.click(screen.getByText("Try again"));
    expect(await screen.findByText("Upload from this iPhone")).toBeInTheDocument();
  });
});
