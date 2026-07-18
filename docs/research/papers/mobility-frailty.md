# Mobility, Gait Speed & Frailty — Research Evidence (supports R3 mobility_decline)

Domain: Gait speed, walking metrics and frailty/sarcopenia/survival in older adults.
All papers below have been verified to exist with a working DOI/PMC/publisher URL (checked 18 July 2026).
Every finding line is written plain-English (reading age ~11) and is safe to show a non-technical user.

Beacon rule mapping: **R3 = mobility_decline** (primary). Several papers also inform recovery/frailty (R4) and the
model target `gait_speed_trend` plus the wearable metric `walking_speed_mps` / `six_minute_walk_distance`.

---

## 1. Studenski et al., 2011 — Gait Speed and Survival in Older Adults

- **Short citation:** Studenski et al., *JAMA* 2011
- **Authors:** Studenski S, Perera S, Patel K, Rosano C, Faulkner K, Inzitari M, Brach J, Chandler J, Cawthon P, Barrett-Connor E, Nevitt M, Visser M, Kritchevsky S, Badinelli S, Harris T, Newman AB, Cauley J, Ferrucci L, Guralnik J
- **Year:** 2011
- **Venue:** JAMA, 305(1):50–58
- **DOI / URL:** https://doi.org/10.1001/jama.2010.1923 · Full text: https://pmc.ncbi.nlm.nih.gov/articles/PMC3080184/
- **Plain-English finding:** In older people, walking a little faster is linked to living longer, and even small gains in walking speed matter.
- **Key numbers:** Pooled analysis of 9 cohorts, **34,485** community-dwelling adults aged 65+ (mean 73.5 y); 17,528 deaths. Each **0.1 m/s** higher gait speed = **hazard ratio 0.88** (95% CI 0.87–0.90) for death. Predicting survival from age+sex+gait speed was as accurate as using many chronic-disease variables.
- **Supports:** R3 mobility_decline — the anchor study linking gait speed to mortality; justifies the 0.1 m/s step size Beacon uses for drift alerts and the model target `gait_speed_trend`.

---

## 2. Cruz-Jentoft et al., 2019 — EWGSOP2: Revised European Consensus on Sarcopenia

- **Short citation:** Cruz-Jentoft et al., *Age and Ageing* 2019 (EWGSOP2)
- **Authors:** Cruz-Jentoft AJ, Bahat G, Bauer J, Boirie Y, Bruyère O, Cederholm T, Cooper C, Landi F, Rolland Y, Sayer AA, Schneider SM, Sieber CC, Topinkova E, Vandewoude M, Visser M, Zamboni M (Writing Group for EWGSOP2)
- **Year:** 2019
- **Venue:** Age and Ageing, 48(1):16–31
- **DOI / URL:** https://doi.org/10.1093/ageing/afy169 · Full text: https://academic.oup.com/ageing/article/48/1/16/5126243
- **Plain-English finding:** European experts agree that walking slower than a set speed is a sign of severe muscle loss (sarcopenia) in older people.
- **Key numbers:** Consensus cut-offs for severity: gait speed **≤0.8 m/s**, or SPPB **≤8 points**, or Timed-Up-and-Go **≥20 s**, or 400 m walk non-completion / ≥6 min. Poor grip strength is the primary screen; slow gait marks severity.
- **Supports:** R3 mobility_decline and the sarcopenia sub-flag — provides the widely used **0.8 m/s** clinical threshold Beacon can cite when flagging severe slowing.

---

## 3. Guralnik et al., 1994 — Short Physical Performance Battery (SPPB)

- **Short citation:** Guralnik et al., *J Gerontol* 1994
- **Authors:** Guralnik JM, Simonsick EM, Ferrucci L, Glynn RJ, Berkman LF, Blazer DG, Scherr PA, Wallace RB
- **Year:** 1994
- **Venue:** Journal of Gerontology, 49(2):M85–M94
- **DOI / URL:** https://doi.org/10.1093/geronj/49.2.M85 · PubMed: https://pubmed.ncbi.nlm.nih.gov/8126356/
- **Plain-English finding:** A quick set of standing, walking, and chair-rise tests can flag older people who are more likely to lose their independence or need extra care later.
- **Key numbers:** More than **5,000** adults aged 71+. Lower scores on the 0–12 battery predicted more disability, nursing-home admission, and death; walking-speed impairment risk rose ~2-fold for scores 7–9 and ~5-fold for 4–6 versus 10–12.
- **Supports:** R3 mobility_decline — defines the SPPB (of which gait speed is one part), a model feature and a citable functional benchmark.

---

## 4. Perera et al., 2006 — Meaningful Change in Physical Performance Measures

- **Short citation:** Perera et al., *JAGS* 2006
- **Authors:** Perera S, Mody SH, Woodman RC, Studenski SA
- **Year:** 2006
- **Venue:** Journal of the American Geriatrics Society, 54(5):743–749
- **DOI / URL:** https://doi.org/10.1111/j.1532-5415.2006.00701.x · PubMed: https://pubmed.ncbi.nlm.nih.gov/16696738/
- **Plain-English finding:** For older adults, a small but real change in walking speed is about 0.05 m/s, and a bigger, clearly important change is about 0.10 m/s.
- **Key numbers:** Small meaningful change ≈ **0.05 m/s** for gait speed (0.5 points SPPB; 20 m on 6-minute walk). Substantial change ≈ **0.10 m/s** (1.0 point SPPB; 50 m 6MWD). Derived from clinical-trial and cohort datasets of older adults and stroke survivors.
- **Supports:** R3 mobility_decline — sets the thresholds Beacon uses to decide when a change in walking speed is worth alerting the user about (avoids noise from tiny fluctuations).

---

## 5. Fried et al., 2001 — Frailty in Older Adults: Evidence for a Phenotype

- **Short citation:** Fried et al., *J Gerontol A* 2001
- **Authors:** Fried LP, Tangen CM, Walston J, Newman AB, Hirsch C, Gottdiener J, Seeman T, Tracy R, Kop WJ, Burke G, McBurnie MA (Cardiovascular Health Study)
- **Year:** 2001
- **Venue:** Journals of Gerontology Series A, 56(3):M146–M156
- **DOI / URL:** https://doi.org/10.1093/gerona/56.3.M146 · PubMed: https://pubmed.ncbi.nlm.nih.gov/11253156/
- **Plain-English finding:** Frailty in older people can be spotted from five simple signs — and walking slowly is one of them.
- **Key numbers:** **5,317** adults aged 65+. Frailty = 3+ of: unintentional weight loss, exhaustion, weak grip, **slow walking speed**, low activity. Slow-gait cut-off set at the slowest 20% (adjusted for sex and height). Frailty predicted falls, disability, hospitalization, and death.
- **Supports:** R3 mobility_decline and R4 recovery/burnout — establishes slow gait as a core frailty criterion, informing Beacon's frailty risk framing.

---

## 6. Abellan van Kan et al., 2009 — Gait Speed as a Predictor of Adverse Outcomes (IANA Task Force)

- **Short citation:** Abellan van Kan et al., *J Nutr Health Aging* 2009 (IANA)
- **Authors:** Abellan van Kan G, Rolland Y, Andrieu S, Bauer J, Beauchet O, Bonnefoy M, Cesari M, Donini LM, Gillette-Guyonnet S, Inzitari M, Nourhashemi F, Onder G, Ritz P, Salva A, Visser M, Vellas B
- **Year:** 2009
- **Venue:** Journal of Nutrition, Health & Aging, 13(10):881–889
- **DOI / URL:** https://doi.org/10.1007/s12603-009-0246-z · PubMed: https://pubmed.ncbi.nlm.nih.gov/19924348/
- **Plain-English finding:** Experts agree that usual walking speed on its own is a good, simple way to spot older people at risk of health problems.
- **Key numbers:** Expert task-force systematic review; concluded usual-pace gait speed reliably predicts adverse outcomes (disability, falls, hospitalization, death) and can be used as a single-item screen, with ~**0.8 m/s** and **1.0 m/s** as commonly cited risk cut-points.
- **Supports:** R3 mobility_decline — justifies using gait speed alone as a lightweight screening signal in Beacon.

---

## 7. Cesari et al., 2005 — Prognostic Value of Usual Gait Speed (Health ABC Study)

- **Short citation:** Cesari et al., *JAGS* 2005 (Health ABC)
- **Authors:** Cesari M, Kritchevsky SB, Penninx BWHJ, Nicklas BJ, Simonsick EM, Newman AB, Tylavsky FA, Brach JS, Satterfield S, Bauer DC, Visser M, Rubin SM, Harris TB, Pahor M
- **Year:** 2005
- **Venue:** Journal of the American Geriatrics Society, 53(10):1675–1680
- **DOI / URL:** https://doi.org/10.1111/j.1532-5415.2005.53501.x · PubMed: https://pubmed.ncbi.nlm.nih.gov/16181165/
- **Plain-English finding:** Among healthy older adults, walking slower than 1 metre per second marks people who are more likely to have future health and mobility problems.
- **Key numbers:** **3,047** well-functioning adults (mean age 74.2), ~4.9 y follow-up. Gait speed **<1.0 m/s** flagged high risk: persistent lower-extremity limitation RR **2.20** (1.76–2.74), severe limitation RR 2.29, death RR **1.64** (1.14–2.37), hospitalization RR 1.48. Measured over a 6 m course.
- **Supports:** R3 mobility_decline — source of the **1.0 m/s** high-risk cut-point Beacon can cite for well-functioning older users.

---

## 8. Enright et al., 2003 — The 6-Minute Walk Test in Elderly Adults (Cardiovascular Health Study)

- **Short citation:** Enright et al., *Chest* 2003
- **Authors:** Enright PL, McBurnie MA, Bittner V, Tracy RP, McNamara R, Arnold A, Newman AB (Cardiovascular Health Study)
- **Year:** 2003
- **Venue:** Chest, 123(2):387–398
- **DOI / URL:** https://doi.org/10.1378/chest.123.2.387 · PubMed: https://pubmed.ncbi.nlm.nih.gov/12576356/
- **Plain-English finding:** How far an older person can walk in six minutes is a quick, useful snapshot of their overall physical health.
- **Key numbers:** **2,281** adults aged 68+ from the Cardiovascular Health Study completed a standardized 6-minute walk; total distance walked (6MWD) tracked with age, sex, body size, strength, and health status, confirming feasibility and value as a functional-status measure in the elderly.
- **Supports:** R3 mobility_decline and the `six_minute_walk_distance` metric — supports 6MWD as an endurance/mobility indicator in older users.

---

## 9. Middleton, Fritz & Lusardi, 2015 — Walking Speed: The Functional Vital Sign

- **Short citation:** Middleton et al., *J Aging Phys Act* 2015
- **Authors:** Middleton A, Fritz SL, Lusardi M
- **Year:** 2015
- **Venue:** Journal of Aging and Physical Activity, 23(2):314–322
- **DOI / URL:** https://doi.org/10.1123/japa.2013-0236 · PubMed (free PMC): https://pubmed.ncbi.nlm.nih.gov/24812254/
- **Plain-English finding:** Walking speed is such a strong, reliable health measure that it is called the "sixth vital sign," like blood pressure or heart rate.
- **Key numbers:** Review synthesizing testing methods and cut-offs; e.g., community-ambulation bands of limited community ambulator ~0.4–0.8 m/s and full community ambulator >0.8 m/s; summarizes minimal detectable change and outcome-linked thresholds across populations.
- **Supports:** R3 mobility_decline — frames walking speed as a headline vital-sign-style metric for Beacon's plain-English mobility card and cut-off bands.

---

## 10. Hardy et al., 2007 — Improvement in Usual Gait Speed Predicts Better Survival

- **Short citation:** Hardy et al., *JAGS* 2007
- **Authors:** Hardy SE, Perera S, Roumani YF, Chandler JM, Studenski SA
- **Year:** 2007
- **Venue:** Journal of the American Geriatrics Society, 55(11):1727–1734
- **DOI / URL:** https://doi.org/10.1111/j.1532-5415.2007.01413.x · PubMed: https://pubmed.ncbi.nlm.nih.gov/17916121/
- **Plain-English finding:** When an older person's walking speed gets better over a year, their chance of living longer improves too.
- **Key numbers:** **439** adults aged 65+, followed 8 years. Improvement of **0.1 m/s** in usual gait speed over 1 year predicted substantially lower mortality; supports gait speed as a modifiable "vital sign."
- **Supports:** R3 mobility_decline — evidence that gait-speed change is directional and modifiable, underpinning Beacon's improvement-goal / positive-feedback messaging.

---

## 11. Schrack et al., 2016 — Rising Energetic Cost of Walking Predicts Gait Speed Decline (BLSA)

- **Short citation:** Schrack et al., *J Gerontol A* 2016 (BLSA)
- **Authors:** Schrack JA, Zipunnikov V, Simonsick EM, Studenski S, Ferrucci L
- **Year:** 2016
- **Venue:** Journals of Gerontology Series A, 71(7):947–953
- **DOI / URL:** https://doi.org/10.1093/gerona/glw002 · Full text: https://pmc.ncbi.nlm.nih.gov/articles/PMC4906328/
- **Plain-English finding:** As walking becomes harder work (uses more energy) for an older person, their walking speed tends to drop faster over time.
- **Key numbers:** Baltimore Longitudinal Study of Aging, adults aged **40–97**. Higher energetic cost of walking at preferred speed was linked with greater risk of becoming slow (**<1.0 m/s**) and a steeper decline in gait speed, using indirect calorimetry over a 6 m course.
- **Supports:** R3 mobility_decline — explains a mechanism behind gait-speed decline and reinforces the <1.0 m/s slow-gait threshold (BLSA age-decline context).

---

## 12. Jerome, Ko et al., 2015 — Gait Characteristics Associated with Walking Speed Decline (BLSA)

- **Short citation:** Jerome, Ko et al., *Arch Gerontol Geriatr* 2015 (BLSA)
- **Authors:** Jerome GJ, Ko S-U, Kauffman D, Studenski SA, Ferrucci L, Simonsick EM
- **Year:** 2015
- **Venue:** Archives of Gerontology and Geriatrics, 60(2):239–243
- **DOI / URL:** https://doi.org/10.1016/j.archger.2015.01.007 · PubMed: https://pubmed.ncbi.nlm.nih.gov/25614178/
- **Plain-English finding:** Even healthy older people can slow down over just a few years, and those who take longer, quicker steps are less likely to slow down.
- **Key numbers:** **362** healthy older adults (mean age 72.4), ~3.2 y follow-up. **23%** had a meaningful decline (defined as **≥0.05 m/s per year**). Longer stride and faster cadence were protective; chronological age alone was not once gait mechanics were accounted for.
- **Supports:** R3 mobility_decline — defines the **≥0.05 m/s/year** decline rate Beacon can use as an age-referenced drift threshold, and the wearable metrics `stride_length` and `cadence`.

---

## 13. Pavasini et al., 2016 — SPPB and All-Cause Mortality (Systematic Review & Meta-Analysis)

- **Short citation:** Pavasini et al., *BMC Medicine* 2016
- **Authors:** Pavasini R, Guralnik J, Brown JC, di Bari M, Cesari M, Landi F, Vaes B, Legrand D, Verghese J, Wang C, Stenholm S, Ferrucci L, Lai JC, Bartes AA, Espaulella J, Ferrer M, Lim J-Y, Ensrud KE, Cawthon P, Turusheva A, Frolova E, Rolland Y, Lauwers V, Corsonello A, Kirk GD, Ferro E, et al.
- **Year:** 2016
- **Venue:** BMC Medicine, 14:215
- **DOI / URL:** https://doi.org/10.1186/s12916-016-0763-7 · Full text: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5178082/
- **Plain-English finding:** Pooling many studies confirms that lower scores on a simple movement test go hand in hand with a higher chance of dying.
- **Key numbers:** Meta-analysis of **24** studies stratifying participants into SPPB groups 0–3, 4–6, 7–9, 10–12; lower SPPB scores were consistently associated with markedly higher all-cause mortality across large older-adult populations.
- **Supports:** R3 mobility_decline — high-level (meta-analytic) evidence backing the SPPB feature and lending strong citation weight to mobility-based risk scoring.

---

## 14. Enright & Sherrill, 1998 — Reference Equations for the Six-Minute Walk

- **Short citation:** Enright & Sherrill, *AJRCCM* 1998
- **Authors:** Enright PL, Sherrill DL
- **Year:** 1998
- **Venue:** American Journal of Respiratory and Critical Care Medicine, 158(5 Pt 1):1384–1387
- **DOI / URL:** https://doi.org/10.1164/ajrccm.158.5.9710086 · PubMed: https://pubmed.ncbi.nlm.nih.gov/9817683/
- **Plain-English finding:** There are simple formulas, based on age, height and weight, that tell you how far a healthy adult should be able to walk in six minutes.
- **Key numbers:** **290** healthy adults (117 men, 173 women), aged 40–80. Median 6-minute walk distance **576 m** (men) and **494 m** (women). Reference equations: men 6MWD = 7.57·height(cm) − 5.02·age − 1.76·weight(kg) − 309; women 6MWD = 2.11·height(cm) − 2.29·weight(kg) − 5.78·age + 667 (explaining ~40% of variance).
- **Supports:** R3 mobility_decline and the `six_minute_walk_distance` metric — gives normative expected values so Beacon can compare a user's 6-minute walk to an age/sex/size-matched baseline.

---

### Coverage summary
- **Mortality / survival:** #1 Studenski 2011, #7 Cesari 2005, #10 Hardy 2007, #13 Pavasini 2016
- **Sarcopenia / frailty cut-offs:** #2 EWGSOP2 (0.8 m/s), #5 Fried phenotype, #6 IANA
- **SPPB tool & validation:** #3 Guralnik 1994, #13 Pavasini 2016
- **Meaningful change thresholds:** #4 Perera 2006 (0.05 / 0.10 m/s)
- **Age-related decline (BLSA):** #11 Schrack 2016, #12 Jerome/Ko 2015 (≥0.05 m/s/yr)
- **6-minute walk:** #8 Enright 2003, #14 Enright & Sherrill 1998 (norms)
- **Concept / framing:** #9 Middleton 2015 (walking speed as vital sign)

All 14 DOIs/URLs were confirmed against PubMed/PMC/publisher pages on 18 July 2026. No fabricated references.
