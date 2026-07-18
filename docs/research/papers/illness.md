# Research: Pre-symptomatic / early illness detection from wearables

**Domain:** Nocturnal respiratory rate, resting heart rate (RHR), heart-rate variability (HRV) and skin temperature changes **before** infection (COVID-19 and other respiratory/viral illness).
**Primarily supports:** **R1 — illness_risk** (early illness / infection drift). Several papers also validate the underlying wearable metrics (RHR, respiratory rate, skin temperature, HRV) used as model features.

All papers below have been checked against a working publisher / PMC / DOI link. Effect sizes and cohort numbers are transcribed from the abstracts/full text.

> Plain-English safety note for user-facing strings: these tools spot *a change from your normal* that *can* come before an illness. They do **not** diagnose anything and are wrong sometimes. Always show the citation and never imply certainty.

---

## 1. Radin et al., 2020 — Wearables improve real-time flu surveillance

- **Short citation:** Radin et al., *The Lancet Digital Health* 2020
- **Authors:** Jennifer M. Radin, Nathan E. Wineinger, Eric J. Topol, Steven R. Steinhubl
- **Year:** 2020
- **Venue:** The Lancet Digital Health (2(2):e85–e93)
- **DOI / URL:** https://doi.org/10.1016/S2589-7500(19)30222-5
- **Plain-English finding:** When lots of people's fitness trackers show their resting heart rate creeping up and their sleep changing, it can flag a flu outbreak sooner than the usual health reports.
- **Key quantitative result:** De-identified data from ~200,000 Fitbit users (47,249 with enough wear time) across 5 US states, 2016–2018. Adding wearable RHR + sleep data improved correlation with state influenza-like-illness (ILI) rates in all 5 states (e.g. Pearson r rose to ~0.84–0.97 in most states vs baseline ILI models).
- **Supports:** **R1** — foundational evidence that elevated RHR + altered sleep track respiratory infection; underpins the RHR-baseline-deviation feature.

---

## 2. Mishra et al., 2020 — Pre-symptomatic COVID-19 from smartwatch data (Stanford)

- **Short citation:** Mishra et al., *Nature Biomedical Engineering* 2020
- **Authors:** Tejaswini Mishra, Meng Wang, Ahmed A. Metwally, Gireesh K. Bogu, Andrew W. Brooks, Amir Bahmani, Arash Alavi, … Xiao Li, Michael P. Snyder
- **Year:** 2020
- **Venue:** Nature Biomedical Engineering (4:1208–1220)
- **DOI / URL:** https://doi.org/10.1038/s41551-020-00640-6
- **Plain-English finding:** A smartwatch spotted signs of COVID-19 in most infected people around the time they got sick — and in some, days before they felt anything — mainly by noticing an unusually high resting heart rate.
- **Key quantitative result:** 32 COVID-19 cases from ~5,300 participants; 26/32 (81%) showed changes in heart rate, steps or sleep. 22/25 cases with symptom info were detected at or before symptom onset (4 at least 9 days early). A retrospective two-tier RHR alarm could have flagged 63% of cases before symptom onset.
- **Supports:** **R1** — core Stanford study; validates the "elevated RHR vs personal baseline" alarm logic Beacon uses.

---

## 3. Quer, Radin et al., 2021 — DETECT: sensor + symptom data for COVID-19 (Scripps)

- **Short citation:** Quer, Radin et al., *Nature Medicine* 2021
- **Authors:** Giorgio Quer, Jennifer M. Radin, Matteo Gadaleta, Katie Baca-Motes, Lauren Ariniello, Edward Ramos, Vik Kheterpal, Eric J. Topol, Steven R. Steinhubl
- **Year:** 2021 (online Oct 2020)
- **Venue:** Nature Medicine (27:73–77)
- **DOI / URL:** https://doi.org/10.1038/s41591-020-1123-x
- **Plain-English finding:** Combining what a fitness tracker sees (heart rate, sleep, activity) with the symptoms a person reports told COVID-positive and COVID-negative people apart better than symptoms alone.
- **Key quantitative result:** 30,529 participants enrolled; 3,811 reported symptoms, of whom 54 tested positive and 279 negative. Combined symptom + sensor model reached **AUC 0.80** (IQR 0.73–0.86) vs symptoms-only.
- **Supports:** **R1** — headline Scripps DETECT result; benchmark AUC for a combined illness_risk model and justification for mixing sensor + self-report features.

---

## 4. Natarajan, Su & Heneghan, 2020 — Physiological signs of COVID-19 (Fitbit)

- **Short citation:** Natarajan et al., *npj Digital Medicine* 2020
- **Authors:** Aravind Natarajan, Hao-Wei Su, Conor Heneghan (Fitbit Research)
- **Year:** 2020
- **Venue:** npj Digital Medicine (3:156)
- **DOI / URL:** https://doi.org/10.1038/s41746-020-00363-7
- **Plain-English finding:** During COVID-19, people's breathing rate and heart rate at rest went up while their heart-rate variability went down — clear physical signs a tracker can measure.
- **Key quantitative result:** 2,745 PCR-confirmed COVID-19 subjects (data May–Sep 2020). Respiration rate and RHR rose and HRV fell around illness; changes were often detectable near symptom onset. Large-scale confirmation of the direction of the three key signals.
- **Supports:** **R1** and metric direction — confirms which way RHR, respiratory rate and HRV move during infection (feature-engineering ground truth).

---

## 5. Miller et al., 2020 — Nocturnal respiratory rate predicts COVID-19 (WHOOP)

- **Short citation:** Miller et al., *PLOS ONE* 2020
- **Authors:** Dean J. Miller, John V. Capodilupo, Michele Lastella, Charli Sargent, Gregory D. Roach, Victoria H. Lee, Emily R. Capodilupo
- **Year:** 2020
- **Venue:** PLOS ONE (15(12):e0243693)
- **DOI / URL:** https://doi.org/10.1371/journal.pone.0243693
- **Plain-English finding:** Watching how fast people breathed at night while asleep helped flag COVID-19 — most infected people were caught within a couple of days of getting symptoms.
- **Key quantitative result:** 271 symptomatic individuals (81 positive, 190 negative), 2,672 person-days from the WHOOP strap. A model on night-time respiratory-rate change flagged 20% of positive cases in the 2 days before symptom onset and 80% by the third day of symptoms.
- **Supports:** **R1** — key evidence for the **nocturnal respiratory rate** feature specifically (WHOOP study).

---

## 6. Mason et al., 2020 — Continuous fever monitoring feasibility (Oura / TemPredict)

- **Short citation:** Mason et al., *Scientific Reports* 2020
- **Authors:** Ashley E. Mason, Frederick M. Hecht, Shakti K. Davis, … Benjamin L. Smarr (TemPredict; UCSF / UCSD / Baruch)
- **Year:** 2020
- **Venue:** Scientific Reports (10:21640)
- **DOI / URL:** https://doi.org/10.1038/s41598-020-78355-6
- **Plain-English finding:** A smart ring that measures skin temperature all day and night could spot the start of a fever, sometimes before the person noticed feeling unwell.
- **Key quantitative result:** First 50 COVID-19 cases from the >65,000-person TemPredict cohort. Ring temperature data flagged pre-symptomatic fever signs in ~76% of cases; illness-associated peripheral-temperature rises were observable and correlated with self-reported fever.
- **Supports:** **R1** and the **skin/peripheral temperature** metric — first evidence that continuous wearable temperature spots fever early (Oura).

---

## 7. Hirten et al., 2021 — Warrior Watch: Apple Watch HRV predicts COVID-19 (Mount Sinai)

- **Short citation:** Hirten et al., *J Med Internet Res (JMIR)* 2021
- **Authors:** Robert P. Hirten, Matteo Danieletto, Lewis Tomalin, … Zahi A. Fayad, Girish N. Nadkarni, Erwin Bottinger (Mount Sinai / Hasso Plattner Institute)
- **Year:** 2021
- **Venue:** Journal of Medical Internet Research (23(2):e26107)
- **DOI / URL:** https://doi.org/10.2196/26107
- **Plain-English finding:** Small changes in the natural variation between heartbeats, measured by an Apple Watch, showed up before people were diagnosed with COVID-19 — up to about a week early.
- **Key quantitative result:** 297 health-care workers (median age 36, 69% women), Apr–Sep 2020. Using a mixed-effect cosinor model, the circadian amplitude of SDNN (an HRV metric) differed between COVID-positive and COVID-negative subjects (**P = .006**) and in the 7 days around diagnosis vs uninfected periods (**P = .01**); HRV normalised ~1–2 weeks after diagnosis.
- **Supports:** **R1** and the **HRV** metric — evidence for HRV (specifically circadian SDNN patterns) as an early infection signal on Apple Watch.

---

## 8. Grzesiak et al., 2021 — Detecting flu & common cold before symptoms (challenge study, Duke)

- **Short citation:** Grzesiak et al., *JAMA Network Open* 2021
- **Authors:** Emilia Grzesiak, Brinnae Bent, Micah T. McClain, Christopher W. Woods, Ephraim L. Tsalik, … Jessilyn P. Dunn
- **Year:** 2021
- **Venue:** JAMA Network Open (4(9):e2128534)
- **DOI / URL:** https://doi.org/10.1001/jamanetworkopen.2021.28534
- **Plain-English finding:** In a controlled study where volunteers were deliberately exposed to a cold or flu virus, a wrist wearable could tell who was getting infected — and roughly how bad it would be — even before symptoms started.
- **Key quantitative result:** 49 participants (31 H1N1, 18 rhinovirus). Wearable-only random-forest models distinguished infection from non-infection with **AUC 0.85** (H1N1) and **0.96** (rhinovirus), and predicted mild vs moderate severity 24 h before symptom onset with **AUC 0.88** (H1N1) and **0.95** (rhinovirus).
- **Supports:** **R1** — strongest *controlled* (viral-challenge) evidence for pre-symptomatic detection and severity prediction from a wrist wearable.

---

## 9. Gadaleta et al., 2021 — Passive, explainable COVID-19 detection (DETECT / Scripps)

- **Short citation:** Gadaleta et al., *npj Digital Medicine* 2021
- **Authors:** Matteo Gadaleta, Jennifer M. Radin, Katie Baca-Motes, Edward Ramos, Vik Kheterpal, Eric J. Topol, Steven R. Steinhubl, Giorgio Quer
- **Year:** 2021
- **Venue:** npj Digital Medicine (4:166)
- **DOI / URL:** https://doi.org/10.1038/s41746-021-00533-1
- **Plain-English finding:** A model that works even when a person reports no symptoms could still spot COVID-19 from tracker data alone, and it can explain which signals drove its decision.
- **Key quantitative result:** 38,911 individuals (1,118 positive, 7,032 negative by PCR). Gradient-boosted model: symptomatic **AUC 0.83** (0.78 using only pre-test data); all individuals with symptoms excluded **AUC 0.78** (0.70 pre-test only). Single high-resolution device type (Fitbit) improved performance.
- **Supports:** **R1** and **R8-adjacent explainability** — validates a passive, sensor-only illness_risk model and the value of per-feature explanations (matches Beacon's "show the reason" requirement).

---

## 10. Alavi et al., 2022 — Real-time smartwatch alerting system (prospective, Stanford)

- **Short citation:** Alavi et al., *Nature Medicine* 2022
- **Authors:** Arash Alavi, Gireesh K. Bogu, Meng Wang, … Amir Bahmani, Michael P. Snyder
- **Year:** 2022
- **Venue:** Nature Medicine (28:175–184)
- **DOI / URL:** https://doi.org/10.1038/s41591-021-01593-2
- **Plain-English finding:** A live alert system that watches your smartwatch heart rate warned most infected people about their illness before symptoms started — but stress, alcohol and travel could set off false alarms too.
- **Key quantitative result:** Prospective cohort of 3,318 participants; 84 SARS-CoV-2 infections. Alerts fired for **67/84 (80%)** of infected people, a median of **3 days before** symptom onset. Non-infection triggers (stress, alcohol, travel) occurred at a low mean rate of 1.15 alert-days per person.
- **Supports:** **R1** — closest match to Beacon's product: a *real-time* RHR-deviation alerting engine, including honest false-positive characterisation for the safety story.

---

## 11. Mason et al., 2022 — Multimodal COVID-19 detection from Oura (first TemPredict study)

- **Short citation:** Mason et al., *Scientific Reports* 2022
- **Authors:** Ashley E. Mason, Frederick M. Hecht, Shakti K. Davis, Joseph L. Natale, … Benjamin L. Smarr (UCSF, MIT Lincoln Laboratory)
- **Year:** 2022
- **Venue:** Scientific Reports (12:3463)
- **DOI / URL:** https://doi.org/10.1038/s41598-022-07314-0
- **Plain-English finding:** Using several signals from a smart ring together (temperature, heart rate, breathing, HRV), a model spotted COVID-19 on average nearly 3 days before people went for a test.
- **Key quantitative result:** 63,153 participants; 73 PCR-confirmed cases used for training. Detected COVID-19 on average **2.75 days** before testing; **ROC AUC 0.819** (95% CI 0.809–0.830), sensitivity 82% / specificity 63% overall (90%/80% in additional held-out participants). Accuracy varied by age and sex.
- **Supports:** **R1** and multimodal feature fusion — validates combining temperature + HR + respiratory + HRV, and flags age/sex as needed covariates.

---

## 12. Natarajan et al., 2021 — Validating respiratory-rate measurement from wearables

- **Short citation:** Natarajan et al., *npj Digital Medicine* 2021
- **Authors:** Aravind Natarajan, Hao-Wei Su, Conor Heneghan, … (Fitbit / Google)
- **Year:** 2021
- **Venue:** npj Digital Medicine (4:136)
- **DOI / URL:** https://doi.org/10.1038/s41746-021-00493-6
- **Plain-English finding:** The breathing rate a wrist tracker calculates from your heartbeat is accurate, and it rises during COVID-19 — so it's a trustworthy signal to watch.
- **Key quantitative result:** Wrist-derived respiratory rate (from respiratory sinus arrhythmia in the heart-beat interval series) agreed with sleep-study reference at **RMSE 0.648 breaths/min** (mean absolute error 0.46). Respiratory rate rose measurably during COVID-19 illness.
- **Supports:** **Metric validation for R1** — confirms wearable **respiratory rate** (the R1 nocturnal-breathing feature) is measured accurately enough to trust.

---

## 13. Mitratza et al., 2022 — Systematic review: wearable sensors for SARS-CoV-2 detection

- **Short citation:** Mitratza et al., *The Lancet Digital Health* 2022
- **Authors:** Marianna Mitratza, Brianna M. Goodale, Aizhan Shagadatova, Vladimir Kovacevic, Janneke van de Wijgert, … Maureen Cronin, George S. Downward
- **Year:** 2022
- **Venue:** The Lancet Digital Health (4(5):e370–e383)
- **DOI / URL:** https://doi.org/10.1016/S2589-7500(22)00019-X
- **Plain-English finding:** Reviewing many studies, scientists found wearables can often catch COVID-19 early — usually by noticing a faster heart rate — but how well they work varies a lot, so they're a helpful hint, not proof.
- **Key quantitative result:** 3,196 records screened; 12 articles + 12 protocols analysed. Detection **AUC ranged 0.52–0.92**; pre-symptomatic detection ranged from 20% to 88% of cases, 14 days to 1 day before symptom onset. Increased heart rate was the most consistent signal, then skin temperature and respiratory rate.
- **Supports:** **R1** — independent, systematic evidence bounding realistic performance and confirming RHR as the most robust feature (good for honest confidence framing).

---

## 14. Cheong et al., 2022 — Systematic scoping review of wearables for early COVID-19 detection

- **Short citation:** Cheong et al., *Preventive Medicine* 2022
- **Authors:** Shing Hui Reina Cheong, Yu Jie Xavia Ng, Ying Lau, Siew Tiang Lau (National University of Singapore)
- **Year:** 2022
- **Venue:** Preventive Medicine (162:107170)
- **DOI / URL:** https://doi.org/10.1016/j.ypmed.2022.107170
- **Plain-English finding:** A wide review found lots of gadgets — mostly smartwatches and fitness trackers — can help catch COVID-19 early, but warns their reported accuracy is often too rosy because the studies weren't checked the same careful way.
- **Key quantitative result:** 40 articles; 22 device types, categorised as smartwatches/fitness trackers (67%), medical devices (27%), other (6%). Reported AUCs 75%–94.4%; sensitivity 36.5%–100%, specificity 73%–95.3%. Authors caution performance was likely over-optimistic due to weak validation standards.
- **Supports:** **R1** and methodology caution — reinforces plain-English uncertainty language and the need to show citations rather than imply certainty.

---

## Cross-cutting takeaways for Beacon R1

- **Most robust single signal:** elevated **resting heart rate vs personal baseline** (Radin 2020, Mishra 2020, Alavi 2022, Mitratza 2022 all converge on this).
- **Nocturnal respiratory rate** adds pre-symptomatic lead time (Miller 2020) and is measured accurately from the wrist (Natarajan 2021).
- **Skin/peripheral temperature** gives early fever signal, best from a ring's continuous measurement (Mason 2020, Mason 2022).
- **HRV drops** before/around infection (Natarajan 2020, Hirten 2021) — useful secondary feature.
- **Realistic performance:** expect AUC roughly 0.75–0.85 for a well-built model; pre-symptomatic lead time typically **~2–4 days** (median 3 in Alavi 2022).
- **Safety framing:** false positives from stress/alcohol/travel are real (Alavi 2022) and reported accuracy can be over-optimistic (Cheong 2022, Mitratza 2022) — always present R1 as a "worth checking" nudge with its citation, never a diagnosis.
