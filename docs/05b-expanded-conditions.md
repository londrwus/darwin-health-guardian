# 05b · Expanded Conditions — top Western health risks as wearable-derivable cards

Companion to `docs/05-research-rules.md`. Extends the engine from 8 areas (R1–R8) to
**16** by adding research-grounded rules R10–R17 for the conditions people in the US and
Europe actually face. Every rule fires against the user's **personal baseline** (28d/90d)
and surfaces a verified citation, exactly like R1–R8. Source: the 15-condition research
sweep (each threshold verified against a named paper; see `app/predict/citations.py`).

**Honesty first.** A consumer wearable/phone measures heart rate, HRV, breathing rate,
blood oxygen, VO₂max, temperature, sleep, activity/gait, weight (scale) and irregular-rhythm
notifications — it does **not** measure glucose, blood pressure or cholesterol. So each card
is labelled `direct` (the device sees the thing), `proxy` (it sees a well-evidenced early
footprint) or, where a condition isn't wearable-detectable at all, it is **folded** into a
card that is. No card claims a diagnosis; every fired card says "not a diagnosis" and routes
to the right next step (GP, cuff, blood test, sleep test, 999/111).

## New areas (R10–R17)

| # | Area (`key`) | Detect | Gate metric | Trigger (vs personal baseline) | Grounding |
|---|---|---|---|---|---|
| R10 | Blood sugar & metabolic health (`metabolic`) | proxy | resting_hr | RHR 28d ≥ +7 bpm/90d **and** ≥1 escalator (HRV −15% / VO₂max −1.5 / weight +2%); red adds weight + a sleep<6h or steps<5k intensifier | Lee, *Diabetes Care* 2020; Aune 2015 |
| R11 | Blood pressure risk (`hypertension`) | proxy | resting_hr | RHR ≥ +7 bpm/90d sustained **and** HRV(RMSSD) −15% vs 28d; red adds weight +3% | Shen, *Medicine* 2020; Schroeder, *Hypertension* 2003 |
| R12 | Heart rhythm (`afib`) | direct | resting_hr | device AFib-burden ≥0.3% (red); proxy amber = RHR +8/90d with erratic (≥2 SD) overnight HRV | Perez, *NEJM* 2019 (Apple Heart Study) |
| R13 | Breathing in your sleep (`sleep_apnea`) | proxy | spo2 | fragmented sleep (eff <85%) **and** (overnight SpO₂ <94% **or** SpO₂ variability ≥1.5); red = both | Hayano, *PLoS ONE* 2020 |
| R14 | Breathing & chest health (`respiratory`) | proxy | resp_rate | breathing rate 7v28 ≥ +1/min **and** low oxygen **and** activity down ≥15%; red when overnight SpO₂ <92% | Tilquin, *PLOS Digital Health* 2026 |
| R15 | Fitness & stamina (`fitness`) | direct | vo2max | VO₂max −10% sustained **or** steps <5k from a ≥7k baseline; red = both. Doubles as the smoking footprint | Mandsager, *JAMA Netw Open* 2018; Paluch, *Lancet PH* 2022 |
| R16 | Weight trend (`weight`) | direct | weight | weight +5% over 90d **and** (RHR +5 or steps −25%); red when sleep also fragments → apnea screen | Peppard, *JAMA* 2000 |
| R17 | Mood & energy (`mood`) | proxy | sleep_duration | ≥3 of {activity −30%, sleep quality ↓, bedtime irregular, HRV ↓, RHR ↑}; red at ≥4. Carries the self-harm safety script | Tazawa, *J Affect Disord* 2019 |

Amber/red cutoffs and the exact evidence strings live in `app/predict/rules.py`
(`_r10…_r17`); citations in `app/predict/citations.py` (R10–R17).

## Conditions folded in, not given their own card (honest scoping)

- **High cholesterol / dyslipidaemia** — no lipid channel exists on any wearable. Its
  footprint (RHR↑, HRV↓, VO₂max↓, weight↑) *is* the metabolic-syndrome cluster, so it is
  covered by **`metabolic`** rather than a card that would over-claim.
- **Coronary/cardiovascular disease & stroke** — not directly measurable; the wearable-visible
  drivers are resting-HR trajectory (existing **`cardio`**), **`fitness`** (VO₂max), **`afib`**,
  **`hypertension`** and **`sleep_apnea`**. Stroke framing is surfaced inside those cards.
- **Anxiety / chronic stress** — mechanistically the existing **`recovery`** (R4) signal
  (sustained HRV suppression + RHR + sleep loss); not duplicated.
- **Smoking / tobacco** — a wearable sees the footprint (VO₂max↓, RHR↑, HRV↓), not the
  cigarette; folded into **`fitness`** with a quit-support nudge.
- **Alcohol overuse** — well-evidenced (elevated sleeping HR + suppressed overnight HRV on
  drinking nights) but needs an episodic "disruption-night count" feature the daily-aggregate
  pipeline doesn't yet derive. Deferred to the roadmap rather than shipped half-built.

## Demo personas (synthetic, grounded magnitudes)

Added to `synthetic/personas.py`; each trips its primary card through the **same** ingest
pipeline as real data. Verified end-to-end (`tests/test_expanded_personas.py`).

| Persona | Device | Story | Primary card (+ coherent comorbidities) |
|---|---|---|---|
| Marcus 47 M | Apple Watch + scale | metabolic drift | **metabolic** (+ hypertension, cardio — the MetS cluster) |
| Daniel 47 M | Apple Watch + scale | hypertension drift | **hypertension** (+ cardio, metabolic) |
| Margaret 64 F | Apple Watch | AFib | **afib** (device irregular-rhythm burden) |
| Raymond 64 M | Oura + iPhone | COPD flare | **respiratory** (5-day prodrome, SpO₂ 94→90) |
| Nigel 52 M | Oura | sleep apnea | **sleep_apnea** (nocturnal desaturation + fragmentation) |
| Gary 44 M | Apple Watch + scale | weight gain | **weight** (+ cardio; red = apnea screen) |
| Alan 52 M | Apple Watch | fitness decline | **fitness** (VO₂max −19%, steps <5k; smoking-footprint demo) |
| Hannah 34 F | Oura | low mood | **mood** (activity/sleep/HRV drift) |

## Model coverage

R10–R17 are **rules-only** (research-grounded, cited, sub-millisecond). The trained
LightGBM targets still cover the original 6 areas; the new metrics (weight, vo2max,
afib_burden, nocturnal SpO₂) are rolled into `daily_features` but not yet in the model
feature vector — adding model targets for the new areas (which would require retraining all
targets on the widened feature set) is roadmap, not shipped. This is the honest hackathon
split: breadth via cited rules now, model depth later.
