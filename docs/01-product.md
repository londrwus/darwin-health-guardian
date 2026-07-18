# 01 · Product

## What Beacon is (pitch to a non-technical judge)
"Your phone and watch already record your health every day — nobody reads it. Beacon reads it. Upload your data, and in two seconds it tells you where your health is heading, backed by published research. Then it becomes your personal health guardian: it interviews you by phone to build your plan, quietly watches your data, and **calls you** — a real phone call — when something drifts. And you can call it anytime, like a healthcare person who actually knows you."

## Target user
Anyone with an iPhone or a wearable (Apple Watch, Whoop, Oura, Garmin, Samsung). Explicitly NON-technical. UK-first framing (NHS 111/999 in safety scripts, UK device market).

## Official challenge alignment (aienginehack.com/emed)
The brief: **at-home chronic condition management (obesity, T2D, cardiovascular) powered by AI**; they want novel surfaces, effortless adherence, human-feeling monitoring — not incremental apps. Map every feature to their five prompts:

| Official prompt | Beacon feature |
|---|---|
| At-home biomarker monitoring; missed critical signals | Prediction engine: drift/skew detection on RHR, HRV, resp rate, gait, sleep, temperature (docs/04, 05) |
| AI with genuine, ongoing support for long-term health | The guardian loop: plan → watch → 60-sec verification call → updated plan |
| Complex needs: heart & women's health | Heart: RHR/HRV/AFib-history trends. Women's: wrist-temperature cycle/perimenopause signals (Oura persona) |
| Connect patients with clinical teams without real-time appointments | Every call auto-produces a clinician-ready summary (SBAR-style); escalation ladder |
| Complex health data → simple actionable advice | Every prediction = one plain sentence + one action + "based on [research]" |

## Judging criteria → what we optimise
- **User impact**: works for anyone with a phone (no wearable needed — gait/activity predictions from iPhone-only data).
- **Innovation**: sensor-grounded *outbound* AI phone calls + personal-baseline predictions — Hippocratic AI et al. do protocol calls for hospitals, data-blind; nobody does consumer calls grounded in YOUR wearable stream.
- **Feasibility**: real Twilio number, real trained model, real research citations, real Apple Health export.
- **Demo quality**: a judge's phone rings on stage. See docs/07.

## The core loop (this IS the product)
1. **Connect**: upload Apple Health export.zip (or link Whoop/Oura token, or pick a demo persona).
2. **Predict** (≤2s): trained model + research rules → "health weather" per risk area, each with citation + one action.
3. **Interview**: agent phones the user, ~3 min onboarding interview (goals, concerns, meds, lifestyle) → DeepSeek builds a longevity/improvement plan.
4. **Guard**: nightly job re-scores data; on drift/skew vs personal baseline OR no improvement vs plan → schedules a **60-second verification call** ("your resting heart rate has been up 4 days — anything going on?"). Answers become labels + plan updates.
5. **Always-on line**: user can call the number anytime — ask about medications (info only), order a refill / test kit (mock pharmacy tool), reschedule, ask "why did you flag me?".

## Explicit non-goals (48h)
No real pharmacy fulfilment (mock tool with order record). No diagnosis. No Garmin/Health Connect integration (roadmap slide only). No auth beyond a simple user token. No frontend from the backend agent.
