# Research Citations — Verification of docs/05-research-rules.md

**Verified:** 17 July 2026. Every citation in `docs/05-research-rules.md` (rules R1–R8 + the "why now" section) was checked against primary sources. Each was **confirmed to exist** with exact title/authors/journal/year and a working URL. This file is the source of truth for the API `citation.short` and `citation.url` fields, and for the user-facing plain-English finding + the quantitative thresholds each paper actually supports.

**Bottom line:** All 11 cited works are real and correctly attributed. Minor corrections to note in warnings: (1) Oura measures **finger** temperature, not "wrist" as R6 says; (2) the "PHIA / Nature Communications 2026" cite is real but the journal record shows submission 2024 / Nat Commun 17, 1143 (2026) — fine to say 2026; (3) the eMed "90% vs 40–60%" figure is eMed **marketing**, not a peer-reviewed number — the 40–60% (really ~33–40% at 12 months) industry side is well supported, the 90% is a company claim.

---

## R1 — Illness onset (respiratory rate + RHR/HRV)

| Field | Value |
|---|---|
| citation.short (primary) | `Miller et al., PLOS ONE 2020` |
| citation.url | https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0243693 |
| citation.short (support) | `Mishra et al., Nat. Biomed. Eng. 2020` |
| support url | https://www.nature.com/articles/s41551-020-00640-6 |
| Plain-English finding | "A wearable spotted a rising night-time breathing rate before people felt any COVID symptoms." |

**Miller et al. (2020)** — Miller DJ, Capodilupo JV, Lastella M, Sargent C, Roach GD, Lee VH, Capodilupo ER. "Analyzing changes in respiratory rate to predict the risk of COVID-19 infection." *PLOS ONE* 15(12):e0243693. DOI: 10.1371/journal.pone.0243693. WHOOP Inc. + CQUniversity.
- 271 symptomatic individuals (81 COVID+, 190 COVID−), 2,672 person-days.
- Key numbers: model flagged **20% of COVID+ cases in the 2 days *before* symptom onset**, and **80% of cases by the third day of symptoms**. Elevations in **nocturnal respiratory rate** were the leading indicator. Supports the R1 "resp_rate ≥ +1.5/min for 2+ nights" trigger direction (paper works on personal-baseline RR elevation, though it does not publish an exact +1.5/min cutoff — the threshold is our operational choice, magnitude-consistent).

**Mishra et al. (2020)** — Mishra T, Wang M, Metwally AA, Bogu GK, Brooks AW, Bahmani A, … Snyder MP. "Pre-symptomatic detection of COVID-19 from smartwatch data." *Nature Biomedical Engineering* 4(12):1208–1220. DOI: 10.1038/s41551-020-00640-6. Stanford (Snyder Lab).
- 32 COVID+ from ~5,300 participants; **26/32 (81%)** showed changes in HR / steps / sleep. **63% could have been detected at or before symptom onset** via a resting-heart-rate-vs-personal-baseline alarm; some **≥9 days early**.
- Supports R1's use of **elevated resting HR vs personal baseline** as the second-signal (the "RHR ≥ +5bpm" arm).

**Thresholds the papers support:** direction and personal-baseline framing are strongly supported; the exact numeric cutoffs (+1.5/min RR, +5 bpm RHR, HRV z ≤ −1.5) are Beacon operational thresholds consistent with the literature magnitude, not lifted verbatim from either paper.

---

## R2 — Cardio drift (resting-HR trajectory)

| Field | Value |
|---|---|
| citation.short | `Jouven et al., NEJM 2005` (+ Paris Prospective / Framingham change-over-time analysis) |
| citation.url | https://www.nejm.org/doi/full/10.1056/NEJMoa043012 |
| support url (change over time) | https://www.nature.com/articles/s41598-024-70806-8 |
| Plain-English finding | "A resting heart rate that keeps creeping up over the years is linked to a shorter life." |

**Jouven et al. (2005)** — Jouven X, Empana JP, Schwartz PJ, Desnos M, Courbon D, Ducimetière P. "Heart-Rate Profile during Exercise as a Predictor of Sudden Death." *NEJM* 352:1951–1958. DOI: 10.1056/NEJMoa043012. 5,713 asymptomatic men aged 42–53.
- A resting HR in the highest range and a blunted HR rise on exertion carried up to **~4× risk of sudden death**.

**Best direct support for the "rising RHR over time" claim in R2** (the doc says "e.g. Jouven; UK Biobank analyses"): the exercise NEJM paper is about *baseline/exercise* HR, not longitudinal drift. The precise finding R2 relies on is the **change-over-time** analysis:
- Nanchen-style / Paris Prospective + Whitehall + Framingham pooled analysis (Empana group), *Scientific Reports* 2024, DOI: 10.1038/s41598-024-70806-8: **each 10 bpm increase in resting HR over ~5 years → HR mortality 1.20 (95% CI 1.13–1.27)** in Paris Prospective I; **1.13 (1.07–1.19) men / 1.09 (1.04–1.15) women** over 8 years in Framingham.
- Also: MRC NSHD longitudinal analysis (PMC4292875) and dose–response meta-analysis (NMCD 2018, per-10-bpm resting HR ↔ all-cause mortality) corroborate. UK Biobank RHR–mortality associations also exist.

**Thresholds supported:** a sustained RHR rise (R2 uses +4 bpm 28-day mean vs 90 days ago for 3+ weeks) is directionally supported; the strongest quantified anchor is **+10 bpm long-term → ~+13–20% mortality**. Recommend `citation.short = "Empana/Jouven cohorts (Paris Prospective, Framingham)"` and link the 2024 Scientific Reports paper for the *trajectory* claim; keep Jouven NEJM as the classic named reference.

---

## R3 — Mobility / frailty (gait speed)

| Field | Value |
|---|---|
| citation.short | `Studenski et al., JAMA 2011` |
| citation.url | https://pmc.ncbi.nlm.nih.gov/articles/PMC3080184/ (DOI 10.1001/jama.2010.1923) |
| Plain-English finding | "How fast an older adult walks is one of the best simple clues to how many years they have left." |

**Studenski et al. (2011)** — Studenski S, Perera S, Patel K, et al. "Gait Speed and Survival in Older Adults." *JAMA* 305(1):50–58. DOI: 10.1001/jama.2010.1923. Pooled individual data, **9 cohorts, 34,485 adults ≥65**, followed 6–21 yrs; 17,528 deaths.
- **Headline quantitative finding: HR for survival = 0.88 per each 0.1 m/s faster gait speed (95% CI 0.87–0.90; adjusted 0.90, 0.89–0.91) → ~12% lower mortality risk per +0.1 m/s.**
- Threshold bands the paper defines: **<0.6 m/s** = poor health/function likely; **~0.8 m/s** = median life expectancy; **≥1.0 m/s** = better-than-expected survival; **>1.2 m/s** = exceptional.
- Supports R3's "−10% gait speed vs 90 days ago" trigger: a personal drop of ~0.1 m/s is exactly the clinically meaningful unit.

**Apple Walking Steadiness fall-risk framing (secondary in R3):** see R7 below (Apple iPhone Mobility Metrics white paper).

---

## R4 — Recovery / burnout (HRV overtraining marker)

| Field | Value |
|---|---|
| citation.short | `Plews et al., Sports Medicine 2013` |
| citation.url | https://pubmed.ncbi.nlm.nih.gov/23852425/ (DOI 10.1007/s40279-013-0071-8) |
| Plain-English finding | "When the heart's beat-to-beat variation drops for several days, the body is under strain and hasn't recovered." |

**Plews et al. (2013)** — Plews DJ, Laursen PB, Stanley J, Kilding AE, Buchheit M. "Training Adaptation and Heart Rate Variability in Elite Endurance Athletes: Opening the Door to Effective Monitoring." *Sports Medicine* 43(9):773–781. DOI: 10.1007/s40279-013-0071-8.
- Establishes **vagal-derived HRV (Ln rMSSD) tracked as a trend** (7-day rolling average) as the recovery/overtraining marker; **falls in HRV below personal baseline = sympathetic shift / poor recovery / overreaching**. Emphasises weekly-averaged over single-day readings — directly supports R4's "HRV z ≤ −1.5 for 5+ days" personal-baseline, multi-day framing.
- No single population cutoff (that's the point — it's individual). R4's z-score threshold is the correct operationalisation.

---

## R5 — Sleep regularity

| Field | Value |
|---|---|
| citation.short | `Windred et al., Sleep 2024` |
| citation.url | https://pmc.ncbi.nlm.nih.gov/articles/PMC10782501/ (DOI 10.1093/sleep/zsad253) |
| Plain-English finding | "Going to sleep and waking at steady times matters more for living longer than how many hours you sleep." |

**Windred et al. (2024)** — Windred DP, Burns AC, Lane JM, Saxena R, Rutter MK, Cain SW, Phillips AJK. "Sleep regularity is a stronger predictor of mortality risk than sleep duration: A prospective cohort study." *Sleep* 47(1):zsad253. **60,977 UK Biobank participants**, >10M hours accelerometry, up to 7.8 yr follow-up (1,859 deaths).
- **Quantitative finding: top 4 SRI quintiles vs least-regular quintile → 20%–48% lower all-cause mortality; 16%–39% lower cancer mortality; 22%–57% lower cardiometabolic mortality.** Most-regular vs least-regular ≈ **30% lower all-cause mortality**.
- Uses the **Sleep Regularity Index (SRI)**; median SRI 81.0 (IQR 73.8–86.3). Supports R5's SRI-falling / high sleep-onset-time SD trigger. (Note: a separate related Windred *eLife* 2023 paper, 88,975 participants, DOI 10.7554/eLife.88359, is a valid alternative/support cite.)

---

## R6 — Women's health: cycle / temperature

| Field | Value |
|---|---|
| citation.short | `Oura ovulation validation, JMIR 2025` |
| citation.url | https://www.jmir.org/2025/1/e60667 |
| support (pilot) | https://link.springer.com/article/10.1186/s12905-019-0844-9 (Maijala et al., BMC Women's Health 2019) |
| Plain-English finding | "A ring that reads body temperature at night can spot ovulation, and a broken temperature pattern can flag a cycle change." |

**Oura ovulation validation (2025)** — "Oura Ring as a Tool for Ovulation Detection: Validation Analysis." *Journal of Medical Internet Research* 2025;27:e60667 (PMC11829181). **1,155 ovulatory cycles, 964 participants**, LH-surge OPK reference.
- **Quantitative finding: the temperature/physiology method detected 1,113/1,155 = 96.4% of ovulations, mean error 1.26 days, vs 3.44 days for the calendar method.** For irregular cycles, **82% of Oura estimates within 2 days** of true ovulation vs 32.5% for calendar. Not valid for anovulatory cycles / hormonal contraception.
- **Maijala et al. (2019)**, "Nocturnal finger skin temperature in menstrual cycle tracking: ambulatory pilot study using a wearable Oura ring," *BMC Women's Health* 19:150, DOI 10.1186/s12905-019-0844-9: pilot, n=22, ovulation detected at **83.3% sensitivity** (fertile window −3 to +2 days) via biphasic nocturnal temperature.
- Supports R6's "biphasic cycle break / sustained temp instability" trigger. **Correction: Oura reads FINGER temperature, not wrist — fix R6 wording.** No published Oura *perimenopause* threshold exists; the "age 45+ → perimenopause framing" is a reasonable Beacon framing, not a cited number.

---

## R7 — Fall risk (iPhone mobility metrics)

| Field | Value |
|---|---|
| citation.short | `Apple iPhone Mobility Metrics white paper 2021/2022` |
| citation.url | https://www.apple.com/healthcare/docs/site/Measuring_Walking_Quality_Through_iPhone_Mobility_Metrics.pdf |
| support (double-support ↔ falls) | InCHIANTI-derived: each +5% double-support time above age norm ≈ +20% fall risk |
| Plain-English finding | "If both feet spend longer on the ground each step and steadiness drops, the risk of a fall in the next year goes up." |

**Apple (2021/2022)** — "Measuring Walking Quality Through iPhone Mobility Metrics." Apple white paper. Describes development + validation of **walking speed, step length, double support time (DST), walking asymmetry** against pressure-mat/GAITRite gold standards; Walking Steadiness (OK / Low / Very Low) estimates **fall risk over the next 12 months** (not momentary fall likelihood).
- **DST ↔ fall risk quantitative anchor (InCHIANTI study lineage): each 5% increase in double support time above the age-adjusted norm ≈ 20% higher fall risk** — directly supports R7's "double_support ≥ +20% relative" trigger.
- Independent caveat (Samford Univ., WKU IJES vol16): iPhone significantly *underestimates* DST and asymmetry vs lab systems (p<0.05) → use for **personal trends, not absolute clinical values**. Keep R7's relative-to-personal-baseline framing (correct choice).

---

## R8 — Engagement lapse (adherence tie-in)

| Field | Value |
|---|---|
| citation.short | `Eysenbach, J Med Internet Res 2005 (Law of Attrition)` |
| citation.url | https://www.jmir.org/2005/1/e11/ (DOI 10.2196/jmir.7.1.e11) |
| support (GLP-1 CV benefit) | https://aon.mediaroom.com/2025-04-30-Aon-Unveils-First-Workforce-Focused-Analysis-on-GLP-1s |
| Plain-English finding | "Most people drift away from digital health programmes, and stopping early is the biggest reason they don't work — so staying engaged matters." |

**Eysenbach (2005)** — Eysenbach G. "The Law of Attrition." *J Med Internet Res* 7(1):e11. DOI: 10.2196/jmir.7.1.e11. Foundational: in any eHealth programme a substantial share of users drop out; distinguishes **non-usage attrition** (low adherence) vs **dropout attrition** (loss to follow-up). Meta-analytic context: often only **~50% complete an intervention (as low as ~25% in routine care)**, and **completing the full intervention is the strongest predictor of good outcomes**. Supports R8's "no data for 5+ days after regular use = meaningful lapse."

**eMed / Aon GLP-1 material (the "adherence is medically material" pitch, R8 + why-now):**
- **Aon workforce analysis (30 Apr 2025), >50M commercially insured lives: adherent GLP-1 use → 44% reduction in risk of hospitalisations from major adverse cardiovascular events (MACE: stroke, heart attack, heart failure) over 24 months.** Phase-two split: **47% reduction for women vs 26% for men.** This is the "44% fewer major-CV-event hospitalisations" figure in docs/05 — **confirmed, correctly attributed to Aon.**
- Real-world GLP-1 persistence context supporting the "40–60% industry" framing: real-world 12-month persistence ≈ **33–40%** (JMCP 2024, DOI 10.18553/jmcp.2024.23332); IQVIA reports as few as **10% persist at 1 year**. So the "industry 40–60%" half is well supported (arguably generous).
- **The eMed "90%" adherence figure is company marketing** (emed.com "industry-leading adherence"), not peer-reviewed — flag as a claim, not a citation, if surfaced to users.

---

## R9 — Red flag (calls only)

Not a research citation — it is a safety **script** (chest pain / one-sided weakness / severe breathlessness → advise UK 999 emergency / 111 urgent, end AI involvement, escalate). Grounded in NHS "When to call 999 / 111" guidance, not a study. No paper to verify. Keep as-is.

---

## "Why now" section (pitch grounding)

| Claim in doc | Verified citation | URL | Verdict |
|---|---|---|---|
| PH-LLM (Nature Medicine 2025): LLM on wearables exceeded expert exam scores — sleep 79% vs 76%, fitness 88% vs 71% | Cosentino/Belyaeva et al., "A personal health large language model for sleep and fitness coaching," *Nature Medicine* 31(10):3394–3403 (2025), DOI 10.1038/s41591-025-03888-0. Preprint arXiv:2406.06474. | https://www.nature.com/articles/s41591-025-03888-0 | **Confirmed. Exact numbers match: sleep 79% (N=629) vs 76% experts; fitness 88% (N=99) vs 71%.** Both exceed the ~70% pass/CME bar. |
| PHIA (Nature Communications 2026): LLM agents that write/run code over wearable data | Merrill MA, Paruchuri A, Rezaei N, et al., "Transforming wearable data into personal health insights using large language model agents," *Nat Commun* 17:1143 (2026), DOI 10.1038/s41467-025-67922-y. Preprint arXiv:2406.06464. | https://www.nature.com/articles/s41467-025-67922-y | **Confirmed.** ReAct agent + code-gen + web search over wearable data; **84% exact-match on numerical questions** (vs 74% code-gen baseline, 22% numerical-reasoning baseline); **83% favourable ratings** on open-ended. Directly validates Beacon's "ask why" pattern. |
| Apple WBM (arXiv 2507.00191): behavioural wearable embeddings predict health states | Erturk E, Kamran F, Abbaspourazad S, Jewell S, Sharma H, Li Y, Williamson S, Foti NJ, Futoma J. "Beyond Sensor Data: Foundation Models of Behavioral Data from Wearables Improve Health Predictions," arXiv:2507.00191 (30 Jun 2025). | https://arxiv.org/abs/2507.00191 | **Confirmed. arXiv ID exact.** Trained on Apple Heart & Movement Study — **2.5B hours, 162,000 participants**; encoder-only "Wearable Behavior Model" evaluated on **57 health tasks**; excels at sleep/behaviour-driven + time-varying tasks (e.g. pregnancy detection). Validates the behavioural-feature approach. |
| Aon/eMed: adherent GLP-1 ↔ 44% fewer major-CV-event hospitalisations | Aon plc press release, 30 Apr 2025 (see R8). | https://aon.mediaroom.com/2025-04-30-Aon-Unveils-First-Workforce-Focused-Analysis-on-GLP-1s | **Confirmed** (industry analysis, not peer-reviewed). 44% MACE-hospitalisation risk reduction with adherent use over 24 months. |

---

## Quick copy-paste map for `predict/rules.py` (citation.short → url)

- R1: `Miller et al., PLOS ONE 2020` → https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0243693
- R2: `Empana/Jouven cohorts (Paris Prospective, Framingham)` → https://www.nature.com/articles/s41598-024-70806-8  (classic named ref: Jouven NEJM 2005, https://www.nejm.org/doi/full/10.1056/NEJMoa043012)
- R3: `Studenski et al., JAMA 2011` → https://pmc.ncbi.nlm.nih.gov/articles/PMC3080184/
- R4: `Plews et al., Sports Medicine 2013` → https://pubmed.ncbi.nlm.nih.gov/23852425/
- R5: `Windred et al., Sleep 2024` → https://pmc.ncbi.nlm.nih.gov/articles/PMC10782501/
- R6: `Oura ovulation validation, JMIR 2025` → https://www.jmir.org/2025/1/e60667
- R7: `Apple iPhone Mobility Metrics (Apple, 2022)` → https://www.apple.com/healthcare/docs/site/Measuring_Walking_Quality_Through_iPhone_Mobility_Metrics.pdf
- R8: `Eysenbach, JMIR 2005 (Law of Attrition)` → https://www.jmir.org/2005/1/e11/
- Why-now PH-LLM: `Nature Medicine 2025` → https://www.nature.com/articles/s41591-025-03888-0
- Why-now PHIA: `Nature Communications 2026` → https://www.nature.com/articles/s41467-025-67922-y
- Why-now WBM: `Apple, arXiv 2507.00191` → https://arxiv.org/abs/2507.00191
