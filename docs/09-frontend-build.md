# 09 · Frontend Build Guide

> Companion to `docs/08-frontend-spec.md` (the "what each screen needs" contract). This file is the
> **how**: the chosen stack, the folder layout, the state model, and each screen wired to the **real,
> live endpoints** (see `contract/openapi.json` + `contract/examples/`). The backend team does NOT
> build this — it's built separately (Windows / Paper MCP) against the API.

> **BUILD ORDER — do the phone design FIRST.** Design and build every screen for the phone
> (iPhone Safari, ~390px wide) before you touch the desktop layout. The Apple Health export lives on
> the phone, the guardian's call rings the phone, and the iPhone-Safari upload is a demo beat — mobile
> is the primary surface, not an afterthought. Start each screen at the smallest breakpoint, get it
> perfect with the thumb, then *widen* to desktop with `sm:`/`md:` (cards go 1-col → 2-col, charts stop
> scrolling). Never design desktop-first and shrink; you'll end up with cramped, un-thumbable phone UI.

## North star: keep it stupidly simple

This is a calm health product for a **non-technical person (reading age ~11)**, judged live on a
laptop but demoed from an iPhone too. Every decision serves that.

- **One idea per screen.** Five screens, a bottom tab bar, nothing nested deep.
- **Plain English on the surface.** The API already returns plain sentences; render them verbatim.
  Jargon only appears behind a "Details" disclosure using the `technical_detail` field.
- **Traffic lights do the talking.** green / amber / red is the whole visual language. No dashboards,
  no dense tables, no numbers the user didn't ask for.
- **One action per card.** Each prediction card has exactly one button. Don't add more.
- **Mobile-first, not mobile-perfect.** Cards stack vertically, buttons are thumb-sized, charts scroll
  horizontally. If a desktop-only nicety is expensive to make mobile, keep it desktop and move on.
- **Never fake confidence.** Model-uncertain → "watching — not enough data yet." Missing wearable →
  a locked card with a "connect" CTA. The backend already flags both (`locked`, empty evidence).

If a feature doesn't help a nervous non-technical user understand their health in five seconds, cut it.

## Stack (and why)

| Choice | Why it fits |
|---|---|
| **Vite + React (SPA)** | Fastest dev loop (instant HMR) and a tiny, code-split production bundle → **quick first load on 4G**, which is exactly the iPhone-Safari demo beat. No SSR needed for a demo app; an SPA against our JSON API is the right weight. |
| **Tailwind CSS** | Utility-first, mobile-first by default (`sm:`/`md:` breakpoints), so responsive stacking + thumb-sized tap targets are trivial. Fast to build the calm, spacious look. |
| **Own component kit** (`src/components/kit.tsx` + friends) | The Paper artboards export to inline styles; a small hand-rolled kit (Card, StatusTag, PillButton, SegmentedPicker, GradientPanel, Sheet, BottomNav) reproduces them 1:1. No shadcn — a component library would fight the design. |
| **Zustand** | Tiny global store without Redux ceremony. Perfect for the handful of shared things (current user, predictions, upload progress, call state, streamed narrative). Keeps components dumb. |
| **Hand-rolled SVG charts** | The four signature chart forms (line+band, meter, bars, ring) are ~40 lines of SVG each, matching the artboards exactly. No chart lib, no bundle cost. |

Rationale in one line: **Vite for speed on phones, a 1:1 kit for design fidelity,
Zustand so state stays trivial. Tested with Vitest + Testing Library + MSW against `contract/examples`.**

## Project layout

```
web/src/
  main.tsx, App.tsx            # router; intro routes outside AppShell, tabs inside
  lib/
    types.ts                   # full API types (derived from contract + router sources)
    api.ts                     # fetch wrapper: BASE_URL, X-User-Id header, JSON, errors
    sse.ts                     # EventSource helper for the narrative stream
    format.ts                  # risk colours/labels (design-exact), dates, plain-English helpers
    webrtc.ts                  # in-browser call fallback (POST /realtime/webrtc-token)
  store/
    useSession.ts              # current user_id, name, phone, persona, onboarded (persisted)
    usePredictions.ts          # cards, timing, streamed narrative
    useUpload.ts               # upload id, stage, pct + polling
    useCall.ts                 # call state (idle/dialing/ringing/not_dialed)
  components/
    kit.tsx                    # Card, StatusTag, PillButton, SegmentedPicker, CitationLink…
    GradientPanel.tsx  BottomNav.tsx  AppShell.tsx (Screen/Header)  Sheet.tsx
    AskSheet.tsx  Backstage.tsx  CallOverlay.tsx  navIcons.tsx
  screens/
    Welcome.tsx  SignUp.tsx  Connect.tsx  Today.tsx  Timeline.tsx  Plan.tsx  Calls.tsx  Profile.tsx
  test/
    setup.ts  server.ts        # Vitest + MSW wired to contract/examples fixtures
```

## API client conventions

- **Base URL** from `VITE_API_BASE_URL` (the server or the cloudflared tunnel). CORS is already open
  (`Access-Control-Allow-Origin: *`), so cross-origin dev just works.
- **Auth is a demo header:** send `X-User-Id: <id>` on requests that need it (uploads). Everything
  else takes the id in the path. There is no real auth — do not build a login.
- Timing header `X-Process-Time-Ms` is on every response; the predictions response also carries a
  `timing` object — use it for the "ready in X.Xs" proof.
- All user-facing strings come from the API already plain-English. Render, don't rewrite.

## The five screens → real endpoints

Every endpoint below has a captured sample in `contract/examples/` — build against those, then flip
to live. `{id}` is the numeric user id from `POST /users` or `POST /demo/seed`.

### 1 · Connect  (`screens/Connect.tsx`)
The entry: choose how to bring in data.
- Buttons: **Upload from iPhone (Health export)**, **Connect Oura**, **Connect Whoop**, **Try a demo person**.
- `POST /demo/seed` → returns the persona list (`screen1_demo_seed.json`); render them as pickable cards
  (Sarah, David, Tom, Maya, Priya, James + "You (Presenter)"). Selecting one sets `useSession.user_id`.
- Upload: `POST /uploads/apple-export` (multipart file, header `X-User-Id`) → `{upload_id}`
  (`screen1_upload_accepted.json`). Then **poll** `GET /uploads/{upload_id}` every ~800ms
  (`screen1_upload_progress.json` → `screen1_upload_done.json`): show a friendly stage line
  ("Reading 14 months of your health data…") driven by `stage` + `pct`. On `status:"done"`, navigate to
  Today and **start the ready-timer**. On `status:"error"`, show the friendly `message`, offer retry.
- Oura/Whoop buttons can be "coming soon" for the demo (no live tokens) — keep them visible for the story.

### 2 · Today  (`screens/Today.tsx`)  — the money screen
- `GET /predictions/{id}` (`screen2_predictions_sarah_illness.json`, `..._david_cardio_mobility.json`,
  `..._presenter_locked.json`, `..._greg_lapse.json`). Render one **PredictionCard** per item:
  icon + `headline` + traffic-light (`risk_level`) + one **ActionButton** (`action`) + a
  "based on [`citation.short`]" link (`citation.url`) + a "Details" disclosure showing `technical_detail`
  and `evidence`.
  - `locked:true` → **LockedCard** with the `reason` and a "Connect a wearable" CTA (presenter demo).
  - green with empty evidence → calm "all clear / we're watching" styling.
- **ReadyTimer:** show "ready in X.Xs" after an upload — measure wall-time of the first
  `GET /predictions/{id}` (or read `timing.total_ms`). This is the ≤2s proof; make it visible.
- **NarrativeStream:** open `GET /predictions/{id}/narrative` as an **SSE EventSource**. Events:
  `event: field` → `{field, text}` deltas (append to headline/action/narrative/clinician_note as they
  stream); `event: complete` → final object. Render `narrative` typing in **below** the cards; put
  `clinician_note` behind a "Note for your doctor" disclosure. Sample: `screen2_narrative_sarah.json`.
- **Ask:** an input → `POST /predictions/{id}/ask {question}` → `{answer, grounded, refused, redirect}`
  (`screen2_ask_why_david.json`). If `refused`, show the answer + a soft "see your GP" chip.
- **Model card link** (judge ammo): `GET /about/model` (`screen2_about_model.json`) → a small "How this
  works" sheet showing AUCs + honest training sources.

### 3 · Timeline  (`screens/Timeline.tsx`)
- One chart per flagged area. `GET /metrics/{id}/series?metric=&days=` (`screen3_series_sarah_resp_rate.json`,
  `screen3_series_david_resting_hr.json`) returns `points` (≤400, downsampled), each with `value`,
  `baseline`, `baseline_low/high`, plus `flags` (amber/red markers).
- Draw: a single line + a shaded **baseline band** (low→high) + **flag dots** at `flags[].date`.
  Sarah's illness flag lives here — this is where "we saw it before she felt it" reads visually.
- Keep it minimal: line + band + dots, horizontal-scroll on mobile. Metric picker maps friendly names
  ("Breathing rate", "Resting heart rate") to canonical metric keys.

### 4 · Your Plan  (`screens/Plan.tsx`)
- `GET /plan/{id}` (`screen4_plan_david.json`): render `goals`, `weekly_actions` (checkable list),
  `review_date`, `focus_areas`. `PATCH /plan/{id}` to persist a checked action or preference.
- **"Call my guardian now"** button → `POST /calls/now {user_id}`. If the server returns
  `status:"not_dialed"` (no tunnel), show a friendly "calling isn't set up in this environment" note;
  when live it returns `status:"initiated"` and their phone rings.
- (Onboarding plan is created automatically after the interview call — no manual build button needed in
  the demo, but `POST /plan/{id}/build {transcript}` exists if you want a "rebuild" affordance.)

### 5 · Calls  (`screens/Calls.tsx`)  — the clinician story
- `GET /calls/{id}` (`screen5_calls_sarah.json`): a list of calls with plain `summary` and an
  expandable **"Note for your doctor"** rendering `clinician_summary` (SBAR: situation/background/
  assessment/recommendation). This screen sells the eMed clinical-connection angle.
- `GET /orders/{id}` (`screen5_orders_david.json`): show any mock-pharmacy orders with their
  confirmation numbers (placed via the concierge `place_order` tool on a call).
- Optional **in-app call button** (Twilio-free fallback): `POST /realtime/webrtc-token {user_id, kind}`
  returns an ephemeral OpenAI Realtime client secret → open a browser WebRTC session with it. Only
  build this if Twilio is flaky at the venue; the phone call is the primary experience.

## State model (Zustand)

- `useSession` — `{ userId, name, phone, persona, setUser() }`. Set on demo-pick or user create.
- `usePredictions` — `{ cards, timing, narrative:{headline,action,narrative,clinician_note}, streaming,
  fetch(id), openNarrative(id) }`. `openNarrative` manages the EventSource lifecycle.
- `useUpload` — `{ uploadId, stage, pct, counts, status, start(file,id), poll() }`.
- `useCall` — `{ status:'idle'|'dialing'|'ringing'|'in_call', callNow(id), webrtcToken(id) }`.

Keep components presentational; stores own all fetch + polling + SSE.

## Design direction — v3 "Litmus" (CHOSEN — designed in Paper, built 1:1)

The design lives in the Paper file **"Beacon — Mobile Screens"**; the code is a 1:1 export of those
artboards. Complete extracted spec (every hex/px/font value + component inventory):
**`design-assets/exports/STYLE-GUIDE.md`** — that file is the source of truth, this section is the summary.

- **Warm paper, not white.** Bg `#F5F2EF`, ink `#1D1D1F`, warm-grey ramp for muted text/borders/tracks
  (`#6B675F → #8A867E → #9A958B → #A8A399`; track `#EBE7E0`, card border `#E8E4DD`). Light mode only.
- **Three typefaces, strict roles.** **Instrument Sans** (titles/CTAs, 700 pages · 600 cards),
  **JetBrains Mono** (ALL data: tags, numbers, timestamps, axis labels, uppercase tracked eyebrows),
  **Inter** (body). Loaded from Google Fonts.
- **Grainy gradient panel — one per screen, placement varies.** Timeline: top hero · Today: mid-page
  "Beacon's take" (the streaming narrative) · Plan: bottom check-in-call CTA · Calls: bottom guardian-line.
  Assets in `web/src/assets/gradients/`.
- **Status colour is the only colour.** Tags = 6px dot + mono uppercase on a 10% tint: red `#DC2626`
  "NEEDS A LOOK", amber `#D97706` "KEEPING WATCH", green `#16A34A` "ALL CLEAR". Chrome never uses them.
- **One signature chart form per page.** Trend line+band lives ONLY on Timeline; Today = severity meter
  + sleep bars; Plan = progress bar/ring/mini-columns; Calls = comparison bars + dot strip. All hand-rolled
  SVG (no chart lib), scaled from real API data — never faked.
- **Floating pill nav** (white pill, 5 icon slots, ink active circle, no labels) + bottom paper fade +
  black pill CTAs (46px, radius 999).
- **OS chrome stays OS chrome.** The artboards' iOS status bar/home indicator are not rendered by the app;
  safe-area insets are respected instead.

## Screens beyond the original five

- **Intro flow** (`/welcome` → `/signup`): app-style onboarding — gradient hero carousel, then
  name + phone (no passwords; POST /users, session in localStorage). "Try a demo person" path skips it.
- **Profile** (`/profile`, via the avatar): identity, call preferences (quiet hours editor →
  PATCH /plan `call_prefs`), plain-English model scorecard (GET /about/model), sign out.
- **Overlays:** Ask-why bottom sheet (POST …/ask, grounded/refused states) · full-screen dark call
  state · **Backstage** presenter panel (long-press the page title: seed personas, advance Sarah, reset).

## Demo beats the UI must nail (from docs/07)

1. Upload the presenter's real export → cards in **under 2s** with the visible timer; one card shows its
   research link.
2. Switch to **Sarah** → Timeline shows the illness flag firing before symptoms. (`POST /demo/advance?user_id=6`
   walks her card amber→red live — wire a hidden "advance" affordance for the presenter.)
3. Plan screen → "Call my guardian now" → their phone rings (backend handles the call).
4. Calls screen → the SBAR "Note for your doctor" appears after the call.

## Covered vs. out of scope

**Covered (build these):** the 5 screens above, SSE narrative streaming, upload progress, the 2s
ready-timer, traffic-light + locked + watching card states, timeline with baseline band + flags, plan
with check-off + call button, calls with SBAR + orders, the model-card sheet, ask-why input, dark mode,
mobile stacking.

**Out of scope (don't build):** any login/auth (demo uses `X-User-Id`), real Oura/Whoop OAuth flows
(buttons are placeholders), a settings/admin area, notifications, offline/PWA install, native app,
pixel-perfect mobile. Real pharmacy fulfilment is mocked server-side; just show confirmation numbers.

## Getting started

```bash
cd web && npm install
npm run dev          # http://localhost:5173 against VITE_API_BASE_URL (default localhost:8000)
npm test             # Vitest + Testing Library + MSW (fixtures = contract/examples)
npm run typecheck && npm run build
```

The app lives in `web/`. Tests run against `contract/examples/*.json` (real captured responses) via
MSW; point `VITE_API_BASE_URL` (`.env.local`) at the live server / tunnel and everything lights up.
