# Darwin — 5-Slide Pitch

> A health guardian that reads your data, calls you when it matters, and answers when you call — built on published research, with a clinician always in the loop.

---

## Slide 1 — The problem
**Your phone and watch already record your health every day. Nobody reads it.**
- Millions wear an Apple Watch / Oura / Whoop or just carry an iPhone — a continuous stream of resting heart rate, HRV, breathing, gait, sleep, temperature.
- That data sits unread until an annual check-up. Critical drift (a creeping resting heart rate, a pre-illness breathing rise, a slowing gait) is missed.
- eMed's challenge: at-home chronic-condition management (obesity, T2D, cardiovascular) with genuine, ongoing, human-feeling support — not another dashboard.

## Slide 2 — Live demo (the 90 seconds that matter)
1. Upload a real Apple Health `export.zip` → **prediction cards appear in under 2 seconds** (point at the timer). One card cites its research paper on screen.
2. Switch to "Sarah" → her **illness flag fired 2 days before her symptoms** — walk the timeline amber→red. *"We saw it before she felt it."*
3. **The phone rings on stage.** A judge answers: the 60-second verification call states the drift, asks one question, adjusts the plan, hangs up — and an SBAR clinician summary appears.
4. Call the number **back**: "why did you flag me?" → real numbers from the data; "order my test kit" → confirmation number.

## Slide 3 — Why it's credible (research-grounded, not vibes)
- **8 deterministic rules** vs each person's own 28-day baseline, each carrying a verified citation — from a **150-paper evidence base** (`docs/research/bibliography.md`): Miller PLOS ONE 2020 (breathing predicts illness), Studenski JAMA 2011 (gait speed ↔ survival), Windred Sleep 2024 (sleep regularity ↔ mortality), Jouven/Framingham (RHR trajectory), and more.
- **A real trained model** (LightGBM ×6 targets, `GET /about/model`): cross-validated AUC 0.75–0.996. We're honest that labels are synthetic-augmented — judges respect a stated model.
- **Predictions come only from rules + model. The LLM explains, never invents** (merge contract: rules/model can raise a risk, never lower). Ask it "do I have diabetes?" and it declines and redirects to a GP.

## Slide 4 — eMed fit (maps to all five prompts)
| eMed prompt | Darwin feature |
|---|---|
| At-home biomarker monitoring; missed critical signals | Drift/skew detection on RHR, HRV, breathing, gait, sleep, temperature |
| Genuine, ongoing long-term support | The guardian loop: plan → watch → 60-sec call → updated plan |
| Complex needs: heart & women's health | RHR/HRV trends; wrist-temperature cycle/perimenopause signals |
| Connect patients with clinical teams, no real-time appointment | Every call auto-produces an SBAR clinician summary + escalation ladder |
| Complex data → simple advice | Every prediction = one plain sentence + one action + "based on [research]" |
- **Adherence is medically material:** Aon/eMed — adherent GLP-1 use ↔ 44% fewer major-CV-event hospitalisations. Our R8 engagement rule + outbound calls target exactly that drop-off.

## Slide 5 — What's real today & the roadmap
**Real now:** live Twilio number, OpenAI Realtime voice with barge-in, trained model, 150 verified citations, real Apple/Oura/Whoop ingest, ≤2s predictions (15–30ms warm), SBAR summaries, self-labelling loop (call answers → training data).
**Roadmap:** Garmin/Health Connect ingest · richer model as real labels accumulate (retrain shows AUC delta live) · clinician portal for the SBAR feed · in-app WebRTC calling.
**Safety is a feature:** never diagnoses, never doses; red-flag → 999/111 script + escalate; every claim cites its source.

---

### Judge Q&A ammo (answers live in the app)
- *"Is the model real?"* → `GET /about/model` (AUCs + honest sources).
- *"Hallucinations?"* → merge contract; LLM explains, never invents. Live: ask "do I have diabetes?" → it declines.
- *"Safety?"* → say "chest pain" to the agent → 999 script + escalate.
- *"Business fit?"* → the table on Slide 4; SBAR = the async-clinical-team ask; R8 = adherence economics.

_The full 90-second run-of-show is in `docs/07-demo-plan.md`._
