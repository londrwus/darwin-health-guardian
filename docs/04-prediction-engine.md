# 04 · Prediction Engine

Three layers, in order: **(1) trained model → (2) research rules → (3) DeepSeek reasoning.** The model produces scores; rules produce hard flags with citations; DeepSeek explains both in plain English and drafts actions. DeepSeek never invents a risk the lower layers didn't produce.

## 1. Trained model (small + fast, trained on Modal)
- **Type**: LightGBM (or sklearn GradientBoosting) classifiers/regressors — one per target. Inference is sub-millisecond; total artifact size a few MB, loaded at startup. **≤2s rule**: see docs/02 latency budget; never call a network for inference.
- **Features** (per user-day, from `daily_features`): 7/14/28-day rolling means & deltas and personal-baseline z-scores for resting_hr, hrv, resp_rate, sleep_duration, sleep_efficiency, temp_deviation, steps, walking_speed, walking_steadiness, walking_asymmetry, recovery_score; day-of-week; data-completeness mask (model must tolerate missing wearable channels → train with channel-dropout augmentation so iPhone-only users still get gait/activity outputs).
- **Targets** (next 7 days unless noted):
  - `illness_risk` — probability of illness onset (resp infection pattern)
  - `recovery_burnout` — overtraining/exhaustion state
  - `cardio_drift` — sustained adverse RHR/HRV/activity trend (90-day, regression on slope)
  - `mobility_decline` — gait/steadiness deterioration (90-day)
  - `sleep_degradation` — sleep regularity/quality down-trend
  - `cycle_phase_shift` (where temp available) — temperature-pattern deviation
- **Training data**: public datasets pulled + preprocessed in `training/` on Modal:
  - **LifeSnaps** (71 users × 4 months Fitbit; SRRS/mood labels)
  - **PMData** (16 participants × 5 months, Fitbit + wellness reports + injuries/illness logs)
  - **MMASH** (24 users, HR/HRV/sleep/activity)
  - PhysioNet "Motion and heart rate from a wrist-worn tracker" (sleep staging)
  - Plus **synthetic personas** (docs/03) as augmentation — label injected events explicitly. It is FINE (and honest) that a hackathon model leans on synthetic augmentation; say so on the slide, judges respect it.
- **Training loop**: `modal run training/train.py` → downloads datasets (cache in a Modal volume) → builds the same `daily_features` → time-series CV split by user → trains all targets → writes `models/{target}_v{n}.joblib` + `models/metrics.json` (AUC per target — shown in demo for credibility).
- Keep it deliberately small: ~2–4h of work budget. If a target won't learn, drop to rules-only for that target and move on.

## 2. Research rules (docs/05 is the source of truth)
Deterministic checks against personal baselines (28d rolling mean/std per metric). Each rule fires with: metric evidence, threshold, citation. Rules can fire even when the model is uncertain — and every rule hit is attached to the prediction card as `citation`.

## 3. DeepSeek reasoning layer (`predict/narrate.py`)
Input: model scores + fired rules + last 14 days of features + user plan. Output (streamed):
- `headline` (one plain sentence, reading age ~11)
- `action` (exactly one concrete thing to do)
- `narrative` (3–5 sentences, cites the research by name)
- `clinician_note` (SBAR-ish technical paragraph — feeds the eMed "connect to clinical teams" story)
Strict JSON via DeepSeek JSON mode; temperature low; system prompt forbids diagnosis language and new risks.

## Labels loop (the clever bit — mention in pitch)
Verification-call answers ("yes I had a cold", "no, just travel") are written to `labels` and become training data. The product generates its own ground truth. `make train` retrains including labels.
