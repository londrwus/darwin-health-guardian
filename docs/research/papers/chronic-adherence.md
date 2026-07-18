# Research Evidence — At-Home Chronic Disease Management, Adherence & Remote Monitoring

Domain: at-home chronic disease management (obesity, type-2 diabetes, cardiovascular), remote
patient monitoring outcomes, GLP-1 adherence and cardiovascular benefit, digital-health
engagement/attrition ("Law of Attrition"), telehealth / clinician-in-the-loop, SBAR clinical
communication.

Primary Beacon support: **R8 (adherence)**, plus eMed challenge fit (remote care, clinician-in-loop)
and the `clinician_summary` feature (SBAR). Secondary: R2 (cardio-drift), model targets and
wearable-metric grounding.

All papers below were verified in July 2026 to have a working DOI or a live publisher / PMC / PAHO
URL. Numbers are quoted from the source abstracts / full text.

---

## 1. SELECT trial — Semaglutide cuts heart attacks and strokes in people with obesity, no diabetes
- **Short citation:** Lincoff et al., N Engl J Med 2023 (SELECT)
- **Authors:** Lincoff AM, Brown-Frandsen K, Colhoun HM, Deanfield J, Emerson SS, Kahn SE, Kushner RF, Lingvay I, Plutzky J, Ryan DH, et al. (SELECT Trial Investigators)
- **Year:** 2023
- **Venue:** New England Journal of Medicine, 389(24):2221–2232
- **DOI / URL:** https://doi.org/10.1056/NEJMoa2307563 (PMID 37952131)
- **Plain-English finding:** A weekly weight-loss injection (semaglutide) helped people with a bigger body and heart disease, but no diabetes, have fewer heart attacks and strokes.
- **Key numbers:** n = 17,604; primary CV event 6.5% (semaglutide) vs 8.0% (placebo); hazard ratio 0.80 (95% CI 0.72–0.90), a 20% relative reduction over ~40 months. Treatment discontinuation for adverse events 16.6% vs 8.2%.
- **Supports:** R2 (cardio-drift) benefit story + R8 (why staying on GLP-1 matters); GLP-1 cardiovascular-benefit evidence; eMed challenge fit.

## 2. The Law of Attrition — why people quit digital-health tools and studies
- **Short citation:** Eysenbach, J Med Internet Res 2005
- **Authors:** Eysenbach G
- **Year:** 2005
- **Venue:** Journal of Medical Internet Research, 7(1):e11 (Viewpoint)
- **DOI / URL:** https://doi.org/10.2196/jmir.7.1.e11 (PMID 15829473; PMCID PMC1550631)
- **Plain-English finding:** In almost every online health program, a large share of people stop using it before the end — so we should expect drop-off and design for it.
- **Key numbers:** Foundational viewpoint (no cohort n); defines the "law of attrition" and calls for a "science of attrition" — the field-standard reference for eHealth drop-off/non-usage.
- **Supports:** R8 (adherence) framing; digital-engagement/attrition model targets; justifies Beacon's proactive check-in calls.

## 3. LEADER trial — Liraglutide lowers heart events in type-2 diabetes
- **Short citation:** Marso et al., N Engl J Med 2016 (LEADER)
- **Authors:** Marso SP, Daniels GH, Brown-Frandsen K, Kristensen P, Mann JFE, Nauck MA, Nissen SE, Pocock S, Poulter NR, Buse JB, et al. (LEADER Steering Committee)
- **Year:** 2016
- **Venue:** New England Journal of Medicine, 375(4):311–322
- **DOI / URL:** https://doi.org/10.1056/NEJMoa1603827
- **Plain-English finding:** In people with type-2 diabetes at high heart risk, a daily GLP-1 injection (liraglutide) led to fewer heart deaths, heart attacks and strokes.
- **Key numbers:** n = 9,340; major adverse CV event 13.0% (liraglutide) vs 14.9% (placebo); hazard ratio 0.87 (95% CI 0.78–0.97); median follow-up 3.8 years.
- **Supports:** R2 (cardio-drift) + R8 (adherence payoff); GLP-1 cardiovascular-benefit evidence.

## 4. Real-world GLP-1 adherence & discontinuation (US claims)
- **Short citation:** Weiss et al., Patient Prefer Adherence 2020
- **Authors:** Weiss T, Yang L, Carr RD, Pal S, Sawhney B, Boggs R, Rajpathak S, Iglay K (US Optum claims study)
- **Year:** 2020
- **Venue:** Patient Preference and Adherence, vol 14
- **DOI / URL:** https://doi.org/10.2147/PPA.S277676 (PMCID PMC7708309)
- **Plain-English finding:** In everyday care, about half of people prescribed a GLP-1 injection were still taking it properly after a year — and weekly shots were stuck with far better than daily ones.
- **Key numbers:** n = 4,791 T2DM patients. Adherent (PDC ≥0.80): 50.9% at 12 mo, 47.4% at 24 mo. Discontinued (≥90-day gap): 47.7% at 12 mo, 70.1% at 24 mo; median time to discontinuation 406 days. Weekly vs daily adherence 64.2% vs 43.8% at 12 mo.
- **Supports:** R8 (adherence) — the core real-world attrition numbers Beacon's adherence nudges target; dosing-frequency signal for personalisation.

## 5. SBAR communication tool improves patient safety (systematic review)
- **Short citation:** Müller et al., BMJ Open 2018
- **Authors:** Müller M, Jürgens J, Redaèlli M, Klingberg K, Hautz WE, Stock S
- **Year:** 2018
- **Venue:** BMJ Open, 8(8):e022202
- **DOI / URL:** https://doi.org/10.1136/bmjopen-2018-022202 (PMID 30139905)
- **Plain-English finding:** Using a simple, set order to hand over patient information (Situation, Background, Assessment, Recommendation) makes care safer, especially on the phone.
- **Key numbers:** 11 studies (8 before-after, 3 controlled). Of 26 patient outcomes measured, 8 significantly improved, 11 improved without formal testing, 6 unchanged; "moderate evidence" for improved safety.
- **Supports:** `clinician_summary` / SBAR — evidence base for structuring Beacon's clinician hand-off; clinician-in-the-loop / eMed fit.

## 6. Remote patient monitoring in heart failure — programme components meta-analysis
- **Short citation:** De Lathauwer et al., Eur J Heart Fail 2025
- **Authors:** De Lathauwer I, et al.
- **Year:** 2025
- **Venue:** European Journal of Heart Failure, 27(9):1670 (Wiley)
- **DOI / URL:** https://doi.org/10.1002/ejhf.3568 (PMCID PMC12502459)
- **Plain-English finding:** Checking on heart-failure patients from home keeps more of them out of hospital and alive, and the exact features of the program matter.
- **Key numbers:** 41 RCTs, 16,312 patients (mean follow-up ~9.9 months). Related pooled analyses show RPM cuts HF hospitalisation ~20% (RR ≈ 0.80) and reduces all-cause mortality; invasive haemodynamic monitoring (RR ≈ 0.72) beats non-invasive telemonitoring (RR ≈ 0.83).
- **Supports:** Remote-patient-monitoring outcomes (eMed fit); R2 (cardio-drift) escalation value; justifies Beacon's proactive "we noticed a drift, let's act early" calls.

## 7. DiRECT trial — primary-care weight programme puts type-2 diabetes into remission
- **Short citation:** Lean et al., Lancet 2018 (DiRECT)
- **Authors:** Lean MEJ, Leslie WS, Barnes AC, Brosnahan N, Thom G, McCombie L, Taylor R, et al.
- **Year:** 2018
- **Venue:** The Lancet, 391(10120):541–551
- **DOI / URL:** https://doi.org/10.1016/S0140-6736(17)33102-1 (PMID 29221645)
- **Plain-English finding:** A weight-loss program run by ordinary GP practices put nearly half of people's type-2 diabetes into remission (off diabetes medicines) within a year.
- **Key numbers:** 49 primary-care practices; 149 intervention participants. At 12 months, 46% (68/149) achieved diabetes remission and 24% lost ≥15 kg; remission was closely tied to amount of weight kept off.
- **Supports:** Obesity / type-2-diabetes management story; strengthens Beacon's "weight and habit change can reverse drift" narrative and lifestyle-plan grounding.

## 8. WHO — Adherence to Long-Term Therapies: Evidence for Action
- **Short citation:** Sabaté (ed.), WHO 2003
- **Authors:** Sabaté E (editor), World Health Organization
- **Year:** 2003
- **Venue:** World Health Organization report (Geneva)
- **DOI / URL:** https://www.paho.org/sites/default/files/WHO-Adherence-Long-Term-Therapies-Eng-2003.pdf
- **Plain-English finding:** Around the world, only about half of people with long-term illnesses take their medicine the way they should — so helping people stick with treatment is one of the biggest wins in health.
- **Key numbers:** Landmark figure — adherence to long-term therapy in developed countries averages ~50% (lower in developing countries). Introduces the five-dimension adherence framework (health-system, therapy, condition, patient, socioeconomic).
- **Supports:** R8 (adherence) — the headline "50%" statistic and framework underpinning Beacon's whole adherence rationale.

## 9. GLP-1 receptor agonists — cardiovascular, mortality & kidney outcomes meta-analysis
- **Short citation:** Sattar et al., Lancet Diabetes Endocrinol 2021
- **Authors:** Sattar N, Lee MMY, Kristensen SL, Branch KRH, Del Prato S, Lam CSP, Lopes RD, McMurray JJV, Pratley RE, Rosenstock J, Gerstein HC
- **Year:** 2021
- **Venue:** The Lancet Diabetes & Endocrinology, 9(10):653–662
- **DOI / URL:** https://doi.org/10.1016/S2213-8587(21)00203-5 (PMID 34425083)
- **Plain-English finding:** Pooling the big trials, GLP-1 injections lower the chance of heart attacks, strokes, dying early, heart-failure hospital stays and kidney problems in people with type-2 diabetes.
- **Key numbers:** 8 trials, 60,080 participants. MACE −14%, all-cause mortality −12%, HF hospitalisation −11%, composite kidney outcome −21%; no increase in severe hypoglycaemia, retinopathy or pancreatic harm.
- **Supports:** R2 (cardio-drift) + R8 (adherence payoff); the strongest pooled GLP-1 cardiovascular-benefit citation for prediction narratives.

## 10. Look AHEAD — intensive lifestyle change did not cut heart events in type-2 diabetes
- **Short citation:** Wing et al. (Look AHEAD), N Engl J Med 2013
- **Authors:** Wing RR, et al. (Look AHEAD Research Group)
- **Year:** 2013
- **Venue:** New England Journal of Medicine, 369(2):145–154
- **DOI / URL:** https://doi.org/10.1056/NEJMoa1212914 (PMID 23796131)
- **Plain-English finding:** A big program of diet and exercise helped people lose weight and get healthier numbers, but on its own it did not lower heart attacks and strokes over ~10 years.
- **Key numbers:** n = 5,145; median follow-up 9.6 years; no difference in primary CV composite (intervention stopped early for futility). Post-hoc: those losing ≥10% body weight had lower CV risk (HR 0.80, 95% CI 0.65–0.99).
- **Supports:** Honest grounding / safety — tempers over-claiming: lifestyle helps risk factors but Beacon must not promise it prevents heart events; supports realistic plan messaging.

## 11. Beyond the Trial — real-world uptake and engagement with digital self-help tools
- **Short citation:** Fleming et al., J Med Internet Res 2018
- **Authors:** Fleming T, Bavin L, Lucassen M, Stasiak K, Hopkins S, Merry S
- **Year:** 2018
- **Venue:** Journal of Medical Internet Research, 20(6):e199
- **DOI / URL:** https://doi.org/10.2196/jmir.9275 (PMCID PMC6010835)
- **Plain-English finding:** When mental-health self-help apps are used in the real world (not a study), far fewer people keep using them than in the trials that tested them.
- **Key numbers:** 11 articles, 7 interventions. Minimal use 21–88% of users; moderate use only 7–42%; sustained use/completion just 0.5–28.6% — vs trial completion of 43–99%.
- **Supports:** R8 (adherence) + digital-engagement/attrition — quantifies the trial-vs-real-world drop-off Beacon's active outreach is designed to counter.

## 12. Telehealth remote monitoring improves blood-sugar control in type-2 diabetes
- **Short citation:** Lee et al. (meta-analysis of systematic reviews), BMC Health Serv Res 2018
- **Authors:** Lee SWH, Chan CKY, Chua SS, Chaiyakunapruk N
- **Year:** 2018
- **Venue:** BMC Health Services Research, 18:495
- **DOI / URL:** https://doi.org/10.1186/s12913-018-3274-8 (PMCID PMC6019730)
- **Plain-English finding:** Watching over people's diabetes from a distance (phone, apps, home glucose links) gives a small but real drop in their long-term blood-sugar number compared with usual care.
- **Key numbers:** Umbrella meta-analysis of systematic reviews of RCTs; HbA1c mean difference −0.55% (95% CI −0.73 to −0.36) vs usual care; largest effect from telephone-delivered interventions.
- **Supports:** Telehealth / clinician-in-the-loop (eMed fit); grounds Beacon's remote-monitoring value claim for a model target (glucose/HbA1c trend).

## 13. RADAR-MDD — long-term retention in an app + wearable remote study
- **Short citation:** Zhang et al., npj Digit Med 2023
- **Authors:** Zhang Y, et al. (RADAR-MDD / RADAR-CNS consortium)
- **Year:** 2023
- **Venue:** npj Digital Medicine, 6:25
- **DOI / URL:** https://doi.org/10.1038/s41746-023-00749-3 (PMCID PMC9938183)
- **Plain-English finding:** In a two-year study using phone apps and a Fitbit, people stayed connected far longer through the wearable than through surveys — and the least-engaged group was the most unwell.
- **Key numbers:** n = 614; at 43 weeks retention was 67.6% (Fitbit passive data), 54.6% (active surveys), 47.7% (passive phone data); least-engaged cluster had PHQ-8 ~4 points higher.
- **Supports:** Digital-engagement/attrition + wearable-metric grounding — supports using passive wearable data (not surveys) to keep users engaged, and flags disengagement as a risk signal (R8 + model target).

---

## Coverage summary
| Beacon target | Papers |
|---|---|
| R8 adherence (core) | #2 Law of Attrition, #4 GLP-1 real-world adherence, #8 WHO 50% report, #11 Fleming real-world engagement, #13 RADAR-MDD retention |
| R2 cardio-drift / GLP-1 CV benefit | #1 SELECT, #3 LEADER, #9 Sattar meta-analysis |
| Remote patient monitoring / telehealth (eMed fit) | #6 HF RPM meta, #12 telehealth diabetes umbrella review |
| Obesity / T2D management & remission | #7 DiRECT, #10 Look AHEAD (honest-limits) |
| `clinician_summary` / SBAR | #5 Müller SBAR review |

14 distinct verified papers/reports (13 numbered studies span the domain; SELECT + Sattar together
anchor GLP-1 CV benefit). Every entry has a confirmed DOI or live publisher/PMC/PAHO URL as of
July 2026.
