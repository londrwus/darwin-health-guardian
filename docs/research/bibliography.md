# Beacon — Research Bibliography

**150 verified papers** grounding Beacon's prediction rules, model targets, and pitch. Gathered and existence-checked by a 12-domain research workflow (17–18 July 2026). Per-domain detail lives in `docs/research/papers/*.md`. Each entry: citation · finding (plain English) · key numbers · what it supports.

## R1 — Illness onset (respiratory rate, RHR, HRV)  (23)

- **Li et al., PLOS Biology 2017** — Everyone has their own normal pattern of heart rate, temperature and oxygen, and watching for changes from that personal normal can flag illness early.  
  _Up to 43 individuals, >250,000 daily multi-sensor measurements; found personalised baselines, SpO2 drops in flights linked to fatigue, and detected illness (incl. a Lyme infection) from deviations before symptoms._  
  Supports: Personal-baseline deviation method (foundational); multi-signal HR/skin-temp/SpO2 feature; R1 · [https://doi.org/10.1371/journal.pbio.2001402](https://doi.org/10.1371/journal.pbio.2001402)
- **Goodale et al., JMIR 2019** — A sleep bracelet tracking skin warmth, heart rate and breathing correctly spotted the most fertile days in 9 out of 10 cycles.  
  _n=193 women, 708 cycles; wrist skin temp 33.87→34.32 °C, HR 56.56→60.47 bpm follicular→late-luteal (all p<.001); 6-day fertile window detected in 90% of cycles (95% CI 0.89-0.92), specificity 0.93, sensitivity 0.81._  
  Supports: R6 — multi-signal (temp+RHR+respiration) phase shift; fertile-window model target; luteal RHR rise not to be confused with illness (R1/R2). · [https://doi.org/10.2196/13404](https://doi.org/10.2196/13404)
- **Radin et al., Lancet Digital Health 2020** — When lots of people's fitness trackers show resting heart rate creeping up and sleep changing, it can flag a flu outbreak sooner than usual health reports.  
  _~200,000 Fitbit users (47,249 analysed) across 5 US states, 2016-2018; adding wearable RHR+sleep improved correlation with state flu-like-illness rates (r up to ~0.84-0.97)._  
  Supports: R1 illness_risk; foundational RHR + sleep baseline-deviation feature · [https://doi.org/10.1016/S2589-7500(19)30222-5](https://doi.org/10.1016/S2589-7500(19)30222-5)
- **Mishra et al., Nature Biomedical Engineering 2020** — A smartwatch spotted signs of COVID-19 in most infected people around when they got sick, and in some days before they felt anything, mainly from an unusually high resting heart rate.  
  _32 COVID cases from ~5,300 participants; 26/32 (81%) showed heart-rate/steps/sleep changes; 22/25 detected at or before symptom onset (4 at least 9 days early); retrospective RHR alarm could flag 63% pre-symptom._  
  Supports: R1 illness_risk; validates elevated-RHR-vs-baseline alarm logic (Stanford) · [https://doi.org/10.1038/s41551-020-00640-6](https://doi.org/10.1038/s41551-020-00640-6)
- **Natarajan et al., npj Digital Medicine 2020** — During COVID-19, people's breathing rate and resting heart rate went up while their heart-rate variability went down, clear physical signs a tracker can measure.  
  _2,745 PCR-confirmed COVID subjects (May-Sep 2020); respiration rate and RHR elevated, HRV decreased around illness._  
  Supports: R1 illness_risk; confirms direction of RHR, respiratory rate and HRV signals (feature ground truth) · [https://doi.org/10.1038/s41746-020-00363-7](https://doi.org/10.1038/s41746-020-00363-7)
- **Miller et al., PLOS ONE 2020** — Watching how fast people breathed at night while asleep helped flag COVID-19, catching most infected people within a couple of days of symptoms.  
  _271 symptomatic (81 positive, 190 negative), 2,672 person-days on WHOOP; night respiratory-rate model flagged 20% of positives 2 days before symptoms and 80% by day 3 of symptoms._  
  Supports: R1 illness_risk; primary evidence for nocturnal respiratory rate feature (WHOOP) · [https://doi.org/10.1371/journal.pone.0243693](https://doi.org/10.1371/journal.pone.0243693)
- **Mason et al., Scientific Reports 2020** — A smart ring measuring skin temperature all day and night could spot the start of a fever, sometimes before the person noticed feeling unwell.  
  _First 50 COVID cases from >65,000-person TemPredict cohort; ring temperature flagged pre-symptomatic fever signs in ~76% of cases, correlated with self-reported fever._  
  Supports: R1 illness_risk; validates continuous skin/peripheral temperature metric (Oura) · [https://doi.org/10.1038/s41598-020-78355-6](https://doi.org/10.1038/s41598-020-78355-6)
- **Mishra et al., Nat Biomed Eng 2020** — A smartwatch can spot the early signs of an infection like COVID from a rising resting heart rate, sometimes days before you feel ill.  
  _32 COVID-19 cases from ~5,300 participants; 26/32 (81%) showed HR/steps/sleep alterations; 22/25 with symptom data detected at or before onset (4 >=9 days earlier); RHR-baseline alarm could flag 63% at/before symptom onset._  
  Supports: R1 illness; personal-baseline (resting-HR-over-baseline) anomaly detection · [https://doi.org/10.1038/s41551-020-00640-6](https://doi.org/10.1038/s41551-020-00640-6)
- **Sjoding et al., NEJM 2020** — Fingertip oxygen readings can read too high and miss dangerously low oxygen more often in people with darker skin, so a normal-looking number isn't always safe.  
  _Michigan cohort: occult hypoxemia (true SaO2 <88% despite SpO2 92-96%) in 11.7% of Black vs 3.6% of White patients; multicenter cohort 17.0% vs 6.2% (~3x); 10,789 and 37,308 measurement pairs._  
  Supports: Blood-oxygen (SpO2) feature reliability caveat; R1/safety - treat wearable SpO2 as lower-confidence and skin-tone-aware · [https://doi.org/10.1056/NEJMc2029240](https://doi.org/10.1056/NEJMc2029240)
- **Mishra, Snyder et al., Nature Biomedical Engineering 2020 (Wearable illness detection)** — A watch can notice your body changing, like a rising resting heart rate, days before you feel sick, flagging infection early.  
  _32 COVID-19 cases from ~5,300 participants; 26 (81%) showed physiological changes; 22 of 25 detectable at/before symptom onset (4 at least 9 days earlier); RHR alarm could flag 63% pre-symptomatically._  
  Supports: R1 illness; scientific basis for the resting-heart-rate illness-drift rule; validates baseline-relative RHR metric · [https://doi.org/10.1038/s41551-020-00640-6](https://doi.org/10.1038/s41551-020-00640-6)
- **Smarr et al., Scientific Reports 2020 (TemPredict)** — In people who caught COVID-19, an Oura ring often spotted a rising temperature before they felt any symptoms.  
  _50 confirmed COVID-19 cases (from >65,000-person cohort); temperature signals flagged fever in ~76% of cases; in 38 of 50 the fever began before self-reported symptoms._  
  Supports: R1 illness and R6 cycle-temperature; validates continuous skin-temperature deviation as an early illness signal · [https://doi.org/10.1038/s41598-020-78355-6](https://doi.org/10.1038/s41598-020-78355-6)
- **Quer, Radin et al., Nature Medicine 2021** — Combining what a fitness tracker sees (heart rate, sleep, activity) with reported symptoms told COVID-positive and COVID-negative people apart better than symptoms alone.  
  _30,529 enrolled; 3,811 symptomatic (54 positive, 279 negative); combined symptom+sensor model AUC 0.80 (IQR 0.73-0.86)._  
  Supports: R1 illness_risk; benchmark AUC for combined sensor+self-report model (Scripps DETECT) · [https://doi.org/10.1038/s41591-020-1123-x](https://doi.org/10.1038/s41591-020-1123-x)
- **Hirten et al., JMIR 2021** — Small changes in the natural variation between heartbeats, measured by an Apple Watch, showed up before people were diagnosed with COVID-19, up to about a week early.  
  _297 health-care workers (median age 36, 69% women); circadian amplitude of SDNN (HRV) differed COVID-positive vs negative (P=.006) and 7 days around diagnosis vs uninfected (P=.01); HRV normalised ~1-2 weeks after._  
  Supports: R1 illness_risk; evidence for HRV (circadian SDNN) as early signal (Mount Sinai Warrior Watch, Apple Watch) · [https://doi.org/10.2196/26107](https://doi.org/10.2196/26107)
- **Grzesiak et al., JAMA Network Open 2021** — In a controlled study where volunteers were deliberately given a cold or flu virus, a wrist wearable could tell who was getting infected, and roughly how bad it would be, before symptoms started.  
  _49 participants (31 H1N1, 18 rhinovirus); wearable-only models: infection AUC 0.85 (H1N1), 0.96 (rhinovirus); severity 24h pre-symptom AUC 0.88 (H1N1), 0.95 (rhinovirus)._  
  Supports: R1 illness_risk; strongest controlled viral-challenge evidence for pre-symptomatic detection and severity · [https://doi.org/10.1001/jamanetworkopen.2021.28534](https://doi.org/10.1001/jamanetworkopen.2021.28534)
- **Gadaleta et al., npj Digital Medicine 2021** — A model that works even when a person reports no symptoms could still spot COVID-19 from tracker data alone, and explain which signals drove its decision.  
  _38,911 individuals (1,118 positive, 7,032 negative); gradient-boosted model AUC 0.83 symptomatic (0.78 pre-test only); 0.78 all-individuals symptoms-excluded (0.70 pre-test)._  
  Supports: R1 illness_risk plus explainability; passive sensor-only model with per-feature reasons · [https://doi.org/10.1038/s41746-021-00533-1](https://doi.org/10.1038/s41746-021-00533-1)
- **Natarajan et al., npj Digital Medicine 2021** — The breathing rate a wrist tracker calculates from your heartbeat is accurate, and it rises during COVID-19, so it's a trustworthy signal to watch.  
  _Wrist-derived respiratory rate (from respiratory sinus arrhythmia) agreed with sleep-study reference at RMSE 0.648 breaths/min (MAE 0.46); respiratory rate rose during COVID illness._  
  Supports: Metric validation for R1; confirms wearable respiratory rate is measured accurately enough to trust · [https://doi.org/10.1038/s41746-021-00493-6](https://doi.org/10.1038/s41746-021-00493-6)
- **Quer et al., Nat Med 2021** — Combining smartwatch signals with how you say you feel spots COVID better than either the watch data or the symptoms on their own.  
  _DETECT study 30,529 enrolled, 3,811 symptomatic, 54 positive vs 279 negative; combined sensor+symptom model AUC 0.80 (IQR 0.73-0.86) vs symptoms-only 0.71 and sensor-only 0.72._  
  Supports: R1 illness; model target validating multi-signal AUC and physiology+self-report fusion · [https://doi.org/10.1038/s41591-020-1123-x](https://doi.org/10.1038/s41591-020-1123-x)
- **Alavi et al., Nature Medicine 2022** — A live alert system watching smartwatch heart rate warned most infected people before symptoms started, though stress, alcohol and travel could also set it off.  
  _Prospective cohort 3,318 participants, 84 SARS-CoV-2 infections; alerts for 67/84 (80%), median 3 days before symptom onset; non-infection triggers at low 1.15 alert-days per person._  
  Supports: R1 illness_risk; closest match to Beacon's real-time RHR alerting engine, with honest false-positive data · [https://doi.org/10.1038/s41591-021-01593-2](https://doi.org/10.1038/s41591-021-01593-2)
- **Mason et al., Scientific Reports 2022** — Using several signals from a smart ring together (temperature, heart rate, breathing, HRV), a model spotted COVID-19 on average nearly 3 days before people went for a test.  
  _63,153 participants, 73 PCR-confirmed for training; detected COVID on average 2.75 days before testing; ROC AUC 0.819 (95% CI 0.809-0.830), sensitivity 82%/specificity 63% overall (90%/80% held-out)._  
  Supports: R1 illness_risk; validates multimodal fusion (temp+HR+resp+HRV) and age/sex covariates (TemPredict/Oura) · [https://doi.org/10.1038/s41598-022-07314-0](https://doi.org/10.1038/s41598-022-07314-0)
- **Mitratza et al., Lancet Digital Health 2022** — Reviewing many studies, scientists found wearables can often catch COVID-19 early, usually by noticing a faster heart rate, but how well they work varies a lot, so they're a helpful hint not proof.  
  _3,196 records screened, 12 articles + 12 protocols; detection AUC 0.52-0.92; pre-symptomatic detection 20%-88% of cases, 14 to 1 days before symptoms; increased heart rate most consistent signal._  
  Supports: R1 illness_risk; systematic-review bounds on realistic performance and confidence framing · [https://doi.org/10.1016/S2589-7500(22)00019-X](https://doi.org/10.1016/S2589-7500(22)00019-X)
- **Cheong et al., Preventive Medicine 2022** — A wide review found many gadgets, mostly smartwatches and fitness trackers, can help catch COVID-19 early, but warns their reported accuracy is often too rosy because studies weren't checked carefully.  
  _40 articles, 22 device types (smartwatches/trackers 67%, medical devices 27%, other 6%); reported AUC 75%-94.4%, sensitivity 36.5%-100%, specificity 73%-95.3%; authors caution over-optimism from weak validation._  
  Supports: R1 illness_risk plus methodology caution; supports plain-English uncertainty language and citation display · [https://doi.org/10.1016/j.ypmed.2022.107170](https://doi.org/10.1016/j.ypmed.2022.107170)
- **Jiang et al., PLOS Digital Health 2023** — For blood-oxygen readings the Apple Watch was closest to a medical oximeter, while a tested Garmin watch was much further off, so smartwatch oxygen numbers need care.  
  _49 adults (18-85) vs FDA-cleared Masimo MightySat; Apple Watch Series 7 MAE 2.2%/RMSE 2.9%; Garmin Venu 2S MAE 5.8%/RMSE 6.7%; missing-data 69.5-88.9%._  
  Supports: R1 illness; SpO2 as a soft corroborating signal only due to high error and missingness, never a standalone alert · [https://doi.org/10.1371/journal.pdig.0000296](https://doi.org/10.1371/journal.pdig.0000296)
- **Gombert-Labedens et al., Temperature 2025** — As oestrogen falls around menopause, the brain's thermostat gets twitchy, so the body suddenly tries to cool down with hot flushes and night sweats.  
  _Mechanistic review; hot-flash prevalence 50-82% in natural menopause; symptomatic women have a narrower thermoneutral inter-threshold zone and lower sweating thresholds; falling estradiol drives KNDy-neuron hyperactivity → neurokinin B → heat-loss._  
  Supports: R6 perimenopause branch — interpret night-time temperature spikes/night sweats and widened temperature range as vasomotor symptoms, not fever/illness (R1). · [https://doi.org/10.1080/23328940.2025.2484499](https://doi.org/10.1080/23328940.2025.2484499)

## R2 — Cardio drift (resting-HR trajectory)  (31)

- **Kannel et al., Am Heart J 1987** — People with a faster resting heartbeat were more likely to die early, and the faster it was, the higher the risk.  
  _n=5,070 disease-free, 30-yr follow-up, 1,876 deaths (894 cardiovascular); all-cause, CV and coronary death rates rose progressively with higher resting heart rate, stronger in men._  
  Supports: R2 cardio_drift — foundational Framingham cohort evidence that RHR predicts cardiovascular and all-cause mortality · [https://doi.org/10.1016/0002-8703(87)90666-1](https://doi.org/10.1016/0002-8703(87)90666-1)
- **Jouven et al., Cardiovasc Res 2001** — Among healthy middle-aged men, those with a higher resting heart rate were more likely to die suddenly from a heart problem.  
  _n=5,713 men aged 42-53, no known heart disease; risk of all-cause, non-sudden MI and sudden MI death rose across increasing quintiles of resting heart rate._  
  Supports: R2 cardio_drift — links elevated RHR specifically to sudden cardiac death · [https://doi.org/10.1016/s0008-6363(01)00230-9](https://doi.org/10.1016/s0008-6363(01)00230-9)
- **Jouven et al., NEJM 2005** — In healthy men, a high resting heart rate and a heart rate that changes little between rest and exercise both signalled a higher chance of dying suddenly.  
  _n=5,713 asymptomatic men, ~23-yr follow-up, 81 sudden deaths, 1,516 total deaths; high resting HR and small rise from rest to peak exercise each strong independent predictors of sudden death._  
  Supports: R2 cardio_drift — landmark NEJM evidence tying resting HR and blunted HR reactivity to fatal outcomes · [https://doi.org/10.1056/NEJMoa043012](https://doi.org/10.1056/NEJMoa043012)
- **Tverdal et al., Eur Heart J 2008** — In a very large group of 40-45 year-olds, a faster resting heartbeat went hand-in-hand with a higher chance of dying from heart disease, a stroke, or any cause.  
  _n=379,843 (180,353 men, 199,490 women) aged 40-45, 4.78M person-years; positive graded association of heart rate with all-cause, CVD, ischaemic heart disease and stroke death._  
  Supports: R2 cardio_drift — very large general-population cohort confirming the RHR-mortality gradient · [https://doi.org/10.1093/eurheartj/ehn435](https://doi.org/10.1093/eurheartj/ehn435)
- **Kodama et al., JAMA 2009** — For every small step up in your fitness, your risk of dying early or having a heart problem drops by a meaningful amount.  
  _Meta-analysis of 33 cohorts; all-cause mortality 102,980 participants/6,910 cases; each 1-MET fitness increase = 13% lower all-cause mortality and 15% lower CHD/CVD risk; low (<7.9 METs) vs high (>=10.9) = 70% higher death risk._  
  Supports: Model target: per-MET/VO2max risk conversion; R2 cardio-drift · [https://doi.org/10.1001/jama.2009.681](https://doi.org/10.1001/jama.2009.681)
- **Nauman et al., JAMA 2011** — It is not just your heart rate today that matters; if your resting heart rate goes up over the years, your risk of dying from heart disease rises too.  
  _RHR measured ~10 years apart in a large population cohort; people whose RHR increased over time had higher ischaemic-heart-disease death risk than those staying low, independent of baseline RHR and risk factors._  
  Supports: R2 cardio_drift — core change-over-time evidence: a rising RHR trend is itself a danger signal · [https://doi.org/10.1001/jama.2011.1826](https://doi.org/10.1001/jama.2011.1826)
- **Jensen et al., Heart 2013** — A higher resting heart rate raised the risk of dying even after accounting for how fit someone was, so it is a real warning sign, not just a sign of being unfit.  
  _n=2,798 healthy men, 16-yr follow-up, 1,082 deaths; mortality risk rose 16% (95% CI 10-22%) per +10 bpm RHR independent of VO2max fitness; 20% per 10 bpm in smokers._  
  Supports: R2 cardio_drift — shows RHR predicts mortality independently of fitness · [https://doi.org/10.1136/heartjnl-2012-303375](https://doi.org/10.1136/heartjnl-2012-303375)
- **O Hartaigh et al., J Epidemiol Community Health 2014** — Even a fast heartbeat measured back in childhood was linked to a higher chance of dying decades later as an adult.  
  _n=4,638 from 1946 British birth cohort, RHR at ages 6-11 and 36-43, followed to 66; top-fifth RHR (>=97 bpm) at age 11 had 42% higher death risk (adjusted HR 1.42, 95% CI 1.04-1.93)._  
  Supports: R2 cardio_drift — life-course evidence that RHR and its changes carry long-run risk information · [https://doi.org/10.1136/jech-2014-203940](https://doi.org/10.1136/jech-2014-203940)
- **Zhang et al., CMAJ 2016** — Pooling almost 1.25 million people, each extra 10 beats per minute at rest raised the risk of dying by about 9%.  
  _46 studies; 1,246,203 people / 78,349 deaths (all-cause), 848,320 / 25,800 (CV). Per +10 bpm RHR: all-cause RR 1.09 (95% CI 1.07-1.12), CV RR 1.08 (1.06-1.10); roughly linear dose-response._  
  Supports: R2 cardio_drift — the headline dose-response figure (~9% more risk per +10 bpm) Beacon can quote · [https://doi.org/10.1503/cmaj.150535](https://doi.org/10.1503/cmaj.150535)
- **Yazar & Yazıcı, Med Princ Pract 2016** — In the second half of the cycle the body leans a little more toward its 'action' nervous system, which shows up as a lower overall heart-rate-variability score.  
  _n=30 women (22-37); SDNN 136±39 ms luteal vs 154±32 ms follicular (p=0.015); SDANN 122 vs 142 ms (p=0.004); rMSSD/pNN50 and heart-rate recovery unchanged._  
  Supports: R6 and R2 — independent confirmation of luteal autonomic shift so cardio-drift rule does not misread a normal luteal HRV dip as cardiovascular deterioration. · [https://doi.org/10.1159/000444322](https://doi.org/10.1159/000444322)
- **Marso et al., NEJM 2016 (LEADER)** — In people with type-2 diabetes at high heart risk, a daily GLP-1 injection led to fewer heart deaths, heart attacks and strokes.  
  _n=9,340; MACE 13.0% vs 14.9%; HR 0.87 (95% CI 0.78-0.97); median follow-up 3.8 years._  
  Supports: R2 cardio-drift + R8 adherence payoff; GLP-1 cardiovascular-benefit evidence. · [https://doi.org/10.1056/NEJMoa1603827](https://doi.org/10.1056/NEJMoa1603827)
- **Aune et al., Nutr Metab Cardiovasc Dis 2017** — Across many studies, a faster resting heartbeat was tied to more heart failure, heart attacks, strokes and early death, with risk climbing steadily the faster the heart rate.  
  _Dose-response meta-analysis; per +10 bpm RHR: +7% coronary heart disease, +9% sudden cardiac death, +18% heart failure, +6% stroke, +15% CVD, +14% cancer, +17% all-cause mortality._  
  Supports: R2 cardio_drift — outcome-specific dose-response coefficients (heart failure especially RHR-sensitive) · [https://doi.org/10.1016/j.numecd.2017.04.004](https://doi.org/10.1016/j.numecd.2017.04.004)
- **Lunsford-Avery et al., Scientific Reports 2018** — In older adults, more irregular sleep schedules were tied to higher heart-disease risk, diabetes, high blood pressure and obesity, even when they slept a normal number of hours.  
  _n=1,978 (mean age 68.7, MESA cohort); greater sleep irregularity correlated with higher 10-year cardiovascular risk, obesity, hypertension, fasting glucose, HbA1c and diabetes, and was independent of sleep duration._  
  Supports: R5 sleep_regularity and R2 - shows irregularity carries cardiometabolic risk beyond total sleep hours. · [https://doi.org/10.1038/s41598-018-32402-5](https://doi.org/10.1038/s41598-018-32402-5)
- **Mandsager et al., JAMA Network Open 2018** — The fitter your heart and lungs are, the longer you tend to live, and there is no point where being even more fit stops helping.  
  _Retrospective cohort n=122,007 adults; 13,637 deaths over 1.1M person-years; cardiorespiratory fitness inversely associated with all-cause mortality with no upper limit; low vs elite fitness ~5-fold higher mortality risk._  
  Supports: Model target: fitness/VO2max estimate as a mortality-linked outcome; R2 context · [https://doi.org/10.1001/jamanetworkopen.2018.3605](https://doi.org/10.1001/jamanetworkopen.2018.3605)
- **Nelson & Allen, JMIR mHealth uHealth 2019** — Popular wrist trackers measured heart rate close to a medical ECG across a normal day, including at rest and asleep.  
  _24-hr comparison vs ambulatory ECG (102,740 beats). Apple Watch 3: mean diff -1.80 bpm, MAE 5.86%, 95% agreement; Fitbit Charge 2: -3.47 bpm, 5.96%, 91% agreement; both within <±10% band._  
  Supports: Wearable-metric validity for R2 — justifies trusting resting/24h HR read from consumer wearables · [https://doi.org/10.2196/10828](https://doi.org/10.2196/10828)
- **Haghayegh et al., Chronobiol Int 2019** — While people slept, a Fitbit's heart rate reading was very close to a medical heart trace, so overnight heart rate from a wrist band can be trusted.  
  _Fitbit Charge 2 vs ECG during sleep; small HR-dependent bias: +0.51 bpm overestimate when sleeping HR <50 bpm, -0.63 bpm underestimate when HR >80 bpm._  
  Supports: Nocturnal wearable RHR validity for R2 — sleep-time PPG heart rate is accurate, the window Beacon reads RHR · [https://doi.org/10.1080/07420528.2019.1596947](https://doi.org/10.1080/07420528.2019.1596947)
- **Perez et al., NEJM 2019 (Apple Heart Study)** — A smartwatch can notice an irregular pulse that often turns out to be a real heart-rhythm problem, prompting people to get it checked.  
  _419,297 participants; only 0.52% received an irregular-pulse notification; among those given an ECG patch, 34% had atrial fibrillation and 84% of notification periods were concordant with AF on simultaneous ECG (positive predictive value)._  
  Supports: R2 cardio-drift (irregular-rhythm/pulse-anomaly detection); safety flag-then-refer framing · [https://doi.org/10.1056/NEJMoa1901183](https://doi.org/10.1056/NEJMoa1901183)
- **Perez, Mahaffey et al., NEJM 2019 (Apple Heart Study)** — A smartwatch that watches your pulse can spot an irregular heartbeat in everyday life, and most of the time its alerts were real.  
  _419,297 participants; 0.52% received an irregular-pulse notification; among those wearing a follow-up ECG patch, 84% of notification periods showed confirmed atrial fibrillation._  
  Supports: R2 cardio-drift; validity of pulse alerts from consumer wearables; alert-not-diagnosis safety framing · [https://doi.org/10.1056/NEJMoa1901183](https://doi.org/10.1056/NEJMoa1901183)
- **Pasadyn et al., Cardiovasc Diagn Ther 2019** — During exercise a chest strap is the most accurate heart-rate tool, but the Apple Watch came closest to it among the wrist devices.  
  _50 athletic adults, treadmill 4-9 mph; vs 3-lead ECG: Polar H7 rc=0.98, Apple Watch III rc=0.96, Fitbit Ionic/Garmin Vivosmart HR/TomTom Spark 3 rc=0.89; accuracy drops as intensity rises._  
  Supports: R2 cardio-drift; wrist HR trustworthy at rest/moderate effort, flag high-motion readings lower confidence · [https://doi.org/10.21037/cdt.2019.06.05](https://doi.org/10.21037/cdt.2019.06.05)
- **Raisi-Estabragh et al., PLOS ONE 2020** — In half a million UK adults, a higher resting heart rate meant a clearly higher chance of dying, for both men and women.  
  _n=502,534 (228,594 men, 272,737 women), 7-12 yr follow-up. Per +10 bpm RHR: all-cause HR 1.22 (95% CI 1.20-1.24) men, 1.19 (1.16-1.22) women; CV sub-hazard 1.17 (1.13-1.21) men, 1.14 (1.07-1.22) women._  
  Supports: R2 cardio_drift — modern huge well-adjusted cohort with sex-specific effect sizes for personalisation · [https://doi.org/10.1371/journal.pone.0233898](https://doi.org/10.1371/journal.pone.0233898)
- **Huang et al., JACC 2020** — Older adults whose sleep length and bedtimes jumped around the most were about twice as likely to have a heart attack or stroke over five years.  
  _n=1,992 CVD-free adults, 7-day actigraphy, 111 CVD events over median 4.9y; sleep-duration SD >120 vs <=60 min HR ~2.14; sleep-timing SD >90 vs <=30 min HR ~2.11 (adjusted)._  
  Supports: R5 sleep_regularity and R2 cardio-drift - links day-to-day sleep irregularity to incident cardiovascular events. · [https://doi.org/10.1016/j.jacc.2019.12.054](https://doi.org/10.1016/j.jacc.2019.12.054)
- **Quer et al., PLOS ONE 2020** — A normal resting heart rate is very different from person to person, so the smart way to spot a problem is to compare you with your own usual number, not a fixed one.  
  _Cohort n=92,457 adults over 2 years; mean daily RHR 65 bpm (range 40-109); individuals' normals differ by up to ~70 bpm; seasonal min July, max January; 20% had at least one week with RHR shift >=10 bpm._  
  Supports: Personal-baseline deviation method + seasonal adjustment; R2 cardio-drift; RHR baseline/threshold model feature · [https://doi.org/10.1371/journal.pone.0227709](https://doi.org/10.1371/journal.pone.0227709)
- **Stucky et al., J Med Internet Res 2021** — Overnight, a Fitbit measured heart rate almost exactly like a full sleep-lab test, missing it by only about one beat per minute on average.  
  _Naturalistic shift-worker study vs polysomnography; Fitbit HR underestimated by only 0.9 bpm overall, smaller in N2/N3/REM (0.6-0.7 bpm) than N1 (1.2 bpm) or wake (1.9 bpm)._  
  Supports: Nocturnal wearable RHR validity for R2 — second independent sleep-lab validation of overnight wrist HR accuracy · [https://doi.org/10.2196/26476](https://doi.org/10.2196/26476)
- **Sattar et al., Lancet Diabetes Endocrinol 2021** — Pooling the big trials, GLP-1 injections lower the chance of heart attacks, strokes, dying early, heart-failure hospital stays and kidney problems in people with type-2 diabetes.  
  _8 trials, 60,080 participants; MACE -14%, all-cause mortality -12%, HF hospitalisation -11%, composite kidney outcome -21%; no rise in severe hypoglycaemia, retinopathy or pancreatic harm._  
  Supports: R2 cardio-drift + R8 adherence payoff; strongest pooled GLP-1 cardiovascular-benefit citation. · [https://doi.org/10.1016/S2213-8587(21)00203-5](https://doi.org/10.1016/S2213-8587(21)00203-5)
- **Chevance et al., JMIR mHealth uHealth 2022** — Newer Fitbits with more sensors tend to read heart rate, steps and calories a little lower than the true value.  
  _52 studies, 41 in meta-analysis, 203 comparisons; high-quality bias HR -2.99 bpm (LoA -23.99 to +18.01), steps -3.11/min, energy expenditure -2.77 kcal/min._  
  Supports: R2 cardio-drift and R4 recovery; quantifies systematic under-read; wide LoA warns against single-reading alarms · [https://doi.org/10.2196/35626](https://doi.org/10.2196/35626)
- **Lincoff et al., NEJM 2023 (SELECT)** — A weekly weight-loss injection helped people with a bigger body and heart disease, but no diabetes, have fewer heart attacks and strokes.  
  _n=17,604; primary CV event 6.5% vs 8.0%; HR 0.80 (95% CI 0.72-0.90), 20% relative reduction over ~40 months; discontinuation for adverse events 16.6% vs 8.2%._  
  Supports: R2 cardio-drift + R8 (why staying on GLP-1 matters); GLP-1 cardiovascular-benefit evidence; eMed fit. · [https://doi.org/10.1056/NEJMoa2307563](https://doi.org/10.1056/NEJMoa2307563)
- **Gaye et al., Sci Rep 2024** — People whose resting heart rate crept up over several years had a shorter life on average, even if it started out normal.  
  _Three cohorts; per +10 bpm INCREASE over ~5 yr, mortality HR 1.20 (95% CI 1.13-1.27) in Paris Prospective I; over ~8 yr in Framingham HR 1.13 (1.07-1.19) men, 1.09 (1.04-1.15) women, adjusted for risk factors and baseline RHR._  
  Supports: R2 cardio_drift — strongest recent evidence that an upward RHR trajectory itself predicts death · [https://doi.org/10.1038/s41598-024-70806-8](https://doi.org/10.1038/s41598-024-70806-8)
- **Huang et al., J Am Heart Assoc 2024** — People whose nightly sleep length bounced around a lot were more likely to later have a heart attack or stroke, even after accounting for how long they usually slept.  
  _n=86,219 UK Biobank, 7-day accelerometer, 2,310 major CVD events; per 1h increase in sleep-duration SD: CVD HR 1.19 (95% CI 1.10-1.27), MI HR 1.23, stroke HR 1.17; stronger in long sleepers._  
  Supports: R5 sleep_degradation and R2 - supports using SD of nightly sleep duration as an early cardio-risk signal. · [https://doi.org/10.1161/JAHA.124.040027](https://doi.org/10.1161/JAHA.124.040027)
- **Abbaspourazad et al., ICLR 2024 (AHMS biosignal FM)** — Watch heart signals from a huge study can train an AI that already knows facts about a person's age, sex and health without any labels.  
  _Self-supervised training on ~141,000 participants over ~3 years (Apple Heart and Movement Study); PPG+ECG embeddings encode demographics and health conditions._  
  Supports: Model-target feasibility for physiological-signal features; R2 cardio-drift; low-label setting · [https://arxiv.org/abs/2312.05409](https://arxiv.org/abs/2312.05409)
- **Doherty et al., Sports Medicine 2024** — A big review of many other reviews found fitness watches and rings usually get heart rate right to within about 3%, but only a few devices have ever been properly tested.  
  _24 systematic reviews, 249 validation studies, 430,465 participants; HR mean bias +/-3%; arrhythmia pooled sensitivity 100%, specificity 95%; VO2max overestimated +/-15.24% (rest); only ~11% of devices validated for one metric._  
  Supports: Overall data-layer trust; sets the +/-3% HR accuracy prior for R2/R4; honest not-all-validated caveat · [https://link.springer.com/article/10.1007/s40279-024-02077-2](https://link.springer.com/article/10.1007/s40279-024-02077-2)
- **De Lathauwer et al., Eur J Heart Fail 2025** — Checking on heart-failure patients from home keeps more of them out of hospital and alive, and the exact features of the program matter.  
  _41 RCTs, 16,312 patients (mean follow-up ~9.9 mo); RPM cuts HF hospitalisation ~20% (RR ~0.80) and lowers all-cause mortality; invasive monitoring (RR ~0.72) beats non-invasive telemonitoring (RR ~0.83)._  
  Supports: Remote-patient-monitoring outcomes (eMed fit); R2 cardio-drift early-escalation value. · [https://doi.org/10.1002/ejhf.3568](https://doi.org/10.1002/ejhf.3568)

## R3 — Mobility / frailty (gait speed)  (21)

- **Guralnik et al., J Gerontol 1994** — A quick set of standing, walking and chair-rise tests can flag older people more likely to lose their independence or need extra care later.  
  _n>5,000 aged 71+; low 0-12 SPPB scores predicted disability, nursing-home admission and death; ~2-fold (score 7-9) to ~5-fold (4-6) higher gait-impairment risk vs 10-12._  
  Supports: R3 mobility_decline; defines SPPB (gait speed a component), a model feature · [https://doi.org/10.1093/geronj/49.2.M85](https://doi.org/10.1093/geronj/49.2.M85)
- **Enright & Sherrill, AJRCCM 1998** — There are simple formulas, based on age, height and weight, that tell you how far a healthy adult should be able to walk in six minutes.  
  _n=290 healthy adults (117 men, 173 women) aged 40-80; median 6MWD 576 m (men), 494 m (women); sex-specific reference equations explaining ~40% of variance._  
  Supports: R3 mobility_decline + six_minute_walk_distance; normative expected values for age/sex/size baseline · [https://doi.org/10.1164/ajrccm.158.5.9710086](https://doi.org/10.1164/ajrccm.158.5.9710086)
- **Fried et al., J Gerontol A 2001** — Frailty in older people can be spotted from five simple signs, and walking slowly is one of them.  
  _n=5,317 aged 65+; frailty = 3+ of weight loss, exhaustion, weak grip, slow gait, low activity; slow-gait cut-off = slowest 20% (sex/height adjusted); predicted falls, disability, death._  
  Supports: R3 mobility_decline + R4 recovery/burnout; establishes slow gait as core frailty criterion · [https://doi.org/10.1093/gerona/56.3.M146](https://doi.org/10.1093/gerona/56.3.M146)
- **Enright et al., Chest 2003** — How far an older person can walk in six minutes is a quick, useful snapshot of their overall physical health.  
  _n=2,281 aged 68+ (Cardiovascular Health Study) completed a standardized 6-minute walk; 6MWD tracked with age, sex, body size, strength and health status._  
  Supports: R3 mobility_decline + six_minute_walk_distance metric · [https://doi.org/10.1378/chest.123.2.387](https://doi.org/10.1378/chest.123.2.387)
- **Cesari et al., JAGS 2005 (Health ABC)** — Among healthy older adults, walking slower than 1 metre per second marks people more likely to have future health and mobility problems.  
  _n=3,047 (mean 74.2 y), ~4.9 y follow-up; <1.0 m/s = persistent limitation RR 2.20 (1.76-2.74), death RR 1.64 (1.14-2.37), hospitalization RR 1.48; 6 m course._  
  Supports: R3 mobility_decline; source of the 1.0 m/s high-risk cut-point · [https://doi.org/10.1111/j.1532-5415.2005.53501.x](https://doi.org/10.1111/j.1532-5415.2005.53501.x)
- **Perera et al., JAGS 2006** — For older adults, a small but real change in walking speed is about 0.05 m/s, and a bigger, clearly important change is about 0.10 m/s.  
  _Small meaningful change ~0.05 m/s gait speed (0.5 pt SPPB, 20 m 6MWD); substantial change ~0.10 m/s (1.0 pt SPPB, 50 m 6MWD)._  
  Supports: R3 mobility_decline; sets alert thresholds so tiny fluctuations don't trigger warnings · [https://doi.org/10.1111/j.1532-5415.2006.00701.x](https://doi.org/10.1111/j.1532-5415.2006.00701.x)
- **Hardy et al., JAGS 2007** — When an older person's walking speed gets better over a year, their chance of living longer improves too.  
  _n=439 aged 65+, 8-year follow-up; improvement of 0.1 m/s in usual gait speed over 1 year predicted substantially lower mortality._  
  Supports: R3 mobility_decline; shows gait-speed change is modifiable, supports improvement-goal messaging · [https://doi.org/10.1111/j.1532-5415.2007.01413.x](https://doi.org/10.1111/j.1532-5415.2007.01413.x)
- **Abellan van Kan et al., J Nutr Health Aging 2009 (IANA)** — Experts agree that usual walking speed on its own is a good, simple way to spot older people at risk of health problems.  
  _Expert task-force systematic review; usual-pace gait speed predicts disability, falls, hospitalization and death; ~0.8 and 1.0 m/s cited as risk cut-points; usable as single-item screen._  
  Supports: R3 mobility_decline; justifies gait speed alone as a lightweight screening signal · [https://doi.org/10.1007/s12603-009-0246-z](https://doi.org/10.1007/s12603-009-0246-z)
- **Studenski et al., JAMA 2011** — In older people, walking a little faster is linked to living longer, and even small gains in walking speed matter.  
  _Pooled 9 cohorts, n=34,485 aged 65+ (17,528 deaths); each 0.1 m/s higher gait speed = hazard ratio 0.88 (95% CI 0.87-0.90) for death._  
  Supports: R3 mobility_decline; anchor mortality study; justifies 0.1 m/s drift step and model target gait_speed_trend · [https://doi.org/10.1001/jama.2010.1923](https://doi.org/10.1001/jama.2010.1923)
- **Middleton et al., J Aging Phys Act 2015** — Walking speed is such a strong, reliable health measure that it is called the sixth vital sign, like blood pressure or heart rate.  
  _Review; community-ambulation bands ~0.4-0.8 m/s (limited) and >0.8 m/s (full community ambulator); summarizes minimal detectable change and outcome-linked thresholds._  
  Supports: R3 mobility_decline; frames walking speed as a headline vital-sign metric and cut-off bands · [https://doi.org/10.1123/japa.2013-0236](https://doi.org/10.1123/japa.2013-0236)
- **Jerome, Ko et al., Arch Gerontol Geriatr 2015 (BLSA)** — Even healthy older people can slow down over just a few years, and those who take longer, quicker steps are less likely to slow down.  
  _n=362 healthy older adults (mean 72.4 y), ~3.2 y follow-up; 23% had meaningful decline (>=0.05 m/s per year); longer stride and faster cadence protective; age alone not associated after adjusting gait mechanics._  
  Supports: R3 mobility_decline; defines >=0.05 m/s/year decline rate and stride_length/cadence metrics · [https://doi.org/10.1016/j.archger.2015.01.007](https://doi.org/10.1016/j.archger.2015.01.007)
- **Schrack et al., J Gerontol A 2016 (BLSA)** — As walking becomes harder work and uses more energy for an older person, their walking speed tends to drop faster over time.  
  _Baltimore Longitudinal Study of Aging, ages 40-97; higher energetic cost of walking linked to greater risk of becoming slow (<1.0 m/s) and steeper gait-speed decline; indirect calorimetry, 6 m course._  
  Supports: R3 mobility_decline; mechanism of age-related decline, reinforces <1.0 m/s threshold (BLSA) · [https://doi.org/10.1093/gerona/glw002](https://doi.org/10.1093/gerona/glw002)
- **Pavasini et al., BMC Medicine 2016** — Pooling many studies confirms that lower scores on a simple movement test go hand in hand with a higher chance of dying.  
  _Meta-analysis of 24 studies stratifying by SPPB groups 0-3, 4-6, 7-9, 10-12; lower SPPB consistently associated with markedly higher all-cause mortality._  
  Supports: R3 mobility_decline; meta-analytic evidence backing SPPB feature and mobility risk scoring · [https://doi.org/10.1186/s12916-016-0763-7](https://doi.org/10.1186/s12916-016-0763-7)
- **Feehan et al., JMIR mHealth uHealth 2018** — Fitbit step counts are usually close in calm walking tests but tend to slightly under-count, and get less reliable in everyday life.  
  _Review of 67 studies; within +/-3% of true steps ~50% of the time in controlled conditions, tendency to under-count; accuracy drops in free-living and at slow speeds._  
  Supports: R3 mobility; treat low daily step totals as a confidence band not an exact value · [https://doi.org/10.2196/10527](https://doi.org/10.2196/10527)
- **Cruz-Jentoft et al., Age and Ageing 2019 (EWGSOP2)** — European experts agree that walking slower than a set speed is a sign of severe muscle loss (sarcopenia) in older people.  
  _Consensus severity cut-offs: gait speed <=0.8 m/s, SPPB <=8 points, TUG >=20 s, or 400 m walk non-completion / >=6 min._  
  Supports: R3 mobility_decline + sarcopenia flag; source of 0.8 m/s clinical threshold · [https://doi.org/10.1093/ageing/afy169](https://doi.org/10.1093/ageing/afy169)
- **Saint-Maurice et al., JAMA 2020** — Taking more steps a day is linked to living longer, and how many steps matters far more than how fast you walk.  
  _NHANES accelerometer cohort n=4,840 adults >=40y; 1,165 deaths over ~10.1y; vs 4,000 steps/day, 8,000 = 51% lower and 12,000 = 65% lower all-cause mortality; step intensity not significant after adjusting for total steps._  
  Supports: R3 mobility; step-volume activity feature (volume over cadence) · [https://doi.org/10.1001/jama.2020.1382](https://doi.org/10.1001/jama.2020.1382)
- **Fuller et al., JMIR mHealth uHealth 2020** — Across many brands, watches count steps quite well but are less good at guessing how many calories you burn.  
  _Systematic review of 158 publications; Apple/Samsung best for steps; Apple/Fitbit/Garmin accurate ~50% of time for steps; no brand within acceptable limits for energy expenditure._  
  Supports: R3 mobility (step trust) and R8 adherence; flags energy expenditure as low-trust · [https://doi.org/10.2196/18694](https://doi.org/10.2196/18694)
- **Paluch et al., Lancet Public Health 2022** — Walking more steps each day lowers your chance of dying early, but you don't need 10,000, especially if you are older.  
  _Harmonised meta-analysis of 15 cohorts (~47,471 adults); mortality benefit plateaued ~6,000-8,000 steps/day for adults >=60 and ~8,000-10,000 for adults <60._  
  Supports: R3 mobility; step-count activity feature thresholds · [https://doi.org/10.1016/S2468-2667(21)00302-9](https://doi.org/10.1016/S2468-2667(21)00302-9)
- **Del Pozo Cruz et al., JAMA Internal Medicine 2022** — People who walk more each day, up to about 10,000 steps, are less likely to get cancer or heart disease or to die early, and a brisker pace adds a little more.  
  _Prospective device-measured UK Biobank cohort n=78,500 adults 40-79 (median 7y follow-up); more steps/day (up to ~10,000) lower all-cause, cancer and CVD mortality/incidence; higher peak-30 cadence = extra risk reduction._  
  Supports: R3 mobility; steps + cadence activity feature · [https://doi.org/10.1001/jamainternmed.2022.4000](https://doi.org/10.1001/jamainternmed.2022.4000)
- **Albites-Sanabria et al., npj Aging 2025 (InCHIANTI)** — This study measured how much and how fast older people really walk in daily life, giving normal reference numbers to compare a person against.  
  _n=200 aged 65-94 (mean 79.5+/-6.8), one week real-world walking via Mobilise-D; ~1.6+/-0.7 h/day, 8524.8+/-3659.1 steps/day, real-world speed 0.64+/-0.07 m/s (short bouts), 0.79+/-0.11 m/s (long bouts)_  
  Supports: R7 fall_risk and R3 mobility - real-world reference distributions for daily steps and walking speed to set baselines / detect drift · [https://doi.org/10.1038/s41514-025-00245-w](https://doi.org/10.1038/s41514-025-00245-w)
- **Erturk, Kamran, Abbaspourazad et al., arXiv 2025 (Behavioral FM)** — Modeling higher-level behavior from a watch (activity, mobility) predicts health better than modeling the raw sensor squiggles, and is cheaper to run.  
  _2.5B hours of wearable data from 162,000 people; evaluated on 57 health tasks; best on behavior-driven tasks like sleep, improves further with raw-sensor data._  
  Supports: Model-target design (use derived behavioral metrics on the 2s path); R3 mobility, R5 sleep; why-now · [https://arxiv.org/abs/2507.00191](https://arxiv.org/abs/2507.00191)

## R4 — Recovery / burnout (HRV)  (22)

- **Tsuji et al., Circulation 1994** — In older people, having lower heart-rate-variability was linked to a higher chance of dying over the next few years.  
  _n=736 elderly (mean age 72), 2-hour ECG, 4-year follow-up, 74 deaths; ~1.5x higher death hazard per 1-SD lower SDNN (HR approx 1.47)._  
  Supports: R4 credibility: HRV is a genuine health/mortality signal; citation shown to users · [https://doi.org/10.1161/01.CIR.90.2.878](https://doi.org/10.1161/01.CIR.90.2.878)
- **Dekker et al., Circulation 2000** — In a very large group of middle-aged adults, those with the lowest heart-rate-variability were more likely to later get heart disease and to die.  
  _n=14,672 aged 45-65 (case-cohort), 2-minute rhythm strip; 395 incident CHD, 443 deaths; lowest HRV tertile had elevated CHD and all-cause death risk independent of other factors._  
  Supports: R4 for general (non-athlete) population: low HRV as early warning · [https://doi.org/10.1161/01.cir.102.11.1239](https://doi.org/10.1161/01.cir.102.11.1239)
- **Kiviniemi et al., Eur J Appl Physiol 2007** — People who let their morning heart-rate-variability decide whether to train hard or rest got fitter than people on a fixed plan.  
  _Randomised, n=26 men (HRV-guided 9, predefined 8, control 9), 4-week running program; HRV-guided group improved VO2max/peak treadmill velocity._  
  Supports: R4 recovery/burnout: ease training when HRV drifts below rolling baseline; HRV-guided training · [https://doi.org/10.1007/s00421-007-0552-2](https://doi.org/10.1007/s00421-007-0552-2)
- **Nunan et al., Pacing Clin Electrophysiol 2010** — This big review collected the normal heart-rate-variability numbers from many studies so we can tell if one person's reading is high or low for a healthy adult.  
  _44 studies pooled, n=21,438; reference means for SDNN, RMSSD, LF, HF; men higher SDNN/RMSSD/LF-HF than women; very large between-person spread._  
  Supports: HRV feature reference ranges / normalisation used across R4 and all HRV features · [https://doi.org/10.1111/j.1540-8159.2010.02841.x](https://doi.org/10.1111/j.1540-8159.2010.02841.x)
- **Kemp et al., Biol Psychiatry 2010** — People with depression tend to have less variation between their heartbeats, and the more severe the depression the smaller that variation.  
  _18 studies, 673 depressed vs 407 healthy; lower HRV in depression (HF Hedges' g -0.29, time-domain g -0.30, both p<.001); severity correlated with lower HRV (r -0.35, p<.001)._  
  Supports: R4 recovery-burnout + depression context: links low HRV to low mood. · [https://doi.org/10.1016/j.biopsych.2009.12.012](https://doi.org/10.1016/j.biopsych.2009.12.012)
- **Plews et al., Eur J Appl Physiol 2012** — In a triathlete heading for burnout, the smoothed 7-day heart-rate-variability trend fell and became jumpier before things went wrong.  
  _Case comparison, 2 elite triathletes, 77 days; 7-day rolling Ln RMSSD declined toward a poor race and NFOR diagnosis; coefficient of variation of the rolling average rose in the NFOR athlete, stable in control._  
  Supports: R4 + HRV features: origin of 7-day rolling mean AND its coefficient of variation as early-warning signals · [https://doi.org/10.1007/s00421-012-2354-4](https://doi.org/10.1007/s00421-012-2354-4)
- **Le Meur et al., Med Sci Sports Exerc 2013** — When athletes were pushed into short-term overtraining their performance dropped but their resting heart-rate-variability actually went up.  
  _n=21 male triathletes (13 intensified, 8 normal), 5 weeks; intensified group became functionally overreached with ~ -9% performance drop and increased vagal HRV during overload._  
  Supports: R4: HRV rising can also signal trouble (functional overreaching), not just drops · [https://doi.org/10.1249/MSS.0b013e3182980125](https://doi.org/10.1249/MSS.0b013e3182980125)
- **Vesterinen et al., Med Sci Sports Exerc 2016** — Runners who used daily heart-rate-variability to time their hard sessions improved as much or more while doing fewer hard workouts.  
  _n=40 recreational runners, 8-week block; threshold = baseline mean LnRMSSD +/-0.5xSD; HRV-guided group improved endurance (3000-m/VO2max) with fewer high-intensity sessions._  
  Supports: R4: validates personal LnRMSSD baseline +/- half-SD band as the drift trigger · [https://doi.org/10.1249/MSS.0000000000000910](https://doi.org/10.1249/MSS.0000000000000910)
- **Kajaia et al., Georgian Med News 2017** — Athletes who were burnt out or overtrained had lower heart-rate-variability and a stressed nervous-system pattern versus healthy trained athletes.  
  _n=43 NFO/OTS vs 40 trained non-NFO/OTS vs 35 sedentary; NFO/OTS showed lower HRV, lower vagal influence, higher sympathetic control; 67% of OTS had total autonomic dystonia._  
  Supports: R4: severe/chronic overtraining shows HRV DOWN with sympathetic dominance (complements Le Meur) · [https://pubmed.ncbi.nlm.nih.gov/28480859/](https://pubmed.ncbi.nlm.nih.gov/28480859/)
- **Kim et al., Psychiatry Investig 2018** — When people are stressed, the gaps between their heartbeats get more even, which is a reliable sign the body's calming nerve has switched down.  
  _Meta-analysis/review of 37 studies; stress consistently lowers parasympathetic (vagal) HRV (high-frequency down, low-frequency up); supports HRV as an objective stress marker._  
  Supports: R4 recovery-burnout: core evidence that falling HRV reflects rising stress/autonomic load. · [https://doi.org/10.30773/pi.2017.08.17](https://doi.org/10.30773/pi.2017.08.17)
- **Schmalenberger et al., J Clin Med 2020** — After ovulation the hormone progesterone rises, and that is what makes the calming 'rest and recover' heart signal dip in the second half of the cycle.  
  _Two within-person studies (n=40 and n=50) with hormone assays; higher-than-usual progesterone predicted lower vagally-mediated HRV within a person; HRV lowest mid-luteal; no significant estradiol effect._  
  Supports: R6 mechanism and R4 — explains normal luteal HRV drop so recovery/burnout logic adjusts for cycle phase before flagging. · [https://doi.org/10.3390/jcm9030617](https://doi.org/10.3390/jcm9030617)
- **Bellenger et al., Front Physiol 2021** — After a very hard training block, runners' post-exercise heart-rate-variability rose while their race times worsened, then bounced back after an easy week.  
  _n=11 male runners; post-exercise RMSSD rose at heavy training (ES 0.65, p=0.06); 5-km slower during overload then supercompensated after 10-day taper (p<0.001); within-person r=0.47 (p=0.03)._  
  Supports: R4: use post-exercise/recovery HRV, not only resting, to catch overreaching · [https://doi.org/10.3389/fphys.2020.614765](https://doi.org/10.3389/fphys.2020.614765)
- **Manresa-Rocamora et al., Scand J Med Sci Sports 2021** — Pulling many studies together, a single day's heart-rate-variability was a poor overtraining alarm but a whole-week average worked much better.  
  _Meta-analysis; single resting vagal HRV did not detect overreaching (SMD approx -0.01); weekly-averaged HRV rose moderately in overreached athletes (ES 0.81); HR-recovery indices also more sensitive._  
  Supports: R4 + HRV feature design: use the 7-day rolling average, not single-night value, as trigger · [https://doi.org/10.1111/sms.13932](https://doi.org/10.1111/sms.13932)
- **Rykov et al., JMIR mHealth uHealth 2021** — Using only wrist-wearable data like activity, heart rate and sleep, a computer model could pick out people at higher risk of depression about 8 times out of 10.  
  _267 working adults, Fitbit Charge 2 ~2 weeks, PHQ-9; best model (contrasted subsample) AUC 0.80, sensitivity 82%, specificity 78%, accuracy 80%; weaker across whole sample._  
  Supports: R4 + depression-detection model target: wearable features can screen for depression, with honest accuracy bounds. · [https://doi.org/10.2196/24872](https://doi.org/10.2196/24872)
- **Altini & Kinnunen, Sensors 2021** — Adding heart, temperature and body-clock signals (not just movement) lets a finger ring guess the four sleep stages much better than movement alone.  
  _106 individuals, 440 nights, 3,444 hours paired PSG; sleep/wake accuracy 96% (full model) vs 94% (accelerometer only); 4-stage accuracy 79% (full) vs 57% (accelerometer only)._  
  Supports: R5 sleep-regularity and R4 recovery; validates temperature+HRV features for staging; why multi-signal beats motion-only · [https://pmc.ncbi.nlm.nih.gov/articles/PMC8271886/](https://pmc.ncbi.nlm.nih.gov/articles/PMC8271886/)
- **Miller et al., Sensors 2022** — In a sleep lab, six popular wearables were very good at knowing sleep from wake, and the best read overnight heart rate almost perfectly, but naming the exact sleep stage was harder.  
  _53 adults, PSG+ECG; Apple S6, Garmin FR245, Polar Vantage V, Oura Gen2, WHOOP 3.0, Somfit; sleep/wake 86-89%, 4-stage 50-65%; HR ICC up to 0.99 (WHOOP bias 0.7 bpm); HRV RMSSD ICC up to 0.99 (WHOOP bias 4.7 ms)._  
  Supports: R4 recovery-burnout (overnight HR/HRV trustworthy) and R5 sleep-regularity (trust total sleep over per-stage) · [https://pmc.ncbi.nlm.nih.gov/articles/PMC9412437/](https://pmc.ncbi.nlm.nih.gov/articles/PMC9412437/)
- **Narayanswamy et al., arXiv 2024 (Google LSM)** — Trained on a huge amount of watch data, an AI keeps getting better at filling in and predicting a person's body signals, the same bigger-data pattern seen in chatbots.  
  _Up to 40M hours of multimodal wearable data (HR, HRV, EDA, accelerometer, skin temperature, altimeter) from 165,090 people; up to 38% improvement over traditional imputation._  
  Supports: Model-target roadmap (multimodal physiological forecasting); R4 recovery, R6 temperature feasibility; why-now scaling · [https://arxiv.org/abs/2410.13638](https://arxiv.org/abs/2410.13638)
- **Living systematic review, Sports Medicine 2025 (wearable HRV across cycle)** — Across many wearable studies, women's rest-and-recover heart signal is usually higher early in the cycle and lower in the second half, but the exact pattern varies by person and device.  
  _Living systematic review of wearable-derived HRV; most studies show RMSSD/SDNN higher early cycle, lower in assumed luteal phase; frequency-domain metrics heterogeneous; PPG wearables noisier than ECG chest straps._  
  Supports: R6 and R4 — evidence base for cycle-phase HRV coupling and device-reliability caution for phase flagging from HRV. · [https://doi.org/10.1007/s40279-025-02388-y](https://doi.org/10.1007/s40279-025-02388-y)
- **Cosentino, Belyaeva, Liu et al., Nature Medicine 2025 (PH-LLM)** — A Gemini model taught to read numbers from watches and phones gave sleep and fitness advice that matched or beat human experts.  
  _Beat human experts on sleep-medicine (79% vs 76%) and fitness (88% vs 71%) exams; 857 real-world case studies; on par with experts for fitness._  
  Supports: Ask-why narrative generation + why-now pitch; R4 recovery and R5 sleep coaching · [https://doi.org/10.1038/s41591-025-03888-0](https://doi.org/10.1038/s41591-025-03888-0)
- **Wang et al., Transl Psychiatry 2025** — Across many mental-health conditions people tend to have lower heart-rate variability, but each condition has its own pattern, so low HRV is a warning sign rather than a way to name an illness.  
  _Umbrella review: 21 systematic reviews, 53 meta-analyses, 442 studies, 34,625 participants; suggestive reduced HRV in PTSD (SMD -0.70), schizophrenia (RMSSD/HF SMD -0.93 to -0.97), somatic disorders (-0.46), dementia (-0.37)._  
  Supports: R4 recovery-burnout + broader mental-health context; justifies flagging trends not diagnoses. · [https://doi.org/10.1038/s41398-025-03339-x](https://doi.org/10.1038/s41398-025-03339-x)
- **NFBC1966 digital-phenotyping study, medRxiv 2025** — A person's daily movement and sleep pattern from wearable sensors gives a machine a fair but imperfect chance of spotting who has signs of depression or anxiety.  
  _2,810 adults (age 46), 14-day wrist+waist accelerometry, 54 features; random forest best: accuracy 66-72%, AUC 0.66-0.70 across BDI-II, GAD-7, HSCL-25; top features wake time, time in bed, bedtime, activity intensity, sedentary bouts._  
  Supports: R4 + depression/anxiety model target: large validation of wearable-only detection; realistic ~0.7 AUC expectation. · [https://doi.org/10.1101/2025.09.01.25334782](https://doi.org/10.1101/2025.09.01.25334782)
- **Dial et al., Physiol Rep 2025** — Popular sleep-tracking rings and watches measure overnight heart rate and heart-rate variability accurately enough to trust for spotting your own trends.  
  _13 adults, 536 nights vs ECG; resting HR Oura Gen 3/4 best (CCC 0.97-0.98, MAPE <2%), WHOOP CCC 0.91; HRV (RMSSD) Oura Gen 4 CCC 0.99 (MAPE 5.96%), WHOOP 0.94, Garmin 0.87, Polar 0.82._  
  Supports: Wearable-metric validation (resting HR, HRV) underpinning R4 recovery-burnout inputs. · [https://doi.org/10.14814/phy2.70527](https://doi.org/10.14814/phy2.70527)

## R5 — Sleep regularity  (17)

- **Cappuccio et al., SLEEP 2010** — Both very short and very long sleepers are more likely to die early than people who sleep around 7 to 8 hours.  
  _Meta-analysis of 16 studies, ~1.38 million participants, 112,566 deaths; short sleep RR 1.12 (95% CI 1.06-1.18), long sleep RR 1.30 (1.22-1.38) for all-cause mortality._  
  Supports: R5 sleep duration - classic evidence for a U-shaped duration-mortality curve; grounds too-little/too-much thresholds. · [https://doi.org/10.1093/sleep/33.5.585](https://doi.org/10.1093/sleep/33.5.585)
- **Cappuccio et al., Diabetes Care 2010** — People who regularly sleep too little or too much are more likely to develop type 2 diabetes.  
  _Meta-analysis, 10 studies, 107,756 participants, 3,586 incident diabetes cases; short sleep RR 1.28 (95% CI 1.03-1.60), long sleep RR 1.48 (1.13-1.96)._  
  Supports: R5 sleep duration and cardiometabolic - links abnormal sleep duration to incident type 2 diabetes. · [https://doi.org/10.2337/dc09-1124](https://doi.org/10.2337/dc09-1124)
- **Shan et al., Diabetes Care 2015** — The chance of getting type 2 diabetes is lowest at about 7 to 8 hours of sleep and rises the more your sleep drifts shorter or longer.  
  _Dose-response meta-analysis, 10 studies, 482,502 participants, 18,443 diabetes cases; below 7h RR 1.09 per 1h decrement (95% CI 1.04-1.15), above 8h RR 1.14 per 1h increment (1.03-1.26)._  
  Supports: R5 sleep duration - per-hour diabetes risk slope complementing the mortality dose-response. · [https://doi.org/10.2337/dc14-2073](https://doi.org/10.2337/dc14-2073)
- **Wong et al., J Clin Endocrinol Metab 2015** — People whose sleep is much later on days off than on workdays, a kind of self-inflicted jet lag, tend to have worse cholesterol, more body fat and higher blood-sugar problems.  
  _n=447 non-shift-working adults (aged 30-54); greater social jet lag associated with worse HDL, higher triglycerides, larger waist/BMI, higher fasting insulin and HOMA-IR, independent of sleep duration._  
  Supports: R5 sleep_regularity/timing - weekday-weekend timing shift from wearables is itself a cardiometabolic risk marker. · [https://doi.org/10.1210/jc.2015-2923](https://doi.org/10.1210/jc.2015-2923)
- **Shen et al., Scientific Reports 2016** — Sleeping much more than 7 hours a day is linked to a sharply higher chance of dying, while sleeping a bit less raises risk only slightly.  
  _Meta-analysis (nighttime sleep: ~1.53 million participants, 35 articles); vs 7h all-cause mortality RR 1.07 (4h), 1.37 (10h), 1.55 (11h); 24-hour sleep RR up to 1.84 at 11h._  
  Supports: R5 sleep duration - reinforces asymmetry that long sleep is a stronger red flag than short sleep. · [https://doi.org/10.1038/srep21480](https://doi.org/10.1038/srep21480)
- **Phillips et al., Scientific Reports 2017** — People who sleep and wake at very different times each day tend to have a later body clock and worse grades than people with steady sleep times.  
  _n=61 undergraduates over 30 days; introduces the Sleep Regularity Index (SRI, 0-100 scale); SRI vs academic performance r=0.37, p<0.004; melatonin onset ~2.5h later in most-irregular vs most-regular quintile (p<0.003)._  
  Supports: R5 sleep_regularity - defines and validates the SRI metric Beacon uses; foundational reference for the rule. · [https://doi.org/10.1038/s41598-017-03171-4](https://doi.org/10.1038/s41598-017-03171-4)
- **Yin et al., J Am Heart Assoc 2017** — The risk of dying or having heart problems is lowest at about 7 hours of sleep and rises the further you drift from that, especially toward longer sleep.  
  _Dose-response meta-analysis, 74 studies, ~3.3 million participants; below 7h RR 1.06 per 1h decrement (95% CI 1.04-1.07), above 7h RR 1.13 per 1h increment (1.11-1.15) for all-cause mortality._  
  Supports: R5 sleep duration - quantifies per-hour slope around the 7h optimum for scaling the duration-deviation score. · [https://doi.org/10.1161/JAHA.117.005947](https://doi.org/10.1161/JAHA.117.005947)
- **Lyall et al., Lancet Psychiatry 2018** — People whose daily rest-and-activity rhythm is weak or blurry are more likely to have low mood, mood swings and lower wellbeing.  
  _91,105 participants, 7-day accelerometry; each quintile drop in circadian relative amplitude raised depression odds 6% (OR 1.06, 95% CI 1.04-1.08) and bipolar 11% (OR 1.11, 1.03-1.20)._  
  Supports: R5 sleep-regularity + circadian-disruption narrative; largest objective rest-activity vs mood study. · [https://doi.org/10.1016/S2215-0366(18)30139-1](https://doi.org/10.1016/S2215-0366(18)30139-1)
- **Sabia et al., Nature Communications 2021** — People who regularly slept 6 hours or less in their 50s and 60s were about 30% more likely to develop dementia decades later than those who slept around 7 hours.  
  _n=7,959 (Whitehall II), 521 dementia cases, 25y follow-up; sleep <=6h vs 7h at age 50 HR 1.22 (95% CI 1.01-1.48), at 60 HR 1.37 (1.10-1.72), persistent short sleep HR 1.30 (1.00-1.69)._  
  Supports: R5 sleep duration - long-horizon evidence linking chronic short sleep to dementia; supports gentle duration guidance. · [https://doi.org/10.1038/s41467-021-22354-2](https://doi.org/10.1038/s41467-021-22354-2)
- **Fang et al., npj Digit Med 2021** — When trainee doctors' sleep and wake times jumped around from day to day, they felt worse the next day and showed more signs of depression over the year.  
  _2,115 medical interns, wearable sleep + app mood + PHQ-9; greater variability in total sleep time and wake time predicted more depressive symptoms, similar in size to mean sleep duration's effect._  
  Supports: R5 sleep-regularity: wearable, real-world evidence that day-to-day sleep variability drives mood/depression. · [https://doi.org/10.1038/s41746-021-00400-z](https://doi.org/10.1038/s41746-021-00400-z)
- **Windred et al., SLEEP 2023** — People with the steadiest sleep timing were much less likely to die over the next few years than people with the most irregular sleep, and steadiness mattered more than sleep length.  
  _n=60,977 UK Biobank adults, accelerometer, 1,859 deaths over ~6.3y; top 4 SRI quintiles vs lowest: 20-48% lower all-cause mortality, 16-39% lower cancer, 22-57% lower cardiometabolic; SRI stronger predictor than sleep duration._  
  Supports: R5 sleep_regularity - headline evidence that SRI predicts mortality; grounds the SRI-based risk flag. · [https://doi.org/10.1093/sleep/zsad253](https://doi.org/10.1093/sleep/zsad253)
- **Cribb et al., eLife 2023** — A second large study of the same UK data confirmed that very irregular sleepers were about 50% more likely to die during follow-up than typical sleepers.  
  _n=88,975 UK Biobank, 3,010 deaths over median 7.1y; vs median SRI (61), 5th-percentile SRI (41) all-cause mortality HR 1.53 (95% CI 1.41-1.66), CVD HR 1.88 (1.61-2.21), cancer HR 1.36 (1.22-1.53)._  
  Supports: R5 sleep_regularity - independent replication of the SRI-mortality link. · [https://doi.org/10.7554/eLife.88359](https://doi.org/10.7554/eLife.88359)
- **Robbins et al., Sensors 2024** — Popular rings and watches are very good at telling whether you are asleep or awake, but only fair-to-good at guessing which sleep stage you are in.  
  _n=35 healthy adults vs polysomnography; sleep-vs-wake sensitivity >=95% all devices; sleep-stage sensitivity 50-86% (Oura 76.0-79.5%, Fitbit 61.7-78.0%, Apple 50.5-86.1%); 4-stage kappa Oura 0.65, Apple 0.60, Fitbit 0.55._  
  Supports: Wearable-metric trust / R5 - sets accuracy bounds: trust total sleep time and sleep/wake, treat device deep/REM percentages cautiously. · [https://doi.org/10.3390/s24206532](https://doi.org/10.3390/s24206532)
- **Windred et al., SLEEP 2024** — Going to sleep and waking at about the same times every day is linked to living longer, and a steady schedule matters even more than how many hours you sleep.  
  _60,977 UK Biobank adults, ~10M hours accelerometer, 6.3yr follow-up; most-regular sleepers had 20-48% lower all-cause, 16-39% lower cardiometabolic, 22-39% lower cancer mortality; SRI beat sleep duration as a predictor._  
  Supports: R5 sleep-regularity: headline evidence grounding Beacon's Sleep Regularity Index metric. · [https://doi.org/10.1093/sleep/zsad253](https://doi.org/10.1093/sleep/zsad253)
- **Svensson et al., Sleep Medicine 2024** — A large multi-night study found the Oura ring is very good at telling sleep from wake and matches lab sleep tests well overall, though less sure of the exact stage.  
  _96 participants (ages 20-70), 421,045 epochs, multi-night PSG; sleep detection sensitivity 94.4-94.5%, specificity 73.0-74.6%, accuracy 91.7-91.8%; stage accuracy 75.5% (light) to 90.6% (REM); ring-to-ring reliability 94.8%._  
  Supports: R5 sleep-regularity; trust total sleep and sleep/wake timing, hedge per-stage labels in technical_detail · [https://doi.org/10.1016/j.sleep.2024.01.020](https://doi.org/10.1016/j.sleep.2024.01.020)
- **Li et al., Psychol Med 2025** — People who sleep on a regular schedule are much less likely to develop depression or anxiety later, and a regular routine helps even if you already get enough hours.  
  _79,666 UK Biobank adults free of depression/anxiety at baseline; regular vs irregular: depression HR 0.62 (95% CI 0.52-0.73), anxiety HR 0.67 (0.58-0.77); adequate-but-irregular sleepers still raised risk (depression HR 1.48)._  
  Supports: R5 sleep-regularity: prospective link from irregular sleep to future depression/anxiety. · [https://doi.org/10.1017/S0033291725101281](https://doi.org/10.1017/S0033291725101281)
- **Khan et al., OTO Open 2025** — Pooling several studies, the Oura ring's total sleep time and time in each stage matched proper sleep tests closely, with no meaningful difference.  
  _6 studies, 388 participants vs PSG/actigraphy; total sleep time mean difference -2.97 min (95% CI -10.27 to +4.33, P=.42); deep +1.39 (P=.82), light -4.27 (P=.68), REM -3.89 (P=.57), none significant._  
  Supports: R5 sleep-regularity; strengthens confidence in Oura total-sleep and stage-duration model inputs · [https://pmc.ncbi.nlm.nih.gov/articles/PMC12602993/](https://pmc.ncbi.nlm.nih.gov/articles/PMC12602993/)

## R6 — Women's health (cycle / temperature)  (6)

- **Maijala et al., BMC Women's Health 2019** — A smart ring measuring finger warmth during sleep could tell when a woman was in the second half of her cycle and roughly when she had ovulated.  
  _n=22 women; luteal nocturnal skin temp 0.30 °C (SD 0.12) higher than follicular (p<0.001); menstruation detected 71.9-86.5% sensitivity; best ovulation algorithm 83.3% sensitivity in a -3 to +2 day window; 21/22 met 0.15 °C biphasic threshold._  
  Supports: R6 cycle_phase_shift — validates Oura nocturnal-skin-temperature signal; 0.15 °C / ~0.3 °C luteal rise as rule threshold; cycle-phase model target. · [https://doi.org/10.1186/s12905-019-0844-9](https://doi.org/10.1186/s12905-019-0844-9)
- **Zhu et al., JMIR 2021** — Measuring skin warmth all night is better at catching the moment of ovulation than one temperature reading each morning.  
  _193 cycles from 57 women; continuous wrist skin temp ovulation sensitivity 0.62 (95% CI 0.55-0.70) vs basal body temp 0.23 (0.17-0.30), p<0.001; PPV 86.2% vs 84.8%._  
  Supports: R6 — justifies relying on continuous nocturnal skin temperature over spot BBT; sets sensitivity expectation for ovulation model target. · [https://doi.org/10.2196/20710](https://doi.org/10.2196/20710)
- **Niggli et al., Sensors 2023** — In thousands of real users, a wrist device pinpointed the day of ovulation almost as reliably as a urine hormone test.  
  _61 trial participants/205 cycles plus 3,268 real-world users/6,081 cycles vs urinary LH; retrospective accuracy 0.93 (trial), 0.91 (real-world); sensitivity 0.80/0.77, specificity 0.95/0.94; mean timing error 0.31 days._  
  Supports: R6 — large real-world validation that wearable temperature/cardio signals localize ovulation; supports phase-shift model at scale. · [https://doi.org/10.3390/s23249730](https://doi.org/10.3390/s23249730)
- **Gombert-Labedens et al., J Biol Rhythms 2024** — A wave-shaped pattern in the ring's nightly temperature matched home ovulation tests about 8 times out of 10, and a smooth curve fit the data better than a simple on/off step.  
  _n=120 women (18-52); temperature-oscillation vs LH-surge agreement 82% (111 adherent); cosinor curve model fit better than square-wave/biphasic (p=0.022); menses ~7.05 days (SD 3.27) after temperature peak._  
  Supports: R6 — validates the cosinor curve-fitting method (r²>0.25 threshold) on Oura temperature to place cycle phase. · [https://doi.org/10.1177/07487304241247893](https://doi.org/10.1177/07487304241247893)
- **Alzueta et al., J Biol Rhythms 2024** — The cycle's temperature and heart-rate rhythm still shows up in women in their 40s and 50s, though their fingers run a little warmer overall and their recovery signal sits lower.  
  _n=96 (56 young 18-35; 40 midlife 42-55); midlife higher temperature mesor (p=0.03), same period/amplitude; HR rose in ovulatory/luteal vs menses (p<0.01); midlife consistently lower RMSSD (p<0.01); no cycle change in Oura sleep metrics._  
  Supports: R6 and perimenopause — phase-shift rule still applies in midlife but baselines shift, so thresholds must be personalized by age/life-stage. · [https://doi.org/10.1177/07487304241265018](https://doi.org/10.1177/07487304241265018)
- **npj Digital Medicine 2026 (wearable menstrual cycle)** — Looking at more than a million nights of ring and watch data, researchers confirmed heart rate and temperature swing across the cycle, and that the swing is bigger for women with longer or more variable cycles.  
  _1.2 million days from 2,596 women, 42,759 cycles; nightly RHR, HRV, respiratory rate, skin temperature, SpO2; average cycle 28.4 ± 2.4 days; cycle length strongly associated with size of cardiorespiratory variation; larger variability with 6 vs 8 h sleep._  
  Supports: R6 — population-scale confirmation of temperature/RHR cycle signal; cycle-length and sleep as covariates in the phase-shift detector. · [https://doi.org/10.1038/s41746-026-02799-9](https://doi.org/10.1038/s41746-026-02799-9)

## R7 — Fall risk (gait quality)  (10)

- **Hausdorff et al., Arch Phys Med Rehabil 2001** — Older adults whose stride timing was more uneven were much more likely to fall in the next year, even when their strength and balance looked fine.  
  _n=52 aged >=70, 12-mo prospective, ~40% fell; stride-time variability 106+/-30 ms in future fallers vs 49+/-4 ms in non-fallers (p<.04); predicted falls (p<.05); strength/balance/speed did not differentiate_  
  Supports: R7 fall_risk - foundational evidence that stride/step-time variability is an independent fall predictor · [https://doi.org/10.1053/apmr.2001.24893](https://doi.org/10.1053/apmr.2001.24893)
- **Verghese et al., J Gerontol A 2009** — Older adults who spend longer with both feet on the ground and whose steps vary a lot from stride to stride are more likely to fall later.  
  _n=597 aged >=70, 20-mo follow-up, 38% fell; double-support phase per 10% increase RR 1.165 (95% CI 1.026-1.321); stride-length variability RR 1.076 (1.030-1.111); slow gait <=70cm/s RR 1.540 (1.095-2.150)_  
  Supports: R7 fall_risk - justifies double-support time and stride/step variability as features; variability > mean · [https://doi.org/10.1093/gerona/glp033](https://doi.org/10.1093/gerona/glp033)
- **Callisaya et al., Age Ageing 2011** — In a whole-population sample of older adults, those whose step length and two-feet-down time changed most from step to step were more likely to fall more than once.  
  _n=412 aged 60-86, population-based, 12-mo prospective; step-length and double-support variability linearly associated with multiple falls (P=0.04); non-linear for gait speed (P=0.002), cadence (P=0.004); no gait measure predicted single falls_  
  Supports: R7 fall_risk - population-level confirmation that double-support and step-length variability predict recurrent falls · [https://doi.org/10.1093/ageing/afr055](https://doi.org/10.1093/ageing/afr055)
- **Montero-Odasso et al., Arch Phys Med Rehabil 2012** — When older people with early memory problems walked while doing a thinking task, their steps became much more uneven - a known warning sign for falls.  
  _n=68 (43 mild cognitive impairment, 25 controls); gait variability rose with dual-task complexity (P=.016); larger increase in MCI (2.68-9.84%) vs controls (1.86-3.74%), between-group P=.041, exceeding walking-speed change_  
  Supports: R7 fall_risk - supports gait-variability CV as a stability marker; links gait instability to cognition · [https://doi.org/10.1016/j.apmr.2011.08.026](https://doi.org/10.1016/j.apmr.2011.08.026)
- **Barry et al., BMC Geriatr 2014 (Timed Up and Go meta-analysis)** — The popular stand-up-and-walk timing test is good at confirming high fall risk but misses most people who go on to fall, so it should not be used on its own.  
  _Systematic review of 25 studies, meta-analysis of 10 (2,314 patients); at >=13.5s cutoff pooled sensitivity 0.31-0.32 (95% CI 0.13-0.57), specificity 0.73-0.74 (0.51-0.88)_  
  Supports: R7 fall_risk - cautions against a single-number cutoff; supports Beacon multi-signal approach · [https://doi.org/10.1186/1471-2318-14-14](https://doi.org/10.1186/1471-2318-14-14)
- **Chen et al., Sensors 2022** — Small movement sensors can judge fall risk, and they work best when worn near the middle of the body (lower back or waist).  
  _Review of 25 studies; accuracy 57-90%, sensitivity 43-93%, specificity 54.5-100%; IMUs in ~80%, mostly ~100 Hz; lumbar/waist (center of mass) placement outperformed sternum/neck_  
  Supports: R7 fall_risk - justifies phone-at-waist / lower-back accelerometry as the strongest signal source · [https://doi.org/10.3390/s22186752](https://doi.org/10.3390/s22186752)
- **Apple Inc., iPhone Mobility Metrics white paper 2022** — Apple checked that the iPhone's walking measurements - speed, step length, time with both feet down, and left/right evenness - match a lab gait mat, so the Health app numbers can be trusted for trends.  
  _In-lab validation vs ProtoKinetics Zeno Walkway pressure mat; validated step count, walking speed, step length, double support time, walking asymmetry; multi-cohort, up to 2 visits >=8 wks apart; Cohort B knee brace simulated impairment; independent 2023 lab work found iPhone underestimates double-support time and asymmetry_  
  Supports: R7 fall_risk - primary validation source for the four iPhone gait metrics Beacon consumes (double-support time, walking asymmetry) · [https://www.apple.com/healthcare/docs/site/Measuring_Walking_Quality_Through_iPhone_Mobility_Metrics.pdf](https://www.apple.com/healthcare/docs/site/Measuring_Walking_Quality_Through_iPhone_Mobility_Metrics.pdf)
- **Truslow et al., npj Digit Med 2024 (Apple Heart & Movement Study)** — This is the giant Apple study using iPhone and Apple Watch from hundreds of thousands of people that the Walking Steadiness fall-risk feature was built and checked on.  
  _Longitudinal app cohort; enrolment goal up to 500,000, reported >278,000 participants with up to 5 yrs data; mean age 39.3+/-13.1, 74% male at birth, 72% White; passive Watch/iPhone sensor + survey + health data_  
  Supports: R7 fall_risk (provenance) - peer-reviewed cohort behind Apple Walking Steadiness and iPhone mobility metrics; user-facing citation · [https://doi.org/10.1038/s41746-024-01187-5](https://doi.org/10.1038/s41746-024-01187-5)
- **Kim et al., Sci Rep 2025** — Older adults at risk of falling wobbled more side-to-side when walking, and the wobble stood out even more when they sped up.  
  _n=303 (136 fall-risk, 167 not; mean ages 81.0 vs 78.9); step-width CV at +20% speed 27.22%+/-12.14 vs 14.61%+/-4.95 (p<0.001); Wilks' lambda 0.697 for step-width CV, better than gait velocity 0.827_  
  Supports: R7 fall_risk - adds step-width (lateral) variability feature; supports a walk-faster challenge test · [https://doi.org/10.1038/s41598-025-02128-2](https://doi.org/10.1038/s41598-025-02128-2)
- **Mou et al., Front Public Health 2026** — Pooling many studies, wearable devices are quite good at spotting who will fall, though they still miss about half of future fallers.  
  _Meta-analysis of 20 studies; pooled AUC 0.85 (95% CI 0.81-0.88), sensitivity 0.55 (0.42-0.67), specificity 0.89 (0.84-0.93); ML models best (AUC 0.90)_  
  Supports: R7 fall_risk model target - realistic performance benchmark (AUC ~0.85, high specificity, modest sensitivity) · [https://doi.org/10.3389/fpubh.2026.1778750](https://doi.org/10.3389/fpubh.2026.1778750)

## R8 — Adherence / engagement  (6)

- **Sabate (ed.), WHO 2003 (Adherence to Long-Term Therapies)** — Around the world only about half of people with long-term illnesses take their medicine the way they should, so helping people stick with treatment is one of the biggest wins in health.  
  _Landmark figure: adherence to long-term therapy in developed countries averages ~50% (lower in developing countries); introduces the five-dimension adherence framework._  
  Supports: R8 adherence headline statistic and framework underpinning Beacon's whole adherence rationale. · [https://www.paho.org/sites/default/files/WHO-Adherence-Long-Term-Therapies-Eng-2003.pdf](https://www.paho.org/sites/default/files/WHO-Adherence-Long-Term-Therapies-Eng-2003.pdf)
- **Eysenbach, JMIR 2005 (Law of Attrition)** — In almost every online health program a large share of people stop using it before the end, so we should expect drop-off and design for it.  
  _Foundational viewpoint (no cohort n); field-standard reference defining the 'law of attrition' and calling for a science of eHealth non-usage/drop-off._  
  Supports: R8 adherence framing; digital-engagement/attrition model target; justifies proactive check-in calls. · [https://doi.org/10.2196/jmir.7.1.e11](https://doi.org/10.2196/jmir.7.1.e11)
- **Fleming et al., JMIR 2018 (Beyond the Trial)** — When mental-health self-help apps are used in the real world, not a study, far fewer people keep using them than in the trials that tested them.  
  _11 articles, 7 interventions; minimal use 21-88% of users, moderate use only 7-42%, sustained use/completion 0.5-28.6% vs trial completion 43-99%._  
  Supports: R8 adherence + digital-engagement/attrition; quantifies trial-vs-real-world drop-off Beacon's outreach counters. · [https://doi.org/10.2196/jmir.9275](https://doi.org/10.2196/jmir.9275)
- **Weiss et al., Patient Prefer Adherence 2020** — In everyday care about half of people prescribed a GLP-1 injection were still taking it properly after a year, and weekly shots were stuck with far better than daily ones.  
  _n=4,791 T2DM; adherent (PDC>=0.80) 50.9% at 12mo, 47.4% at 24mo; discontinued 47.7% at 12mo, 70.1% at 24mo; median time to discontinuation 406 days; weekly vs daily adherence 64.2% vs 43.8% at 12mo._  
  Supports: R8 adherence core real-world attrition numbers; dosing-frequency signal for personalisation. · [https://doi.org/10.2147/PPA.S277676](https://doi.org/10.2147/PPA.S277676)
- **Zhang et al., npj Digit Med 2023 (RADAR-MDD)** — In a two-year study using phone apps and a Fitbit, people stayed connected far longer through the wearable than through surveys, and the least-engaged group was the most unwell.  
  _n=614; at 43 weeks retention 67.6% (Fitbit passive), 54.6% (active surveys), 47.7% (passive phone); least-engaged cluster had PHQ-8 ~4 points higher._  
  Supports: Digital-engagement/attrition + wearable-metric grounding; supports using passive wearable data to keep users engaged and flagging disengagement as a risk signal (R8). · [https://doi.org/10.1038/s41746-023-00749-3](https://doi.org/10.1038/s41746-023-00749-3)
- **Merrill, Paruchuri et al., Nature Communications 2025 (PHIA)** — An AI agent that writes and runs its own code can answer tricky questions about your step, sleep and heart data, and refuses unsafe medical questions.  
  _84% accuracy on numerical questions; 83% favourable on open-ended; 4,000+ question benchmarks; 650-hour expert eval; refused diagnosis requests._  
  Supports: Agent architecture (code + retrieval over user metrics); ask-why grounding; safety-by-refusal (R8/general) · [https://doi.org/10.1038/s41467-025-67922-y](https://doi.org/10.1038/s41467-025-67922-y)

## Model targets · wearable validation · LLM-health · digital biomarkers  (14)

- **Wing et al., NEJM 2013 (Look AHEAD)** — A big program of diet and exercise helped people lose weight and get healthier numbers, but on its own it did not lower heart attacks and strokes over about ten years.  
  _n=5,145; median follow-up 9.6 years; no difference in primary CV composite (stopped for futility); post-hoc, losing >=10% body weight linked to lower CV risk (HR 0.80, 95% CI 0.65-0.99)._  
  Supports: Honest-limits grounding: lifestyle helps risk factors but Beacon must not promise it prevents heart events; realistic plan messaging. · [https://doi.org/10.1056/NEJMoa1212914](https://doi.org/10.1056/NEJMoa1212914)
- **Esco & Flatt, J Sports Sci Med 2014** — You don't need a full 5-minute reading: a 60-second heart-rate-variability sample gives almost the same recovery number.  
  _n=23 collegiate athletes; Ln RMSSD from 10/30/60-s vs 5-min criterion at rest and post-exercise; 60 s gave best agreement (largest ICC, tightest LOA) and was an acceptable substitute; agreement fell at 10-30 s._  
  Supports: HRV feature engineering: justifies accepting ~60-s morning/wearable HRV samples · [https://pubmed.ncbi.nlm.nih.gov/25177179/](https://pubmed.ncbi.nlm.nih.gov/25177179/)
- **Munoz et al., PLoS ONE 2015** — In thousands of adults, even very short recordings gave heart-rate-variability numbers that closely matched the standard longer reading.  
  _n=3,387 adults; SDNN and RMSSD from 10/30/120 s vs 240-300 s gold standard; RMSSD valid from ~10-60 s, SDNN from ~30 s; at 120 s RMSSD r approx 0.99 (bias 0.01), SDNN r approx 0.96._  
  Supports: HRV features: large-cohort backing for short resting HRV samples (complements Esco & Flatt) · [https://doi.org/10.1371/journal.pone.0138921](https://doi.org/10.1371/journal.pone.0138921)
- **Muller et al., BMJ Open 2018 (SBAR review)** — Using a set order to hand over patient information (Situation, Background, Assessment, Recommendation) makes care safer, especially on the phone.  
  _11 studies; of 26 patient outcomes measured, 8 significantly improved, 11 improved without formal testing, 6 unchanged; 'moderate evidence' for improved safety._  
  Supports: clinician_summary / SBAR evidence base; clinician-in-the-loop / eMed fit. · [https://doi.org/10.1136/bmjopen-2018-022202](https://doi.org/10.1136/bmjopen-2018-022202)
- **Lean et al., Lancet 2018 (DiRECT)** — A weight-loss program run by ordinary GP practices put nearly half of people's type-2 diabetes into remission (off diabetes medicines) within a year.  
  _49 practices; 149 intervention participants; at 12 months 46% (68/149) achieved remission and 24% lost >=15 kg; remission tied to weight kept off._  
  Supports: Obesity / type-2-diabetes management; grounds lifestyle-plan and 'drift can reverse' narrative. · [https://doi.org/10.1016/S0140-6736(17)33102-1](https://doi.org/10.1016/S0140-6736(17)33102-1)
- **Lee et al., BMC Health Serv Res 2018** — Watching over people's diabetes from a distance (phone, apps, home glucose links) gives a small but real drop in their long-term blood-sugar number compared with usual care.  
  _Umbrella meta-analysis of systematic reviews of RCTs; HbA1c mean difference -0.55% (95% CI -0.73 to -0.36) vs usual care; largest effect from telephone-delivered interventions._  
  Supports: Telehealth / clinician-in-the-loop (eMed fit); grounds remote-monitoring value for a glucose/HbA1c model target. · [https://doi.org/10.1186/s12913-018-3274-8](https://doi.org/10.1186/s12913-018-3274-8)
- **Cao et al., J Med Internet Res 2022** — A smart ring worn at night measured resting heart rate and one key heart-rate-variability number (RMSSD) almost as accurately as a medical ECG.  
  _Oura vs ECG, 5-min and whole-night; HR and RMSSD accurate in both; SDNN/pNN50/AVNN/HF acceptable only when averaged over the night; LF and LF/HF had high error in both tests._  
  Supports: HRV features/data layer: trust ring-derived RMSSD and night-averaged values; avoid wearable LF/HF · [https://doi.org/10.2196/27487](https://doi.org/10.2196/27487)
- **Singhal et al., Nature 2023 (Med-PaLM / MultiMedQA)** — Big language models already hold a lot of medical knowledge, and a careful human checklist is needed to judge them safely.  
  _Flan-PaLM reached 67.6% on MedQA (>17% over prior SOTA); introduced MultiMedQA + HealthSearchQA and a human-eval framework (factuality, reasoning, harm, bias)._  
  Supports: Ask-why grounding + human-facing safety-scoring mindset (factuality/harm axes) · [https://arxiv.org/abs/2212.13138](https://arxiv.org/abs/2212.13138)
- **Nori, King, McKinney et al., arXiv 2023 (GPT-4 medical)** — A general-purpose AI with no medical training passed US medical-licensing exams comfortably and was better at knowing when it was right.  
  _Exceeded USMLE passing score by >20 points (~87% accuracy); outperformed GPT-3.5 and medical-tuned Med-PaLM; markedly better probability calibration than GPT-3.5._  
  Supports: Why-now for a strong general LLM (DeepSeek) doing Beacon reasoning; calibration for ask-why confidence · [https://arxiv.org/abs/2303.13375](https://arxiv.org/abs/2303.13375)
- **Zakka, Shad, Hiesinger et al., NEJM AI 2024 (Almanac)** — Giving a medical AI a trusted document library to quote from made its answers more correct, more complete, and much harder to trick.  
  _Significant gains over standard LLMs across factuality, completeness, user preference and adversarial safety; retriever scoring more robust to adversarial prompts than ChatGPT._  
  Supports: Retrieval-grounded rule/citation approach (every prediction shows its source); safety vs prompt manipulation · [https://doi.org/10.1056/aioa2300068](https://doi.org/10.1056/aioa2300068)
- **Dial et al., Physiological Reports 2025** — Comparing five popular wearables against a medical ECG during sleep, the Oura rings matched the ECG best for both resting heart rate and heart-rate-variability.  
  _13 adults, 536 nights, 5 devices; Oura Gen 3/4 highest HRV agreement; resting HR Oura Gen 3 CCC 0.97 (MAPE 1.67%), Gen 4 CCC 0.98 (MAPE 1.94%), beating Whoop (0.91) and Polar (0.86); Garmin lowest._  
  Supports: HRV features/device-trust weighting: which wearables' night HR/HRV to weight most · [https://doi.org/10.14814/phy2.70527](https://doi.org/10.14814/phy2.70527)
- **Singhal, Tu et al., Nature Medicine 2025 (Med-PaLM 2)** — A medical AI reached the level of human doctors on US medical-licensing-style questions, and physicians often preferred its written answers.  
  _86.5% on MedQA (USMLE-style), >19% jump over Med-PaLM; physicians preferred its answers on 8 of 9 clinical quality axes; rated as safe as physician answers._  
  Supports: Clinical-reasoning benchmark backing ask-why explanations; safety framing · [https://doi.org/10.1038/s41591-024-03423-7](https://doi.org/10.1038/s41591-024-03423-7)
- **Bedi, Liu, Orr-Ewing et al., JAMA 2025 (LLM evaluation review)** — Across hundreds of studies, almost no medical AI systems were tested on real patient data, showing why careful real-world safety testing matters.  
  _Systematic review of 519 studies (Jan 2022-Feb 2024); only ~5% evaluated the LLM on real patient-care data; most used exam questions or vignettes._  
  Supports: Safety / evaluation-rigor pitch; justifies Beacon guardrails, citations and never-diagnose stance · [https://doi.org/10.1001/jama.2024.21700](https://doi.org/10.1001/jama.2024.21700)
- **Tu et al., Nature 2025 (AMIE)** — An AI that talks with patients to take their history matched or beat family doctors on getting the diagnosis right and being empathetic, in a careful blinded test.  
  _Randomized double-blind crossover study; 159 case scenarios (Canada, UK, India); AMIE vs 20 primary-care physicians; matched or outperformed PCPs on diagnostic accuracy, history-taking, communication and empathy._  
  Supports: Voice agent design (structured history-taking, empathy) and safety framing; conversational AI supports not replaces clinicians · [https://doi.org/10.1038/s41586-025-08866-7](https://doi.org/10.1038/s41586-025-08866-7)
