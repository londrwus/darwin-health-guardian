import { describe, expect, it } from "vitest";
import {
  RISK_COLOR,
  RISK_LABEL,
  RISK_TINT,
  dateTime,
  longDate,
  metricValue,
  pounds,
  readySeconds,
  shortDate,
  uploadStageLine,
} from "./format";

describe("format helpers", () => {
  it("risk maps cover all three levels with design-exact values", () => {
    for (const level of ["green", "amber", "red"] as const) {
      expect(RISK_COLOR[level]).toMatch(/^#[0-9A-F]{6}$/);
      expect(RISK_TINT[level]).toMatch(/^#[0-9A-F]{6}1[AF]$/);
      expect(RISK_LABEL[level].length).toBeGreaterThan(3);
    }
    expect(RISK_LABEL.red).toBe("NEEDS A LOOK");
    expect(RISK_LABEL.amber).toBe("KEEPING WATCH");
    expect(RISK_LABEL.green).toBe("ALL CLEAR");
  });

  it("formats dates plainly", () => {
    expect(shortDate("2026-07-17")).toBe("17 Jul");
    expect(longDate("2026-07-17")).toBe("Friday 17 July");
    expect(shortDate("garbage")).toBe("garbage");
    expect(dateTime(null)).toBe("");
    expect(dateTime("2026-07-17T15:06:00+01:00")).toContain("17 Jul");
  });

  it("ready timer shows one decimal", () => {
    expect(readySeconds(1512)).toBe("1.5s");
    expect(readySeconds(30)).toBe("0.0s");
  });

  it("metric values: steps rounded with separators, others 1dp", () => {
    expect(metricValue(10412.3, "steps")).toBe("10,412");
    expect(metricValue(65.234, "resting_hr")).toBe("65.2");
  });

  it("pence become pounds with two decimals", () => {
    expect(pounds(3900)).toBe("£39.00");
    expect(pounds(650)).toBe("£6.50");
    expect(pounds(2499)).toBe("£24.99");
  });

  it("upload stages read like a human wrote them", () => {
    expect(uploadStageLine("parse")).toContain("Reading");
    expect(uploadStageLine("weird_stage")).toBe("Working…");
  });
});
