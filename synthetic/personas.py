"""Persona engine — generates organic daily wearable series with injected storylines.

Parameters come from docs/research/physiology.md (published values). Output is a
per-day dict of canonical daily values; synthetic/writers.py turns these into
provider-shaped raw files (Apple export.xml / Oura JSON / Whoop JSON) that flow
through the SAME ingest pipeline as real data (docs/03 rule — never insert rows
directly).
"""
from dataclasses import dataclass, field
from datetime import date, timedelta

import numpy as np

TODAY = date(2026, 7, 17)
DEFAULT_DAYS = 300


@dataclass
class Persona:
    key: str
    name: str
    age: int
    sex: str  # M|F
    provider: str  # apple|oura|whoop
    device: str  # "watch" | "iphone" | "oura" | "whoop"
    phone: str
    seed: int
    # baselines
    rhr: float = 60.0
    hrv: float = 45.0  # SDNN for apple, RMSSD for oura/whoop
    resp: float = 15.0
    steps: float = 8000.0
    walk_speed: float = 1.40
    asymmetry: float = 4.0
    double_support: float = 26.0
    steadiness: float = 90.0
    sleep_h: float = 7.2
    sleep_eff: float = 90.0
    onset_sd_min: float = 35.0
    readiness: float = 82.0
    recovery: float = 68.0
    strain: float = 12.0
    weight: float = 0.0   # kg baseline; 0 => no smart scale, weight not tracked
    vo2max: float = 0.0   # mL/kg/min baseline; 0 => provider doesn't estimate cardio fitness
    spo2: float = 97.5    # % baseline nightly oxygen
    story: str = "healthy"
    end_offset: int = 0  # days before TODAY that this persona's data ends (engagement-lapse demo)
    meta: dict = field(default_factory=dict)


PERSONAS = [
    Persona("maya", "Maya", 34, "F", "oura", "oura", "+15550100001", 101,
            rhr=62, hrv=55, resp=15, steps=9000, walk_speed=1.40, sleep_h=7.3,
            sleep_eff=90, readiness=82, story="cycle"),
    Persona("david", "David", 58, "M", "apple", "watch", "+15550100002", 102,
            rhr=58, hrv=35, resp=14.5, steps=8500, walk_speed=1.42, sleep_h=6.8,
            sleep_eff=87, story="cardio_drift"),
    Persona("tom", "Tom", 29, "M", "whoop", "whoop", "+15550100003", 103,
            rhr=50, hrv=75, resp=14, steps=12000, walk_speed=1.45, sleep_h=7.0,
            sleep_eff=90, recovery=68, strain=14, story="overtraining"),
    Persona("sarah", "Sarah", 45, "F", "apple", "watch", "+15550100004", 104,
            rhr=60, hrv=45, resp=14, steps=8000, walk_speed=1.38, sleep_h=7.2,
            sleep_eff=90, story="illness"),
    Persona("priya", "Priya", 51, "F", "oura", "oura", "+15550100005", 105,
            rhr=64, hrv=32, resp=15, steps=7500, walk_speed=1.32, sleep_h=6.3,
            sleep_eff=80, onset_sd_min=95, readiness=74, story="perimenopause"),
    Persona("james", "James", 67, "M", "apple", "iphone", "+15550100006", 106,
            steps=4500, walk_speed=1.05, asymmetry=6.0, double_support=26.0,
            steadiness=88, story="fall_risk"),
    # ---- expanded top-Western-condition personas (docs/05b) ----
    Persona("marcus", "Marcus", 47, "M", "apple", "watch", "+15550100008", 108,
            rhr=62, hrv=42, resp=15, steps=8500, walk_speed=1.40, sleep_h=6.8,
            sleep_eff=88, weight=88.0, vo2max=34.0, story="metabolic_drift"),
    Persona("daniel", "Daniel", 47, "M", "apple", "watch", "+15550100009", 109,
            rhr=58, hrv=45, resp=14.5, steps=8000, walk_speed=1.42, sleep_h=7.0,
            sleep_eff=89, weight=86.0, vo2max=38.0, story="hypertension_drift"),
    Persona("margaret", "Margaret", 64, "F", "apple", "watch", "+15550100010", 110,
            rhr=63, hrv=34, resp=15, steps=7500, walk_speed=1.28, sleep_h=7.0,
            sleep_eff=86, vo2max=28.0, story="afib"),
    Persona("raymond", "Raymond", 64, "M", "oura", "oura", "+15550100011", 111,
            rhr=68, hrv=30, resp=15, steps=5500, sleep_h=6.6, sleep_eff=87,
            readiness=72, spo2=94.5, story="copd_flare"),
    Persona("nigel", "Nigel", 52, "M", "oura", "oura", "+15550100012", 112,
            rhr=61, hrv=36, resp=15.5, steps=7000, sleep_h=7.0, sleep_eff=90,
            readiness=76, spo2=96.0, story="sleep_apnea"),
    Persona("gary", "Gary", 44, "M", "apple", "watch", "+15550100013", 113,
            rhr=58, hrv=42, resp=14.5, steps=8400, walk_speed=1.42, sleep_h=7.1,
            sleep_eff=90, weight=88.0, vo2max=39.0, story="weight_gain"),
    Persona("alan", "Alan", 52, "M", "apple", "watch", "+15550100014", 114,
            rhr=60, hrv=40, resp=14.5, steps=7600, walk_speed=1.40, sleep_h=7.0,
            sleep_eff=89, weight=82.0, vo2max=34.0, story="fitness_decline"),
    Persona("hannah", "Hannah", 34, "F", "oura", "oura", "+15550100015", 115,
            rhr=58, hrv=42, resp=15, steps=8200, sleep_h=7.4, sleep_eff=90,
            onset_sd_min=25, readiness=82, story="low_mood"),
]


def _annual(d: date) -> float:
    """Low-amplitude seasonal RHR term: peak early Jan, trough end July (~±1 bpm)."""
    doy = d.timetuple().tm_yday
    return np.cos(2 * np.pi * (doy - 5) / 365.0)


def _weekend(d: date) -> bool:
    return d.weekday() >= 5


def generate(p: Persona, days: int = DEFAULT_DAYS, end: date | None = None) -> list[dict]:
    """Return a list of per-day dicts with canonical daily values for this persona."""
    if end is None:
        end = TODAY - timedelta(days=p.end_offset)
    rng = np.random.default_rng(p.seed)
    dates = [end - timedelta(days=n) for n in range(days - 1, -1, -1)]
    out = []

    # storyline anchors (relative to the end date). Drift/decline windows are ~120d
    # so a trailing-90d comparison captures most of the change and clears the
    # per-90d rule thresholds in docs/05 (R2 +4bpm, R3 -10%, R7 +20% rel).
    illness_symptom_i = days - 2          # Sarah: symptom day 2 days ago; illness ongoing through 'today'
    drift_start_i = days - 120            # David: ~4-month cardio+gait drift window
    fall_start_i = days - 120             # James: ~4-month gait deterioration window
    overtrain_start_i = days - 11         # Tom: 11-day overtraining block
    # expanded conditions (docs/05b) — chronic drifts use ~120-150d windows so the
    # trailing-90d rule comparisons clear their gates; acute ones use short windows.
    # chronic drifts use ~120d windows so the trailing-90d rule comparison (which looks
    # back ~90 days) captures most of the change and clears the per-90d gates.
    metab_start_i = days - 120            # Marcus: cardiometabolic drift
    htn_start_i = days - 120              # Daniel: blood-pressure-risk drift
    weight_start_i = days - 120           # Gary: weight gain
    fitness_start_i = days - 120          # Alan: fitness decline
    mood_start_i = days - 112             # Hannah: low-mood drift
    apnea_start_i = days - 35             # Nigel: OSA drift (long enough for a 28d-mean shift)
    copd_acute_i = days - 5               # Raymond: 5-day exacerbation prodrome
    afib_start_i = days - 10              # Margaret: 10-day rhythm window
    has_wearable = p.device in ("watch", "oura", "whoop")
    cycle_len = 28
    sc = float(p.meta.get("event_scale", 1.0))  # 1.0 for demo personas; varied for training

    def _ramp(start_i: int) -> float:
        return 0.0 if i < start_i else (i - start_i) / max(1, days - start_i)

    for i, d in enumerate(dates):
        rec: dict = {"date": d}
        wknd = _weekend(d)

        # --- activity (everyone) ---
        step_mu = p.steps * (0.85 if wknd else 1.0)
        # James: slow frailty decline over the whole window
        if p.story == "fall_risk":
            step_mu *= 1.0 - 0.15 * (i / days)
        # expanded stories: activity falls off as part of the drift
        if p.story == "metabolic_drift":
            step_mu *= 1.0 - 0.25 * sc * _ramp(metab_start_i)
        elif p.story == "weight_gain":
            step_mu *= 1.0 - 0.30 * sc * _ramp(weight_start_i)
        elif p.story == "fitness_decline":
            step_mu *= 1.0 - 0.49 * sc * _ramp(fitness_start_i)
        elif p.story == "low_mood":
            step_mu *= 1.0 - 0.43 * sc * _ramp(mood_start_i)
        elif p.story == "afib":
            step_mu *= 1.0 - 0.47 * sc * _ramp(afib_start_i)
        elif p.story == "copd_flare":
            step_mu *= 1.0 - 0.22 * (i / days)                       # slow decline
            if i >= copd_acute_i:
                step_mu *= 0.70                                       # acute -30%
        rec["steps"] = max(200, int(rng.lognormal(np.log(max(step_mu, 500)), 0.28)))
        rec["distance_km"] = round(rec["steps"] * 0.00073 * rng.normal(1.0, 0.05), 3)
        rec["flights"] = max(0, int(rng.normal(9, 4)))
        rec["active_energy"] = round(rec["steps"] * 0.04 * rng.normal(1.0, 0.08), 1)

        # --- gait (apple devices + oura/whoop have none; iphone/watch do) ---
        if p.device in ("watch", "iphone"):
            ws = p.walk_speed
            asym = p.asymmetry
            ds = p.double_support
            steady = p.steadiness
            if p.story == "cardio_drift" and i >= drift_start_i:
                ws *= 1.0 - 0.16 * sc * (i - drift_start_i) / (days - drift_start_i)
            if p.story == "fall_risk" and i >= fall_start_i:
                frac = (i - fall_start_i) / (days - fall_start_i)
                ws -= 0.30 * sc * frac                  # 1.05 → ~0.75
                asym += 8.0 * sc * frac                 # 6 → ~14 (>50% rise vs 90d ago)
                ds += 10.0 * sc * frac                  # 26 → ~36 (~+25% rel over 90d, clears R7 +20%)
                steady = 90 - 16 * sc * frac            # crosses into "Low" (<80)
            rec["walking_speed"] = round(max(0.4, rng.normal(ws, 0.05)), 3)
            rec["walking_asymmetry"] = round(max(0, rng.normal(asym, 2.0)), 2)
            rec["walking_double_support"] = round(max(10, rng.normal(ds, 2.0)), 2)
            rec["walking_steadiness"] = round(float(np.clip(rng.normal(steady, 3.0), 40, 100)), 1)

        # --- heart / respiratory / temp (wearable only) ---
        if has_wearable:
            rhr = p.rhr + _annual(d)
            hrv = p.hrv
            resp = p.resp
            temp_dev = rng.normal(0.0, 0.08)
            spo2_mu = p.spo2
            spo2_sd = 0.8

            if p.story in ("cardio_drift", "demo") and i >= drift_start_i:
                # +9bpm over ~6mo → ~+4.5bpm across any 90d window, clears R2's +4/90d
                # ("demo" = presenter's export: same heart drift but WITHOUT the gait decline)
                rhr += 9.0 * sc * (i - drift_start_i) / (days - drift_start_i)
                hrv -= 5.0 * sc * (i - drift_start_i) / (days - drift_start_i)
            if p.story in ("illness", "demo"):
                # resp rises 2 nights BEFORE the symptom day (the "flagged before she felt it"
                # signal) and stays elevated; RHR/HRV/temp move from the symptom day onward.
                # Illness is still active as of 'today' so the card fires live.
                if i >= illness_symptom_i - 2:
                    resp += 2.0 * sc
                if i >= illness_symptom_i:
                    rhr += 8.0 * sc
                    hrv -= 10.0 * sc
                    temp_dev += 0.4 * sc
            if p.story == "overtraining" and i >= overtrain_start_i:
                frac = (i - overtrain_start_i) / max(1, days - overtrain_start_i)
                hrv -= p.hrv * 0.28 * sc * min(1.0, 0.4 + frac)   # ~ -25-30%
                rhr += 6.0 * sc * min(1.0, 0.4 + frac)
            if p.story == "cycle":
                temp_dev += _cycle_temp(i, cycle_len, rng)
                phase = (i % cycle_len)
                if 15 <= phase <= 27:  # luteal coupling
                    rhr += 2.5
                    hrv -= 3.0
            if p.story == "perimenopause":
                temp_dev = rng.normal(0.0, 0.25)
                if rng.random() < 0.12:                # sporadic night sweats
                    temp_dev += 0.5
                    rhr += 5.0
            # ---- expanded conditions ----
            hrv_volatility = hrv * 0.10
            if p.story == "metabolic_drift":
                fr = _ramp(metab_start_i); rhr += 13.0 * sc * fr; hrv -= p.hrv * 0.30 * sc * fr
            if p.story == "hypertension_drift":
                fr = _ramp(htn_start_i); rhr += 13.0 * sc * fr; hrv -= p.hrv * 0.30 * sc * fr
            if p.story == "weight_gain":
                fr = _ramp(weight_start_i); rhr += 7.0 * sc * fr; hrv -= p.hrv * 0.20 * sc * fr
            if p.story == "fitness_decline":
                fr = _ramp(fitness_start_i); rhr += 6.0 * sc * fr; hrv -= p.hrv * 0.12 * sc * fr
            if p.story == "low_mood":
                fr = _ramp(mood_start_i); rhr += 7.0 * sc * fr; hrv -= p.hrv * 0.20 * sc * fr
            if p.story == "afib" and i >= afib_start_i:
                if rng.random() < 0.6:                 # erratic nocturnal HR on some nights
                    rhr += rng.uniform(8.0, 14.0) * sc
                hrv_volatility = hrv * 0.35             # beat-to-beat variability spikes
            if p.story == "sleep_apnea" and i >= apnea_start_i:
                fr = _ramp(apnea_start_i); rhr += 6.0 * sc * fr
                spo2_mu = p.spo2 - 4.0 * sc * fr        # 96 → ~92, nocturnal desaturations
                spo2_sd = 0.8 + 2.2 * sc * fr           # dip-and-recover variability
            if p.story == "copd_flare":
                if i >= copd_acute_i:                   # 5-day exacerbation prodrome
                    resp += 3.0 * sc
                    rhr += 10.0 * sc
                    spo2_mu = p.spo2 - 4.5 * sc         # 94.5 → ~90

            rec["resting_hr"] = round(rng.normal(rhr, 2.6), 1)
            rec["hrv"] = round(max(5, rng.normal(hrv, hrv_volatility)), 1)
            rec["resp_rate"] = round(rng.normal(resp, 0.45), 2)
            rec["spo2"] = round(float(np.clip(rng.normal(spo2_mu, spo2_sd), 85, 100)), 1)
            rec["temp_deviation"] = round(temp_dev, 3)
            if p.story == "afib" and i >= days - 2:      # recent irregular-rhythm burden %
                rec["afib_burden"] = round(rng.uniform(3.0, 8.0), 1)

        # --- sleep (wearable + watch; iphone-only has none) ---
        if has_wearable:
            dur = p.sleep_h
            eff = p.sleep_eff
            onset_sd = p.onset_sd_min
            if p.story == "overtraining" and i >= overtrain_start_i:
                dur -= 1.0
                onset_sd = 80
            if p.story == "perimenopause":
                eff = rng.normal(80, 5)
            if p.story == "metabolic_drift":
                dur -= 1.2 * sc * _ramp(metab_start_i)          # 6.8 → ~5.6h
            if p.story == "weight_gain" and i >= weight_start_i:
                eff = rng.normal(90 - 8 * sc * _ramp(weight_start_i), 3)   # snoring/fragmentation
            if p.story == "sleep_apnea" and i >= apnea_start_i:
                eff = rng.normal(90 - 14 * sc * _ramp(apnea_start_i), 4)   # fragmented → ~76
            if p.story == "low_mood" and i >= mood_start_i:
                fr = _ramp(mood_start_i)
                eff = rng.normal(90 - 7 * sc * fr, 3)
                onset_sd = 25 + 50 * sc * fr                    # bedtime drift 25 → ~75min
            if wknd and p.age < 40:
                pass  # later onset handled via onset jitter below
            onset_jitter_h = rng.normal(0.0, onset_sd / 60.0)
            if wknd and p.age < 40:
                onset_jitter_h += 0.75
            rec["sleep_dur_h"] = round(max(3.5, rng.normal(dur, 0.8)), 2)
            rec["sleep_eff"] = round(float(np.clip(rng.normal(eff, 3.5), 60, 99)), 1)
            rec["bed_onset_h"] = 23.0 + onset_jitter_h   # clock hour of falling asleep
            if p.story == "illness" and i >= illness_symptom_i:
                rec["steps"] = int(rec["steps"] * 0.4)   # sick day: fewer steps

        # --- body composition & cardio-fitness (smart scale / Apple Cardio Fitness) ---
        if p.weight:
            w = p.weight
            if p.story == "metabolic_drift":
                w += 4.0 * sc * _ramp(metab_start_i)        # 88 → 92 kg (+4.5%)
            elif p.story == "hypertension_drift":
                w += 4.0 * sc * _ramp(htn_start_i)          # 86 → 90 kg (+4.7%)
            elif p.story == "weight_gain":
                w += 6.2 * sc * _ramp(weight_start_i)       # 88 → 94.2 kg (+7%)
            rec["weight"] = round(rng.normal(w, 0.3), 2)
        if p.vo2max and p.device == "watch":
            v = p.vo2max
            if p.story == "metabolic_drift":
                v -= 3.0 * sc * _ramp(metab_start_i)        # 34 → 31 (kept below the fitness -10% arm)
            elif p.story == "fitness_decline":
                v -= 6.5 * sc * _ramp(fitness_start_i)      # 34 → 27.5 (~-19%)
            rec["vo2max"] = round(rng.normal(v, 0.4), 1)

        # --- provider scores ---
        if p.provider == "oura":
            rec["readiness"] = round(float(np.clip(rng.normal(p.readiness, 7 if p.story == "cycle" else 12), 30, 99)), 0)
        if p.provider == "whoop":
            recov = p.recovery
            strain = p.strain
            if p.story == "overtraining" and i >= overtrain_start_i:
                recov = 35
                strain = rng.normal(17, 1.5)
            rec["recovery"] = round(float(np.clip(rng.normal(recov, 12), 5, 99)), 0)
            rec["strain"] = round(float(np.clip(strain if isinstance(strain, float) else rng.normal(strain, 3), 2, 21)), 1)

        # realistic missingness: occasional charging gaps for wearable channels
        if has_wearable and rng.random() < 0.04:
            for k in ("resting_hr", "hrv", "resp_rate", "sleep_dur_h", "sleep_eff", "bed_onset_h", "temp_deviation"):
                rec.pop(k, None)

        out.append(rec)
    return out


def _cycle_temp(i: int, cycle_len: int, rng) -> float:
    """Smooth cosinor biphasic temp deviation with an ovulation dip (docs physiology §4)."""
    phase = (i % cycle_len) / cycle_len  # 0..1
    luteal = 0.15 - 0.15 * np.cos(2 * np.pi * (phase - 0.03))  # rises after ovulation, ~+0.30 luteal
    ovulation_dip = -0.15 * np.exp(-((phase - 0.5) ** 2) / (2 * 0.02 ** 2))
    return float(luteal + ovulation_dip + rng.normal(0, 0.05))
