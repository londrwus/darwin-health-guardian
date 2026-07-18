// Exhaustive error sweep: every live persona × every route, plus intro/guest flows.
// Collects page crashes, console errors, and unexpected failed requests.
// Usage: node scripts/error-sweep.mjs [appUrl] [apiUrl]
import { chromium } from "playwright";
import { mkdirSync } from "node:fs";

const APP = process.argv[2] ?? "http://localhost:5173";
const API = process.argv[3] ?? "http://localhost:8000";
const OUT = new URL("../screenshots/sweep/", import.meta.url).pathname.replace(
  /^\/([A-Za-z]:)/,
  "$1",
);
mkdirSync(OUT, { recursive: true });

// Expected-by-design failures (handled UI states, not bugs):
const EXPECTED = [
  /\/plan\/\d+.*404/, // no plan until an onboarding call
  // NOTE: DeepSeek/OpenAI keys are LIVE now — narrative/ask/webrtc failures
  // are no longer expected and must be reported.
];

const users = await (await fetch(`${API}/users`)).json();
console.log(`personas: ${users.map((u) => `${u.user_id}:${u.persona}`).join(" ")}`);

const browser = await chromium.launch();
const page = await browser.newPage({
  viewport: { width: 390, height: 844 },
  deviceScaleFactor: 2,
  isMobile: true,
  hasTouch: true,
});

// SAFETY: never dial a real phone or re-seed from this sweep. Stub the dial
// endpoints and /demo/seed in-browser; everything else hits the real backend.
const seedStub = users
  .filter((u) => u.persona)
  .map((u) => ({
    user_id: u.user_id,
    persona: u.persona,
    name: u.name,
    phone: u.phone_e164,
    provider: "apple",
    days: 300,
    metrics: {},
  }));
await page.route(/\/(calls\/(now|onboarding|verify)|demo\/seed)(\?.*)?$/, (route) => {
  if (route.request().method() !== "POST") return route.fallback();
  const body = route.request().url().includes("/demo/seed")
    ? { seeded: seedStub.length, users: seedStub }
    : {
        call_id: 0,
        status: "not_dialed",
        reason: "stubbed by sweep — real dialing disabled",
        would_call: "+15550100000",
        kind: "now",
      };
  return route.fulfill({
    status: 200,
    contentType: "application/json",
    body: JSON.stringify(body),
  });
});

const findings = [];
let ctx = "startup";
page.on("pageerror", (e) => findings.push({ ctx, kind: "CRASH", detail: e.message }));
page.on("console", (m) => {
  if (m.type() !== "error") return;
  // 4xx responses already flow through the HTTP channel (URL-filtered against
  // EXPECTED); the browser's generic duplicate line carries no URL to filter on.
  if (/Failed to load resource.*(404|400|502)/.test(m.text())) return;
  findings.push({ ctx, kind: "console", detail: m.text() });
});
page.on("requestfailed", (r) =>
  findings.push({ ctx, kind: "reqfail", detail: `${r.url()} ${r.failure()?.errorText}` }),
);
page.on("response", (r) => {
  if (r.status() >= 400) {
    const line = `${r.url()} ${r.status()}`;
    if (!EXPECTED.some((rx) => rx.test(line))) {
      findings.push({ ctx, kind: "http", detail: line });
    }
  }
});

const visit = async (path, name) => {
  ctx = name;
  await page.goto(`${APP}${path}`);
  await page.waitForLoadState("networkidle").catch(() => {});
  await page.waitForTimeout(700);
  // blank-screen detection: paper bg with almost no text = something didn't render
  const textLen = (await page.evaluate(() => document.body.innerText.trim().length)) ?? 0;
  if (textLen < 10) findings.push({ ctx, kind: "BLANK", detail: `body text ${textLen} chars` });
  await page.screenshot({ path: `${OUT}${name}.png` });
};

// 1 · intro flow (fresh, no session)
await visit("/welcome", "welcome");
await visit("/signup", "signup");
// guest connect (no session)
await page.evaluate(() => localStorage.clear());
await visit("/connect", "connect-guest");

// 2 · every persona × every tab
const ROUTES = ["/today", "/timeline", "/plan", "/calls", "/connect", "/profile"];
for (const u of users) {
  await page.evaluate(
    ([id, name, phone, persona]) => {
      localStorage.setItem(
        "beacon-session",
        JSON.stringify({
          state: { userId: id, name, phone, persona, onboarded: true },
          version: 0,
        }),
      );
    },
    [u.user_id, u.name, u.phone_e164, u.persona],
  );
  for (const route of ROUTES) {
    await visit(route, `${u.persona ?? u.user_id}${route.replaceAll("/", "-")}`);
  }
}

// 3 · interactions on Sarah (sheets + range picker + expand)
const sarah = users.find((u) => u.persona === "sarah") ?? users[0];
await page.evaluate(
  ([id, name]) => {
    localStorage.setItem(
      "beacon-session",
      JSON.stringify({ state: { userId: id, name, phone: null, persona: "sarah", onboarded: true }, version: 0 }),
    );
  },
  [sarah.user_id, sarah.name],
);
await visit("/timeline", "x-timeline-base");
ctx = "x-range-3months";
await page.getByText("3 months", { exact: true }).click().catch((e) => findings.push({ ctx, kind: "UI", detail: String(e) }));
await page.waitForTimeout(900);
ctx = "x-range-year";
await page.getByText("This year", { exact: true }).click().catch((e) => findings.push({ ctx, kind: "UI", detail: String(e) }));
await page.waitForTimeout(900);
await page.screenshot({ path: `${OUT}x-timeline-year.png` });
ctx = "x-asksheet";
await page.getByText("Ask why we flagged this").click().catch((e) => findings.push({ ctx, kind: "UI", detail: String(e) }));
await page.waitForTimeout(400);
await page.getByPlaceholder("Ask about your results…").fill("Why did you flag my breathing?").catch(() => {});
await page.keyboard.press("Enter");
await page.waitForTimeout(1500);
await page.screenshot({ path: `${OUT}x-asksheet.png` });

ctx = "x-today-expand";
await visit("/today", "x-today-base");
await page.getByText("See what to do").first().click().catch((e) => findings.push({ ctx, kind: "UI", detail: String(e) }));
await page.waitForTimeout(300);
await page.screenshot({ path: `${OUT}x-today-expanded.png` });
ctx = "x-modelsheet";
await page.getByText("HOW THIS WORKS", { exact: false }).click().catch((e) => findings.push({ ctx, kind: "UI", detail: String(e) }));
await page.waitForTimeout(700);
await page.screenshot({ path: `${OUT}x-modelsheet.png` });

// 4 · plan call button (safe: not_dialed)
await visit("/plan", "x-plan");
ctx = "x-callnow";
await page.getByText("Call my guardian now").click().catch((e) => findings.push({ ctx, kind: "UI", detail: String(e) }));
await page.waitForTimeout(1200);
await page.screenshot({ path: `${OUT}x-callnow.png` });

await browser.close();

const crashes = findings.filter((f) => f.kind === "CRASH" || f.kind === "BLANK");
console.log(`\n=== ${findings.length} findings (${crashes.length} crash/blank) ===`);
for (const f of findings) console.log(`[${f.kind}] ${f.ctx}: ${f.detail.slice(0, 200)}`);
process.exit(findings.length ? 1 : 0);
