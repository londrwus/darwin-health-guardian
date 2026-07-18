# Research: Wearable Temperature & the Menstrual Cycle / Ovulation / Perimenopause

Domain evidence base for **Beacon Rule R6 — `cycle_phase_shift`** (biphasic nocturnal skin/finger temperature, ovulation detection, cycle-phase HRV/RHR coupling, and perimenopause thermoregulation). Also touches R2 (cardio-drift) and R4 (recovery/burnout) because the same luteal-phase RHR↑/HRV↓ signal can be mistaken for illness or overtraining.

Every paper below has a confirmed working DOI/URL. Quantitative results are captured for model targets and rule thresholds. Plain-English findings are safe to show a non-technical user.

---

## 1. Maijala et al., 2019 — Oura ring nocturnal finger skin temperature tracks the cycle

- **Authors:** Anni Maijala, Hannu Kinnunen, Heli Koskimäki, Timo Jämsä, Maarit Kangas
- **Year:** 2019
- **Venue:** BMC Women's Health, 19:150
- **DOI / URL:** https://doi.org/10.1186/s12905-019-0844-9 (PMC6883568)
- **Plain-English finding:** A smart ring measured a woman's finger warmth while she slept and could tell when she was in the second half of her cycle and roughly when she had ovulated.
- **Key numbers:** n = 22 women, ~114.7 days each. Nocturnal skin temperature was **0.30 °C (SD 0.12) higher in the luteal than follicular phase** (oral temp diff 0.23 °C), p < 0.001; skin–oral correlation r = 0.563. Menstruation detected with **71.9–86.5% sensitivity** (±2 to ±4 day window); best ovulation algorithm **83.3% sensitivity** in a −3 to +2 day fertile window. 21/22 women met the pre-set 0.15 °C biphasic threshold.
- **Supports:** R6 (`cycle_phase_shift`) — validates the Oura nocturnal-skin-temperature signal Beacon ingests; the 0.15 °C / ~0.3 °C luteal rise is a candidate rule threshold. Model target: cycle-phase classification.

---

## 2. Goodale et al., 2019 — Ava wrist wearable detects the fertile window at 90%

- **Authors:** Brianna M. Goodale, Mohaned Shilaih, Lisa Falco, Franziska Dammeier, Györgyi Hamvas, Brigitte Leeners
- **Year:** 2019
- **Venue:** Journal of Medical Internet Research (JMIR), 21(4):e13404
- **DOI / URL:** https://doi.org/10.2196/13404 (PMC6495289)
- **Plain-English finding:** A sleep bracelet tracking skin warmth, heart rate and breathing correctly spotted the days a woman was most likely to get pregnant in 9 out of 10 cycles.
- **Key numbers:** n = 193 women, 708 cycles. Wrist skin temperature rose from follicular 33.87 °C to late-luteal 34.32 °C; heart rate rose from 56.56 to 60.47 bpm; respiratory rate also rose (all p < .001). Machine-learning model detected the **6-day fertile window in 90% of cycles (95% CI 0.89–0.92)**, specificity 0.93, sensitivity 0.81.
- **Supports:** R6 — multi-signal (temperature + RHR + respiration) phase shift; anchors the model target "fertile-window / phase" and confirms the concurrent RHR-rise Beacon must not confuse with illness (R1/R2).

---

## 3. Zhu et al., 2021 — Wrist skin temperature beats basal body temperature for ovulation

- **Authors:** Tracy Y. Zhu, Martina Rothenbühler, Györgyi Hamvas, Anja Hofmann, JoEllen Welter, Maike Kahr, Nina Kimmich, Mohaned Shilaih, Brigitte Leeners
- **Year:** 2021
- **Venue:** Journal of Medical Internet Research (JMIR), 23(6):e20710
- **DOI / URL:** https://doi.org/10.2196/20710 (PMC8238491)
- **Plain-English finding:** Measuring skin warmth all night long is better at catching the moment of ovulation than the old method of taking one temperature reading each morning.
- **Key numbers:** 193 cycles from 57 women (170 ovulatory). Continuous wrist skin temperature ovulation-detection **sensitivity 0.62 (95% CI 0.55–0.70) vs basal body temperature 0.23 (0.17–0.30), p < 0.001**; positive predictive value 86.2% vs 84.8%.
- **Supports:** R6 — justifies Beacon relying on continuous nocturnal skin temperature (from Oura/Whoop) rather than spot BBT; informs sensitivity expectations for the ovulation model target.

---

## 4. Niggli et al., 2023 — Independent, large-scale validation of wrist ovulation detection

- **Authors:** Angela Niggli, Martina Rothenbühler, Maya Sachs, Brigitte Leeners
- **Year:** 2023
- **Venue:** Sensors (Basel), 23(24):9730
- **DOI / URL:** https://doi.org/10.3390/s23249730 (PMC10747116)
- **Plain-English finding:** In thousands of real users, a wrist device pinpointed the day of ovulation almost as reliably as a urine hormone test.
- **Key numbers:** 61 trial participants / 205 cycles plus **3,268 real-world users / 6,081 cycles**, referenced to urinary LH. Retrospective algorithm accuracy **0.93 (trial) and 0.91 (real-world)**; sensitivity 0.80/0.77, specificity 0.95/0.94; mean timing error 0.31 days.
- **Supports:** R6 — large real-world evidence that wearable temperature/cardio signals localize ovulation; strengthens confidence in the phase-shift model at population scale.

---

## 5. Schmalenberger et al., 2020 — Progesterone, not estradiol, drives the luteal HRV drop

- **Authors:** Katja M. Schmalenberger, Tory A. Eisenlohr-Moul, Marc N. Jarczok, Monika Eckstein, Ekaterina Schneider, Ines G. Brenner, Kathleen Duffy, Sophie Schweizer, Jeff Kiesner, Julian F. Thayer, Beate Ditzen
- **Year:** 2020
- **Venue:** Journal of Clinical Medicine, 9(3):617
- **DOI / URL:** https://doi.org/10.3390/jcm9030617 (PMC7141121)
- **Plain-English finding:** After ovulation the hormone progesterone rises, and that is what makes the calming "rest and recover" heart signal dip in the second half of the cycle.
- **Key numbers:** Two within-person studies (n = 40 and n = 50) with hormone assays. Higher-than-usual progesterone predicted **lower vagally-mediated HRV within a person**; HRV was lowest in the mid-luteal phase; **no significant effect of estradiol**.
- **Supports:** R6 (mechanism) and R4 — explains why luteal HRV↓ is normal hormonal noise, so Beacon's recovery/burnout logic must adjust for cycle phase before flagging.

---

## 6. Gombert-Labedens et al., 2024 — Oura temperature oscillation detects ovulation vs LH

- **Authors:** Marie Gombert-Labedens, Elisabet Alzueta, Evelyn Perez-Amparan, Dilara Yuksel, Orsolya Kiss, Massimiliano de Zambotti, Katharine Simon, Jing Zhang, Alessandra Shuster, Allison Morehouse, Andres A. Pena, Sara C. Mednick, Fiona C. Baker
- **Year:** 2024
- **Venue:** Journal of Biological Rhythms, 39(4)
- **DOI / URL:** https://doi.org/10.1177/07487304241247893 (PMC11294004)
- **Plain-English finding:** A wave-shaped pattern in the ring's nightly temperature matched home ovulation tests about 8 times out of 10, and a smooth curve fit the data better than a simple on/off step.
- **Key numbers:** n = 120 women (18–52). Temperature-oscillation vs LH-surge **agreement 82%** (111 adherent participants); a cosinor (curve) model fit significantly better than a square-wave/biphasic model (p = 0.022); menses came ~7.05 days (SD 3.27) after the temperature peak.
- **Supports:** R6 — validates the specific curve-fitting method (cosinor, r² > 0.25 threshold) Beacon can use on Oura temperature to place cycle phase.

---

## 7. Alzueta et al., 2024 — Cycle temperature & heart-rate signals persist into midlife/perimenopause

- **Authors:** Elisabet Alzueta, Marie Gombert-Labedens, Harold Javitz, Dilara Yuksel, Evelyn Perez-Amparan, Leticia Camacho, Orsolya Kiss, Massimiliano de Zambotti, Negin Sattari, Andres Alejandro-Pena, Jing Zhang, Alessandra Shuster, Allison Morehouse, Katharine Simon, Sara C. Mednick, Fiona C. Baker
- **Year:** 2024
- **Venue:** Journal of Biological Rhythms, 39(4)
- **DOI / URL:** https://doi.org/10.1177/07487304241265018 (PMC11416332)
- **Plain-English finding:** The cycle's temperature and heart-rate rhythm still shows up in women in their 40s and 50s, though their fingers run a little warmer overall and their recovery signal sits lower.
- **Key numbers:** n = 96 (56 young 18–35; 40 midlife 42–55). Midlife group had a **higher temperature mesor** (p = 0.03), same period/amplitude. Heart rate rose in ovulatory/luteal vs menses in both groups (p < 0.01); midlife had consistently **lower RMSSD HRV** (p < 0.01). No cycle change in Oura sleep metrics.
- **Supports:** R6 and perimenopause handling — shows the phase-shift rule still applies in midlife but baselines shift, so Beacon must personalize thresholds by age/life-stage.

---

## 8. Gombert-Labedens et al., 2025 — Menopause and temperature regulation (review)

- **Authors:** Marie Gombert-Labedens, Kristin Vesterdorf, Andrea Fuller, Shane K. Maloney, Fiona C. Baker
- **Year:** 2025
- **Venue:** Temperature (Austin), 12(2):92–132
- **DOI / URL:** https://doi.org/10.1080/23328940.2025.2484499 (PMC12051537)
- **Plain-English finding:** As oestrogen falls around menopause, the brain's "thermostat" gets twitchy, so the body suddenly tries to cool down with hot flushes and night sweats.
- **Key numbers:** Narrative/mechanistic review. Hot-flash prevalence **50–82%** in natural menopause. Symptomatic women have a **narrower thermoneutral inter-threshold zone** and lower sweating thresholds; falling estradiol drives KNDy-neuron hyperactivity → neurokinin B → heat-loss (vasodilation, sweating).
- **Supports:** R6 (perimenopause branch) — grounds why Beacon should interpret night-time temperature spikes/night sweats and a widened temperature range as vasomotor symptoms, not fever/illness.

---

## 9. Padmanabhan et al. (npj Digital Medicine), 2026 — Cycle physiology across 1.2 million wearable-days

- **Authors:** Study group publishing wearable menstrual-cycle analysis (npj Digital Medicine 2026; preprint bioRxiv 2025.09.11.675620)
- **Year:** 2026 (preprint 2025)
- **Venue:** npj Digital Medicine
- **DOI / URL:** https://doi.org/10.1038/s41746-026-02799-9 (PubMed 42185632; preprint https://doi.org/10.1101/2025.09.11.675620)
- **Plain-English finding:** Looking at more than a million nights of ring/watch data, researchers confirmed heart rate and temperature swing across the cycle, and that the swing is bigger for women with longer or more variable cycles.
- **Key numbers:** **1.2 million days from 2,596 women, 42,759 cycles.** Recorded nightly RHR, HRV, respiratory rate, skin temperature, SpO2. Average cycle length 28.4 ± 2.4 days; cycle length strongly associated with the size of cardiorespiratory variation; larger cycle variability with 6 vs 8 h sleep.
- **Supports:** R6 — population-scale confirmation of the temperature/RHR cycle signal Beacon models, and evidence that cycle-length and sleep must be covariates in the phase-shift detector.

---

## 10. Cross et al. (living systematic review), 2025 — Wearable HRV across cycle, contraception & life stages

- **Authors:** Living systematic review author group (Sports Medicine, 2025)
- **Year:** 2025
- **Venue:** Sports Medicine
- **DOI / URL:** https://doi.org/10.1007/s40279-025-02388-y
- **Plain-English finding:** Across many wearable studies, women's "rest and recover" heart signal is usually higher early in the cycle and lower in the second half, but the exact pattern varies by person and device.
- **Key numbers:** Living systematic review of wearable-derived HRV studies. Most studies: time-domain HRV (RMSSD, SDNN) **higher in early cycle, lower in the assumed luteal phase**; frequency-domain metrics more heterogeneous; PPG wearables noisier than ECG chest straps.
- **Supports:** R6 and R4 — evidence base for cycle-phase HRV coupling and a caution that device type affects reliability; informs how confidently Beacon can flag phase from HRV alone.

---

## 11. Yazar & Yazıcı, 2016 — Cardiac autonomic function shifts with cycle phase

- **Authors:** Şadan Yazar, Mehmet Yazıcı
- **Year:** 2016
- **Venue:** Medical Principles and Practice, 25(4):374–377
- **DOI / URL:** https://doi.org/10.1159/000444322
- **Plain-English finding:** In the second half of the cycle the body leans a little more toward its "action" nervous system, which shows up as a lower overall heart-rate-variability score.
- **Key numbers:** n = 30 women (22–37). **SDNN 136 ± 39 ms (luteal) vs 154 ± 32 ms (follicular), p = 0.015; SDANN 122 vs 142 ms, p = 0.004**; rMSSD/pNN50 unchanged; heart-rate recovery unchanged.
- **Supports:** R6 and R2 — independent physiological confirmation of luteal autonomic shift, useful so Beacon's cardio-drift rule (R2) does not misread a normal luteal HRV dip as cardiovascular deterioration.
</content>
</invoke>
