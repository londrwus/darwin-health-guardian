# 05 · Research-Grounded Rules (source of truth for prediction logic)

Every rule = trigger vs PERSONAL 28-day baseline (not population), plus the citation surfaced to the user. Implement in `predict/rules.py` as data (list of rule dicts), not code branches. Verify exact citation strings during build; if a paper can't be confirmed, keep the rule but soften the citation to the strongest confirmed source.

| # | Area | Trigger (vs personal baseline) | Grounding (surface to user) |
|---|---|---|---|
| R1 | Illness onset | resp_rate ≥ +1.5/min for 2+ nights AND (RHR ≥ +5bpm OR HRV z ≤ −1.5) | WHOOP respiratory-rate COVID study (Miller et al., PLOS ONE 2020); Stanford wearable pre-symptomatic detection (Mishra et al., Nat. Biomed. Eng. 2020) |
| R2 | Cardio drift | RHR 28d mean ≥ +4bpm vs 90d ago, sustained 3+ weeks | Resting-HR trajectory ↔ CV & all-cause mortality risk (multiple cohorts, e.g. Jouven; UK Biobank analyses) |
| R3 | Mobility / frailty | walking_speed 28d mean −10% vs 90d ago OR appleWalkingSteadiness enters "Low" OR asymmetry ≥ +50% relative | Gait speed ↔ survival (Studenski et al., JAMA 2011); Apple Walking Steadiness fall-risk framework |
| R4 | Recovery / burnout | HRV z ≤ −1.5 for 5+ days AND sleep_duration deficit ≥ 1h vs baseline AND (strain high if Whoop) | HRV as overtraining/recovery marker (Plews et al.; Whoop recovery literature) |
| R5 | Sleep regularity | Sleep-onset time SD (7d) ≥ 90min OR regularity index falling 3 weeks | Sleep Regularity Index ↔ mortality risk, > duration (Windred et al., Sleep 2024) |
| R6 | Women's health: cycle/temperature | temp_deviation pattern breaks established biphasic cycle OR sustained instability ≥ 3 cycles (age 45+ → perimenopause framing) | Oura wrist-temperature ovulation/cycle validation studies; wearable temp in perimenopause research |
| R7 | Fall risk (iPhone-only capable) | walking_double_support ≥ +20% relative AND steadiness ↓ | Apple Mobility Metrics validation papers |
| R8 | Engagement lapse (eMed adherence tie-in) | no data uploads/wear for 5+ days after previously regular | Digital-programme dropout literature; eMed's 90% vs 40–60% industry adherence framing |
| R9 | Red flag (calls only) | user reports chest pain / one-sided weakness / severe breathlessness during any call | NOT a prediction — immediate script: advise 999 (emergency) / 111 (urgent), end AI involvement, escalate |

## Additional grounding for the pitch (why "now")
- PH-LLM (Nature Medicine 2025): LLM fine-tuned on wearable data exceeded human-expert exam scores (sleep 79% vs 76%, fitness 88% vs 71%).
- PHIA (Nature Communications 2026): LLM agents that write/run code over wearable data answer personal-health questions accurately — our "ask why" pattern.
- Apple's WBM (arXiv 2507.00191): behavioural wearable embeddings predict health states — validates the feature approach.
- Aon/eMed analyses: adherent GLP-1 use ↔ 44% fewer major-CV-event hospitalisations — adherence (R8) is medically material, not engagement vanity.

## Rule → card contract
Each fired rule yields: `{area, risk_level: green|amber|red, evidence: [metric deltas], citation: {short, url}, suggested_action}`. Model score and rule flags merge in `predict/merge.py`: rules can raise but never lower a model's risk level.
