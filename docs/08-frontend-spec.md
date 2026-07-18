# 08 · Frontend Spec (SPEC ONLY — backend agent must NOT build this)

Frontend is built separately on Windows using Paper MCP against the API in docs/02. This file exists so the backend returns exactly what these screens need.

## Platforms
Primary: laptop browser (the judged demo). Secondary: **iPhone Safari — the same responsive web app**, no native build. Mobile-first CSS is nearly free and pays off: the Apple Health export.zip lives ON the iPhone, so uploading straight from the phone browser ("share export → open Beacon → upload") is a great secondary demo beat, and the guardian's call rings the same device. Don't chase pixel-perfect mobile — cards stack vertically, buttons thumb-sized, charts scroll horizontally, done. Skip anything mobile-specific that costs real time.

## Design principles
Non-technical audience: plain English, big type, traffic-light colours (green/amber/red), one idea per screen, zero jargon on the surface (jargon lives behind a "details" disclosure using `technical_detail`). Feels like a calm health product, not a dashboard.

## Screens (5 total)
1. **Connect** — three buttons: "Upload from iPhone (Health export)", "Connect Oura", "Connect Whoop" + "Try a demo person" (personas from /demo/seed). Upload shows a friendly progress state ("Reading 14 months of your health data…").
2. **Today** — the prediction cards from GET /predictions: each = icon, headline sentence, traffic-light, ONE action button, "based on [research name]" link. A visible "ready in X.Xs" timer after upload (the 2s proof). Narrative streams in below cards.
3. **Timeline** — one chart per flagged area with the baseline band and the flag markers (Sarah's illness flag lives here). Keep charts minimal: line + shaded baseline + flag dot.
4. **Your Plan** — from GET /plan: goals, this-week actions (checkable), next review call date, "Call my guardian now" button (triggers POST /calls/now → their phone rings).
5. **Calls** — call log with plain summaries + expandable "Note for your doctor" (clinician_summary). This screen sells the eMed clinical-connection story.

## States the backend must support (already in API contract)
- iPhone-only user: wearable-dependent cards render as locked with "connect a wearable to unlock" (predictions API returns `locked: true` + reason).
- Empty/first-run, parse-in-progress (progress events), model-uncertain (card says "watching — not enough data yet", never fake confidence).
