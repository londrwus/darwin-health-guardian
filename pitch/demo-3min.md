# Darwin — 3-minute live demo script

## 0:00–0:30 — Opener (problem + differentiation)
"Every one of us carries a phone that quietly records our heart rate, sleep, breathing,
and walking — and nobody ever reads it. Millions of early warnings die in that data
every year. **Darwin reads it.** It's an AI health guardian that turns your existing
wearable data into research-cited predictions about where your health is heading — and
here's what makes it different: **Darwin has a phone number.** It calls you when
something drifts, you call it any time, and it acts — orders, doctor letters, plans —
all by voice. Not a chatbot in an app. A guardian on the phone. Let me show you, live."

## 0:30–0:50 — Upload → predictions
DO: fresh signup → Connect → upload export.zip (on desktop).
SAY: "A real Apple Health export — 300 days. Under five seconds to parse, predictions in
under 100 milliseconds. Two things need a look: resting heart rate up six beats in three
months, and night-time breathing up — an early illness signal. Every card cites the
research — this one's the Paris Prospective cohort, NEJM."

## 0:50–1:10 — Today + Timeline
DO: scroll Today; tap green Heart rhythm card (graph expands); open Timeline.
SAY: "Everything else is green — every card opens into the real data behind it. Timeline
shows the receipts: the exact day Darwin flagged my breathing, on the chart, against MY
baseline. Trained model plus published clinical rules — the AI explains, never invents."

## 1:10–2:20 — THE CALL (70s)
DO: tap "Call me now" → answer on speaker → press a key at the trial prompt.
SAY (while ringing): "Darwin doesn't wait for you to open an app. When something drifts,
it phones you. And I can phone it."
Conversation (short turns):
 1. "Why did you flag my heart?"            → answers with real numbers
 2. "Order me a home test kit."             → "sent to your Darwin app"
 3. "Actually, order my statins too."       → REFUSES (POM) + offers GP note
    SAY: "Safety is a feature — it never touches prescription meds; red-flag symptoms
    trigger a 999/111 script."
 4. "Yes — prepare that note for my doctor." → confirmed
 5. "Thanks, bye."

## 2:20–2:40 — The paper trail
DO: Messages → tap pay link → Pay → order flips PAID live. Calls → transcript + SBAR
note visible. Tap "Note for your doctor (PDF)".
SAY: "Everything from that 60-second call is already here: payment in one tap, full
transcript, clinician-grade SBAR summary, and a formatted GP letter — data, trends,
citations. The call becomes the medical record."

## 2:40–2:55 — Plan + cross-device
DO: open Plan (auto-drafted). Optionally lift iPhone: sign in with phone number.
SAY: "Darwin drafts a weekly plan from my data, rescored nightly — drifting off it is
what triggers the call. And it's just the web — on my iPhone I sign in with my number
and everything's there."

## 2:55–3:00 — Close
"Your data already knows. Darwin makes sure YOU do — and a clinician is always in the
loop. This is Darwin."

## Judge Q&A cheat-sheet
- Predictions: 16 areas, LightGBM (Modal-trained) + published clinical rules; rules
  raise risk, model-only warnings need corroboration from the area's own signals; every
  card cited; ~60ms latency (budget 2s); /about/model = honest AUCs + training sources.
- Voice: Twilio <-> OpenAI Realtime, barge-in (transcript keeps only what you heard),
  9 tools (snapshot, evidence, orders, GP letter, calendar, escalate...).
- Safety: never diagnoses, never prescription meds (UK POM law), 999/111 script, plus a
  deterministic transcript scanner that escalates even if the model misses it.
- Actions: in-app messages (SMS-ready when Twilio geo unblocks), one-tap checkout
  (Stripe-ready via env key), GP letter PDF, .ics invites.
- Data: Apple Health / Oura / Whoop imports; demographics read from the export; 90-day
  personal baselines, not population averages.

## Pre-demo checklist (15 min before)
export.zip on desktop · phone charged, loud, on 4G · tunnel + backend up (curl /healthz)
· one rehearsal signup · narrative cache warm (open Today once) · backup: Sarah persona
via Backstage if wifi dies (all pre-computed).
