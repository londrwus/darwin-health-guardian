# Research Papers — LLMs & AI Agents for Health, and Digital Biomarkers

**Domain:** Large language models and AI agents that turn wearable/personal data into health insight; foundation models for physiological signals; clinical-reasoning benchmarks; retrieval-grounded medical QA; AI safety in clinical advice.

**Why this file exists (Beacon pitch):** These papers ground three things — (a) the *"why now"* story that LLMs + wearable foundation models can reason over personal health data at expert level; (b) Beacon's *ask-why* grounded explanations; and (c) our *safety* posture (never diagnose, cite evidence, escalate red flags).

All entries below were checked against a live publisher / PMC / arXiv URL or a resolving DOI. Last verified: 18 July 2026.

Beacon rule key: R1 illness · R2 cardio-drift · R3 mobility · R4 recovery-burnout · R5 sleep-regularity · R6 cycle-temperature · R7 fall-risk · R8 adherence.

---

## 1. PH-LLM — Personal Health Large Language Model for sleep & fitness coaching

- **Short citation:** Cosentino, Belyaeva, Liu et al., *Nature Medicine* 2025 (PH-LLM)
- **Authors:** Justin Cosentino, Anastasiya Belyaeva, Xin Liu, Nicholas A. Furlotte, et al. (Google)
- **Year:** 2025
- **Venue:** Nature Medicine, 31:3394–3403
- **DOI / URL:** https://doi.org/10.1038/s41591-025-03888-0 · preprint https://arxiv.org/abs/2406.06474
- **Plain-English finding:** A version of Google's Gemini model, taught to read numbers from watches and phones, gave sleep and fitness advice that matched or beat human experts.
- **Key quantitative result:** Beat expert humans on sleep-medicine (79% vs 76%) and fitness (88% vs 71%) multiple-choice exams; evaluated on 857 real-world case studies; performed on par with experts for fitness coaching.
- **Supports:** *Ask-why* narrative generation + "why now" pitch; R4 (recovery/burnout) and R5 (sleep) coaching language; evidence that an LLM can reason over daily wearable summaries.

---

## 2. PHIA — Personal Health Insights Agent (wearable data → insights)

- **Short citation:** Merrill, Paruchuri et al., *Nature Communications* 2025 (PHIA)
- **Authors:** Mike A. Merrill, Akshay Paruchuri, Naghmeh Rezaei, et al. (Google)
- **Year:** 2025
- **Venue:** Nature Communications, article s41467-025-67922-y
- **DOI / URL:** https://doi.org/10.1038/s41467-025-67922-y · preprint https://arxiv.org/abs/2406.06464 · code https://github.com/yahskapar/personal-health-insights-agent
- **Plain-English finding:** An AI agent that writes and runs its own code (and searches the web) can answer tricky questions about your own step, sleep and heart data — and knows when to refuse unsafe medical questions.
- **Key quantitative result:** 84% accuracy on objective numerical questions; 83% favourable ratings on open-ended questions; two benchmark sets of 4,000+ questions; 650-hour human expert evaluation; refused clinical-diagnosis requests (safety).
- **Supports:** Beacon's agent architecture (code + retrieval over the user's own metrics); *ask-why* grounding; safety-by-refusal behaviour (rule R8 adherence / general safety guardrails).

---

## 3. Apple — Behavioral-data foundation model beats raw sensor models

- **Short citation:** Erturk, Kamran, Abbaspourazad et al., arXiv 2025 (Behavioral FM)
- **Authors:** Eray Erturk, Fahad Kamran, Salar Abbaspourazad, Sean Jewell, Harsh Sharma, Yujie Li, Sinead Williamson, Nicholas J. Foti, Joseph Futoma (Apple)
- **Year:** 2025
- **Venue:** arXiv preprint (cs.LG)
- **DOI / URL:** https://arxiv.org/abs/2507.00191
- **Plain-English finding:** Modeling higher-level behavior from a watch (like activity and mobility) predicts health better than modeling the raw sensor squiggles, and is cheaper to run.
- **Key quantitative result:** Trained on 2.5 billion hours of wearable data from 162,000 people; evaluated on 57 health tasks; strongest on behavior-driven tasks (e.g. sleep) and improves further when combined with raw-sensor representations.
- **Supports:** Beacon's model-target design (use derived behavioral metrics, not raw signal, for the ≤2s prediction path); R3 (mobility) and R5 (sleep); "why now" foundation-model story.

---

## 4. Apple — Foundation models for wearable biosignals (PPG & ECG)

- **Short citation:** Abbaspourazad et al., ICLR 2024 (AHMS biosignal FM)
- **Authors:** Salar Abbaspourazad, Oussama Elachqar, Andrew C. Miller, Saba Emrani, Udhyakumar Nallasamy, Ian Shapiro (Apple)
- **Year:** 2024
- **Venue:** ICLR 2024 (arXiv 2312.05409)
- **DOI / URL:** https://arxiv.org/abs/2312.05409
- **Plain-English finding:** Watch heart signals (PPG and ECG) from a huge, real-world study can train an AI that, without labels, already "knows" facts about a person's age, sex and health conditions.
- **Key quantitative result:** Self-supervised training on ~141,000 participants over ~3 years from the Apple Heart and Movement Study; learned embeddings encode demographics and health conditions; first foundation models built on large-scale consumer-wearable PPG/ECG.
- **Supports:** Model-target feasibility for physiological-signal features; R2 (cardio-drift); reduces reliance on labeled data — relevant to Beacon's synthetic-data + limited-label setting.

---

## 5. Med-PaLM 2 — Toward expert-level medical question answering

- **Short citation:** Singhal, Tu et al., *Nature Medicine* 2025 (Med-PaLM 2)
- **Authors:** Karan Singhal, Tao Tu, Juraj Gottweis, et al. (Google)
- **Year:** 2025
- **Venue:** Nature Medicine, 31:943–950
- **DOI / URL:** https://doi.org/10.1038/s41591-024-03423-7 · preprint https://arxiv.org/abs/2305.09617
- **Plain-English finding:** A medical AI reached the level of human doctors when answering US medical-licensing-style questions, and physicians often preferred its longer written answers.
- **Key quantitative result:** 86.5% on the MedQA (USMLE-style) benchmark (>19% jump over Med-PaLM); physicians preferred its answers to other physicians' on 8 of 9 clinical quality axes; rated as safe as physician answers.
- **Supports:** Clinical-reasoning benchmark backing for *ask-why* explanations; sets the bar for "grounded, expert-level" text quality Beacon aims for; safety framing.

---

## 6. Med-PaLM — Large language models encode clinical knowledge

- **Short citation:** Singhal et al., *Nature* 2023 (Med-PaLM / MultiMedQA)
- **Authors:** Karan Singhal, Shekoofeh Azizi, Tao Tu, S. Sara Mahdavi, et al. (Google)
- **Year:** 2023
- **Venue:** Nature, 620(7972):172–180
- **DOI / URL:** https://arxiv.org/abs/2212.13138 · publisher https://www.nature.com/articles/s41586-023-06291-2
- **Plain-English finding:** Big language models already hold a lot of medical knowledge, and a careful human-scoring checklist (is it factual? could it cause harm?) is needed to judge them safely.
- **Key quantitative result:** Flan-PaLM reached 67.6% on MedQA (>17% over prior state of the art); introduced MultiMedQA + HealthSearchQA benchmarks and a human-evaluation framework across factuality, reasoning, harm and bias.
- **Supports:** The *ask-why* grounding + our human-facing safety-scoring mindset (factuality/harm axes); benchmark heritage behind Beacon's LLM narrative.

---

## 7. Almanac — Retrieval-augmented language models for clinical medicine

- **Short citation:** Zakka, Shad, Hiesinger et al., *NEJM AI* 2024 (Almanac)
- **Authors:** Cyril Zakka, Rohan Shad, William Hiesinger, et al. (Stanford)
- **Year:** 2024
- **Venue:** NEJM AI, 1(2)
- **DOI / URL:** https://doi.org/10.1056/aioa2300068 · open access https://pmc.ncbi.nlm.nih.gov/articles/PMC10857783/
- **Plain-English finding:** Giving a medical AI a trusted document library to quote from (instead of relying on memory) made its answers more correct, more complete, and much harder to trick with adversarial prompts.
- **Key quantitative result:** Significant gains over standard LLMs across factuality, completeness, user preference and adversarial safety; retriever-based scoring made it more robust to adversarial prompts than ChatGPT.
- **Supports:** Beacon's retrieval-grounded rule/citation approach (every prediction shows its research source); safety against prompt manipulation.

---

## 8. Systematic review — Testing & evaluation of health-care LLMs

- **Short citation:** Bedi, Liu, Orr-Ewing et al., *JAMA* 2025 (LLM evaluation review)
- **Authors:** Suhana Bedi, Yutong Liu, Lucy Orr-Ewing, et al.
- **Year:** 2025
- **Venue:** JAMA, 333(4):319–328
- **DOI / URL:** https://doi.org/10.1001/jama.2024.21700 · https://jamanetwork.com/journals/jama/fullarticle/2825147
- **Plain-English finding:** Across hundreds of studies, almost none of the medical AI systems were tested on real patient data — showing why careful, real-world safety testing (like Beacon plans) matters.
- **Key quantitative result:** Reviewed 519 studies (Jan 2022–Feb 2024); only ~5% evaluated the LLM on real patient-care data; most used exam questions or vignettes; question-answering and diagnosis were the most common tasks.
- **Supports:** Safety / evaluation-rigor pitch; justifies Beacon's guardrails, citations and "never diagnose" stance as a differentiator, not a disclaimer.

---

## 9. Apple Heart Study — Smartwatch identification of atrial fibrillation

- **Short citation:** Perez, Mahaffey et al., *NEJM* 2019 (Apple Heart Study)
- **Authors:** Marco V. Perez, Kenneth W. Mahaffey, Mintu P. Turakhia, et al. (Stanford / Apple)
- **Year:** 2019
- **Venue:** New England Journal of Medicine, 381:1909–1917
- **DOI / URL:** https://doi.org/10.1056/NEJMoa1901183
- **Plain-English finding:** A smartwatch that watches your pulse can spot an irregular heartbeat (atrial fibrillation) in everyday life, and most of the time its alerts were real.
- **Key quantitative result:** 419,297 participants; 0.52% received an irregular-pulse notification; among those who wore a follow-up ECG patch, 84% of notification periods showed confirmed atrial fibrillation (positive predictive value).
- **Supports:** R2 (cardio-drift) — validity of pulse-based alerts from consumer wearables; "why now" evidence that watch signals map to real cardiac events; safety framing (alert ≠ diagnosis, needs confirmation).

---

## 10. Pre-symptomatic detection of COVID-19 from smartwatch data

- **Short citation:** Mishra, Snyder et al., *Nature Biomedical Engineering* 2020 (Wearable illness detection)
- **Authors:** Tejaswini Mishra, Meng Wang, Ahmed A. Metwally, Gireesh K. Bogu, Michael P. Snyder, et al. (Stanford)
- **Year:** 2020
- **Venue:** Nature Biomedical Engineering, 4:1208–1220
- **DOI / URL:** https://doi.org/10.1038/s41551-020-00640-6
- **Plain-English finding:** A watch can notice your body changing — like a rising resting heart rate — days before you feel sick, which can flag an infection early.
- **Key quantitative result:** Of 32 COVID-19 cases (from ~5,300 participants), 26 (81%) showed changes in heart rate, steps or sleep; 22 of 25 cases with symptom data were detectable at or before symptom onset (4 at least 9 days earlier); a resting-heart-rate alarm could have flagged 63% pre-symptomatically.
- **Supports:** R1 (illness) — the core scientific basis for Beacon's resting-heart-rate illness-drift rule; validates baseline-relative RHR as a wearable metric.

---

## 11. Capabilities of GPT-4 on medical challenge problems

- **Short citation:** Nori, King, McKinney et al., arXiv 2023 (GPT-4 medical)
- **Authors:** Harsha Nori, Nicholas King, Scott Mayer McKinney, Dean Carignan, Eric Horvitz (Microsoft / OpenAI)
- **Year:** 2023
- **Venue:** arXiv preprint
- **DOI / URL:** https://arxiv.org/abs/2303.13375
- **Plain-English finding:** A general-purpose AI (GPT-4), with no medical training, passed US medical-licensing exams comfortably and was better at knowing when it was right.
- **Key quantitative result:** Exceeded the USMLE passing score by >20 points (~87% accuracy); outperformed GPT-3.5 and the medical-tuned Med-PaLM; markedly better probability calibration than GPT-3.5.
- **Supports:** "Why now" for using a strong general LLM (DeepSeek) for Beacon's reasoning; calibration matters for *ask-why* confidence; benchmark reference.

---

## 12. Scaling Wearable Foundation Models — the Large Sensor Model (LSM)

- **Short citation:** Narayanswamy et al., arXiv 2024 (Google LSM)
- **Authors:** Girish Narayanswamy, Xin Liu, Kumar Ayush, Yuzhe Yang, Xuhai Xu, Daniel McDuff, et al. (Google Research / Health / DeepMind)
- **Year:** 2024
- **Venue:** arXiv preprint
- **DOI / URL:** https://arxiv.org/abs/2410.13638
- **Plain-English finding:** When trained on a huge amount of watch data, an AI keeps getting better at filling in and predicting a person's body signals — the same "bigger data helps" pattern seen in chatbots.
- **Key quantitative result:** Up to 40 million hours of multimodal wearable data (heart rate, HRV, electrodermal activity, accelerometer, skin temperature, altimeter) from 165,090 people; up to 38% improvement over traditional imputation; enables sample-efficient activity/exercise classification.
- **Supports:** Model-target roadmap (multimodal physiological forecasting); R4 (recovery) and R6 (temperature) feature feasibility; "why now" scaling story.

---

## 13. AMIE — Toward conversational diagnostic artificial intelligence

- **Short citation:** Tu et al., *Nature* 2025 (AMIE)
- **Authors:** Tao Tu, Mike Schaekermann, Anil Palepu, et al. (Google Research / DeepMind)
- **Year:** 2025
- **Venue:** Nature, 642(8067):442–450
- **DOI / URL:** https://doi.org/10.1038/s41586-025-08866-7 · https://pmc.ncbi.nlm.nih.gov/articles/PMC12158756/
- **Plain-English finding:** An AI that talks with patients to take their history matched or beat family doctors on getting the diagnosis right and on being empathetic, in a careful blinded test.
- **Key quantitative result:** Randomized, double-blind crossover study; 159 case scenarios (Canada, UK, India); AMIE vs 20 primary-care physicians; AMIE matched or outperformed PCPs across diagnostic accuracy, history-taking, management, communication and empathy (rated by specialists and patient-actors).
- **Supports:** Beacon's voice agent design (structured history-taking, empathy, communication) and safety framing; evidence that conversational AI can support — not replace — clinicians.
