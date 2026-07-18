// Throwaway visual-audit shooter: personas x routes x viewports.
// Usage: node scripts/audit-shots.mjs [personaFilter]
import { chromium } from "playwright";
import { mkdirSync } from "node:fs";

const APP = "http://localhost:5173";
const OUT = new URL("../screenshots/audit/", import.meta.url).pathname;
mkdirSync(OUT, { recursive: true });

const PERSONAS = [
  { key: "david", userId: 4, name: "David", phone: "+15550100002", persona: "david" },
  { key: "sarah", userId: 6, name: "Sarah", phone: "+15550100004", persona: "sarah" },
  { key: "presenter", userId: 9, name: "You (Presenter)", phone: "+447700900123", persona: "presenter" },
  { key: "marcus", userId: 19, name: "Marcus", phone: "+15550100008", persona: "marcus" },
].filter((p) => !process.argv[2] || p.key === process.argv[2]);

const ROUTES = ["today", "timeline", "plan", "calls", "profile"];
const SIZES = [
  { tag: "mobile", width: 390, height: 844, isMobile: true, hasTouch: true },
  { tag: "desktop", width: 1440, height: 900, isMobile: false, hasTouch: false },
];

const browser = await chromium.launch();
for (const p of PERSONAS) {
  for (const s of SIZES) {
    const ctx = await browser.newContext({
      viewport: { width: s.width, height: s.height },
      deviceScaleFactor: s.tag === "mobile" ? 2 : 1,
      isMobile: s.isMobile,
      hasTouch: s.hasTouch,
    });
    const page = await ctx.newPage();
    const errors = [];
    page.on("pageerror", (e) => errors.push(`pageerror: ${e.message}`));
    page.on("console", (m) => {
      if (m.type() === "error") errors.push(`console: ${m.text()}`);
    });
    // Seed session before app JS runs.
    await page.addInitScript(
      ({ userId, name, phone, persona }) => {
        localStorage.setItem(
          "beacon-session",
          JSON.stringify({
            state: { userId, name, phone, persona, onboarded: true },
            version: 0,
          }),
        );
      },
      p,
    );
    for (const route of ROUTES) {
      await page.goto(`${APP}/${route}`);
      await page.waitForLoadState("networkidle").catch(() => {});
      await page.waitForTimeout(1000);
      const file = `${OUT}${p.key}-${route}-${s.tag}.png`;
      await page.screenshot({ path: file, fullPage: true });
      console.log(`shot: ${p.key}-${route}-${s.tag}`);
    }
    if (errors.length) console.log(`ERRORS[${p.key}/${s.tag}]:\n${errors.join("\n")}`);
    await ctx.close();
  }
}
await browser.close();
