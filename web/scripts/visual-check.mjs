// End-to-end visual pass at iPhone 13 Pro size (390×844) against the LIVE backend.
// Drives the real user journey and saves screenshots for comparison with the Paper artboards.
// Usage: node scripts/visual-check.mjs [appUrl]   (default http://localhost:5173)
import { chromium } from "playwright";
import { mkdirSync } from "node:fs";

const APP = process.argv[2] ?? "http://localhost:5173";
const OUT = new URL("../screenshots/", import.meta.url).pathname.replace(
  /^\/([A-Za-z]:)/,
  "$1",
);
mkdirSync(OUT, { recursive: true });

const browser = await chromium.launch();
const page = await browser.newPage({
  viewport: { width: 390, height: 844 },
  deviceScaleFactor: 2,
  isMobile: true,
  hasTouch: true,
});

const errors = [];
page.on("pageerror", (e) => errors.push(`pageerror: ${e.message}`));
page.on("console", (m) => {
  if (m.type() === "error") errors.push(`console: ${m.text()}`);
});

const shot = async (name) => {
  await page.waitForTimeout(600);
  await page.screenshot({ path: `${OUT}${name}.png` });
  console.log(`shot: ${name}`);
};

// 1 · Welcome
await page.goto(`${APP}/welcome`);
await page.waitForLoadState("networkidle");
await shot("01-welcome");

// 2 · Sign up (fill but don't submit junk into the demo DB unless needed)
await page.getByText("Get started").click();
await page.waitForURL("**/signup");
await shot("02-signup");

// 3 · Connect via "Try a demo person" path
await page.goto(`${APP}/welcome`);
await page.getByText("Try a demo person").click();
await page.waitForURL("**/connect");
await page.waitForLoadState("networkidle");
await shot("03-connect");

// 4 · Pick Sarah via the persisted session (avoids the picker's POST /demo/seed,
// which reseeds all personas and can take ~55s).
await page.evaluate(() => {
  localStorage.setItem(
    "beacon-session",
    JSON.stringify({
      state: {
        userId: 6,
        name: "Sarah",
        phone: "+15550100004",
        persona: "sarah",
        onboarded: true,
      },
      version: 0,
    }),
  );
});
await page.goto(`${APP}/today`);
await page.waitForLoadState("networkidle");
await shot("04-today-sarah");

// 5 · Timeline / Plan / Calls / Profile via nav + avatar
for (const [label, name] of [
  ["timeline", "05-timeline-sarah"],
  ["plan", "06-plan-sarah"],
  ["calls", "07-calls-sarah"],
]) {
  await page.getByRole("button", { name: label }).click();
  await page.waitForLoadState("networkidle");
  await shot(name);
}
await page.getByRole("button", { name: "Profile" }).click();
await page.waitForLoadState("networkidle");
await shot("08-profile");

// 6 · Backstage (long-press the page title)
await page.getByRole("button", { name: "today" }).click();
await page.waitForLoadState("networkidle");
const title = page.getByText("Today", { exact: true }).first();
const box = await title.boundingBox();
if (box) {
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
  await page.mouse.down();
  await page.waitForTimeout(900);
  await page.mouse.up();
}
await shot("09-backstage");

console.log(errors.length ? `\nERRORS:\n${errors.join("\n")}` : "\nno page errors");
await browser.close();
process.exit(errors.length ? 1 : 0);
