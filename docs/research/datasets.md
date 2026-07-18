# Training Datasets — Download & Structure Reference

Research for the Beacon prediction engine (`docs/04-prediction-engine.md`). For each public
dataset: exact download URL, access/licence, size, file structure, columns, and which of our
target signals it carries. Written for a Modal container that downloads these unattended.

**Target signals we care about** (from `daily_features`): resting HR (RHR), HRV, respiratory
rate, sleep stages/duration, sleep efficiency, steps, temperature (deviation), plus
walking_speed / walking_steadiness / walking_asymmetry (Apple gait), recovery_score.

## Signal coverage at a glance

| Dataset | RHR | HRV | Resp rate | Sleep stages | Sleep dur/eff | Steps | Temp | SpO2 | Gait | Longitudinal? | Illness/injury labels |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **LifeSnaps** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ (nightly + wrist) | ✅ | ❌ | ✅ ~4 mo | ❌ (mood/stress surveys only) |
| **PMData** | ✅ | ❌ | ❌ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | ✅ ~5 mo | ✅ injury.csv + wellness |
| **MMASH** | ✅ (HR) | ✅ (IBI/RR) | ❌ | ✅ (metrics) | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ 24 h only | ❌ |
| **sleep-accel** | ❌ (HR only) | ❌ | ❌ | ✅ (PSG gold) | ⚠️ single night | ✅ | ❌ | ❌ | ❌ | ❌ 1 night | ❌ |

Bottom line: **LifeSnaps is the workhorse** — it is the only dataset with the full sensor set
(RHR, HRV, resp rate, temperature, SpO2, sleep phases) at daily granularity over months, so it
should drive `illness_risk`, `recovery_burnout`, `cardio_drift`, `sleep_degradation`, and
`cycle_phase_shift`. PMData adds real injury/illness-adjacent labels. MMASH and sleep-accel are
narrow (short/single-session) and best used for the sleep-staging sub-model and HRV feature
sanity, not longitudinal targets. **No dataset has gait metrics** → `mobility_decline` must be
synthetic-only.

---

## 1. LifeSnaps (Fitbit Sense, 71 users × 4 months)

- **Primary paper:** Yfantidou et al., *Scientific Data* 9:663 (2022).
  https://www.nature.com/articles/s41597-022-01764-x — open text at PMC:
  https://pmc.ncbi.nlm.nih.gov/articles/PMC9622868/
- **Data record (Zenodo):** https://zenodo.org/records/6832242 (concept DOI
  `10.5281/zenodo.6826682`). Later version: https://zenodo.org/records/8084982 — **warning:
  record 8084982 only holds the 1.9 MB PDF descriptor, NOT the data.** Use **6832242** (also
  mirrored at 6832186) for the actual data.
- **The one download file:** `rais_anonymized.zip` — **643.0 MB**.
  - **Direct scriptable URL:**
    `https://zenodo.org/records/6832242/files/rais_anonymized.zip?download=1`
    (`curl -L -o rais_anonymized.zip "<url>"` works with no auth.)
- **Access:** Fully open, no login / no DUA. **Licence: CC BY 4.0** (commercial use OK, attribution required).
- **Internal structure (inside the zip):**
  - `csv_rais_anonymized/daily_fitbit_sema_df_unprocessed.csv` ← **use this** (one row per user-day).
  - `csv_rais_anonymized/hourly_fitbit_sema_df_unprocessed.csv` (hourly granularity).
  - `scored_surveys/` — CSVs for BREQ-2, IPIP, PANAS, STAI, TTM (scored questionnaires).
  - `mongo_rais_anonymized/fitbit.bson`, `.../sema`, `.../surveys` — raw MongoDB BSON dumps
    (only needed if the CSVs lack a field; import with `mongorestore`).
- **Fitbit data types present** (confirmed in paper — these become CSV columns):
  Resting Heart Rate, **Heart Rate Variability**, Heart Rate (sub-minute), **Respiratory Rate
  Summary**, **SpO2**, **Nightly (Computed) Temperature**, **Wrist Temperature**, Estimated
  Oxygen Variation, sleep duration + phases (light/deep/rem/wake, minutes asleep/awake), **daily
  Stress Score**, sleep score/points, steps, distance, calories, active/sedentary minutes,
  exercise, VO2 max, time-in-HR-zones, floors, ECG, EDA.
  → Covers **every wearable signal in our feature list except gait**.
- **Labels:** No clinical illness/injury labels. Psychological only — daily EMA **mood** +
  **context** (SEMA3), plus scored **PANAS** (affect), **STAI** (anxiety), IPIP, BREQ-2, TTM.
  These map to `recovery_burnout`-adjacent stress signals, not to `illness_risk`.
- **Study window:** two rounds — May–Jul 2021 and Nov 2021–Jan 2022; 71 completers.
- **Column-name tip:** exact daily column headers are best read from the CSV header at build
  time; preprocessing notebooks that construct the unified dataframe live at
  https://github.com/kcristinaa/LifeSnaps-EDA .
- **Kaggle mirror** (convenience, may lag): https://www.kaggle.com/datasets/skywescar/lifesnaps-fitbit-dataset

---

## 2. PMData (Fitbit Versa 2, 16 participants × 5 months)

- **Primary paper:** Thambawita et al., "PMData: A Sports Logging Dataset," ACM MMSys 2020,
  DOI `10.1145/3339825.3394926`.
- **Official page:** https://datasets.simula.no/pmdata/ (⚠️ this host currently throws a TLS
  "unable to verify first certificate" error to scripted fetchers — prefer a mirror below).
- **Download options (pick one for Modal):**
  - **OSF:** https://osf.io/vx4bk/ — open, no login. Whole-project zip via OSF API:
    `https://files.osf.io/v1/resources/vx4bk/providers/osfstorage/?zip=` (or download per-node).
  - **Hugging Face mirror (easiest to script):** `aai530-group6/pmdata` —
    https://huggingface.co/datasets/aai530-group6/pmdata (use `huggingface_hub.snapshot_download`,
    no auth for public dataset).
  - **Kaggle:** https://www.kaggle.com/datasets/vlbthambawita/pmdata-a-sports-logging-dataset
    (needs Kaggle API token — least convenient).
- **Licence: CC BY-NC 4.0** (non-commercial). Fine for a hackathon model; **flag: do not ship
  the trained weights commercially** on the strength of this data.
- **Approx size:** ~small-to-moderate CSV/JSON (tens of MB range; ~21 M HR rows across 16 users).
- **Structure:** top level = `p01 … p16` folders + `participant-overview.xlsx`. Each `pXX/`:
  - `fitbit/` (Fitbit Versa 2 export, JSON + CSV):
    - `heart_rate.json` — minute-level HR.
    - `resting_heart_rate.json` — **daily RHR**.
    - `sleep.json` — per-sleep breakdown into light / deep / rem / awake periods.
    - `sleep_score.csv` — 0–100 overall (composition + revitalization + duration), deep-sleep
      minutes, **resting heart rate**, restlessness score.
    - `steps.json` (per-minute), `calories.json`, `distance.json`,
      `time_in_heart_rate_zones.json`, `very_active_minutes.json`, etc.
  - `pmsys/` (subjective, CSV, with `*-info` explainer files):
    - `wellness.csv` — date/time, **fatigue, mood, readiness (0–10), sleep duration (hrs),
      sleep quality, soreness (+area), stress**; fatigue/quality/soreness/stress/mood on 1–5 (3=normal).
    - `srpe.csv` — session end-time, activity type, RPE, duration (→ training load = RPE×min).
    - `injury.csv` — **date, injury location, minor/major severity** ← real injury labels.
  - `googledocs/`:
    - `reporting.csv` — daily meals (breakfast/lunch/dinner/evening), weight, glasses of water,
      whether exercised.
- **Signals:** RHR ✅, sleep stages + duration + efficiency ✅, steps ✅, mood/stress/fatigue ✅,
  **injury labels ✅**. **Missing: HRV, respiratory rate, temperature, SpO2** — Versa 2 lacks
  those sensors. Illness isn't a formal label but wellness dips + reporting can proxy it.
- **Aggregate counts:** 2,440 activity sessions, ~20.99 M HR measurements, 1,836 sleep-score days,
  783 training sessions, 1,747 wellness reports, 225 injury reports.
- **Window:** Nov 2019 – Mar 2020.

---

## 3. MMASH — Multilevel Monitoring of Activity and Sleep in Healthy people (PhysioNet)

- **Page:** https://physionet.org/content/mmash/1.0.0/ · DOI redirect `10.13026/cerq-fc86`.
- **Paper:** Rossi et al., *Data* 5(4):91 (2020), https://www.mdpi.com/2306-5729/5/4/91/htm .
- **Access:** Fully **open, no credentialing** ("anyone can access… conform to the licence").
  - `wget -r -N -c -np https://physionet.org/files/mmash/1.0.0/`
  - or `aws s3 sync --no-sign-request s3://physionet-open/mmash/1.0.0/ ./mmash`
- **Size: 23.5 MB.** **Licence: Open Data Commons ODbL v1.0** (share-alike/attribution).
- **Participants: 22** healthy young-adult **males** (NOT 24 — see warnings), **24 hours** each.
- **Structure:** one folder per participant, **7 CSVs each**:
  - `RR.csv` — `ibi_s` (inter-beat interval, seconds), `day`, `time` → **HRV source**.
  - `Actigraph.csv` — `Axis1/2/3` (accel), `Steps`, `HR` (bpm), `Inclinometer`
    (Off/Standing/Sitting/Lying), `Vector Magnitude`, `day`, `time`.
  - `Activity.csv` — activity category 1–12 (sleeping, laying, sitting, light/medium/heavy
    movement, eating, small/large screen, caffeine, smoking, alcohol), `Start`, `End`, `day`.
  - `sleep.csv` — In/Out-Bed datetimes, Onset, Latency, Efficiency, Total Minutes in Bed,
    **TST**, **WASO**, Awakenings, Avg Awakening Length, Movement/Fragmentation/Sleep-Fragmentation Index.
  - `saliva.csv` — melatonin, cortisol, sample timing.
  - `questionnaire.csv` — MEQ, STAI1, STAI2, PSQI, BIS/BAS, Daily_stress, PANAS.
  - `user_info.csv` — gender, height (cm), weight (kg), age.
- **Signals:** HR ✅, **HRV via IBI ✅**, sleep metrics + efficiency ✅, steps ✅. **Missing:
  respiratory rate, temperature, SpO2, RHR-as-daily-baseline.** **Only 24 h per subject** → no
  rolling baselines/deltas; use for HRV feature calibration and cross-checks, not our
  next-7-day targets.
- **Helper notebook:** https://github.com/RossiAlessio/MMASH

---

## 4. sleep-accel — "Motion and heart rate from a wrist-worn wearable and labeled sleep from PSG"

(This is the `docs/04` entry called PhysioNet "Motion and heart rate from a wrist-worn tracker".)

- **Page:** https://physionet.org/content/sleep-accel/1.0.0/ · DOI `10.13026/hmhs-py35`.
- **Paper:** Walch et al., "Sleep stage prediction with raw acceleration and PPG heart rate…",
  *SLEEP* (2019). PLOS validation: https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0285703
- **Device:** **Apple Watch Series 2/3** (NOT a generic Fitbit-style tracker) + gold-standard PSG.
- **Access:** Fully **open, no credentialing**.
  - `wget -r -N -c -np https://physionet.org/files/sleep-accel/1.0.0/`
  - or `aws s3 sync --no-sign-request s3://physionet-open/sleep-accel/1.0.0/ ./sleep-accel`
- **Size: 550.1 MB zip / 2.2 GB uncompressed** (accel files are large, ~44 MB each).
- **Licence: Open Data Commons Attribution License (ODC-By) v1.0.**
- **Subjects: 31** (39 enrolled, 8 excluded), 21 female, ages 19–55.
- **Structure — 4 folders, files named by subject id (e.g. `46343_*`):**
  - `heart_rate/<id>_heartrate.txt` — `time_s, hr_bpm` (time = seconds from PSG start).
  - `motion/<id>_acceleration.txt` — `time_s, x_g, y_g, z_g`.
  - `steps/<id>_steps.txt` — `time_s, step_count`.
  - `labels/<id>_labeled_sleep.txt` — `time_s, stage` where **stage: 0=Wake, 1=N1, 2=N2, 3=N3,
    5=REM** (4 unused; -1/absent = unscored).
- **Signals:** HR ✅, motion/accel ✅, steps ✅, **PSG-scored sleep stages ✅ (ground truth).**
  **Missing: HRV (only HR bpm, no IBI), RHR baseline, resp rate, temperature.** Single lab night
  (+ ~1 week lead-in for some) → **use only to train/validate the sleep-staging sub-model**, not
  longitudinal features.

---

## Modal download notes (unattended-scriptability)

- **No login walls, no DUAs, no credentialed access** on any of the four. All are directly
  fetchable from a headless container.
- **LifeSnaps** → single `curl` of the Zenodo file URL (643 MB) then `unzip`.
- **MMASH / sleep-accel** → PhysioNet open buckets; **prefer the S3 `--no-sign-request` sync**
  over recursive `wget` (faster, no HTML crawl). Both live under `s3://physionet-open/`.
- **PMData** → avoid the Simula host (TLS chain error); use the **Hugging Face mirror**
  (`huggingface_hub.snapshot_download("aai530-group6/pmdata", repo_type="dataset")`) or the OSF
  zip endpoint.
- Cache all four in a Modal Volume after first pull (see `training/` in `docs/04`).

## Licence summary for the credibility slide
LifeSnaps CC BY 4.0 · PMData CC BY-**NC** 4.0 (non-commercial) · MMASH ODbL v1.0 · sleep-accel ODC-By v1.0.
All allow research/hackathon use with attribution; only PMData restricts commercial use.
