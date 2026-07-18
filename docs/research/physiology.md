# Physiology reference values for synthetic personas

Purpose: parameterize the 6 synthetic wearable personas in `docs/03-data-layer.md` and the rule triggers in `docs/05-research-rules.md`. Every number below is a published value with an inline source, expressed as generator parameters: **baseline mean**, **intra-person day-to-day SD**, **circadian/weekday pattern**, and **event delta/duration**. All values in canonical units (HRV ms, temp °C deviation, speed m/s, RHR bpm).

Personas: Maya 34 F (Oura, cycle), David 58 M (Apple Watch, cardio+frailty drift), Tom 29 M (Whoop, overtraining), Sarah 45 F (Apple Watch, acute illness), Priya 51 F (Oura, perimenopause), James 67 M (iPhone-only, fall risk).

> Read the "WARNINGS / doc conflicts" section at the bottom before coding — two doc assumptions need adjusting.

---

## 1. Resting heart rate (RHR)

Primary source: Quer et al., *PLOS ONE* 2020, 92,457 Fitbit wearers, ~33M daily RHR values — the definitive wearable RHR-variability reference. https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0227709 (PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC7001906/)

**Population mean:** 65.5 ± 7.7 bpm overall (this 7.7 is the *between-person* SD, not day-to-day).
- Women mean higher than men; women 95% range ≈ 53–82 bpm, men 95% range ≈ 50–80 bpm.
- RHR rises with age until ~50, then trends slightly down.
- US HHS averages (awake clinical): women 20s 74–81 bpm, women 60s 70–77 bpm (from Ultrahuman/HHS summary https://www.ultrahuman.com/blog/whats-a-good-resting-heart-rate-by-age/).
- Note: wearable *nighttime* RHR runs a few bpm below clinical awake pulse. Miller/WHOOP athlete cohort baseline nighttime RHR was 55.89 ± 7.37 bpm (fit young population).

**Intra-person day-to-day variability (KEY generator param):**
- Average within-person relative SD ≈ **3.0 bpm** (women 3.10, men 2.90). https://pmc.ncbi.nlm.nih.gov/articles/PMC7001906/
- Median week-to-week fluctuation only ~3 bpm; ~80% of people have max weekly fluctuation <10 bpm.
- → Use daily gaussian noise SD ≈ **2.5–3.0 bpm** around each person's baseline.

**Seasonal / circadian:** ~2 bpm annual swing — peak first week of January, trough end of July (add a low-amplitude ±1 bpm annual sinusoid). RHR is lowest during deep sleep; report as a single overnight value per day.

**Persona baselines (suggested means):**
- Maya 34 F: 62 bpm (rises ~2–3 bpm in luteal phase — see §4 cycle coupling).
- David 58 M: start 58 bpm, **+6 bpm creep over 6 months → 64 bpm** (matches doc storyline & R2). Ramp linearly ~+1 bpm/month; keep daily SD 2.5.
- Tom 29 M: 50 bpm (fit); during overtraining block RHR drifts **+5–8 bpm** and stays elevated.
- Sarah 45 F: baseline 60 bpm; illness event **+8 bpm** (doc R1 storyline) — see §3 timing.
- Priya 51 F: 64 bpm; elevated + more variable on night-sweat nights (+4–6 bpm spikes).
- James 67 M: 68 bpm (iPhone-only has NO RHR — do not emit; kept here only for internal consistency).

**Illness RHR elevation magnitude & timing:** Stanford Mishra et al., *Nat. Biomed. Eng.* 2020 (n=32 COVID+ from ~5300 cohort). https://pubmed.ncbi.nlm.nih.gov/33208926/
- 81% showed RHR/steps/sleep alterations; 22 of 25 detected *before or at* symptom onset; some up to **9.5 days early**; commentary cites typical aberrant signal **4–7 days before** symptoms.
- Signal is "extreme elevation vs personal baseline" (no fixed bpm published). For Sarah, use **+8 bpm starting 2 days before symptom day**, matching R1 and the demo tagline ("flagged before she felt it").

---

## 2. HRV (SDNN and RMSSD)

Canonical: Apple Watch reports **SDNN**; Whoop & Oura report **RMSSD**. Do NOT compare the two numbers directly — SDNN > RMSSD for the same person.

**By age (Umetani et al., *JACC* 1998, 24h Holter, n=260, 10–99y).** https://pubmed.ncbi.nlm.nih.gov/9502641/
- SDNN declines ~linearly to 60% of 20s-baseline by the 10th decade; SDNN index to 46%.
- RMSSD & pNN50 drop fastest, reaching ~47% and ~24% of baseline by the 6th decade (50s), then plateau.
- Gender: HRV lower in females <30; differences vanish after ~30 (RMSSD) / after 50 (all).

**Pooled short-term reference (Nunan et al., PACE 2010, n=21,438 healthy adults):** SDNN ≈ 50 ms, RMSSD ≈ 42 ms. (via Kubios https://www.kubios.com/blog/heart-rate-variability-normal-range/)

**Overnight wearable norms by decade (RMSSD, ms):**
- 20s: ~60 ms (range 40–90) · 30s: 50–70 ms · 40s: ~40 ms · 50s: 25–40 ms · 60s: ~30 ms · 70s: ~24 ms.
Source syntheses: https://onetwenty.com/blog/hrv-by-age , https://www.corahealth.app/blog/hrv-chart-by-age

**SDNN by decade (Apple Watch style):** 20s ~55–65 ms; 50s ~25–40 ms; 70s ~15–25 ms.

**Intra-person day-to-day variability:** HRV is far noisier than RHR — coefficient of variation ~10–27% night to night (Miller 2020 reports HR CV 27.2% vs resp-rate CV 3.28%). Use daily gaussian noise **CV ≈ 8–12%** of the person's mean (e.g. RMSSD 55 ms → daily SD ≈ 5–7 ms). This wide noise is why rules use z-scores / 7-day rolling means, not single days.

**Persona HRV baselines:**
- Maya 34 F (Oura RMSSD): 55 ms; dips slightly in luteal phase (parasympathetic ↓, small). 
- Tom 29 M (Whoop RMSSD): baseline 75 ms → **suppressed to ~55 ms** during overtraining block (see below).
- Sarah 45 F (Apple SDNN): 45 ms; during illness onset **z ≤ −1.5** (drop ~1.5 daily-SD, ~7–10 ms) — this is the OR-branch of R1.
- Priya 51 F (Oura RMSSD): 32 ms, extra low-HRV nights coinciding with fragmented sleep.
- David 58 M (Apple SDNN): 35 ms, mild downward drift with the cardio storyline.

**Overtraining HRV magnitude (Tom):** Le Meur et al. 2013 / Plews work. https://www.frontiersin.org/journals/physiology/articles/10.3389/fphys.2020.614765/full
- IMPORTANT nuance (see WARNINGS): in *functional* overreaching in elite endurance athletes, log-RMSSD often *rises* (parasympathetic hyperactivity) with a **collapsing coefficient of variation**. Clear RMSSD *suppression* is the marker of *non-functional* overreaching / overtraining / accumulated fatigue and pre-competition overload.
- For a demo "burnout" persona, model **non-functional overreaching**: 7-day rolling RMSSD trending down ~**20–30%** below baseline (75→~55 ms) sustained ≥5 days, plus the collapsing day-to-day CV. This satisfies R4 (HRV z ≤ −1.5 for 5+ days).
- Performance decrement that defines F-OR in the literature: −2% to −9% max test performance.

---

## 3. Respiratory rate (during sleep)

Primary: Miller et al., *PLOS ONE* 2020 (WHOOP, n=271). https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0243693 (PMC https://pmc.ncbi.nlm.nih.gov/articles/PMC7728254/)

**Baseline sleeping resp rate:** **15.53 ± 1.42 breaths/min** (rpm).
- Extremely stable metric night-to-night: coefficient of variation only **3.28%** (vs 27% for HR). → daily gaussian noise SD ≈ **0.4–0.5 rpm** around personal baseline. This low variance is exactly why a +1.5 rpm shift is detectable (R1).

**Adult normal range generally:** 12–20 rpm awake; sleeping typically 13–17 rpm.

**Illness elevation:** study built a model on *relative* nightly change; identified 20% of COVID+ two days before symptom onset, 80% by day 3 of symptoms. Absolute rpm delta not published, but the anecdotal case (Watney) went "low 14s → low 18s" (~+4 rpm). WHOOP guidance: illness commonly raises sleeping resp rate ~2+ rpm.
- **Sarah generator:** resp_rate **+2 rpm** for 2 nights BEFORE symptom day (matches doc R1 ≥ +1.5/min for 2+ nights and the "killer demo"), then stays elevated ~3–4 nights.
- Priya: no sustained resp elevation; keep at baseline 15 rpm with normal noise (helps model discriminate perimenopause from illness).

---

## 4. Wrist/finger skin temperature — menstrual cycle & perimenopause

Reported as **deviation from personal baseline in °C** (Oura convention; canonical `temp_deviation`). Oura long-term "normal" absolute band 35.5–37.4 °C, but we emit deviation only.

**Biphasic cycle amplitude (Maya):**
- BBT classic: luteal phase **+0.2–0.4 °C** above follicular. https://www.jmir.org/2021/6/e20710
- Continuous *wrist* skin temp shows a *larger* shift: Zhu et al. (Ava) luteal rise ~**+0.50 °C** vs BBT +0.20 °C; a **~0.33 °C drop** at menses (36.13→35.80 °C).
- Oura finger temp: significantly higher in luteal vs follicular; also captures a distal-temp **dip around ovulation**. https://pmc.ncbi.nlm.nih.gov/articles/PMC6883568/ , https://pmc.ncbi.nlm.nih.gov/articles/PMC9005074/
- **The doc's "~0.3 °C biphasic amplitude" is CONFIRMED as a reasonable/conservative figure** (BBT 0.2–0.4 °C; wrist can be ~0.5 °C). See WARNINGS for the "smooth vs step" caveat.

**Maya generator (28-day cycle, temp_deviation °C, relative to follicular baseline ≈ 0):**
- Follicular (days ~1–13): deviation ~0.0 °C (noise SD 0.08 °C).
- Ovulation (~day 14): brief dip **−0.1 to −0.2 °C**.
- Luteal (days ~15–28): plateau **+0.30 °C** (use +0.30 to +0.35; noise SD 0.10).
- Menses onset: sharp drop back toward baseline (~−0.30 °C over 1–2 days).
- Model as a smooth cosinor oscillation rather than a hard square wave (real-world data fits cosinor better than step; https://pmc.ncbi.nlm.nih.gov/articles/PMC11294004/). Coupled signals in luteal phase: RHR +2–3 bpm, HRV slightly ↓.

**Perimenopause instability (Priya, 51):**
- Mechanism: falling/fluctuating estrogen destabilizes hypothalamic thermoregulation → narrowed thermoneutral zone, nocturnal temp instability, night sweats. https://www.versalie.com/blogs/learn/navigating-hot-cold-perimenopause-menopause
- Generator: replace the clean biphasic curve with **irregular cycle lengths** (vary 24–40 days, sometimes skipped) and **larger erratic temp swings** — night-to-night deviation SD **0.20–0.30 °C** (vs Maya's 0.08–0.10), plus occasional **night-sweat spikes +0.5 °C** on individual nights that don't follow a cycle. This satisfies R6 "sustained instability ≥3 cycles, age 45+ → perimenopause framing."
- Oura temp-deviation flag threshold for reference: **±0.5 °C** = "pay attention" (illness/luteal/stress). https://support.ouraring.com/hc/en-us/articles/360025587493

---

## 5. Sleep — duration, efficiency, onset variability

**Duration:** healthy adult 7–9 h. Persona means: Maya 7.3 h, David 6.8 h, Tom 7.0 h (drops to ~6.0 h in overtraining block = R4's ≥1 h deficit), Sarah 7.2 h, Priya 6.3 h (fragmented), James 6.8 h. Daily SD ~0.7–0.9 h.

**Efficiency (time asleep / time in bed):** normal ≥85%, young adults 90–95%, declines ~1 percentage point/decade → 60s–70s mid-80s, ~80% by age 80. https://en.wikipedia.org/wiki/Sleep_efficiency
- Persona means: Maya/Tom/Sarah ~90%; David 87%; James 84%; Priya **78–82% with high variance** (fragmentation). Daily SD ~3–4%.

**Sleep-onset variability / regularity (R5):** Windred et al., *Sleep* 2024, Sleep Regularity Index (SRI), UK Biobank n=60,977, 7-day actigraphy. https://academic.oup.com/sleep/article/47/1/zsad285/7344663
- SRI 0–100; cohort **median 81.0 [IQR 73.8–86.3]**. Top-4 quintiles (SRI 71.6–98.5) had 20–48% lower all-cause mortality vs bottom quintile (SRI <71.6). Regularity beat duration as a predictor.
- Doc R5 uses **sleep-onset time SD (7d) ≥ 90 min** as the trigger (a simpler proxy — the commentary explicitly offers intra-individual SD of onset as an easier alternative to SRI).
- Generator: give most personas **onset SD ~30–45 min** (regular). Priya perimenopause and a fragmented state push onset SD toward **≥90 min** to fire R5. Tom's overtraining block can also raise onset variability. Model weekday/weekend: onset ~30–60 min later on Fri/Sat nights for younger personas (Maya, Tom).

---

## 6. Steps & walking speed (activity + frailty)

**Daily steps by age/sex** (accelerometer/wearable norms):
- Working-age adults ~7,000–8,000/day (Finland cohort mean 7,308; US pedometer ~5,100–5,500). Men ~10–12% > women. https://pmc.ncbi.nlm.nih.gov/articles/PMC3169444/
- Older adults ~5,400 (Japan mean 5,412 ± 2,878) to ~8,900; strong age decline and **rising coefficient of variation with age**. NHANES: men 65–69 highest.
- **Persona daily-steps means:** Maya 9,000, David 8,500 (dips with cardio drift), Tom 12,000 (athlete, training load), Sarah 8,000 (drops sharply on symptom days → ~3,000), Priya 7,500, James **4,500 declining** (frailty). Weekday > weekend for office workers; athletes higher on training days. Daily SD ≈ 35–45% of mean (steps are right-skewed — consider lognormal).

**Comfortable walking speed by age/sex** — Bohannon meta-analysis (n=23,111). https://pubmed.ncbi.nlm.nih.gov/21820535/
- Men hold ~**1.43 m/s** across 30s–50s; women peak ~**1.39 m/s** (40s), ~1.31 m/s 50s. Decline begins ~age 60: ~**10% per decade** 60–79, steeper (~25%) after 80.
- Clinical thresholds: **≥1.2 m/s** exceptional; **0.8 m/s** = median life expectancy / sarcopenia cutoff; **<0.6 m/s** high mortality risk. Studenski *JAMA* 2011: each +0.1 m/s = 12% lower mortality; cohort mean 0.92 ± 0.27 m/s (age 65+). https://pmc.ncbi.nlm.nih.gov/articles/PMC3080184/

**Age-related decline rate** — Baltimore Longitudinal Study of Aging: −0.31 cm/s per year <71; **−1.75 cm/s/yr (≈ −0.0175 m/s/yr) after 71**. https://www.sciencedirect.com/science/article/abs/pii/S0167494315000084

**Persona walking-speed generators:**
- David 58 M: baseline 1.42 m/s → **−12% over 6 months → ~1.25 m/s** (doc storyline + R3's −10% trigger). Ramp linearly; daily SD ~0.05 m/s.
- James 67 M: baseline ~1.05 m/s → **declining ~0.02–0.03 m/s/month** toward/below 0.8 m/s frailty threshold; couple with steadiness decline & double-support rise (R3/R7). iPhone estimates walking_speed, step_length, double_support, asymmetry, steadiness (validated by Apple https://www.apple.com/healthcare/docs/site/Measuring_Walking_Quality_Through_iPhone_Mobility_Metrics.pdf).
- Others: keep stable near age norm (Maya ~1.40, Tom ~1.45, Sarah ~1.38, Priya ~1.32).

---

## 7. Walking asymmetry & double-support % (Apple mobility metrics)

Source: Apple "Measuring Walking Quality Through iPhone Mobility Metrics" + gait-metric summaries. https://www.superage.app/en/blog/apple-watch-gait-metrics-walking-asymmetry-steadiness/

**Walking asymmetry (% of steps with L/R contact-time difference):**
- Healthy adults **2–4%**; under 50: 3–13%; over 60: 7–18%; **>25% warrants assessment**. Sudden rise >8–10% = new injury/pathology.
- Daily fluctuation 3–5% is normal noise.
- **James generator:** baseline ~6% → drifts up to ~10–12%, plus a **≥50% relative increase** episode to fire R3's asymmetry branch. Daily SD ~2%.

**Double-support time (% of gait cycle both feet down):**
- Healthy **20–40%**; higher = balance/coordination concern. Trend flag: **+2–3 percentage points over 6 months** without injury = declining balance.
- R7 trigger: double_support **≥ +20% relative** AND steadiness ↓.
- **James generator:** baseline ~26% → rising to ~32% over the storyline (≈ +23% relative), daily SD ~2%. `appleWalkingSteadiness` transitions OK → **Low** partway through (categorical: OK / Low / Very Low).

---

## 8. Whoop distributions (Tom)

Source: WHOOP official. https://www.whoop.com/us/en/thelocker/how-does-whoop-recovery-work-101/ , developer https://developer.whoop.com/docs/whoop-101/

**Recovery score (0–100%):** bands **Red 0–33, Yellow 34–66, Green 67–100**. **Population average ≈ 58% (yellow).** Inputs: HRV (dominant), RHR, sleep, respiratory rate. WHOOP needs ~30 days to set baseline.
- Whoop API fields (per doc 03): `recovery_score`, `resting_heart_rate`, `hrv_rmssd_milli`.
- **Tom generator:** healthy baseline recovery mean ~68% (green-ish), daily SD ~15. During overtraining block **drop to mean ~35% (red/low-yellow) for 5+ days**, driven by suppressed RMSSD + elevated RHR + short sleep.

**Strain (0–21, non-linear, Borg-based):** daily cardiovascular load. Not a distribution around a fixed mean — driven by activity. Athlete training days high.
- **Tom generator:** normal training strain mean ~14 (SD ~3); overtraining block sustains **high strain 16–19** while recovery stays red — the R4 "strain high" mismatch. Rest days lower (~8).

---

## 9. Oura distributions (Maya, Priya)

Source: Oura support/API. https://ouraring.com/blog/readiness-score/ , https://support.ouraring.com/hc/en-us/articles/360025589793

**Readiness score (0–100):** ~85+ optimal; <70 = pay attention; 100s rare. No official population mean (personalized), but well-recovered individuals cluster **low-to-mid 80s** (one trial: 83.2 ± 7.4 healthy vs 64 ± 21.8). Contributors: previous-night sleep, HRV balance (vs 28-day avg), RHR trend, **body temperature deviation**, prior-day activity; "balance" contributors use 14-day weighted avg vs ~2-month baseline.
- **Maya generator:** readiness mean ~82 (SD ~7); dips a few points in late luteal (temp/RHR up). 
- **Priya generator:** readiness mean **~74 with high variance (SD ~12)**; frequent sub-70 days on fragmented/night-sweat nights. Temperature deviation is a **one-way penalty** (only lowers readiness when off-baseline).

**Oura v2 API objects to shape (doc 03):** `daily_sleep`, `daily_readiness`, `daily_activity`, `sleep` periods, `temperature_deviation` (°C, on daily_readiness / daily temperature endpoint), `heartrate`.

---

## Quick-reference generator table

| Metric | Baseline (unit) | Day-to-day SD | Key event delta |
|---|---|---|---|
| RHR | 50–68 bpm by persona | 2.5–3.0 bpm | illness +8 bpm (2d pre-symptom); David +6 bpm/6mo; Tom +5–8 bpm |
| HRV RMSSD | age: 20s 60, 30s 55, 50s 32, 60s 30 ms | CV 8–12% | overtraining −20–30% ≥5d; illness z≤−1.5 |
| HRV SDNN (Apple) | 20s 55–65, 50s 25–40, 70s 15–25 ms | CV 8–12% | as above |
| Resp rate (sleep) | 15.5 rpm | 0.4–0.5 rpm | illness +2 rpm, 2 nights pre-symptom |
| Temp deviation | 0.0 °C (personal) | 0.08–0.10 (Maya) / 0.20–0.30 (Priya) | luteal +0.30 °C; ovulation dip −0.1–0.2; night sweat +0.5 |
| Sleep duration | 6.3–7.3 h | 0.7–0.9 h | overtraining −1 h |
| Sleep efficiency | 78–92% | 3–4% | fragmentation → high variance |
| Sleep onset SD (7d) | 30–45 min regular | — | perimenopause/overtraining → ≥90 min (R5) |
| Steps | 4,500–12,000/day | 35–45% (lognormal) | illness day → ~3,000; frailty slow decline |
| Walking speed | 1.05–1.45 m/s by age | 0.05 m/s | David −12%/6mo; James −0.02–0.03 m/s/mo |
| Walking asymmetry | 2–6% | 2% | James → 10–12% (≥50% relative rise) |
| Double support | 20–32% | 2% | James +23% relative (26→32%) |
| Whoop recovery | 68% (Tom healthy) | 15 | overtraining → ~35% red ≥5d |
| Whoop strain | 14 (training) | 3 | overtraining sustained 16–19 |
| Oura readiness | 82 (Maya) / 74 (Priya) | 7 / 12 | dips with temp/RHR/fragmentation |

---

## WARNINGS / doc conflicts

1. **Overtraining HRV direction (docs/03 persona 3 & docs/05 R4).** The docs assume overtraining = "HRV down-trend." Reality is nuanced: in *functional* overreaching in elite endurance athletes, log-RMSSD frequently *rises* (parasympathetic hyperactivity) with a *collapsing* day-to-day CV, and meta-analysis found RMSSD often fails to detect F-OR at the group level. RMSSD *suppression* is reliably associated with *non-functional* overreaching / overtraining / pre-competition overload. **Recommendation:** model Tom as non-functional overreaching (RMSSD down 20–30% + low recovery + high strain + short sleep) so the "HRV down" signal is physiologically defensible; optionally also emit the collapsing-CV signal. Do not claim a single published "% RMSSD drop = overtraining" threshold exists — there isn't one. (Le Meur 2013; Plews et al.)

2. **Menstrual temperature "biphasic" model (docs/05 R6, docs/03 persona 1).** The ~0.3 °C biphasic amplitude in the docs is CONFIRMED (BBT +0.2–0.4 °C; wrist skin temp can be ~0.5 °C rise / ~0.3 °C menses drop). Caveat: recent real-world Oura data (PMC11294004) shows the curve fits a **smooth cosinor oscillation better than a hard follicular-plateau→step→luteal-plateau** square wave. Generate as a smooth sinusoid with an ovulation dip, not a step function, or the signal will look synthetic to a knowledgeable judge.

3. **Illness resp-rate/RHR delta magnitudes are model-relative, not fixed bpm/rpm.** Miller 2020 and Mishra 2020 both detect via *relative-to-personal-baseline* change, not absolute thresholds; published absolute deltas are anecdotal (resp ~+4 rpm anecdote; RHR "extreme elevation"). The doc's concrete R1 numbers (+1.5 rpm, +5 bpm) are reasonable engineering choices but are *rule thresholds*, not directly-cited population deltas. Sarah's +2 rpm / +8 bpm event is consistent with the literature's direction and timing (2 days pre-symptom), which is the load-bearing claim for the demo.

4. **iPhone-only personas (James) must NOT emit RHR/HRV/resp/temp/sleep-stage** — Apple Health from iPhone alone gives steps, distance, flights, walking metrics (speed, step length, asymmetry, double support, steadiness), headphone audio only. This matches docs/03 "iPhone-only reality." James's fall-risk story runs entirely on gait metrics.
