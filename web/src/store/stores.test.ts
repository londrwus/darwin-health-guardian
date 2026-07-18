import { beforeEach, describe, expect, it, vi } from "vitest";
import { http, HttpResponse } from "msw";
import { server, fixtures } from "../test/server";
import { useSession } from "./useSession";
import { usePredictions } from "./usePredictions";
import { useUpload } from "./useUpload";
import { useCall } from "./useCall";

beforeEach(() => {
  useSession.getState().signOut();
  usePredictions.getState().reset();
  useUpload.getState().reset();
  useCall.getState().reset();
});

describe("useSession", () => {
  it("stores the user and onboarding state, persists to localStorage", () => {
    useSession.getState().setUser({ userId: 4, name: "David", persona: "david" });
    useSession.getState().finishOnboarding();
    const s = useSession.getState();
    expect(s.userId).toBe(4);
    expect(s.onboarded).toBe(true);
    expect(localStorage.getItem("beacon-session")).toContain('"userId":4');
  });

  it("signOut clears everything", () => {
    useSession.getState().setUser({ userId: 4, name: "David" });
    useSession.getState().signOut();
    expect(useSession.getState().userId).toBeNull();
    expect(useSession.getState().onboarded).toBe(false);
  });
});

describe("usePredictions", () => {
  it("fetch populates cards and measures wall time", async () => {
    await usePredictions.getState().fetch(fixtures.predictionsSarah.user_id);
    const s = usePredictions.getState();
    expect(s.data?.cards).toHaveLength(8);
    expect(s.wallMs).not.toBeNull();
    expect(s.error).toBeNull();
  });

  it("fetch failure sets a plain-English error", async () => {
    await usePredictions.getState().fetch(424242);
    expect(usePredictions.getState().error).toBe("We couldn't find that person.");
  });
});

describe("useUpload", () => {
  it("start → done flows through the accepted + progress endpoints", async () => {
    const file = new File(["x"], "export.zip");
    await useUpload.getState().start(12, file);
    // poll resolves immediately because MSW returns the done fixture
    await vi.waitFor(() => {
      expect(useUpload.getState().progress?.status).toBe("done");
    });
    expect(useUpload.getState().active).toBe(false);
    expect(useUpload.getState().error).toBeNull();
  });

  it("upload error surfaces the friendly message", async () => {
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
    await useUpload.getState().start(12, new File(["x"], "bad.zip"));
    await vi.waitFor(() => {
      expect(useUpload.getState().error).toContain("We couldn't read that file");
    });
  });
});

describe("useCall", () => {
  it("not_dialed response becomes the friendly demo state (never a crash)", async () => {
    await useCall.getState().callNow(4);
    const s = useCall.getState();
    expect(s.status).toBe("not_dialed");
    expect(s.wouldCall).toBe("+447700900123");
    expect(s.message).toContain("isn't set up");
  });

  it("initiated response moves to ringing", async () => {
    server.use(
      http.post("http://localhost:8000/calls/now", () =>
        HttpResponse.json({
          call_id: 1,
          call_sid: "CA123",
          status: "initiated",
          to: "+447700900123",
        }),
      ),
    );
    await useCall.getState().callNow(4);
    expect(useCall.getState().status).toBe("ringing");
  });
});
