# Oura API v2 & Whoop API v2 — Response Shapes (research, current July 2026)

Purpose: precise enough to (a) write a synthetic-data writer that emits realistic provider-shaped JSON, and (b) later write real HTTP clients. Field names, endpoint paths, and value ranges below are exact where sourced; realistic ranges are annotated `[range]`.

Primary sources (inline links throughout):
- Oura API v2 docs: https://cloud.ouraring.com/v2/docs (JS-rendered; schema mirrored via clients below)
- Oura auth docs: https://cloud.ouraring.com/docs/authentication
- Whoop developer docs: https://developer.whoop.com/api/
- Whoop v1→v2 migration: https://developer.whoop.com/docs/developing/v1-v2-migration/
- Whoop recovery model: https://developer.whoop.com/docs/developing/user-data/recovery/
- hedgertronic/oura-ring (Python client, field lists): https://github.com/hedgertronic/oura-ring
- openwearables Oura/Whoop blogs: https://openwearables.io/blog/oura-api-accessing-ring-data-sleep-hrv-readiness · https://openwearables.io/blog/whoop-api-recovery-strain-sleep-data-for-developers

---

## ⚠️ WARNINGS — reality vs project docs

1. **Oura personal access tokens are DEPRECATED (December 2025).** `docs/03-data-layer.md` line 11 says Oura is "personal access token; easiest". This is no longer true for **new** tokens: Oura deprecated personal access tokens in December 2025; new ones can no longer be created and OAuth2 is the only supported auth for new integrations. Previously-issued PATs *may still work for now*. Source: https://cloud.ouraring.com/v2/docs and multiple client maintainers (e.g. https://github.com/Pinta365/oura_api, https://jsr.io/@pinta365/oura-api). **Impact for hackathon:** if the user already holds a PAT (env `OURA_ACCESS_TOKEN`), it still authenticates as `Authorization: Bearer <token>` and works — keep using it for the demo. But do NOT assume you can mint a fresh PAT at the event. Have OAuth2 as fallback. For the **synthetic writer this is irrelevant** — we only emit JSON bodies, no auth.

2. **Whoop v1 is fully removed (deadline 1 Oct 2025).** `docs/03` line 12 just says "Whoop API (OAuth)". Current reality: **v2 only**; v1 API + v1 webhooks were shut off after 2025-10-01. IDs changed from integers to UUIDs for sleep/workout (cycle IDs remain int64). Source: https://developer.whoop.com/docs/developing/v1-v2-migration/. Register the OAuth app before the event (docs already say this).

3. **Whoop recovery is NOT a top-level dated collection like Oura's daily_* endpoints.** Recovery is keyed to a **cycle** (and references a **sleep** UUID). To get "today's recovery" you fetch the current cycle then its recovery. The synthetic writer must generate cycle_id/sleep_id linkage, not standalone dated recovery rows.

4. **Oura `temperature_deviation` / `temperature_trend_deviation` live on `daily_readiness`**, NOT on a dedicated temperature endpoint (there is no `/temperature` collection in v2). Persona "Maya/Priya" temp storylines must be written into daily_readiness records. (Detailed per-night `sleep` periods carry no temperature field in v2.)

---

# OURA API v2

## Base URL & auth
- REST base: `https://api.ouraring.com/v2`
- All data endpoints: `https://api.ouraring.com/v2/usercollection/<resource>`
- Header: `Authorization: Bearer <access_token>`
- OAuth2 authorize URL: `https://cloud.ouraring.com/oauth/authorize`
- OAuth2 token URL: `https://api.ouraring.com/oauth/token`
- OAuth scopes: `personal`, `daily`, `heartrate`, `workout`, `session`, `spo2`, `ring_configuration`, `tag`
  Source: https://openwearables.io/blog/oura-api-accessing-ring-data-sleep-hrv-readiness
- Refresh tokens are **single-use**: the refresh response returns a new `refresh_token` you MUST persist (old one is invalidated). Client-only/implicit flow has no refresh; token TTL ~30 days.
- Rate limit: **5000 requests / 5-minute window** (per-token and per-application layers); over-limit → `429 Too Many Requests`.
- Errors: `401` bad/expired/revoked token; `403` missing scope or lapsed Oura Membership (Gen3+ without active membership cannot be read via API).

## Common query params & envelope
- Daily/period endpoints: `start_date`, `end_date` (ISO `YYYY-MM-DD`, inclusive-ish; end is exclusive of the next day boundary).
- Time-series endpoints (heartrate): `start_datetime`, `end_datetime` (ISO 8601 with tz).
- Pagination: response envelope is `{ "data": [ ... ], "next_token": "<str|null>" }`; pass `next_token` back as query param to page.

```json
{ "data": [ /* records */ ], "next_token": null }
```

Single record fetch: `GET /v2/usercollection/<resource>/<document_id>` returns the bare record (no envelope).

---

## 1. `daily_sleep` — `GET /v2/usercollection/daily_sleep`
Daily **sleep SCORE summary** (one per day). NOT the detailed sleep; see `sleep` below.

Fields: `id` (uuid), `day` (date), `score` (int 0–100), `timestamp` (ISO with tz, midnight of day), `contributors` (object, each 0–100 int or null).

`contributors`: `deep_sleep`, `efficiency`, `latency`, `rem_sleep`, `restfulness`, `timing`, `total_sleep`.

```json
{
  "id": "c9f2a3b1-1e44-4b0a-9f0c-2a7e5d1c8b90",
  "day": "2026-07-16",
  "score": 82,
  "timestamp": "2026-07-16T00:00:00+00:00",
  "contributors": {
    "deep_sleep": 88,
    "efficiency": 96,
    "latency": 74,
    "rem_sleep": 80,
    "restfulness": 61,
    "timing": 92,
    "total_sleep": 85
  }
}
```
Realistic: `score` healthy 70–90, poor nights 40–65. contributors 40–100.

---

## 2. `daily_readiness` — `GET /v2/usercollection/daily_readiness`
Daily readiness score + **temperature deviation lives here**.

Fields: `id` (uuid), `day` (date), `score` (int 0–100), `timestamp` (ISO), `temperature_deviation` (float °C, nullable), `temperature_trend_deviation` (float °C, nullable), `contributors` (object 0–100 ints, nullable members).

`contributors`: `activity_balance`, `body_temperature`, `hrv_balance`, `previous_day_activity`, `previous_night`, `recovery_index`, `resting_heart_rate`, `sleep_balance`.

```json
{
  "id": "8f9a5221-639e-4a85-81cb-4065ef23f979",
  "contributors": {
    "activity_balance": 56,
    "body_temperature": 98,
    "hrv_balance": 75,
    "previous_day_activity": null,
    "previous_night": 35,
    "recovery_index": 47,
    "resting_heart_rate": 94,
    "sleep_balance": 73
  },
  "day": "2026-07-16",
  "score": 66,
  "temperature_deviation": -0.2,
  "temperature_trend_deviation": 0.1,
  "timestamp": "2026-07-16T00:00:00+00:00"
}
```
Source (exact schema/example): https://cloud.ouraring.com/v2/docs (mirrored in WebSearch of official docs).

**Value ranges / semantics for synthetic storylines:**
- `temperature_deviation`: nightly deviation from personal baseline, °C. Typical **−0.5 to +0.5**; illness/luteal-phase spikes **+0.6 to +1.5**. This is the field to move for Sarah (illness), Maya/Priya (cycle/perimenopause). Baseline ~0.0.
- `temperature_trend_deviation`: smoothed multi-day trend, °C, smaller amplitude (**−0.3 to +0.3** typical).
- `score`: healthy 70–90; illness/overtraining dips to 40–60.
- Note: canonical unit in our schema (`docs/03`) is °C deviation — Oura already reports °C, no conversion.

---

## 3. `daily_activity` — `GET /v2/usercollection/daily_activity`
Fields: `id`, `day`, `timestamp`, `score` (int 0–100), `active_calories` (int kcal), `total_calories` (int kcal), `target_calories` (int), `steps` (int), `equivalent_walking_distance` (int m), `average_met_minutes` (float), `high_activity_met_minutes` (int), `medium_activity_met_minutes` (int), `low_activity_met_minutes` (int), `sedentary_met_minutes` (int), `high_activity_time` (int s), `medium_activity_time` (int s), `low_activity_time` (int s), `sedentary_time` (int s), `resting_time` (int s), `non_wear_time` (int s), `inactivity_alerts` (int), `meters_to_target` (int), `target_meters` (int), `class_5_min` (string of digits, one char per 5-min bucket), `contributors` (object 0–100 ints), `met` (time-series object: `{ "interval": 60, "items": [float,...], "timestamp": "<ISO>" }`).

`contributors`: `meet_daily_targets`, `move_every_hour`, `recovery_time`, `stay_active`, `training_frequency`, `training_volume`.

`class_5_min` digit legend: `0`=non-wear, `1`=rest, `2`=inactive, `3`=low, `4`=medium, `5`=high activity. 288 chars = 24h × 12 buckets.

```json
{
  "id": "a1b2c3d4-0000-4a10-9f00-111122223333",
  "day": "2026-07-16",
  "timestamp": "2026-07-16T04:00:00+00:00",
  "score": 78,
  "active_calories": 512,
  "total_calories": 2489,
  "target_calories": 500,
  "steps": 10240,
  "equivalent_walking_distance": 7800,
  "average_met_minutes": 1.6,
  "high_activity_met_minutes": 45,
  "medium_activity_met_minutes": 210,
  "low_activity_met_minutes": 380,
  "sedentary_met_minutes": 90,
  "high_activity_time": 900,
  "medium_activity_time": 2400,
  "low_activity_time": 12600,
  "sedentary_time": 39600,
  "resting_time": 28800,
  "non_wear_time": 0,
  "inactivity_alerts": 2,
  "meters_to_target": -3000,
  "target_meters": 9000,
  "class_5_min": "1111112222333443...",
  "contributors": {
    "meet_daily_targets": 80,
    "move_every_hour": 70,
    "recovery_time": 90,
    "stay_active": 74,
    "training_frequency": 62,
    "training_volume": 66
  },
  "met": { "interval": 60, "items": [0.9, 1.0, 1.1], "timestamp": "2026-07-16T04:00:00+00:00" }
}
```
Realistic: `steps` 2k–18k; `active_calories` 150–900; `total_calories` 1800–3200; times in **seconds** and sum ≈ 86400 across activity+resting+non_wear.

---

## 4. `sleep` (detailed sleep periods) — `GET /v2/usercollection/sleep`
Per **sleep period** (can be >1/day: main + naps). This is where per-night HR/HRV/breath/durations live.

Fields (all durations in **seconds**, HRV in **ms**):
`id`, `day` (date the night is attributed to), `bedtime_start` (ISO+tz), `bedtime_end` (ISO+tz), `type` (enum: `long_sleep`|`late_nap`|`rest`|`sleep`|`deleted`), `period` (int, 0=main), `time_in_bed` (s), `total_sleep_duration` (s), `awake_time` (s), `deep_sleep_duration` (s), `light_sleep_duration` (s), `rem_sleep_duration` (s), `latency` (s), `efficiency` (int %), `restless_periods` (int), `average_heart_rate` (float bpm), `lowest_heart_rate` (int bpm), `average_hrv` (int ms, RMSSD-based), `average_breath` (float breaths/min), `readiness_score_delta` (float, nullable), `sleep_score_delta` (float, nullable), `low_battery_alert` (bool), `sleep_phase_5_min` (string digits, one/5-min), `movement_30_sec` (string digits, one/30-s), `heart_rate` (series obj), `hrv` (series obj).

`sleep_phase_5_min` legend: `1`=deep, `2`=light, `3`=REM, `4`=awake.
`movement_30_sec` legend: `1`=no motion … `4`=high motion.
Series objects: `{ "interval": 300, "items": [58, 57, null, 56, ...], "timestamp": "<ISO start>" }` (heart_rate interval=300s, hrv interval=300s; `items` may contain `null` gaps).

```json
{
  "id": "b6d7e8f9-2233-4c55-8a99-445566778899",
  "day": "2026-07-16",
  "type": "long_sleep",
  "period": 0,
  "bedtime_start": "2026-07-15T23:12:34+01:00",
  "bedtime_end": "2026-07-16T07:03:10+01:00",
  "time_in_bed": 28236,
  "total_sleep_duration": 26100,
  "awake_time": 2136,
  "deep_sleep_duration": 5400,
  "light_sleep_duration": 14400,
  "rem_sleep_duration": 6300,
  "latency": 540,
  "efficiency": 92,
  "restless_periods": 24,
  "average_heart_rate": 54.5,
  "lowest_heart_rate": 48,
  "average_hrv": 62,
  "average_breath": 14.2,
  "readiness_score_delta": null,
  "sleep_score_delta": null,
  "low_battery_alert": false,
  "sleep_phase_5_min": "2221112223333221...",
  "movement_30_sec": "1112111211...",
  "heart_rate": { "interval": 300.0, "items": [58, 57, 55, null, 54], "timestamp": "2026-07-15T23:12:34+01:00" },
  "hrv": { "interval": 300.0, "items": [48, 55, 61, null, 66], "timestamp": "2026-07-15T23:12:34+01:00" }
}
```
Source field list: https://github.com/hedgertronic/oura-ring (get_sleep_periods).

**Value ranges (map to our canonical metrics in `docs/03`):**
- `lowest_heart_rate` → our `resting_hr` proxy: healthy 42–58 bpm; David's creep storyline +6 over 6 months (e.g. 52→58).
- `average_hrv` (ms, RMSSD) → our `hrv_rmssd`: healthy 40–90 ms; Tom overtraining down-trend (e.g. 65→35).
- `average_breath` → our `resp_rate`: 12–18 /min; Sarah illness +2/min (14→16) 2 days pre-symptom.
- `total_sleep_duration`: 5–9h (18000–32400 s); fragmentation storylines raise `awake_time`/`restless_periods`, lower `efficiency`.
- `efficiency`: 80–96 healthy; fragmented 65–80.

---

## 5. `heartrate` — `GET /v2/usercollection/heartrate`
Time-series (not daily). Query `start_datetime` / `end_datetime` (ISO 8601 w/ tz).

Record fields: `bpm` (int), `source` (enum: `awake`|`rest`|`sleep`|`session`|`live`|`workout`), `timestamp` (ISO+tz).

```json
{
  "data": [
    { "bpm": 61, "source": "awake", "timestamp": "2026-07-16T09:15:00+01:00" },
    { "bpm": 54, "source": "sleep", "timestamp": "2026-07-16T03:20:00+01:00" }
  ],
  "next_token": null
}
```
Realistic `bpm`: sleep 45–60, rest 55–70, awake 60–90, workout 100–175. Sampling ~5-min at night, sparser awake.

---

## Other Oura v2 endpoints (context, likely not needed for demo)
`daily_spo2` (`spo2_percentage.average` float %, `breathing_disturbance_index`), `daily_stress` (`stress_high`, `recovery_high`, `day_summary`), `daily_cardiovascular_age` (`vascular_age`), `daily_resilience`, `workout`, `session`, `tag`/`enhanced_tag`, `ring_configuration`, `personal_info` (`age`,`weight` kg,`height` m,`biological_sex`,`email`), `vO2_max`. All under `/v2/usercollection/`.

---

# WHOOP API v2

## Base URL & auth
- API base: `https://api.prod.whoop.com/developer`
- v2 data paths: `https://api.prod.whoop.com/developer/v2/<resource>`
- OAuth2 authorize: `https://api.prod.whoop.com/oauth/oauth2/auth`
- OAuth2 token: `https://api.prod.whoop.com/oauth/oauth2/token`
- Header: `Authorization: Bearer <access_token>`
- Scopes: `read:recovery`, `read:cycles`, `read:sleep`, `read:workout`, `read:profile`, `read:body_measurement`, `offline` (for refresh token). Source: https://developer.whoop.com/api/
- Access token TTL ~1h; use `offline` scope + refresh token to renew.

## Common envelope & pagination
Collection responses: `{ "records": [ ... ], "next_token": "<str|null>" }`. Page via `nextToken` query param. Date filters: `start`, `end` (ISO 8601 date-time), `limit` (max 25). Single-record fetch returns the bare object.

## v2 breaking changes (from migration guide)
- Sleep & Workout IDs are now **UUID strings** (v1 were int). Cycle IDs remain **int64**. Recovery has no own id — keyed by `cycle_id` (int) + `sleep_id` (uuid).
- Workout records include `v1_id` (int, the old id) for mapping; use Activity ID Mapping endpoint for one-time v1→v2 lookup.
- v1 webhooks removed; v2 webhooks carry UUIDs. Recovery webhook now references the **sleep UUID** (not cycle id).
- Strength Trainer activities exposed via `/v2/activity/workout`.
Source: https://developer.whoop.com/docs/developing/v1-v2-migration/

---

## 1. Cycle (strain) — `GET /v2/cycle`
A "cycle" = one physiological day (wake-to-wake). Holds day **strain**.

Fields: `id` (int64), `user_id` (int64), `created_at`, `updated_at`, `start` (ISO), `end` (ISO, **nullable** = current/ongoing cycle), `timezone_offset` (e.g. `"+01:00"`), `score_state` (`SCORED`|`PENDING_SCORE`|`UNSCORABLE`), `score` (object, present only if `SCORED`).

`score`: `strain` (float 0–21), `kilojoule` (float, day energy expenditure), `average_heart_rate` (int bpm), `max_heart_rate` (int bpm).

```json
{
  "records": [
    {
      "id": 93845,
      "user_id": 10129,
      "created_at": "2026-07-16T11:25:44.774Z",
      "updated_at": "2026-07-16T14:25:44.774Z",
      "start": "2026-07-16T02:25:44.774Z",
      "end": "2026-07-16T10:25:44.774Z",
      "timezone_offset": "+01:00",
      "score_state": "SCORED",
      "score": {
        "strain": 12.53,
        "kilojoule": 8288.297,
        "average_heart_rate": 68,
        "max_heart_rate": 141
      }
    }
  ],
  "next_token": "MTIzOjEyMzEyMw"
}
```
Single cycle: `GET /v2/cycle/{cycleId}`. Current cycle = first record of `GET /v2/cycle?limit=1`.

**Ranges:** `strain` 0–21 (Whoop scale, logarithmic): light day 4–9, moderate 10–14, hard 15–18, all-out 19–21. Tom overtraining storyline = sustained high strain 15–19 with low recovery. `kilojoule` ~6000–14000 (÷4.184 for kcal). `average_heart_rate` 60–80 resting-ish daily avg.

---

## 2. Recovery — `GET /v2/recovery` (collection) and `GET /v2/cycle/{cycleId}/recovery`
Recovery is per-cycle. "Current recovery" = get current cycle, then its recovery (may 404 if none). Source: https://developer.whoop.com/docs/tutorials/get-current-recovery-score/

Fields: `cycle_id` (int64), `sleep_id` (uuid, the sleep it derives from), `user_id` (int64), `created_at`, `updated_at`, `score_state` (`SCORED`|`PENDING_SCORE`|`UNSCORABLE`), `score` (object if SCORED).

`score`: `user_calibrating` (bool), `recovery_score` (int 0–100 %), `resting_heart_rate` (int bpm), `hrv_rmssd_milli` (float **ms**), `spo2_percentage` (float %, Whoop 4.0+), `skin_temp_celsius` (float °C, Whoop 4.0+).

```json
{
  "cycle_id": 93845,
  "sleep_id": "123e4567-e89b-12d3-a456-426614174000",
  "user_id": 10129,
  "created_at": "2026-07-16T11:25:44.774Z",
  "updated_at": "2026-07-16T14:25:44.774Z",
  "score_state": "SCORED",
  "score": {
    "user_calibrating": false,
    "recovery_score": 44,
    "resting_heart_rate": 64,
    "hrv_rmssd_milli": 31.813562,
    "spo2_percentage": 95.6875,
    "skin_temp_celsius": 33.7
  }
}
```
Collection form wraps records: `{ "records": [ { ...recovery... } ], "next_token": null }`.
Source: https://developer.whoop.com/docs/developing/user-data/recovery/

**Ranges (map to our canonical metrics):**
- `recovery_score` → our `recovery_score`: green ≥67, yellow 34–66, red ≤33. Tom overtraining sits red/yellow.
- `resting_heart_rate` → our `resting_hr`: 40–70 bpm; David creep +6.
- `hrv_rmssd_milli` → our `hrv_rmssd`: 20–120 ms (this is RMSSD in **ms**, matches our unit). Tom down-trend.
- `spo2_percentage`: 94–99 %.
- `skin_temp_celsius`: ~32–35 °C absolute (NOTE: absolute skin temp, NOT a deviation — Oura gives deviation. Our `temp_deviation` canonical metric should be derived from Oura; for Whoop, either skip or compute deviation vs personal baseline in normalize.py).

---

## 3. Sleep — `GET /v2/activity/sleep`
Fields: `id` (uuid), `cycle_id` (int64), `user_id` (int64), `created_at`, `updated_at`, `start` (ISO), `end` (ISO), `timezone_offset`, `nap` (bool), `score_state`, `score` (object if SCORED).

`score` object:
- `stage_summary`: `total_in_bed_time_milli`, `total_awake_time_milli`, `total_no_data_time_milli`, `total_light_sleep_time_milli`, `total_slow_wave_sleep_time_milli` (deep), `total_rem_sleep_time_milli`, `sleep_cycle_count` (int), `disturbance_count` (int). **All durations in milliseconds.**
- `sleep_needed`: `baseline_milli`, `need_from_sleep_debt_milli`, `need_from_recent_strain_milli`, `need_from_recent_nap_milli` (ms; last can be negative).
- `respiratory_rate` (float breaths/min)
- `sleep_performance_percentage` (float/int %)
- `sleep_consistency_percentage` (float/int %)
- `sleep_efficiency_percentage` (float %)

```json
{
  "records": [
    {
      "id": "ecfc6a15-4661-442f-a9a4-f160dd7afae8",
      "cycle_id": 93845,
      "user_id": 10129,
      "created_at": "2026-07-16T11:25:44.774Z",
      "updated_at": "2026-07-16T14:25:44.774Z",
      "start": "2026-07-16T02:25:44.774Z",
      "end": "2026-07-16T10:25:44.774Z",
      "timezone_offset": "+01:00",
      "nap": false,
      "score_state": "SCORED",
      "score": {
        "stage_summary": {
          "total_in_bed_time_milli": 30272735,
          "total_awake_time_milli": 1403507,
          "total_no_data_time_milli": 0,
          "total_light_sleep_time_milli": 14905851,
          "total_slow_wave_sleep_time_milli": 6630370,
          "total_rem_sleep_time_milli": 5879573,
          "sleep_cycle_count": 3,
          "disturbance_count": 12
        },
        "sleep_needed": {
          "baseline_milli": 27395716,
          "need_from_sleep_debt_milli": 352230,
          "need_from_recent_strain_milli": 208595,
          "need_from_recent_nap_milli": -12312
        },
        "respiratory_rate": 16.11,
        "sleep_performance_percentage": 98,
        "sleep_consistency_percentage": 90,
        "sleep_efficiency_percentage": 91.7
      }
    }
  ],
  "next_token": "MTIzOjEyMzEyMw"
}
```
Single: `GET /v2/activity/sleep/{sleepId}` (uuid).

**Ranges:** in-bed 5–9h (18–32 M ms); `respiratory_rate` → our `resp_rate` 12–18/min (Sarah +2); `sleep_efficiency_percentage` 80–96; `disturbance_count` 3–25 (fragmentation up in Priya/Sarah).

---

## 4. Workout (strain) — `GET /v2/activity/workout`
Fields: `id` (uuid), `v1_id` (int, legacy), `user_id` (int64), `created_at`, `updated_at`, `start`, `end`, `timezone_offset`, `sport_name` (string, e.g. `"running"`), `sport_id` (int), `score_state`, `score` (if SCORED).

`score`: `strain` (float 0–21), `average_heart_rate` (int), `max_heart_rate` (int), `kilojoule` (float), `percent_recorded` (float %), `distance_meter` (float, nullable), `altitude_gain_meter` (float, nullable), `altitude_change_meter` (float, nullable), `zone_durations` (object, ms in each HR zone): `zone_zero_milli`, `zone_one_milli`, `zone_two_milli`, `zone_three_milli`, `zone_four_milli`, `zone_five_milli`.

```json
{
  "records": [
    {
      "id": "ecfc6a15-4661-442f-a9a4-f160dd7afae8",
      "v1_id": 1043,
      "user_id": 9012,
      "created_at": "2026-07-16T11:25:44.774Z",
      "updated_at": "2026-07-16T14:25:44.774Z",
      "start": "2026-07-16T02:25:44.774Z",
      "end": "2026-07-16T10:25:44.774Z",
      "timezone_offset": "+01:00",
      "sport_name": "running",
      "sport_id": 1,
      "score_state": "SCORED",
      "score": {
        "strain": 8.25,
        "average_heart_rate": 123,
        "max_heart_rate": 146,
        "kilojoule": 1569.34,
        "percent_recorded": 100,
        "distance_meter": 1772.77,
        "altitude_gain_meter": 46.64,
        "altitude_change_meter": -0.78,
        "zone_durations": {
          "zone_zero_milli": 300000,
          "zone_one_milli": 600000,
          "zone_two_milli": 900000,
          "zone_three_milli": 900000,
          "zone_four_milli": 600000,
          "zone_five_milli": 300000
        }
      }
    }
  ],
  "next_token": "MTIzOjEyMzEyMw"
}
```
Common `sport_id`/`sport_name`: `-1` Activity(generic), `0` Running(actually running is a specific id), `1` running, `16` Baseball… (Whoop maintains a large sport-id table; for synthetic use `running`/`cycling`/`weightlifting`/`walking` with any small int and it will render fine). `zone_*_milli` sum ≈ workout duration.

---

## 5. User endpoints (context)
- `GET /v2/user/profile/basic` → `{ "user_id", "email", "first_name", "last_name" }`
- `GET /v2/user/measurement/body` → `{ "height_meter", "weight_kilogram", "max_heart_rate" }`

---

# Mapping cheat-sheet → our canonical `metric_samples.metric` (docs/03)

| Canonical metric | Oura source field | Whoop source field | Unit |
|---|---|---|---|
| `resting_hr` | sleep.`lowest_heart_rate` | recovery.`resting_heart_rate` | bpm |
| `hrv_rmssd` | sleep.`average_hrv` | recovery.`hrv_rmssd_milli` | ms |
| `resp_rate` | sleep.`average_breath` | sleep.`respiratory_rate` | /min |
| `sleep_duration` | sleep.`total_sleep_duration` (s) | sleep stage_summary (ms→s) | s |
| `temp_deviation` | daily_readiness.`temperature_deviation` | (derive from `skin_temp_celsius` vs baseline) | °C |
| `recovery_score` | daily_readiness.`score` (proxy) | recovery.`recovery_score` | 0–100 |
| `strain` | — | cycle.`score.strain` / workout.`score.strain` | 0–21 |
| `readiness` | daily_readiness.`score` | recovery.`recovery_score` | 0–100 |
| `steps` | daily_activity.`steps` | (n/a) | count |
| `spo2` | daily_spo2.`spo2_percentage.average` | recovery.`spo2_percentage` | % |

Notes for synthetic writer:
- Oura durations are **seconds**; Whoop durations are **milliseconds** — convert at ingest (normalize.py), keep provider-native in raw files.
- Whoop temp is **absolute skin temp °C** (~32–35), Oura temp is a **deviation** (~±0.5). Don't confuse them.
- Every SCORED Whoop record must carry linked `cycle_id`/`sleep_id` UUIDs so recovery↔sleep↔cycle join is realistic.
- Emit `score_state: "SCORED"` for demo data; occasionally `PENDING_SCORE` (with `score: null`) to exercise graceful handling.
- Both providers: include realistic **missingness** (charging gaps → missing days, `null` items in HR/HRV series) per docs/03.
</content>
</invoke>
