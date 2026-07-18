import { describe, expect, it } from "vitest";
import { api, ApiError } from "./api";
import { fixtures } from "../test/server";

describe("api client (against captured contract fixtures)", () => {
  it("fetches predictions with 8 cards and a timing block", async () => {
    const data = await api.predictions(fixtures.predictionsDavid.user_id);
    expect(data.cards).toHaveLength(8);
    expect(data.timing?.total_ms).toBeGreaterThan(0);
    const areas = data.cards.map((c) => c.area).sort();
    expect(new Set(areas).size).toBe(8);
  });

  it("throws a plain-English ApiError on 404", async () => {
    await expect(api.predictions(424242)).rejects.toThrow(
      "We couldn't find that person.",
    );
    await expect(api.predictions(424242)).rejects.toBeInstanceOf(ApiError);
  });

  it("sends X-User-Id on upload and gets an upload_id back", async () => {
    const file = new File(["zipbytes"], "export.zip", { type: "application/zip" });
    const res = await api.uploadAppleExport(12, file);
    expect(res.upload_id).toBe(fixtures.uploadAccepted.upload_id);
  });

  it("locked presenter cards carry a reason and no action", async () => {
    const data = await api.predictions(fixtures.predictionsPresenter.user_id);
    const locked = data.cards.filter((c) => c.locked);
    expect(locked.length).toBeGreaterThan(0);
    for (const card of locked) {
      expect(card.reason).toBeTruthy();
      expect(card.action).toBeNull();
      expect(card.trend).toBe("unknown");
    }
  });

  it("series points carry baseline band and flags", async () => {
    const s = await api.series(4, "resting_hr", 365);
    expect(s.points.length).toBeLessThanOrEqual(400);
    expect(s.flags.length).toBeGreaterThan(0);
    const withBand = s.points.filter((p) => p.baseline_low !== null);
    expect(withBand.length).toBeGreaterThan(0);
  });
});
