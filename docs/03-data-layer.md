# 03 · Data Layer

## Integrations (priority order)
1. **Apple Health export.zip** (PRIMARY — the user's own real data is iPhone-only, no Watch).
   - Stream-parse `export.xml` with `lxml.etree.iterparse` (real exports are 100MB–1GB; never load into memory; clear elements as you go).
   - Known gotchas: broken XML DTD header in some exports (strip/repair before parse); duplicate records from multiple sources.
   - **Dedup rule**: same (type, start, end) from multiple sources → keep by source priority Watch > iPhone > third-party apps. Otherwise metrics inflate (classic bug).
   - Record types to ingest (map from `HKQuantityTypeIdentifier*` / `HKCategoryTypeIdentifier*`):
     steps, distance, flights, active/basal energy, **walkingSpeed, walkingStepLength, walkingAsymmetryPercentage, walkingDoubleSupportPercentage, appleWalkingSteadiness, sixMinuteWalkTestDistance**, heartRate, restingHeartRate, heartRateVariabilitySDNN, respiratoryRate, oxygenSaturation, bodyMass, bodyTemperature/appleSleepingWristTemperature, sleepAnalysis (stages), vo2Max, headphoneAudioExposure, mindfulSession, HKCategory AFib burden / irregular rhythm notifications if present.
   - **iPhone-only reality** (the user's own export): expect steps, distance, flights, walking metrics, headphone audio — NO HRV/RHR/sleep/temp. The system must degrade gracefully: gait/activity predictions fire; wearable-dependent cards show "connect a wearable to unlock" state.
2. **Oura v2 REST API** (personal access token; easiest): daily_sleep, daily_readiness, daily_activity, sleep periods, **temperature_deviation**, heartrate.
3. **Whoop API** (OAuth): recovery (recovery_score, resting_heart_rate, hrv_rmssd_milli), sleep, cycle (strain), workout. Register the OAuth app BEFORE the event.
4. Roadmap only (do not build): Google Health Connect, Garmin, HealthKit live SDK.

## Unified schema (PostgreSQL)
```
users(id, name, phone_e164, tz, created_at)
metric_samples(id, user_id, metric TEXT, ts_start, ts_end, value DOUBLE, unit,
               source TEXT, provider TEXT, quality SMALLINT)
  -- metric is our canonical name: 'steps','resting_hr','hrv_sdnn','hrv_rmssd',
  -- 'resp_rate','walking_speed','walking_steadiness','walking_asymmetry',
  -- 'sleep_stage','sleep_duration','temp_deviation','recovery_score','strain',
  -- 'spo2','vo2max','weight','readiness' ... (normalize.py owns the mapping table)
daily_features(user_id, date, feature JSONB)      -- built incrementally at ingest
baselines(user_id, metric, window, mean, std, updated_at)  -- rolling 28d personal baseline
predictions(id, user_id, run_at, area, risk_level, score, trend, headline, action,
            citation JSONB, technical_detail, model_version)
plans(user_id, plan JSONB, updated_at)
calls(id, user_id, kind, status, started_at, transcript, summary, clinician_summary JSONB)
labels(user_id, date, area, outcome, source)      -- from verification calls: ground truth
orders(id, user_id, item, status, created_at)     -- mock pharmacy
```
Unit rule: canonical units only (HRV ms, temp °C deviation, speed m/s); convert at ingest.

## Synthetic data (MUST feel real — will be shown to judges)
Generator in `synthetic/` producing **provider-shaped raw files** that flow through the SAME ingest pipeline as real data (never insert synthetic rows directly into PG — that's how demos get caught):
- Apple Health `export.xml` (correct HK identifiers, sources "Apple Watch"/"iPhone", overlapping duplicates included so dedup is exercised)
- Oura v2 JSON responses · Whoop API JSON responses
- Personas (6–8, 9–12 months daily data), each = baseline profile + circadian & weekday/weekend structure + gaussian noise + realistic missingness (charging gaps, forgotten wear) + **injected storylines**:
  1. "Maya, 34, Oura" — regular cycles visible in temp_deviation; late luteal temp shifts (women's-health card)
  2. "David, 58, Apple Watch" — 6-month resting-HR creep +6bpm, walking speed −12% (cardio-metabolic + frailty drift; the eMed chronic patient)
  3. "Tom, 29, Whoop" — overtraining: HRV down-trend, poor recovery, strain high (burnout card)
  4. "Sarah, 45, Apple Watch" — acute illness: resp_rate +2/min & RHR +8bpm 2 days BEFORE symptom day (the killer demo — 'we flagged it before she felt it')
  5. "Priya, 51, Oura" — perimenopause temperature instability + sleep fragmentation
  6. "James, 67, iPhone-only" — proves no-wearable value: steadiness decline → fall-risk card
- Parameters (means/stds/event magnitudes) taken from published values in docs/05 so signals match what the model was trained on.
- Generation can run as a Modal batch job for speed.
