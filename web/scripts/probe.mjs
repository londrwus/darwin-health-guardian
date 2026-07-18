// THROWAWAY interaction probe — report-only. Drives the live app at :5173.
import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const BASE = "http://localhost:5173";
const OUT = path.join(path.dirname(fileURLToPath(import.meta.url)), "..", "screenshots", "probe");
fs.mkdirSync(OUT, { recursive: true });

const issues = []; // {step, type, text}
let currentStep = "boot";
let shotIdx = 0;
const cleanSteps = [];
const stepNotes = []; // {step, note}

function note(n) {
  stepNotes.push({ step: currentStep, note: n });
  console.log(`  [note] ${n}`);
}
function issue(type, text) {
  issues.push({ step: currentStep, type, text });
  console.log(`  [${type}] ${text}`);
}

const browser = await chromium.launch({
  headless: true,
  args: ["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"],
});
const context = await browser.newContext({
  viewport: { width: 390, height: 844 },
  isMobile: true,
  hasTouch: true,
  deviceScaleFactor: 2,
});
const page = await context.newPage();

// SAFETY: never dial a real phone or re-seed from this probe. Stub the dial
// endpoints and /demo/seed in-browser; everything else hits the real backend.
const allUsers = await (await fetch("http://localhost:8000/users")).json();
const seedStub = allUsers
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
        reason: "stubbed by probe — real dialing disabled",
        would_call: "+15550100000",
        kind: "now",
      };
  return route.fulfill({
    status: 200,
    contentType: "application/json",
    body: JSON.stringify(body),
  });
});

page.on("pageerror", (err) => issue("pageerror", String(err)));
page.on("console", (msg) => {
  if (msg.type() === "error") issue("console-error", msg.text());
});
page.on("requestfailed", (req) => {
  issue("request-failed", `${req.method()} ${req.url()} — ${req.failure()?.errorText}`);
});
page.on("response", (res) => {
  if (res.status() >= 400) issue(`http-${res.status()}`, `${res.request().method()} ${res.url()}`);
});

async function shot(name) {
  shotIdx += 1;
  const file = path.join(OUT, `${String(shotIdx).padStart(2, "0")}-${name}.png`);
  await page.screenshot({ path: file });
}

async function step(name, fn) {
  currentStep = name;
  const before = issues.length;
  console.log(`\n== STEP ${name}`);
  try {
    await fn();
    if (issues.length === before) cleanSteps.push(name);
  } catch (e) {
    issue("step-failure", `${e.message?.split("\n")[0]}`);
    await shot(`${name}-FAILED`).catch(() => {});
    // recovery: close any stuck dialog/overlay so later steps aren't blocked
    try {
      for (let i = 0; i < 3 && (await page.locator('[role="dialog"]').count()) > 0; i++) {
        await page.mouse.click(195, 40);
        await page.waitForTimeout(400);
      }
      const alert = page.locator('[role="alert"]');
      if ((await alert.count()) > 0) await alert.click();
    } catch {
      /* best effort */
    }
  }
}

async function setSession(state) {
  await page.goto(BASE + "/welcome", { waitUntil: "domcontentloaded" });
  await page.evaluate((s) => {
    localStorage.setItem("beacon-session", JSON.stringify({ state: s, version: 0 }));
  }, state);
}

async function closeScrim(expectGone = true) {
  // Click near the top of the viewport — always scrim territory for bottom sheets.
  await page.mouse.click(195, 40);
  if (expectGone) {
    await page.locator('[role="dialog"]').first().waitFor({ state: "detached", timeout: 5000 });
  }
}

async function longPressTitle() {
  const h1 = page.locator("h1").first();
  const bb = await h1.boundingBox();
  await page.mouse.move(bb.x + bb.width / 2, bb.y + bb.height / 2);
  await page.mouse.down();
  await page.waitForTimeout(900);
  await page.mouse.up();
}

// Resolve real ids from the live backend (hardcoded ids went stale after re-seeds).
const sarahUser = allUsers.find((u) => u.persona === "sarah");
const emptyUser = allUsers.find((u) => u.name === "Probe Empty") ?? { user_id: 27 };
const sarah = {
  userId: sarahUser.user_id,
  name: sarahUser.name,
  phone: sarahUser.phone_e164,
  persona: "sarah",
  onboarded: true,
};
const alex = { userId: emptyUser.user_id, name: "Probe Empty", phone: null, persona: null, onboarded: true };

// ---------------------------------------------------------------- 1. Sarah / Today
await step("sarah-today-load", async () => {
  await setSession(sarah);
  await page.goto(BASE + "/today");
  await page.getByText("READY IN", { exact: false }).waitFor({ timeout: 15000 });
  await page.waitForTimeout(2500); // let SSE narrative attempt settle
  await shot("sarah-today");
});

await step("sarah-today-see-what-to-do", async () => {
  const btn = page.getByRole("button", { name: "See what to do" }).first();
  await btn.click();
  await page.getByText("NHS 111", { exact: false }).first().waitFor({ timeout: 5000 });
  await shot("sarah-today-action-open");
  await btn.click();
  await page.waitForTimeout(1000); // allow the exit animation to finish
  const stillOpen = await page.getByText("MODEL SCORE", { exact: false }).count();
  if (stillOpen > 0) note("'See what to do' did not collapse on second tap");
  await shot("sarah-today-action-closed");
});

await step("sarah-today-ask-open-send", async () => {
  await page.getByRole("button", { name: "Ask about your results…" }).click();
  await page.getByText("Ask why", { exact: true }).waitFor({ timeout: 5000 });
  await shot("sarah-ask-open");
  await page.locator('input[placeholder="Ask about your results…"]').fill("Why is my breathing up?");
  await page.locator('button[aria-label="Send"]').click();
  // dummy LLM key → expect the polite failure bubble (or a grounded answer if it worked)
  const failure = page.getByText("Sorry, I couldn't look that up right now.");
  const anyReply = page
    .getByText("FROM YOUR OWN DATA", { exact: true })
    .or(page.getByText("OUT OF MY LANE", { exact: true }));
  await failure.or(anyReply).first().waitFor({ timeout: 60000 });
  await page.waitForTimeout(500);
  await shot("sarah-ask-reply");
  if ((await failure.count()) > 0) note("Ask failed politely (expected with dummy LLM key)");
  else
    note(
      "Ask returned a reply bubble. Tag: " +
        (await anyReply.first().textContent()) +
        " | Body: " +
        (await page
          .locator('[role="dialog"]')
          .textContent()
          .then((t) => t?.slice(0, 400))),
    );
  await closeScrim();
  await shot("sarah-ask-closed");
});

await step("sarah-today-model-sheet", async () => {
  await page.getByRole("button", { name: /HOW THIS WORKS/ }).click();
  await page.locator('[role="dialog"]').waitFor({ timeout: 5000 });
  await page.waitForTimeout(1200); // let /about/model render
  await shot("sarah-model-sheet");
  await closeScrim();
});

await step("sarah-today-clinician-note", async () => {
  const row = page.getByRole("button", { name: "Note for your doctor" });
  if ((await row.count()) === 0) {
    note("No clinician-note row on Today (expected — narrative SSE fails with dummy LLM key)");
  } else {
    await row.first().click();
    await shot("sarah-today-clinician-note");
  }
});

// ---------------------------------------------------------------- 2. Sarah / Timeline
await step("sarah-timeline-load", async () => {
  await page.goto(BASE + "/timeline");
  await page.getByText(/needs your eyes today|All quiet today/).waitFor({ timeout: 15000 });
  await page.waitForTimeout(1500);
  await shot("sarah-timeline-2weeks");
});

await step("sarah-timeline-range-3months", async () => {
  await page.getByRole("button", { name: "3 months" }).click();
  await page.getByText("3 MONTHS AGO").waitFor({ timeout: 15000 });
  await page.waitForTimeout(800);
  await shot("sarah-timeline-3months");
});

await step("sarah-timeline-range-year", async () => {
  await page.getByRole("button", { name: "This year" }).click();
  await page.getByText("A YEAR AGO").waitFor({ timeout: 15000 });
  await page.waitForTimeout(800);
  await shot("sarah-timeline-year");
});

await step("sarah-timeline-expand-collapsed", async () => {
  // collapsed metric cards are the only cursor-pointer divs on this screen
  const collapsed = page.locator('div[style*="cursor: pointer"]');
  const n = await collapsed.count();
  if (n === 0) {
    note("No collapsed metric cards (Sarah has a single fired area → one expanded card only)");
  } else {
    for (let i = 0; i < n; i++) {
      await page.locator('div[style*="cursor: pointer"]').first().click();
      await page.waitForTimeout(1200);
      await shot(`sarah-timeline-expanded-${i + 1}`);
    }
  }
});

await step("sarah-timeline-ask-cta", async () => {
  await page.getByRole("button", { name: "Ask why we flagged this" }).click();
  await page.getByText("Ask why", { exact: true }).waitFor({ timeout: 5000 });
  const seed = await page.locator('input[placeholder="Ask about your results…"]').inputValue();
  note(`Ask sheet seed question: "${seed}"`);
  await shot("sarah-timeline-ask");
  await closeScrim();
});

// ---------------------------------------------------------------- 3. Sarah / Plan
await step("sarah-plan-load", async () => {
  await page.goto(BASE + "/plan");
  await page.getByText("Anything on your mind? Don't wait.").waitFor({ timeout: 15000 });
  await shot("sarah-plan");
  if ((await page.getByText("No plan yet").count()) > 0) {
    note("Plan is in the 'No plan yet' empty state (plan 404 until onboarding call)");
  }
});

await step("sarah-plan-call-now", async () => {
  await page.getByRole("button", { name: "Call my guardian now" }).click();
  const toast = page.locator('[role="alert"]');
  await toast.waitFor({ timeout: 30000 });
  const text = await toast.textContent();
  note(`Toast: "${text}"`);
  await shot("sarah-plan-toast");
  await toast.click();
  await toast.waitFor({ state: "detached", timeout: 5000 });
  await shot("sarah-plan-toast-dismissed");
});

// ---------------------------------------------------------------- 4. Sarah / Calls
await step("sarah-calls-load", async () => {
  await page.goto(BASE + "/calls");
  await page.getByText("YOUR GUARDIAN'S LINE", { exact: false }).waitFor({ timeout: 15000 });
  await shot("sarah-calls");
});

await step("sarah-calls-expand", async () => {
  const rows = page.getByRole("button", { name: "Note for your doctor" });
  const n = await rows.count();
  if (n === 0) {
    note("No expandable call cards (Sarah's calls are queued with no summary yet)");
  } else {
    for (let i = 0; i < n; i++) {
      await rows.nth(0).click(); // clicking removes the button, next one becomes nth(0)
      await page.waitForTimeout(400);
    }
    await shot("sarah-calls-expanded");
  }
});

await step("sarah-calls-browser-call", async () => {
  await page.getByRole("button", { name: "Call from this browser instead" }).click();
  const fail = page.getByText("Browser calling isn't available right now", { exact: false });
  const active = page.getByRole("button", { name: "Hang up" });
  await fail.or(active).first().waitFor({ timeout: 45000 });
  if ((await active.count()) > 0) {
    note("Browser call unexpectedly connected — hanging up");
    await active.click();
  } else {
    note("Browser call failed politely (expected)");
  }
  await shot("sarah-calls-browser-fail");
});

await step("sarah-calls-tel-link", async () => {
  const tel = page.locator('a[href^="tel:"]');
  const n = await tel.count();
  if (n === 0) issue("UX", "No tel: link found on Calls");
  else note(`tel: link present → ${await tel.first().getAttribute("href")}`);
});

// ---------------------------------------------------------------- 5. Sarah / Profile
await step("sarah-profile-load", async () => {
  await page.goto(BASE + "/profile");
  await page.getByText("When we call").waitFor({ timeout: 15000 });
  await page.waitForTimeout(1000);
  await shot("sarah-profile");
});

await step("sarah-profile-quiet-hours", async () => {
  const row = page.getByRole("button", { name: /Quiet hours/ });
  if (await row.isDisabled()) {
    note("Quiet hours row is DISABLED (plan 404 → no prefs). Sheet cannot open.");
  } else {
    await row.click();
    await page.locator("#quiet-start-input").waitFor({ timeout: 5000 });
    await shot("sarah-profile-quiet-open");
    await page.locator("#quiet-start-input").fill("22:00");
    await page.getByRole("button", { name: "Save" }).click();
    await page.locator('[role="dialog"]').waitFor({ state: "detached", timeout: 5000 });
    await shot("sarah-profile-quiet-saved");
  }
});

await step("sarah-profile-best-time", async () => {
  const row = page.getByRole("button", { name: /Best time/ });
  if (await row.isDisabled()) {
    note("Best time row is DISABLED (plan 404 → no prefs). Sheet cannot open.");
  } else {
    await row.click();
    await page.locator("#best-time-input").waitFor({ timeout: 5000 });
    await shot("sarah-profile-best-open");
    await closeScrim();
  }
});

await step("sarah-profile-cycle-frequency", async () => {
  const row = page.getByRole("button", { name: /Check-in calls/ });
  if (await row.isDisabled()) {
    note("Check-in calls row is DISABLED (plan 404 → no prefs). Cannot cycle.");
  } else {
    const before = await row.textContent();
    await row.click();
    await page.waitForTimeout(600);
    const after = await row.textContent();
    note(`Frequency cycled: "${before}" → "${after}"`);
    await shot("sarah-profile-frequency");
  }
});

await step("sarah-profile-scorecard", async () => {
  const btn = page.getByRole("button", { name: "SEE THE FULL SCORECARD" });
  if ((await btn.count()) === 0) {
    note("No SEE THE FULL SCORECARD button (model not trained?)");
  } else {
    await btn.click();
    await page.getByText("The full scorecard", { exact: true }).waitFor({ timeout: 5000 });
    await shot("sarah-profile-scorecard");
    await closeScrim();
  }
});

await step("sarah-profile-sign-out", async () => {
  await page.getByRole("button", { name: "Sign out" }).click();
  await page.waitForURL("**/welcome", { timeout: 10000 });
  const stored = await page.evaluate(() => localStorage.getItem("beacon-session"));
  const st = JSON.parse(stored)?.state;
  if (st?.userId !== null || st?.onboarded !== false) {
    issue("UX", `Session not cleared after sign out: ${stored}`);
  } else {
    note("Signed out → /welcome, session cleared");
  }
  await shot("welcome-after-signout");
});

// ---------------------------------------------------------------- 6. Welcome / onboarding flow
await step("welcome-carousel-dots", async () => {
  if (!page.url().includes("/welcome")) await page.goto(BASE + "/welcome");
  for (let i = 1; i <= 3; i++) {
    await page.getByRole("button", { name: `Go to slide ${i}` }).click();
    await page.waitForTimeout(300);
    await shot(`welcome-slide-${i}`);
  }
  // also try a touch swipe left on the hero
  await page.touchscreen.tap(195, 300); // ensure touch works at all
  const heroText = await page.locator("body").textContent();
  if (!heroText.includes("Backed by research")) note("Slide 3 copy not visible after dot taps");
});

await step("welcome-get-started", async () => {
  await page.getByRole("button", { name: "Get started" }).click();
  await page.waitForURL("**/signup", { timeout: 10000 });
  await shot("signup");
  await page.goBack();
  await page.waitForURL("**/welcome", { timeout: 10000 });
});

await step("welcome-try-demo", async () => {
  await page.getByRole("button", { name: "Try a demo person" }).click();
  await page.waitForURL("**/connect", { timeout: 10000 });
  await shot("connect");
});

await step("connect-persona-picker-greg", async () => {
  await page.getByText("Meet Sarah, David and friends", { exact: false }).click();
  await page.getByText("DEMO PEOPLE").first().waitFor({ timeout: 5000 });
  await shot("connect-picker-opening");
  await page.getByRole("button", { name: /^Greg/ }).waitFor({ timeout: 60000 });
  await shot("connect-picker");
  await page.getByRole("button", { name: /^Greg/ }).click();
  await page.waitForURL("**/today", { timeout: 15000 });
  await page.getByText("READY IN", { exact: false }).waitFor({ timeout: 15000 });
  const amber = await page.getByText("KEEPING WATCH").count();
  if (amber === 0) issue("UX", "Greg's Today does not show an amber (KEEPING WATCH) card");
  else note("Greg's amber card renders (KEEPING WATCH tag present)");
  await page.waitForTimeout(2000);
  await shot("greg-today");
});

// ---------------------------------------------------------------- 7. Backstage
await step("backstage-open", async () => {
  await longPressTitle();
  await page.getByText("BACKSTAGE").waitFor({ timeout: 5000 });
  await shot("backstage-open");
});

await step("backstage-seed", async () => {
  await page.getByRole("button", { name: /Seed demo people/ }).click();
  await page.getByText(/Seeded \d+ people\./).waitFor({ timeout: 60000 });
  await shot("backstage-seeded");
});

await step("backstage-advance-sarah", async () => {
  // First press rewinds ("Sarah is back at …"), later presses walk forward
  // ("Sarah is now at …") — accept either.
  await page.getByRole("button", { name: /Advance Sarah two days/ }).click();
  await page.getByText(/Sarah is (now|back) at/).waitFor({ timeout: 90000 });
  note("Advance status: " + (await page.getByText(/Sarah is (now|back) at/).textContent()));
  await shot("backstage-advanced");
  // Press again so we also cover the walk-forward path.
  await page.getByRole("button", { name: /Advance Sarah two days/ }).click();
  await page.getByText(/Sarah is now at/).waitFor({ timeout: 90000 });
  note("Advance status 2: " + (await page.getByText(/Sarah is now at/).textContent()));
  await shot("backstage-advanced-2");
});

await step("backstage-reset", async () => {
  await page.getByRole("button", { name: /Reset the demo/ }).click();
  await page.getByText("Sarah's clock is back to normal.").waitFor({ timeout: 90000 });
  await shot("backstage-reset");
});

await step("backstage-jump-chip", async () => {
  await page.getByText("JUMP TO").waitFor({ timeout: 5000 });
  await page.getByRole("button", { name: "Sarah", exact: true }).click();
  await page.getByText("You are now Sarah.").waitFor({ timeout: 5000 });
  await shot("backstage-jumped");
  await closeScrim();
  await page.getByText("READY IN", { exact: false }).waitFor({ timeout: 15000 });
  await page.waitForTimeout(1500);
  await shot("today-as-sarah-after-jump");
});

// ---------------------------------------------------------------- 8. User 9 (no data)
const noDataRoutes = [
  ["today", "Nothing to show yet"],
  ["timeline", "No story to draw yet"],
  ["plan", "No plan yet"],
  ["calls", "No calls yet"],
  ["profile", "Your welcome call sets this up."],
  ["connect", "Bring in your health data"],
];

for (const [route, expected] of noDataRoutes) {
  await step(`alex-nodata-${route}`, async () => {
    if (route === "today") await setSession(alex);
    await page.goto(`${BASE}/${route}`);
    await page.getByText(expected, { exact: false }).first().waitFor({ timeout: 20000 });
    await page.waitForTimeout(800);
    await shot(`alex-${route}`);
  });
}

// ---------------------------------------------------------------- report
currentStep = "done";
console.log("\n\n================ PROBE SUMMARY ================");
console.log(`Clean steps (${cleanSteps.length}): ${cleanSteps.join(", ")}`);
console.log("\n--- Notes ---");
for (const n of stepNotes) console.log(`${n.step}: ${n.note}`);
console.log("\n--- Issues ---");
for (const i of issues) console.log(`[${i.type}] ${i.step} → ${i.text}`);
console.log(`\nTotal issues: ${issues.length}`);

await browser.close();
