# Wearable Validation — Evidence Pack

**Domain:** Accuracy of consumer wearables (Apple Watch, Oura Ring, WHOOP, Fitbit, Garmin, Polar) for heart rate, resting HR, HRV, SpO2, temperature, sleep staging, step counting, and arrhythmia detection — measured against gold standards (ECG, polysomnography, arterial blood gas, indirect calorimetry).

**Why Beacon cares:** These papers underpin *data-layer trust*. Every metric we ingest has a known accuracy envelope; we surface honest confidence and put the technical numbers in `technical_detail` fields (not user-facing). They also justify which signals we trust enough to drive rules R1–R8.

**Verification:** Each entry below has a DOI or PMC/publisher URL confirmed to resolve during research (17–18 July 2026). Citations checked via Crossref, PMC, and publisher pages.

---

## 1. Doherty et al., 2024 — Living umbrella review of wearable accuracy

- **Short:** Doherty et al., *Sports Medicine* 2024
- **Authors:** Cailbhe Doherty, Maximus Baldwin, Alison Keogh, Brian Caulfield, Rob Argent
- **Year / Venue:** 2024, *Sports Medicine* 54(11):2907–2926
- **DOI / URL:** 10.1007/s40279-024-02077-2 · https://link.springer.com/article/10.1007/s40279-024-02077-2 · PMC11560992
- **Plain-English finding:** A big review of all the other reviews found that fitness watches and rings usually get your heart rate right to within about 3%, but only a small number of devices have ever been properly tested.
- **Key numbers:** 24 systematic reviews covering 249 validation studies and 430,465 participants (43% female). Heart rate mean bias ±3%; arrhythmia pooled sensitivity 100%, specificity 95%; VO2max overestimated by ±15.24% (rest) / ±9.83% (exercise). Only ~11% of released devices are validated for even one metric; validation studies done = ~3.5% of what a full evaluation would need.
- **Supports:** Overall data-layer trust; sets the ±3% heart-rate accuracy prior used across R2/R4; honest "not everything is validated" caveat for `technical_detail`.

---

## 2. Fuller et al., 2020 — Reliability and validity across commercial wearables (systematic review)

- **Short:** Fuller et al., *JMIR mHealth uHealth* 2020
- **Authors:** Daniel Fuller, Emily Colwell, Jonathan Low, Kassia Orychock, et al.
- **Year / Venue:** 2020, *JMIR mHealth and uHealth* 8(9):e18694
- **DOI / URL:** 10.2196/18694 · https://mhealth.jmir.org/2020/9/e18694/
- **Plain-English finding:** Across many brands, watches count steps quite well but are less good at guessing how many calories you burn.
- **Key numbers:** Systematic review of 158 publications. Apple and Samsung had the highest step-count validity; Apple, Fitbit and Garmin were accurate roughly 50% of the time for steps; no brand fell within acceptable limits for energy expenditure. High inter-device reliability for step counts in the lab.
- **Supports:** R3 mobility (step-count trust) and R8 adherence; flags energy-expenditure estimates as low-trust.

---

## 3. Feehan et al., 2018 — Accuracy of Fitbit devices (systematic review)

- **Short:** Feehan et al., *JMIR mHealth uHealth* 2018
- **Authors:** Lynne M. Feehan, Jasmina Geldman, Eric C. Sayre, Chance Park, et al.
- **Year / Venue:** 2018, *JMIR mHealth and uHealth* 6(8):e10527
- **DOI / URL:** 10.2196/10527 · https://mhealth.jmir.org/2018/8/e10527/
- **Plain-English finding:** Fitbit step counts are usually close in calm walking tests but tend to slightly under-count, and get less reliable during everyday life.
- **Key numbers:** Review of 67 studies. In controlled conditions Fitbits were within ±3% of true steps about 50% of the time, with a general tendency to under-count; accuracy dropped in free-living settings and at slow speeds.
- **Supports:** R3 mobility; tells us to treat low daily step totals with a confidence band rather than as exact.

---

## 4. Chevance et al., 2022 — Combined-sensing Fitbits vs reference (meta-analysis)

- **Short:** Chevance et al., *JMIR mHealth uHealth* 2022
- **Authors:** Guillaume Chevance, Natalie M. Golaszewski, Elizabeth Tipton, Eric B. Hekler, et al.
- **Year / Venue:** 2022, *JMIR mHealth and uHealth* 10(4):e35626
- **DOI / URL:** 10.2196/35626 · https://mhealth.jmir.org/2022/4/e35626 · PMC9047731
- **Plain-English finding:** Newer Fitbits with more sensors tend to read heart rate, steps and calories a little lower than the true value.
- **Key numbers:** 52 studies; 41 in meta-analysis; 203 comparisons (117 HR, 49 energy expenditure, 37 steps). Bias (high-quality subset): heart rate −2.99 bpm (LoA −23.99 to +18.01), steps −3.11/min, energy expenditure −2.77 kcal/min. Consistent underestimation.
- **Supports:** R2 cardio-drift and R4 recovery — quantifies the systematic under-read to correct baselines; wide limits of agreement warn against single-reading alarms.

---

## 5. Miller et al., 2022 — Six wearables for sleep, HR and HRV vs PSG/ECG

- **Short:** Miller et al., *Sensors* 2022
- **Authors:** Dean J. Miller, Charli Sargent, Gregory D. Roach
- **Year / Venue:** 2022, *Sensors* 22(16):6317
- **DOI / URL:** 10.3390/s22166317 · https://pmc.ncbi.nlm.nih.gov/articles/PMC9412437/
- **Plain-English finding:** In a sleep lab, six popular wearables were very good at knowing if you were asleep or awake, and the best ones read overnight heart rate almost perfectly, but naming the exact sleep stage was harder.
- **Key numbers:** 53 adults, one lab night with PSG + ECG. Devices tested: Apple Watch S6, Garmin Forerunner 245, Polar Vantage V, Oura Gen2, WHOOP 3.0, Somfit. Sleep/wake agreement 86–89%; 4-stage agreement 50–65%. Heart rate ICC up to 0.99 (WHOOP bias 0.7 bpm); HRV (RMSSD) ICC up to 0.99 (WHOOP bias 4.7 ms); Garmin worst for HRV (ICC 0.24).
- **Supports:** R4 recovery-burnout (overnight HR/HRV are trustworthy) and R5 sleep-regularity (trust total sleep more than per-stage labels).

---

## 6. Pasadyn / Gillinov et al., 2019 — Wrist HR monitors vs ECG in athletes

- **Short:** Pasadyn et al., *Cardiovasc Diagn Ther* 2019
- **Authors:** Selena R. Pasadyn, Mouhamad Soudan, Marc Gillinov, Penny Houghtaling, Dermot Phelan, Nicholas Gillinov, Barbara Bittel, Milind Y. Desai
- **Year / Venue:** 2019, *Cardiovascular Diagnosis and Therapy* 9(4):379–385
- **DOI / URL:** 10.21037/cdt.2019.06.05 · https://cdt.amegroups.org/article/view/26754/25185
- **Plain-English finding:** During exercise a chest strap is the most accurate heart-rate tool, but the Apple Watch came closest to it among the wrist devices.
- **Key numbers:** 50 healthy athletic adults, treadmill 4–9 mph. Agreement with 3-lead ECG (concordance correlation): Polar H7 chest strap rc=0.98; Apple Watch III rc=0.96; Fitbit Ionic, Garmin Vivosmart HR, TomTom Spark 3 all rc=0.89. Wrist accuracy drops as intensity rises.
- **Supports:** R2 cardio-drift — wrist heart rate is trustworthy at rest/moderate effort; flag high-motion readings as lower confidence.

---

## 7. Dial et al., 2025 — Nocturnal resting HR and HRV vs ECG

- **Short:** Dial et al., *Physiological Reports* 2025
- **Authors:** Michael B. Dial, Margaret E. Hollander, Emaly A. Vatne, Angela M. Emerson, Nathan A. Edwards, Joshua A. Hagen
- **Year / Venue:** 2025, *Physiological Reports* 13
- **DOI / URL:** 10.14814/phy2.70527 · https://physoc.onlinelibrary.wiley.com/doi/10.14814/phy2.70527 · PMC12367097
- **Plain-English finding:** Measured overnight against an ECG, Oura rings read resting heart rate and heart-rate variability best, WHOOP was close, and Polar was the least reliable for HRV.
- **Key numbers:** 13 adults, 536 nights, vs Polar H10 ECG. Resting HR: Oura Gen3 CCC 0.97 (MAPE 1.67%), Oura Gen4 CCC 0.98 (1.94%), WHOOP 4.0 CCC 0.91 (3.00%). HRV: Oura Gen4 CCC 0.99 (5.96%), Oura Gen3 0.97 (7.15%), WHOOP 4.0 0.94 (8.17%), Polar Grit X Pro 0.82 (16.32%).
- **Supports:** R2 cardio-drift (nightly resting HR baseline) and R4 recovery-burnout (HRV trend); tells us device generation matters for HRV confidence.

---

## 8. Svensson et al., 2024 — Oura Gen3 (OSSA 2.0) vs multi-night polysomnography

- **Short:** Svensson et al., *Sleep Medicine* 2024
- **Authors:** Thomas Svensson, Kaushalya Madhawa, Nguyen Thi Hoang, Ung-il Chung, Akiko Kishi Svensson
- **Year / Venue:** 2024, *Sleep Medicine* 115:251–263
- **DOI / URL:** 10.1016/j.sleep.2024.01.020 · https://www.sciencedirect.com/science/article/pii/S1389945724000200
- **Plain-English finding:** A large multi-night study found the Oura ring is very good at telling sleep from wake and matches lab sleep tests well overall, though it is less sure of the exact sleep stage.
- **Key numbers:** 96 participants (ages 20–70), 421,045 epochs, multi-night ambulatory PSG. Sleep detection sensitivity 94.4–94.5%, specificity 73.0–74.6%, overall accuracy 91.7–91.8%. Stage accuracy 75.5% (light) to 90.6% (REM). Ring-to-ring reliability 94.8%.
- **Supports:** R5 sleep-regularity (total sleep and sleep/wake timing are trustworthy); per-stage numbers get a "roughly" hedge in `technical_detail`.

---

## 9. Altini & Kinnunen, 2021 — Multi-sensor Oura sleep staging vs PSG

- **Short:** Altini & Kinnunen, *Sensors* 2021
- **Authors:** Marco Altini, Hannu Kinnunen
- **Year / Venue:** 2021, *Sensors* 21(13):4302
- **DOI / URL:** 10.3390/s21134302 · https://pmc.ncbi.nlm.nih.gov/articles/PMC8271886/
- **Plain-English finding:** Adding heart, temperature and body-clock signals (not just movement) lets a finger ring guess the four sleep stages much better than movement alone.
- **Key numbers:** 106 individuals, 440 nights, 3,444 hours of paired PSG. Sleep/wake accuracy 96% (full model) vs 94% (accelerometer only); 4-stage accuracy 79% (full model) vs 57% (accelerometer only).
- **Supports:** R5 sleep-regularity and R4 recovery — validates using temperature + HRV features for staging; explains why multi-signal beats step/motion-only trackers.

---

## 10. Khan et al., 2025 — Oura Ring vs medical sleep studies (systematic review + meta-analysis)

- **Short:** Khan et al., *OTO Open* 2025
- **Authors:** Sultan Khan, Ahmed F. Ibrahim, Sanjeev S. Vasudevan, Olivia E. Quatela, Douglas P. Nanu, Michele M. Carr
- **Year / Venue:** 2025, *OTO Open* 9(4):e70181
- **DOI / URL:** 10.1002/oto2.70181 · https://pmc.ncbi.nlm.nih.gov/articles/PMC12602993/
- **Plain-English finding:** Pooling several studies, the Oura ring's total sleep time and time in each stage matched proper sleep tests closely, with no meaningful difference.
- **Key numbers:** 6 studies, 388 participants, vs PSG/actigraphy. Total sleep time mean difference −2.97 min (95% CI −10.27 to +4.33, P=.42); deep +1.39 min (P=.82), light −4.27 min (P=.68), REM −3.89 min (P=.57) — none significant.
- **Supports:** R5 sleep-regularity — strengthens confidence in Oura total-sleep and stage-duration inputs used for the sleep model target.

---

## 11. Jiang et al., 2023 — Consumer smartwatch SpO2 accuracy vs FDA-cleared oximeter

- **Short:** Jiang et al., *PLOS Digital Health* 2023
- **Authors:** Yihang Jiang, Connor Spies, Justin Magin, Satasuk Joy Bhosai, Laurie Snyder, Jessilyn Dunn
- **Year / Venue:** 2023, *PLOS Digital Health* 2(7):e0000296
- **DOI / URL:** 10.1371/journal.pdig.0000296 · https://pubmed.ncbi.nlm.nih.gov/37437005/
- **Plain-English finding:** For blood-oxygen readings the Apple Watch was the closest to a medical oximeter, while a tested Garmin watch was much further off — so smartwatch oxygen numbers should be treated with care.
- **Key numbers:** 49 adults (ages 18–85) vs FDA-cleared Masimo MightySat. Apple Watch Series 7 MAE 2.2% / RMSE 2.9%; Garmin Venu 2S MAE 5.8% / RMSE 6.7%. Missing-data rate 69.5–88.9% across devices.
- **Supports:** R1 illness — SpO2 dips can hint at respiratory illness, but the high error and missingness mean it must be a soft, corroborating signal only, never a standalone alert.

---

## 12. Smarr et al., 2020 — Oura temperature detects fever onset (TemPredict)

- **Short:** Smarr et al., *Scientific Reports* 2020
- **Authors:** Benjamin L. Smarr, Kirstin Aschbacher, Sarah M. Fisher, Anoushka Chowdhary, Stephan Dilchert, Karena Puldon, Adam Rao, Frederick M. Hecht, Ashley E. Mason
- **Year / Venue:** 2020, *Scientific Reports* 10:21640
- **DOI / URL:** 10.1038/s41598-020-78355-6 · https://www.nature.com/articles/s41598-020-78355-6
- **Plain-English finding:** In people who caught COVID-19, an Oura ring often spotted a rising temperature before they felt any symptoms.
- **Key numbers:** 50 confirmed COVID-19 cases (from the >65,000-person TemPredict cohort). Temperature signals flagged fever in ~76% of cases; in 38 of 50 people the fever began before self-reported symptoms.
- **Supports:** R1 illness and R6 cycle-temperature — validates continuous skin-temperature deviation as an early illness signal and confirms temperature is a usable ring metric.

---

## 13. Perez et al., 2019 — Apple Heart Study: smartwatch irregular-pulse detection

- **Short:** Perez et al., *NEJM* 2019 (Apple Heart Study)
- **Authors:** Marco V. Perez, Kenneth W. Mahaffey, Haley Hedlin, John S. Rumsfeld, et al. (Apple Heart Study Investigators)
- **Year / Venue:** 2019, *New England Journal of Medicine* 381:1909–1917
- **DOI / URL:** 10.1056/NEJMoa1901183 · https://www.nejm.org/doi/full/10.1056/NEJMoa1901183
- **Plain-English finding:** A smartwatch that watches your pulse rarely bothered healthy people, and when it did warn of an irregular beat it was usually right.
- **Key numbers:** 419,297 participants. Only 0.52% received an irregular-pulse notification; among those who wore a follow-up ECG patch, 84% of notifications coincided with atrial fibrillation (positive predictive value). Not designed to measure sensitivity/specificity.
- **Supports:** R2 cardio-drift / R1 illness — supports using pulse-rhythm irregularity as a low-false-alarm flag that routes to "get this checked," never a diagnosis (aligns with our safety-escalation model).

---

## How this maps to Beacon rules

| Rule | Backed by |
|---|---|
| R1 illness | Jiang 2023 (SpO2), Smarr 2020 (temp/fever), Perez 2019 (rhythm) |
| R2 cardio-drift | Pasadyn 2019, Dial 2025, Chevance 2022, Perez 2019 |
| R3 mobility | Feehan 2018, Fuller 2020 (steps) |
| R4 recovery-burnout | Miller 2022, Dial 2025, Altini 2021 (HRV/overnight) |
| R5 sleep-regularity | Svensson 2024, Altini 2021, Khan 2025, Miller 2022 |
| R6 cycle-temperature | Smarr 2020 (skin temperature) |
| R7 fall-risk | (indirect) Fuller 2020 / Feehan 2018 gait & step trust |
| R8 adherence | Fuller 2020, Doherty 2024 (overall device trust) |

**Cross-cutting takeaways for the data layer:**
- Wrist/ring **resting & overnight heart rate** is highly trustworthy (CCC/ICC often ≥0.97); trust drops during vigorous motion.
- **Sleep/wake** detection is strong (≈86–96%); **exact sleep stage** is only moderate — surface stage durations with a hedge.
- **HRV** accuracy is good on Oura/WHOOP but device-generation dependent; Polar/Garmin weaker.
- **SpO2** is noisy and often missing — corroborating signal only.
- **Steps** trend well but tend to under-count; avoid single-reading alarms.
- **Temperature deviation** is a validated early-illness / cycle signal.
