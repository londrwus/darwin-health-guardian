# HRV as a marker of recovery, autonomic function, overtraining, stress & mortality

Domain research for **Beacon**. Supports **R4 (recovery / burnout)** and the **HRV feature set** (RMSSD, SDNN, night-time HRV, rolling 7-day average and its variation).

Every paper below was checked against a working DOI or a publisher / PMC / PubMed page. All are peer-reviewed journal articles unless noted. Numbers are copied from the abstracts / papers, not invented; where a paper reports a range or a slightly disputed figure, that is flagged in the notes.

Last verified: 18 July 2026.

---

## 1. Nunan, Sandercock & Brodie (2010) — Normal values for short-term HRV

- **Short citation:** Nunan et al., *Pacing Clin Electrophysiol* 2010
- **Authors:** David Nunan, Gavin R. H. Sandercock, David A. Brodie
- **Year / Venue:** 2010 — *Pacing and Clinical Electrophysiology (PACE)*, 33(11):1407–1417
- **DOI:** https://doi.org/10.1111/j.1540-8159.2010.02841.x (PMID 20663071)
- **Plain-English finding:** This big review gathered the "normal" heart-rate-variability numbers from lots of studies so we can tell whether one person's reading is high or low for a healthy adult.
- **Key numbers:** Pooled 44 studies and **21,438 participants**; reports mean and log-transformed reference values for RR, SDNN, RMSSD, LF and HF; men had higher SDNN, RMSSD and LF/HF than women; huge between-person spread (up to ~260,000% for some spectral measures), so context (age, sex, recording method) matters.
- **Supports:** HRV feature normalisation / reference ranges used across R4 and all HRV features (what counts as "normal" RMSSD/SDNN by sex).

---

## 2. Kiviniemi, Hautala, Kinnunen & Tulppo (2007) — HRV-guided training (first RCT)

- **Short citation:** Kiviniemi et al., *Eur J Appl Physiol* 2007
- **Authors:** Antti M. Kiviniemi, Arto J. Hautala, Hannu Kinnunen, Mikko P. Tulppo
- **Year / Venue:** 2007 — *European Journal of Applied Physiology*, 101(6):743–751
- **DOI:** https://doi.org/10.1007/s00421-007-0552-2 (PMID 17849143)
- **Plain-English finding:** People who let their morning heart-rate-variability decide whether to train hard or rest that day got fitter than people following a fixed plan.
- **Key numbers:** Randomised, **n = 26** moderately fit men (HRV-guided n = 9, predefined n = 8, control n = 9); 4-week running program; hard training given when HRV was up/unchanged, easy or rest when HRV dropped below the 10-day reference or fell for 2 days; the HRV-guided group improved cardiorespiratory fitness (peak treadmill velocity / VO2max) effectively.
- **Supports:** R4 recovery/burnout logic and the rule of easing training when HRV drifts down; HRV rolling-baseline feature.

---

## 3. Vesterinen et al. (2016) — Individual endurance training prescription with HRV

- **Short citation:** Vesterinen et al., *Med Sci Sports Exerc* 2016
- **Authors:** Ville Vesterinen, Ari Nummela, Ida Heikura, Tanja Laine, Esa Hynynen, Javier Botella, Keijo Häkkinen
- **Year / Venue:** 2016 — *Medicine & Science in Sports & Exercise*, 48(7):1347–1354
- **DOI:** https://doi.org/10.1249/MSS.0000000000000910 (PMID 26909534)
- **Plain-English finding:** Runners who used daily heart-rate-variability to decide when to push hard improved their running just as much (or more) while doing fewer hard sessions.
- **Key numbers:** **n = 40** recreational runners split into HRV-guided (EXP) vs fixed-plan (TRAD); 8-week intensive block; the "smallest worthwhile change" threshold was set as each runner's baseline mean LnRMSSD ± 0.5×SD; EXP improved endurance performance (e.g. 3000-m time / VO2max) with fewer moderate- and high-intensity sessions.
- **Supports:** R4; validates using a personal LnRMSSD baseline ± half-an-SD band as the "drift" trigger.

---

## 4. Tsuji et al. (1994) — Reduced HRV and mortality, Framingham Heart Study

- **Short citation:** Tsuji et al., *Circulation* 1994
- **Authors:** Hisako Tsuji, Ferdinand J. Venditti Jr, Emily S. Manders, Jane C. Evans, Martin G. Larson, Charles L. Feldman, Daniel Levy
- **Year / Venue:** 1994 — *Circulation*, 90(2):878–883
- **DOI:** https://doi.org/10.1161/01.CIR.90.2.878 (PMID 8044959)
- **Plain-English finding:** In older people, having lower heart-rate-variability was linked to a higher chance of dying over the next few years.
- **Key numbers:** **n = 736** elderly (mean age 72 ± 6), 2-hour ambulatory ECG, **4-year follow-up, 74 deaths**; a one-standard-deviation lower SDNN was associated with roughly a ~1.5× higher hazard of death (hazard ratio ≈ 1.47; the paper's reported 95% CI spans ~1.16–2.09 depending on the measure). Lower HRV predicted all-cause mortality independent of other risk factors.
- **Supports:** The scientific basis that HRV is a genuine health signal, not just a fitness toy — grounds R4 and any HRV-based risk messaging (citation shown to users).

---

## 5. Dekker et al. (2000) — Low HRV predicts CHD and death, ARIC Study

- **Short citation:** Dekker et al., *Circulation* 2000
- **Authors:** Jacqueline M. Dekker, Richard S. Crow, Aaron R. Folsom, Peter J. Hannan, Duanping Liao, Cees A. Swenne, Evert G. Schouten
- **Year / Venue:** 2000 — *Circulation*, 102(11):1239–1244
- **DOI:** https://doi.org/10.1161/01.cir.102.11.1239 (PMID 10982537)
- **Plain-English finding:** In a very large group of middle-aged adults, those with the lowest heart-rate-variability were more likely to later develop heart disease and to die from several different causes.
- **Key numbers:** **n = 14,672** men and women aged 45–65 free of heart disease (case-cohort design), HRV from a short **2-minute rhythm strip**; over follow-up there were 395 incident CHD cases and 443 deaths; the lowest HRV tertile carried a clearly elevated risk of incident CHD and of death, not explained by other risk factors.
- **Supports:** Confirms low HRV as an early warning across a general (non-athlete) population — underpins R4 for everyday users, not just athletes.

---

## 6. Le Meur et al. (2013) — Parasympathetic hyperactivity in functional overreaching

- **Short citation:** Le Meur et al., *Med Sci Sports Exerc* 2013
- **Authors:** Yann Le Meur, Aurélien Pichon, Karine Schaal, Laurent Schmitt, Julien Louis, Jean Guéneron, Pierre-Paul Vidal, Christophe Hausswirth
- **Year / Venue:** 2013 — *Medicine & Science in Sports & Exercise*, 45(11):2061–2071
- **DOI:** https://doi.org/10.1249/MSS.0b013e3182980125 (PMID 24136138)
- **Plain-English finding:** When athletes were pushed into short-term overtraining, their performance dropped but their resting heart-rate-variability actually went up (their "rest-and-recover" nerves went into overdrive).
- **Key numbers:** **n = 21** trained male triathletes (13 intensified training, 8 normal) over 5 weeks (1-wk baseline, 3-wk overload, 1-wk taper); the intensified group became functionally overreached with a **≈ −9% drop** in incremental running performance and showed increased vagal (parasympathetic) HRV — a rise, not a fall — during overload.
- **Supports:** R4 — critical caveat that HRV going UP can also signal trouble (functional overreaching), so R4 must watch for abnormal rises as well as drops.

---

## 7. Bellenger et al. (2021) — Functional overreaching & post-exercise HRV in runners

- **Short citation:** Bellenger et al., *Front Physiol* 2021
- **Authors:** Clint R. Bellenger, Rebecca L. Thomson, Kade Davison, Eileen Y. Robertson, Jonathan D. Buckley
- **Year / Venue:** 2020/2021 — *Frontiers in Physiology*, 11:614765
- **DOI:** https://doi.org/10.3389/fphys.2020.614765 (PMC7820717)
- **Plain-English finding:** After a very hard training block, runners' heart-rate-variability measured just after exercise went up while their race times got worse, then bounced back better after an easy week.
- **Key numbers:** **n = 11** male runners (age 37.5 ± 8.2); post-exercise RMSSD rose during heavy training (effect size 0.65 ± 0.55, p = 0.06); 5-km time slowed during overload (p < 0.001) then super-compensated after a 10-day taper (p < 0.001); within-person link between performance and post-exercise RMSSD r = 0.47 (p = 0.03).
- **Supports:** R4 — supports using post-exercise / recovery HRV, not only resting HRV, to catch overreaching.

---

## 8. Manresa-Rocamora et al. (2021) — Meta-analysis: HRV indices to detect overreaching

- **Short citation:** Manresa-Rocamora et al., *Scand J Med Sci Sports* 2021
- **Authors:** Agustín Manresa-Rocamora, Andrew A. Flatt, Antonio Casanova-Lizón, et al.
- **Year / Venue:** 2021 — *Scandinavian Journal of Medicine & Science in Sports*, 31(6):1164–1182
- **DOI:** https://doi.org/10.1111/sms.13932 (PMID 33533045)
- **Plain-English finding:** Pulling many studies together, a single day's heart-rate-variability reading was a poor overtraining alarm, but a whole-week average of it worked much better.
- **Key numbers:** Meta-analysis; **resting vagal HRV from single readings did NOT detect** overreaching (standardised mean difference ≈ −0.01), whereas **weekly-averaged HRV rose moderately** in overreached athletes (effect size 0.81); heart-rate-recovery indices were also more sensitive than single resting readings.
- **Supports:** R4 and the HRV feature design — strong evidence to use the **7-day rolling average** rather than a single-night value as the trigger.

---

## 9. Kajaia et al. (2017) — Autonomic function in NFO and overtraining syndrome

- **Short citation:** Kajaia et al., *Georgian Med News* 2017
- **Authors:** T. Kajaia, L. Maskhulia, K. Chelidze, V. Akhalkatsi, Z. Kakhabrishvili
- **Year / Venue:** 2017 — *Georgian Medical News*, No. 264:97–103
- **DOI / ID:** No DOI issued; PMID 28480859 — https://pubmed.ncbi.nlm.nih.gov/28480859/
- **Plain-English finding:** Athletes who were burnt out or overtrained had lower heart-rate-variability and a "stressed" nervous-system pattern compared with healthy trained athletes.
- **Key numbers:** **n = 43** athletes with non-functional overreaching (NFO) / overtraining syndrome (OTS) vs **40** trained without NFO/OTS vs **35** sedentary controls; NFO/OTS showed lower HRV, lower vagal influence and higher sympathetic control; **67% of OTS** athletes showed "total autonomic dystonia" (deep suppression of regulation).
- **Supports:** R4 — the more severe/chronic end (NFO/OTS) shows HRV going DOWN with sympathetic dominance, complementing Le Meur (functional overreaching = HRV up). Together they map the two directions R4 must recognise.

---

## 10. Plews, Laursen, Kilding & Buchheit (2012) — "Variation in variability" in elite triathletes

- **Short citation:** Plews et al., *Eur J Appl Physiol* 2012
- **Authors:** Daniel J. Plews, Paul B. Laursen, Andrew E. Kilding, Martin Buchheit
- **Year / Venue:** 2012 — *European Journal of Applied Physiology*, 112(11):3729–3741
- **DOI:** https://doi.org/10.1007/s00421-012-2354-4 (PMID 22367011)
- **Plain-English finding:** In a triathlete heading for burnout, the smoothed 7-day heart-rate-variability trend fell and became more jumpy in the days before things went wrong.
- **Key numbers:** Case comparison of **2 elite triathletes** over **77 days**; the 7-day rolling average of Ln RMSSD declined toward the day of a poor race and a non-functional-overreaching (NFOR) diagnosis (which was followed by a shingles reactivation), and the **coefficient of variation** of that rolling average rose in the NFOR athlete while staying stable in the control.
- **Supports:** R4 and HRV features — origin of the **7-day rolling mean AND its coefficient of variation** as early-warning signals (both the level and the "jumpiness" matter).

---

## 11. Esco & Flatt (2014) — Ultra-short-term HRV agreement in athletes

- **Short citation:** Esco & Flatt, *J Sports Sci Med* 2014
- **Authors:** Michael R. Esco, Andrew A. Flatt
- **Year / Venue:** 2014 — *Journal of Sports Science and Medicine*, 13(3):535–541
- **DOI / ID:** Open-access journal, no DOI assigned; PMID 25177179 — https://pubmed.ncbi.nlm.nih.gov/25177179/ (free full text: https://www.jssm.org)
- **Plain-English finding:** You don't need a full 5-minute reading — a 60-second heart-rate-variability sample gives almost the same recovery number.
- **Key numbers:** **n = 23** collegiate athletes; Ln RMSSD from 10-, 30- and 60-second windows compared with the 5-minute (300 s) criterion at rest and after exercise; **60 s** gave the best agreement (largest ICC, tightest limits of agreement) and was judged an acceptable substitute, while agreement fell off at 10–30 s.
- **Supports:** HRV feature engineering — justifies accepting short (~60 s) morning/wearable HRV samples in the data layer.

---

## 12. Munoz et al. (2015) — Validity of (ultra-)short HRV recordings (large cohort)

- **Short citation:** Munoz et al., *PLoS ONE* 2015
- **Authors:** M. Loretto Munoz, Arie van Roon, Harriëtte Riese, Chris Thio, Emma Oostenbroek, Iris Westrik, Eco J. C. de Geus, Ron Gansevoort, Joop Lefrandt, Ilja M. Nolte, Harold Snieder
- **Year / Venue:** 2015 — *PLoS ONE*, 10(9):e0138921
- **DOI:** https://doi.org/10.1371/journal.pone.0138921 (PMID 26414314)
- **Plain-English finding:** In thousands of adults, even very short recordings gave heart-rate-variability numbers that closely matched the standard longer reading.
- **Key numbers:** **n = 3,387** adults (aged 44–63); SDNN and RMSSD from 10 s, 30 s and 120 s compared with the 240–300 s gold standard; RMSSD was valid from as little as ~10–60 s and SDNN from ~30 s; at 120 s agreement was near-perfect (RMSSD r ≈ 0.99, bias ≈ 0.01; SDNN r ≈ 0.96).
- **Supports:** HRV features — large-cohort backing for using short resting samples; complements Esco & Flatt (athletes) with a general-population sample.

---

## 13. Cao et al. (2022) — Oura Ring nocturnal HR/HRV vs ECG

- **Short citation:** Cao et al., *J Med Internet Res* 2022
- **Authors:** Rui Cao, Iman Azimi, Fatemeh Sarhaddi, Hannakaisa Niela-Vilen, Anna Axelin, Pasi Liljeberg, Amir M. Rahmani
- **Year / Venue:** 2022 — *Journal of Medical Internet Research*, 24(1):e27487
- **DOI:** https://doi.org/10.2196/27487 (PMID 35040799; PMC8808342)
- **Plain-English finding:** A smart ring worn at night measured resting heart rate and one key heart-rate-variability number (RMSSD) almost as accurately as a medical ECG.
- **Key numbers:** Oura vs ECG, 5-minute and whole-night tests; **HR and RMSSD were accurate in both tests**; SDNN, pNN50, AVNN and HF were acceptable only when averaged over the whole night; **LF and LF/HF had high error** in both tests. Time-domain (RMSSD) beats frequency-domain on a ring.
- **Supports:** HRV features / data-layer — tells Beacon to trust ring-derived **RMSSD and night-averaged** values and to avoid leaning on LF/HF from wearables.

---

## 14. Dial et al. (2025) — Multi-wearable nocturnal RHR/HRV validation vs ECG

- **Short citation:** Dial et al., *Physiological Reports* 2025
- **Authors:** M. A. Dial et al. (Physiological Reports)
- **Year / Venue:** 2025 — *Physiological Reports*, 13(16):e70527
- **DOI:** https://doi.org/10.14814/phy2.70527 (PMC12367097)
- **Plain-English finding:** Comparing five popular wearables against a medical ECG during sleep, the Oura rings matched the ECG best for both resting heart rate and heart-rate-variability.
- **Key numbers:** **13 healthy adults (6 female), 536 nights**, 5 devices (Garmin Fenix 6, Oura Gen 3, Oura Gen 4, Polar Grit X Pro, Whoop 4.0); Oura Gen 3/4 had the highest HRV agreement; for resting HR, Oura Gen 3 CCC = 0.97 (MAPE 1.67%) and Gen 4 CCC = 0.98 (MAPE 1.94%), beating Whoop (CCC 0.91) and Polar (CCC 0.86); Garmin lowest.
- **Supports:** HRV features / device-trust weighting — recent, multi-device evidence on which wearables' night HR/HRV Beacon should weight most.

---

## Coverage summary

| Beacon target | Papers |
|---|---|
| R4 recovery/burnout — HRV drift (down) | 2, 4, 5, 9 |
| R4 — functional overreaching (HRV up) | 6, 7, 9 (contrast), 10 |
| R4 — which HRV summary to trust (rolling avg, CV) | 8, 10 |
| HRV feature norms & interpretation | 1 |
| HRV feature: valid short-sample measurement | 11, 12 |
| HRV feature: wearable device accuracy | 13, 14 |
| HRV-guided training / actionability | 2, 3 |
| HRV as a real health/mortality signal (user trust) | 4, 5 |

All 14 verified against a live DOI / PMID / PMC page on 18 July 2026. Target was ≥12.
