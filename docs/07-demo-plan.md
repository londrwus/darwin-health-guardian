# 07 · Demo Plan (build backwards from this)

## The 90-second moment (judging: demo quality)
1. (0–15s) "Everyone's phone already records this. Nobody reads it." → upload the presenter's REAL Apple Health export.zip live.
2. (15–30s) Prediction cards appear **within 2 seconds** of parse completion — point at the timer. One card cites its research paper on screen.
3. (30–45s) Switch to persona "Sarah": show the illness flag firing 2 days before her symptom day on the timeline. "We saw it before she felt it."
4. (45–75s) **The phone rings on stage.** Speaker (or a judge) answers on speakerphone: the 60-second verification call — agent states the drift, asks one question, adjusts the plan, hangs up. Show the auto-generated clinician summary appear.
5. (75–90s) Call the number BACK live: ask "why did you flag me?" and "order my test kit" → confirmation number appears. Close: "A health guardian that reads your data, calls you when it matters, and answers when you call — built on published research, with a clinician always in the loop."

### Step 5 extended — call actions beat (~25s, zero UI driving; G6.8–G6.10)
On the inbound concierge call: "order my test kit" → **the phone buzzes mid-call** (SMS with a Stripe payment link) → tap → pay with test card 4242 4242 4242 4242 → webhook flips the order to paid → the agent says "payment came through — it ships tomorrow" → "and text me a note for my doctor" → GP-letter PDF link arrives by SMS → open the letter (UK format, cited). Order chip flips pending→paid live on the Calls screen. After every call a recap text lands automatically. If asked for a prescription medicine ("order my statins") the agent refuses, offers the GP letter, points to pharmacist/GP — safety as a feature.
Prereqs: Twilio Console → Messaging → Geographic Permissions → enable United Kingdom (trial account, one-time); STRIPE_SECRET_KEY (test mode) in .env; tunnel up + Stripe webhook pointed at PUBLIC_BASE_URL/stripe/webhook. `scripts/actions_check.py` exit 0 = beat is demo-ready.

## Optional iPhone beat (only if the responsive build came free)
After step 5, hold up the iPhone: same app in Safari — export uploaded from the phone itself, and it's the same phone the guardian just called. One sentence: "the whole thing lives where your data lives." Skip without hesitation if mobile layout is rough — the laptop demo carries the pitch alone.

## Precompute / rehearse list
- Presenter's own export parsed once beforehand (live upload re-parses but cache warm).
- Personas seeded (`POST /demo/seed`); Sarah's timeline screenshot as backup.
- Twilio number verified working on venue wifi + 4G hotspot fallback; cloudflared tunnel scripted (`make tunnel`).
- Canned narrative cache if DeepSeek is slow on stage (Redis cache keyed by prediction hash — legitimate caching, same content).
- Fallback chain: Twilio fails → in-app WebRTC call; Realtime fails → Whisper→DeepSeek→TTS pipeline pre-built as `agent/pipeline_fallback.py` (2–3s latency, still demos); network dies → recorded call video (record during rehearsal).

## Judge Q&A prep (have answers in the app, not slides)
- "Is the model real?" → show `models/metrics.json` AUCs + training sources (public datasets + labelled synthetic augmentation, stated honestly).
- "Hallucinations?" → predictions only from model+rules; LLM explains, never invents (show the merge contract).
- "Safety?" → trigger R9 live on request: say "chest pain" to the agent → it does the 999 script.
- "Business fit?" → maps to eMed's five prompts (docs/01 table); clinician_summary = their async-clinical-team ask; R8 = their adherence economics.
