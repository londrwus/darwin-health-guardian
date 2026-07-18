# Digital Biomarkers — Continuous Monitoring & Early-Warning from Consumer Wearables

Evidence base for Beacon's model targets and activity/engagement features.
Domain: personal-baseline deviation methods, multi-signal early warning, VO2max /
cardiorespiratory fitness vs mortality, step-count dose-response, and blood oxygen.

Every paper below was verified to have a working DOI or PMC/publisher URL (checked 18 Jul 2026).
Quantitative results are copied as reported; plain-English lines are written for a
non-technical reader (reading age ~11) and are safe to show a user.

Rule legend: R1 illness · R2 cardio-drift · R3 mobility · R4 recovery/burnout ·
R5 sleep-regularity · R6 cycle-temperature · R7 fall-risk · R8 adherence.

---

## 1. Mandsager et al., JAMA Network Open 2018 — Cardiorespiratory fitness and long-term mortality

- **Short citation:** Mandsager et al., JAMA Network Open 2018
- **Authors:** Kyle Mandsager, Serge Harb, Paul Cremer, Dermot Phelan, Steven E. Nissen, Wael Jaber
- **Year:** 2018
- **Venue:** JAMA Network Open (1(6):e183605)
- **DOI / URL:** https://doi.org/10.1001/jamanetworkopen.2018.3605 · PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC6324439/
- **Plain-English finding:** The fitter your heart and lungs are, the longer you tend to live — and there is no point where being more fit stops helping.
- **Key quantitative result:** Retrospective cohort of n=122,007 adults undergoing treadmill testing; 13,637 deaths over 1.1 million person-years. Cardiorespiratory fitness was inversely associated with all-cause mortality with no observed upper limit; "elite" fitness (≥2 SD above age/sex mean) had the lowest risk-adjusted mortality (low vs elite fitness ≈ 5-fold higher mortality risk).
- **Supports:** Model target (fitness / VO2max estimate as a mortality-linked outcome), R2 cardio-drift context.

---

## 2. Kodama et al., JAMA 2009 — Cardiorespiratory fitness as a quantitative predictor of mortality & CVD

- **Short citation:** Kodama et al., JAMA 2009
- **Authors:** Satoru Kodama, Kazumi Saito, Shiro Tanaka, et al.
- **Year:** 2009
- **Venue:** JAMA (301(19):2024–2035)
- **DOI / URL:** https://doi.org/10.1001/jama.2009.681 · PubMed: https://pubmed.ncbi.nlm.nih.gov/19454641/
- **Plain-English finding:** For every small step up in your fitness, your risk of dying early or having a heart problem drops by a meaningful amount.
- **Key quantitative result:** Meta-analysis of 33 cohort studies; all-cause mortality analysis 102,980 participants / 6,910 cases; CHD/CVD analysis 84,323 participants / 4,485 cases. Each 1-MET increase in cardiorespiratory fitness = 13% lower all-cause mortality and 15% lower CHD/CVD risk. Low (<7.9 METs) vs high (≥10.9 METs) fitness: 70% higher death risk, 56% higher CHD/CVD risk.
- **Supports:** Model target (per-MET / VO2max risk conversion used to phrase fitness predictions), R2 cardio-drift.

---

## 3. Paluch et al., Lancet Public Health 2022 — Daily steps and all-cause mortality (15-cohort meta-analysis)

- **Short citation:** Paluch et al., Lancet Public Health 2022
- **Authors:** Amanda E. Paluch, Shivangi Bajpai, David R. Bassett, et al. (Steps for Health Collaborative)
- **Year:** 2022
- **Venue:** The Lancet Public Health (7(3):e219–e228)
- **DOI / URL:** https://doi.org/10.1016/S2468-2667(21)00302-9 · PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC9289978/
- **Plain-English finding:** Walking more steps each day lowers your chance of dying early, but you don't need 10,000 — the benefit levels off sooner, especially for older people.
- **Key quantitative result:** Harmonised meta-analysis of 15 international cohorts (~47,471 adults). More steps/day linked to progressively lower all-cause mortality; benefit plateaued around 6,000–8,000 steps/day for adults ≥60 and around 8,000–10,000 steps/day for adults <60.
- **Supports:** R3 mobility, activity/engagement feature (daily step target thresholds).

---

## 4. Saint-Maurice et al., JAMA 2020 — Daily step count and step intensity with mortality

- **Short citation:** Saint-Maurice et al., JAMA 2020
- **Authors:** Pedro F. Saint-Maurice, Richard P. Troiano, David R. Bassett Jr, et al.
- **Year:** 2020
- **Venue:** JAMA (323(12):1151–1160)
- **DOI / URL:** https://doi.org/10.1001/jama.2020.1382 · PubMed: https://pubmed.ncbi.nlm.nih.gov/32207799/
- **Plain-English finding:** Taking more steps a day is linked to living longer; how fast you walk matters much less than how many steps you take.
- **Key quantitative result:** NHANES accelerometer cohort, n=4,840 US adults ≥40y; 1,165 deaths over ~10.1 years. Vs 4,000 steps/day: 8,000 steps/day = 51% lower all-cause mortality; 12,000 steps/day = 65% lower. Step intensity showed no significant association after adjusting for total steps.
- **Supports:** R3 mobility, activity/engagement feature (step volume prioritised over cadence).

---

## 5. Del Pozo Cruz et al., JAMA Internal Medicine 2022 — Daily steps with cancer, CVD and mortality (UK Biobank)

- **Short citation:** Del Pozo Cruz et al., JAMA Internal Medicine 2022
- **Authors:** Borja del Pozo Cruz, Matthew N. Ahmadi, I-Min Lee, Emmanuel Stamatakis
- **Year:** 2022
- **Venue:** JAMA Internal Medicine (182(11):1139–1148)
- **DOI / URL:** https://doi.org/10.1001/jamainternmed.2022.4000 · PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC9468953/
- **Plain-English finding:** People who walk more each day — up to about 10,000 steps — are less likely to get cancer or heart disease or to die early, and walking at a brisker pace adds a bit more benefit.
- **Key quantitative result:** Prospective device-measured cohort, n=78,500 adults aged 40–79 (median 7-year follow-up). More steps/day (up to ~10,000) associated with lower all-cause, cancer and CVD mortality and lower cancer/CVD incidence; higher peak-30 cadence associated with additional risk reduction, especially for incident disease.
- **Supports:** R3 mobility, activity/engagement feature (steps + cadence).

---

## 6. Mishra et al., Nature Biomedical Engineering 2020 — Pre-symptomatic detection of COVID-19 from smartwatch data

- **Short citation:** Mishra et al., Nat Biomed Eng 2020
- **Authors:** Tejaswini Mishra, Meng Wang, Ahmed A. Metwally, et al.; senior author Michael P. Snyder (Stanford)
- **Year:** 2020
- **Venue:** Nature Biomedical Engineering (4:1208–1220)
- **DOI / URL:** https://doi.org/10.1038/s41551-020-00640-6 · PubMed: https://pubmed.ncbi.nlm.nih.gov/33208926/
- **Plain-English finding:** A smartwatch can spot the early signs of an infection like COVID from a rising resting heart rate — sometimes days before you feel ill.
- **Key quantitative result:** From ~5,300 participants, 32 COVID-19 cases analysed; 26/32 (81%) showed alterations in heart rate, steps or sleep. Of 25 cases with symptom data, 22 were detected at or before symptom onset (4 at least 9 days earlier). A resting-heart-rate baseline alarm (RHR-Diff) could have flagged 63% of cases at or before symptom onset in retrospective real-time simulation.
- **Supports:** R1 illness, personal-baseline deviation method (resting-heart-rate-over-baseline anomaly detection).

---

## 7. Radin et al., Lancet Digital Health 2020 — Wearable RHR & sleep improve influenza-like-illness surveillance

- **Short citation:** Radin et al., Lancet Digital Health 2020
- **Authors:** Jennifer M. Radin, Nathan E. Wineinger, Eric J. Topol, Steven R. Steinhubl
- **Year:** 2020
- **Venue:** The Lancet Digital Health (2(2):e85–e93)
- **DOI / URL:** https://doi.org/10.1016/S2589-7500(19)30222-5 · PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC8048388/
- **Plain-English finding:** When lots of people's wearables show a raised resting heart rate at once, it helps predict flu spreading in their area faster than official reports.
- **Key quantitative result:** Fitbit data from ~200,000 US users; 47,248 consistent wearers across 5 states (CA, TX, NY, IL, PA) contributing 13,342,651 daily measurements. Adding the proportion of users with abnormal (elevated RHR + increased sleep) data significantly improved state-level real-time ILI prediction versus CDC data alone.
- **Supports:** R1 illness, population-baseline deviation feature (elevated-RHR fraction as an early signal).

---

## 8. Quer et al., Nature Medicine 2021 — Wearable sensor data + self-reported symptoms for COVID-19 detection (DETECT)

- **Short citation:** Quer et al., Nat Med 2021
- **Authors:** Giorgio Quer, Jennifer M. Radin, Matteo Gadaleta, et al.; Eric J. Topol, Steven R. Steinhubl
- **Year:** 2021
- **Venue:** Nature Medicine (27:73–77)
- **DOI / URL:** https://doi.org/10.1038/s41591-020-1123-x · Publisher: https://www.nature.com/articles/s41591-020-1123-x
- **Plain-English finding:** Combining smartwatch signals with how you say you feel spots COVID better than either the symptoms or the watch data on their own.
- **Key quantitative result:** DETECT study, 30,529 enrolled; 3,811 symptomatic; 54 test-positive vs 279 test-negative used for the model. Combined sensor + symptom model AUC = 0.80 (IQR 0.73–0.86) vs symptoms+age+sex alone AUC = 0.71 and sensor alone AUC = 0.72.
- **Supports:** R1 illness, model target (fusing physiological deviation with self-report; validates multi-signal AUC target).

---

## 9. Li et al., PLOS Biology 2017 — Tracking physiomes and activity with wearable biosensors

- **Short citation:** Li et al., PLOS Biology 2017
- **Authors:** Xiao Li, Jessilyn Dunn, Denis Salins, et al.; senior author Michael P. Snyder (Stanford)
- **Year:** 2017
- **Venue:** PLOS Biology (15(1):e2001402)
- **DOI / URL:** https://doi.org/10.1371/journal.pbio.2001402 · PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC5230763/
- **Plain-English finding:** Everyone has their own normal pattern of heart rate, temperature and oxygen, and watching for changes from that personal normal can flag illness early.
- **Key quantitative result:** Up to 43 individuals wearing multiple sensors; >250,000 daily measurements. Found personalised circadian/baseline differences, drops in SpO2 during flights linked to fatigue, and detected illness (including a Lyme infection) from deviations from personal baselines before symptoms.
- **Supports:** Personal-baseline deviation method (foundational), multi-signal monitoring feature (HR, skin temp, SpO2), R1 illness.

---

## 10. Quer et al., PLOS ONE 2020 — Inter- and intra-individual variability in daily resting heart rate

- **Short citation:** Quer et al., PLOS ONE 2020
- **Authors:** Giorgio Quer, Pishoy Gouda, Michael Galarnyk, Eric J. Topol, Steven R. Steinhubl
- **Year:** 2020
- **Venue:** PLOS ONE (15(2):e0227709)
- **DOI / URL:** https://doi.org/10.1371/journal.pone.0227709 · PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC7001906/
- **Plain-English finding:** A "normal" resting heart rate is very different from person to person, so the smart way to spot a problem is to compare you against your own usual number, not a fixed one.
- **Key quantitative result:** Retrospective cohort of n=92,457 adults over 2 years. Mean daily RHR 65 bpm (range 40–109); individuals' normals can differ by up to ~70 bpm. Seasonal pattern (minimum July, maximum January). 20% of people had at least one week where their RHR shifted by ≥10 bpm.
- **Supports:** Personal-baseline deviation method (justifies per-user RHR baselines + seasonal adjustment), R2 cardio-drift, model feature (RHR baseline & drift thresholds).

---

## 11. Perez et al., NEJM 2019 — Large-scale smartwatch assessment to identify atrial fibrillation (Apple Heart Study)

- **Short citation:** Perez et al., NEJM 2019 (Apple Heart Study)
- **Authors:** Marco V. Perez, Kenneth W. Mahaffey, Haley Hedlin, et al.; Apple Heart Study Investigators
- **Year:** 2019
- **Venue:** New England Journal of Medicine (381:1909–1917)
- **DOI / URL:** https://doi.org/10.1056/NEJMoa1901183 · Publisher: https://www.nejm.org/doi/full/10.1056/NEJMoa1901183
- **Plain-English finding:** A smartwatch can notice an irregular pulse that often turns out to be a real heart-rhythm problem, prompting people to get it checked.
- **Key quantitative result:** 419,297 participants; only 0.52% received an irregular-pulse notification. Among those given an ECG patch after a notification, 34% had atrial fibrillation on the patch, and 84% of notification periods were concordant with atrial fibrillation on simultaneous ECG (positive predictive value). Registered NCT03335800.
- **Supports:** R2 cardio-drift (irregular-rhythm / pulse-anomaly detection), safety framing (flag-then-refer, not diagnose).

---

## 12. Sjoding et al., NEJM 2020 — Racial bias in pulse oximetry measurement

- **Short citation:** Sjoding et al., NEJM 2020
- **Authors:** Michael W. Sjoding, Robert P. Dickson, Theodore J. Iwashyna, Steven E. Gay, Thomas S. Valley
- **Year:** 2020
- **Venue:** New England Journal of Medicine (383:2477–2478) — research letter
- **DOI / URL:** https://doi.org/10.1056/NEJMc2029240 · Publisher: https://www.nejm.org/doi/full/10.1056/NEJMc2029240
- **Plain-English finding:** Fingertip oxygen readings can read too high and miss dangerously low oxygen more often in people with darker skin, so a normal-looking number isn't always safe.
- **Key quantitative result:** Two cohorts. Michigan: occult hypoxemia (true SaO2 <88% despite SpO2 92–96%) in 11.7% of Black vs 3.6% of White patients. Multicenter: 17.0% (95% CI 12.2–23.3) of Black vs 6.2% (95% CI 5.4–7.1) of White patients — roughly 3x higher in Black patients. 10,789 measurement pairs (Michigan) and 37,308 pairs (multicenter).
- **Supports:** Blood-oxygen (SpO2) feature reliability caveat — Beacon must treat wearable SpO2 as lower-confidence and skin-tone-aware, and never rule out low oxygen from a "normal" reading (R1 illness / safety).

---

## Coverage summary

| Beacon target | Papers |
|---|---|
| Fitness / VO2max model target (mortality-linked) | 1 Mandsager, 2 Kodama |
| R3 mobility / step-count features | 3 Paluch, 4 Saint-Maurice, 5 Del Pozo Cruz |
| R1 illness / personal-baseline deviation | 6 Mishra, 7 Radin, 8 Quer 2021, 9 Li |
| R2 cardio-drift / RHR baselines & rhythm | 10 Quer 2020, 11 Perez |
| Blood-oxygen (SpO2) feature reliability | 12 Sjoding |

12 distinct verified papers (target was ≥10). Two further searches (HRV-and-mortality
meta-analysis; DETECT real-time alerting, Nat Med 2022) were planned but the session's
web-search budget was exhausted before they could be confirmed — left out rather than
cited unverified.
