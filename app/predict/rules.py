"""Research rules R1-R8 (docs/05) as data-driven checks vs PERSONAL baselines.

Design notes:
- Acute rules (illness) compare recent value vs the 28-day baseline (z / delta).
- Drift & multi-day rules (cardio, mobility, recovery, fall) compare against the
  stored 90-day baseline or the 28d-mean-vs-90d-ago delta, because a short adaptive
  28d baseline absorbs a sustained shift and hides it (the Tom/David problem).
- Every fired card carries its citation. Rules RAISE risk; a green card means the
  channel exists and nothing fired. A locked card means the channel is absent.
- risk order: green < amber < red.
"""
from dataclasses import dataclass
from datetime import date

from app.predict.citations import CITATIONS

RISK_ORDER = {"green": 0, "amber": 1, "red": 2}

# area → the daily-feature channel that must exist for the area to be evaluated
AREA_REQUIRES = {
    "illness": "resp_rate",
    "cardio": "resting_hr",
    "mobility": "walking_speed",
    "recovery": "hrv",           # sdnn or rmssd (see Ctx.hrv)
    "sleep": "sleep_duration",
    "cycle": "temp_deviation",
    "fall_risk": "walking_double_support",
    "engagement": "steps",
    # ---- expanded top-Western-condition areas (docs/05b) ----
    "metabolic": "resting_hr",       # prediabetes/T2D + dyslipidaemia cluster (proxy)
    "hypertension": "resting_hr",    # blood-pressure-risk drift (proxy)
    "afib": "resting_hr",            # irregular rhythm (direct via afib_burden; proxy amber)
    "sleep_apnea": "spo2",           # nocturnal breathing disturbance (proxy)
    "respiratory": "resp_rate",      # COPD/asthma flare prodrome
    "fitness": "vo2max",             # cardiorespiratory fitness / smoking footprint
    "weight": "weight",              # weight-trajectory + linked apnea screen
    "mood": "sleep_duration",        # low-mood behavioural + autonomic drift
}

AREA_TITLES = {
    "illness": "Coming down with something",
    "cardio": "Heart trend",
    "mobility": "Walking & strength",
    "recovery": "Recovery & energy",
    "sleep": "Sleep rhythm",
    "cycle": "Cycle & temperature",
    "fall_risk": "Steadiness & falls",
    "engagement": "Staying connected",
    "metabolic": "Blood sugar & metabolic health",
    "hypertension": "Blood pressure risk",
    "afib": "Heart rhythm",
    "sleep_apnea": "Breathing in your sleep",
    "respiratory": "Breathing & chest health",
    "fitness": "Fitness & stamina",
    "weight": "Weight trend",
    "mood": "Mood & energy",
}

LOCK_REASON = {
    "illness": "Connect a wearable (watch or ring) to watch for early illness signs.",
    "cardio": "Connect a wearable to track your resting heart rate trend.",
    "recovery": "Connect a wearable to measure recovery from heart-rate variability.",
    "sleep": "Connect a wearable to track your sleep rhythm.",
    "cycle": "Connect a ring or newer watch to track temperature and your cycle.",
    "metabolic": "Connect a wearable to watch your metabolic health signals.",
    "hypertension": "Connect a wearable to track blood-pressure-risk signals.",
    "afib": "Connect a wearable to watch your heart rhythm.",
    "sleep_apnea": "Connect a wearable that measures overnight oxygen to watch your breathing in sleep.",
    "respiratory": "Connect a wearable to watch your breathing rate and oxygen.",
    "mood": "Connect a wearable to track the sleep and activity rhythms linked to mood.",
    # fitness (needs VO2max) and weight (needs a smart scale) intentionally have no lock
    # entry → the card is simply omitted for users without that channel, not shown locked.
}


@dataclass
class Ctx:
    """Read-only view over one user's latest features + baselines."""
    f: dict                       # latest daily_features.feature dict
    b: dict                       # {metric: {window: (mean, std)}}
    age: int
    sex: str
    last_date: date
    today: date

    def has(self, ch: str) -> bool:
        if ch == "hrv":
            return self.f.get("hrv_sdnn_28d") is not None or self.f.get("hrv_rmssd_28d") is not None
        flag = self.f.get(f"has_{ch}")
        if flag is not None:
            return bool(flag)
        return self.f.get(f"{ch}_28d") is not None or self.f.get(ch) is not None

    @property
    def hrv_metric(self) -> str:
        return "hrv_rmssd" if self.f.get("hrv_rmssd_28d") is not None else "hrv_sdnn"

    def recent(self, m: str):
        return self.f.get(f"{m}_7d", self.f.get(m))

    def day(self, m: str):
        """Raw daily value (for acute signals like illness onset)."""
        return self.f.get(m, self.f.get(f"{m}_7d"))

    def mean28(self, m: str):
        return self.f.get(f"{m}_28d")

    def z28(self, m: str):
        return self.f.get(f"{m}_z")

    def d90(self, m: str):
        return self.f.get(f"{m}_28v90")

    def rel90(self, m: str):
        """Relative change of the 28d mean vs ~90 days ago (fraction)."""
        d = self.d90(m)
        now = self.mean28(m)
        if d is None or now is None:
            return None
        prior = now - d
        if not prior:
            return None
        return d / abs(prior)

    def z90(self, m: str):
        b = self.b.get(m, {}).get("90d")
        cur = self.recent(m)
        if not b or cur is None or not b[1]:
            return None
        return (cur - b[0]) / b[1]

    def drop_vs_90(self, m: str):
        """How far current sits below the 90d baseline mean (positive = below)."""
        b = self.b.get(m, {}).get("90d")
        cur = self.recent(m)
        if not b or cur is None:
            return None
        return b[0] - cur


# ---- individual rule evaluators: return (risk_level, evidence, technical) or None ----

def _r1_illness(c: Ctx):
    # Acute: use the daily value, not the 7d mean, so a 2-night onset isn't diluted.
    resp_now = c.day("resp_rate")
    m28 = c.mean28("resp_rate")
    if resp_now is None or m28 is None:
        return None
    resp_delta = resp_now - m28
    if resp_delta < 1.5:  # breathing must be up for R1 to consider firing
        return None
    rhr_now, rhr_base = c.day("resting_hr"), c.mean28("resting_hr")
    rhr_delta = (rhr_now - rhr_base) if (c.has("resting_hr") and rhr_now is not None and rhr_base is not None) else None
    hrv_z = c.z28(c.hrv_metric)
    second = (rhr_delta is not None and rhr_delta >= 5) or (hrv_z is not None and hrv_z <= -1.5)
    ev = [f"Night-time breathing up {resp_delta:.1f}/min vs your normal"]
    if rhr_delta is not None and rhr_delta >= 5:
        ev.append(f"Resting heart rate up {rhr_delta:.0f} bpm")
    if hrv_z is not None and hrv_z <= -1.5:
        ev.append("Heart-rate variability unusually low")
    if not second:
        ev.append("This is an early breathing signal — worth watching")
    tech = (f"Resp {resp_now:.1f}/min (baseline {m28:.1f}, +{resp_delta:.1f}); "
            f"RHR delta {'n/a' if rhr_delta is None else round(rhr_delta)}bpm; "
            f"HRV z {'n/a' if hrv_z is None else round(hrv_z,1)}.")
    # amber = breathing only (pre-symptom); red = breathing + heart/HRV signal
    return ("red" if second else "amber", ev, tech)


def _r2_cardio(c: Ctx):
    d = c.d90("resting_hr")
    if d is None or d < 4:
        return None
    ev = [f"Resting heart rate averaging {d:+.0f} bpm higher than three months ago"]
    tech = f"28d-mean RHR {c.mean28('resting_hr'):.1f}bpm, +{d:.1f} vs 90d ago (R2 threshold +4)."
    return ("red" if d >= 6 else "amber", ev, tech)


def _r3_mobility(c: Ctx):
    ev, level = [], None
    ws_rel = c.rel90("walking_speed")
    if ws_rel is not None and ws_rel <= -0.10:
        ev.append(f"Walking pace down {abs(ws_rel)*100:.0f}% over three months")
        level = "red" if ws_rel <= -0.15 else "amber"
    asym_rel = c.rel90("walking_asymmetry")
    if asym_rel is not None and asym_rel >= 0.50:
        ev.append(f"Walking evenness worse by {asym_rel*100:.0f}%")
        level = _raise(level, "amber")
    steady = c.mean28("walking_steadiness")
    if steady is not None and steady < 80:
        ev.append("Apple Walking Steadiness has entered the 'Low' range")
        level = _raise(level, "amber")
    if level is None:
        return None
    tech = (f"walking_speed rel90 {None if ws_rel is None else round(ws_rel*100,1)}%, "
            f"asymmetry rel90 {None if asym_rel is None else round(asym_rel*100,0)}%, "
            f"steadiness28 {None if steady is None else round(steady,1)}%.")
    return (level, ev, tech)


def _r4_recovery(c: Ctx):
    hrv_z = c.z90(c.hrv_metric)
    if hrv_z is None or hrv_z > -1.5:
        return None
    sleep_deficit = c.drop_vs_90("sleep_duration")
    deficit_ok = sleep_deficit is not None and sleep_deficit >= 1.0
    recov = c.mean28("recovery_score")
    strain = c.recent("strain")
    load_flag = (recov is not None and recov <= 45) or (strain is not None and strain >= 15)
    # need HRV suppression + at least one of (sleep deficit, high load)
    if not (deficit_ok or load_flag):
        return None
    ev = ["Heart-rate variability has been low for several days"]
    if deficit_ok:
        ev.append(f"Sleeping about {sleep_deficit:.1f}h less than usual")
    if recov is not None and recov <= 45:
        ev.append(f"Recovery score low (around {recov:.0f}%)")
    elif strain is not None and strain >= 15:
        ev.append("Training strain staying high")
    tech = (f"HRV z90 {hrv_z:.1f}; sleep deficit {None if sleep_deficit is None else round(sleep_deficit,1)}h; "
            f"recovery28 {None if recov is None else round(recov)}; strain {strain}.")
    return ("red" if hrv_z <= -2.0 and load_flag else "amber", ev, tech)


def _r5_sleep(c: Ctx):
    onset_sd = None
    b = c.b.get("sleep_onset_hour", {}).get("28d")
    if b:
        onset_sd = b[1]
    if onset_sd is None:
        onset_sd = c.f.get("sleep_onset_hour_std28")
    if onset_sd is None or onset_sd < 1.5:  # 1.5h = 90min
        return None
    ev = [f"Your sleep and wake times swing by about {onset_sd*60:.0f} minutes night to night"]
    tech = f"sleep_onset_hour SD {onset_sd*60:.0f}min (R5 threshold 90min)."
    return ("amber", ev, tech)


def _r6_cycle(c: Ctx):
    b = c.b.get("temp_deviation", {}).get("28d")
    std = b[1] if b else None
    if std is None:
        return None
    if c.age >= 45 and std >= 0.18:
        ev = ["Your night-time temperature pattern has become irregular"]
        tech = f"temp_deviation SD {std:.2f}C over 28d (age {c.age} → perimenopause framing)."
        return ("amber", ev, tech)
    return None  # regular cycle → green informational card handled by caller


def _r7_fall(c: Ctx):
    ds_rel = c.rel90("walking_double_support")
    steady = c.mean28("walking_steadiness")
    steady_low = steady is not None and steady < 82
    if ds_rel is None or ds_rel < 0.20 or not steady_low:
        return None
    ev = [f"Both feet are on the ground {ds_rel*100:.0f}% longer each step than three months ago",
          "Walking steadiness has dropped into the 'Low' range"]
    tech = f"double_support rel90 {ds_rel*100:.0f}% (R7 +20%), steadiness28 {steady:.1f}%."
    return ("red" if ds_rel >= 0.25 else "amber", ev, tech)


def _r8_engagement(c: Ctx):
    gap = (c.today - c.last_date).days
    if gap < 5:
        return None
    ev = [f"No new health data for {gap} days"]
    tech = f"last_date {c.last_date}, gap {gap}d (R8 threshold 5d)."
    return ("amber", ev, tech)


# ---- expanded top-Western-condition rules (docs/05b) ----

def _r10_metabolic(c: Ctx):
    """Cardiometabolic drift (prediabetes/T2D + dyslipidaemia cluster). Proxy."""
    rhr_d = c.d90("resting_hr")
    if rhr_d is None or rhr_d < 7:               # core gate: sustained RHR rise
        return None
    hrv_rel = c.rel90(c.hrv_metric)
    vo2_d = c.d90("vo2max")
    wt_rel = c.rel90("weight")
    hrv_esc = hrv_rel is not None and hrv_rel <= -0.15
    vo2_esc = vo2_d is not None and vo2_d <= -1.5
    wt_esc = wt_rel is not None and wt_rel >= 0.02
    if not (hrv_esc or vo2_esc or wt_esc):        # need at least one escalator
        return None
    sleep28 = c.mean28("sleep_duration")
    steps28 = c.mean28("steps")
    intensifier = (sleep28 is not None and sleep28 < 6.0) or (steps28 is not None and steps28 < 5000)
    drivers = []
    if hrv_esc:
        drivers.append("recovery down")
    if vo2_esc:
        drivers.append("fitness slipping")
    if wt_esc:
        drivers.append("weight creeping up")
    joined = drivers[0] if len(drivers) == 1 else ", ".join(drivers[:-1]) + " and " + drivers[-1]
    ev = [f"A blood-sugar risk pattern is building: heart rate up {rhr_d:+.0f} bpm with {joined}"]
    if hrv_esc:
        ev.append(f"Recovery (heart-rate variability) down about {abs(hrv_rel) * 100:.0f}%")
    if vo2_esc:
        ev.append("Fitness estimate has slipped")
    if wt_esc:
        ev.append(f"Weight creeping up about {wt_rel * 100:.0f}% over three months")
    red = (hrv_esc or vo2_esc) and wt_esc and intensifier
    tech = (f"RHR +{rhr_d:.1f}bpm/90d; HRV rel90 {None if hrv_rel is None else round(hrv_rel * 100)}%; "
            f"VO2max d90 {None if vo2_d is None else round(vo2_d, 1)}; "
            f"weight rel90 {None if wt_rel is None else round(wt_rel * 100, 1)}%.")
    return ("red" if red else "amber", ev, tech)


def _r11_hypertension(c: Ctx):
    """Blood-pressure-risk drift from resting HR + HRV. Proxy."""
    rhr_d = c.d90("resting_hr")
    hrv_rel = c.rel90(c.hrv_metric)
    if rhr_d is None or rhr_d < 7:
        return None
    if hrv_rel is None or hrv_rel > -0.15:
        return None
    wt_rel = c.rel90("weight")
    red = wt_rel is not None and wt_rel >= 0.03
    ev = [f"Early blood-pressure strain: your heart is working {rhr_d:+.0f} bpm harder at rest",
          f"Recovery (heart-rate variability) down about {abs(hrv_rel) * 100:.0f}%"]
    if red:
        ev.append(f"Weight up about {wt_rel * 100:.0f}%")
    tech = (f"RHR +{rhr_d:.1f}bpm/90d sustained; HRV rel90 {round(hrv_rel * 100)}%; "
            f"weight rel90 {None if wt_rel is None else round(wt_rel * 100, 1)}%.")
    return ("red" if red else "amber", ev, tech)


def _r12_afib(c: Ctx):
    """Irregular heart rhythm. Direct via device AFib burden; proxy amber otherwise."""
    burden = c.recent("afib_burden")             # 7d mean of afib_burden %
    if burden is not None and burden >= 0.3:
        ev = [f"Your watch recorded time in an irregular heart rhythm (about {burden:.1f}% of the time)"]
        tech = f"afib_burden 7d {burden:.2f}% (direct irregular-rhythm signal)."
        return ("red", ev, tech)
    rhr_d = c.d90("resting_hr")
    hrv_std = c.f.get(f"{c.hrv_metric}_std28")
    hrv_base = c.mean28(c.hrv_metric)
    erratic = hrv_std is not None and hrv_base and hrv_std >= 0.30 * hrv_base
    if rhr_d is not None and rhr_d >= 8 and erratic:
        ev = ["Your night-time heart rate has been higher and more erratic than usual"]
        tech = f"RHR +{rhr_d:.1f}bpm/90d; HRV std28 {round(hrv_std, 1)} (>{round(0.30 * hrv_base, 1)})."
        return ("amber", ev, tech)
    return None


def _r13_sleep_apnea(c: Ctx):
    """Obstructive sleep apnea proxy: fragmented sleep + low/variable overnight oxygen."""
    spo2_28 = c.mean28("spo2")
    spo2_std = c.f.get("spo2_std28")
    eff28 = c.mean28("sleep_efficiency")
    frag = eff28 is not None and eff28 < 85.0
    if not frag:                                  # fragmentation is the mandatory anchor
        return None
    low_ox = spo2_28 is not None and spo2_28 < 94.0
    desat_var = spo2_std is not None and spo2_std >= 1.5
    if not (low_ox or desat_var):
        return None
    ev = ["Your sleep is more broken than usual"]
    if low_ox:
        ev.append(f"Overnight oxygen averaging about {spo2_28:.0f}%")
    if desat_var:
        ev.append("Oxygen keeps dipping and recovering through the night")
    red = low_ox and desat_var
    tech = (f"sleep_eff 28d {round(eff28, 1)}%; spo2 28d {None if spo2_28 is None else round(spo2_28, 1)}%; "
            f"spo2 std28 {None if spo2_std is None else round(spo2_std, 2)}.")
    return ("red" if red else "amber", ev, tech)


def _r14_respiratory(c: Ctx):
    """COPD/asthma flare prodrome: breathing rate up + oxygen down + activity down."""
    resp_7v28 = c.f.get("resp_rate_7v28")
    spo2_28 = c.mean28("spo2")
    spo2_recent = c.recent("spo2")
    steps_rel = c.rel90("steps")
    resp_up = resp_7v28 is not None and resp_7v28 >= 1.0
    low_ox = (spo2_28 is not None and spo2_28 < 95.0) or (spo2_recent is not None and spo2_recent < 94.0)
    steps_down = steps_rel is not None and steps_rel <= -0.15
    if not (resp_up and low_ox and steps_down):
        return None
    red = spo2_recent is not None and spo2_recent < 92.0
    ev = [f"Breathing rate up about {resp_7v28:.0f}/min over recent nights"]
    if spo2_recent is not None:
        ev.append(f"Overnight oxygen around {spo2_recent:.0f}%")
    ev.append("Daily activity has dropped")
    tech = (f"resp 7v28 +{resp_7v28:.1f}/min; spo2 28d {None if spo2_28 is None else round(spo2_28, 1)}%, "
            f"recent {None if spo2_recent is None else round(spo2_recent, 1)}%; steps rel90 {round(steps_rel * 100)}%.")
    return ("red" if red else "amber", ev, tech)


def _r15_fitness(c: Ctx):
    """Cardiorespiratory-fitness decline (also the smoking footprint). Direct via VO2max."""
    vo2_rel = c.rel90("vo2max")
    steps28 = c.mean28("steps")
    steps_d = c.d90("steps")
    vo2_arm = vo2_rel is not None and vo2_rel <= -0.10
    steps_arm = (steps28 is not None and steps28 < 5000
                 and steps_d is not None and steps_d < -1500)
    if not (vo2_arm or steps_arm):
        return None
    ev = []
    if vo2_arm:
        ev.append(f"Fitness estimate (VO2max) down about {abs(vo2_rel) * 100:.0f}%")
    if steps_arm:
        ev.append("Daily steps have dropped below 5,000")
    red = vo2_arm and steps_arm
    tech = (f"VO2max rel90 {None if vo2_rel is None else round(vo2_rel * 100)}%; "
            f"steps 28d {None if steps28 is None else round(steps28)}, d90 {None if steps_d is None else round(steps_d)}.")
    return ("red" if red else "amber", ev, tech)


def _r16_weight(c: Ctx):
    """Weight-gain trajectory, with a linked sleep-apnea screen when sleep fragments."""
    wt_rel = c.rel90("weight")
    if wt_rel is None or wt_rel < 0.05:
        return None
    rhr_d = c.d90("resting_hr")
    steps_rel = c.rel90("steps")
    corrob = (rhr_d is not None and rhr_d >= 5) or (steps_rel is not None and steps_rel <= -0.25)
    if not corrob:
        return None
    eff28 = c.mean28("sleep_efficiency")
    red = eff28 is not None and eff28 < 85.0
    ev = [f"Weight up about {wt_rel * 100:.0f}% over the last couple of months"]
    if steps_rel is not None and steps_rel <= -0.25:
        ev.append(f"Daily activity down about {abs(steps_rel) * 100:.0f}%")
    if red:
        ev.append("Sleep looks more broken — worth a sleep-apnea check")
    tech = (f"weight rel90 +{wt_rel * 100:.1f}%; steps rel90 {None if steps_rel is None else round(steps_rel * 100)}%; "
            f"sleep_eff 28d {None if eff28 is None else round(eff28, 1)}%.")
    return ("red" if red else "amber", ev, tech)


def _r17_mood(c: Ctx):
    """Low-mood drift: reduced daytime activity + disturbed sleep + lower HRV."""
    steps_rel = c.rel90("steps")
    eff_d = c.d90("sleep_efficiency")
    b = c.b.get("sleep_onset_hour", {}).get("28d")
    onset_sd = b[1] if b else c.f.get("sleep_onset_hour_std28")
    hrv_rel = c.rel90(c.hrv_metric)
    rhr_d = c.d90("resting_hr")
    signals = {
        "activity": steps_rel is not None and steps_rel <= -0.30,
        "sleep_quality": eff_d is not None and eff_d <= -5.0,
        "sleep_timing": onset_sd is not None and onset_sd >= 1.0,
        "recovery": hrv_rel is not None and hrv_rel <= -0.10,
        "resting_hr": rhr_d is not None and rhr_d >= 5.0,
    }
    n = sum(signals.values())
    if n < 3:
        return None
    ev = []
    if signals["activity"]:
        ev.append(f"Daytime activity down about {abs(steps_rel) * 100:.0f}%")
    if signals["sleep_quality"]:
        ev.append("Sleep quality has dropped")
    if signals["sleep_timing"]:
        ev.append("Bedtimes have become more irregular")
    if signals["recovery"]:
        ev.append("Heart-rate variability is lower")
    ev = ev[:3] or ["Several of your daily rhythms have shifted together"]
    red = n >= 4
    tech = f"mood signals {n}/5: {', '.join(k for k, v in signals.items() if v)}."
    return ("red" if red else "amber", ev, tech)


RULES = {
    "illness": ("R1", _r1_illness), "cardio": ("R2", _r2_cardio),
    "mobility": ("R3", _r3_mobility), "recovery": ("R4", _r4_recovery),
    "sleep": ("R5", _r5_sleep), "cycle": ("R6", _r6_cycle),
    "fall_risk": ("R7", _r7_fall), "engagement": ("R8", _r8_engagement),
    "metabolic": ("R10", _r10_metabolic), "hypertension": ("R11", _r11_hypertension),
    "afib": ("R12", _r12_afib), "sleep_apnea": ("R13", _r13_sleep_apnea),
    "respiratory": ("R14", _r14_respiratory), "fitness": ("R15", _r15_fitness),
    "weight": ("R16", _r16_weight), "mood": ("R17", _r17_mood),
}

GREEN_HEADLINES = {
    "illness": "No early signs of illness — breathing and heart rate look normal.",
    "cardio": "Your resting heart rate is holding steady.",
    "mobility": "Your walking pace and strength look steady.",
    "recovery": "You're recovering well — good energy balance.",
    "sleep": "Your sleep rhythm looks steady.",
    "cycle": "Your cycle and temperature pattern look regular.",
    "fall_risk": "Your steadiness looks good.",
    "engagement": "You're keeping your data up to date — nice.",
    "metabolic": "Your heart, fitness and weight signals look steady — no metabolic drift.",
    "hypertension": "Your resting heart rate and recovery look steady — no blood-pressure drift.",
    "afib": "Your heart rhythm looks regular.",
    "sleep_apnea": "Your overnight breathing and oxygen look steady.",
    "respiratory": "Your breathing rate and oxygen look steady — no flare building.",
    "fitness": "Your fitness score and activity are holding up well.",
    "weight": "No big weight changes — nothing to act on.",
    "mood": "Your activity and sleep rhythm look steady.",
}
GREEN_ACTIONS = {
    "illness": "Keep going as you are.",
    "cardio": "Keep up your regular movement.",
    "mobility": "Keep walking most days.",
    "recovery": "Keep balancing training and rest.",
    "sleep": "Keep your bedtime consistent.",
    "cycle": "Nothing to do — we'll keep watching.",
    "fall_risk": "Keep up strength and balance activity.",
    "engagement": "Keep syncing your device.",
    "metabolic": "Keep moving daily and eating well — it's working.",
    "hypertension": "Keep up the movement that keeps your heart relaxed.",
    "afib": "Nothing to do — we'll keep watching your rhythm.",
    "sleep_apnea": "Keep your sleep routine as it is.",
    "respiratory": "Keep up your usual activity.",
    "fitness": "Keep up the walks and workouts.",
    "weight": "Keep up your steady habits.",
    "mood": "Keep up the activity and steady sleep — they protect your mood.",
}
FIRED_ACTIONS = {
    "illness": "Rest, drink fluids, and keep an eye on how you feel. If it worsens, contact NHS 111.",
    "cardio": "Bring this trend to your GP at your next visit — no need to worry today.",
    "mobility": "Try adding a short daily walk; mention the change to your GP if it continues.",
    "recovery": "Take two easier days and protect your sleep this week.",
    "sleep": "Aim for the same bedtime and wake time for the next week.",
    "cycle": "Note any symptoms; this is common around this age and worth a GP chat.",
    "fall_risk": "Consider a few balance exercises and remove trip hazards at home.",
    "engagement": "Open the app and let your device sync so we can keep watching.",
    "metabolic": "This isn't a diagnosis. Ask your GP for a simple HbA1c or fasting-glucose blood test, and rebuild daily activity — caught early this often reverses.",
    "hypertension": "We can't measure your blood pressure. Check it with a home or pharmacy cuff and mention the trend to your GP. Not a diagnosis.",
    "afib": "Capture a single-lead ECG on your device if you can, and contact your GP. A heads-up, not a diagnosis. If you feel faint or breathless, call 999.",
    "sleep_apnea": "This can be a sign of sleep apnea — common and very treatable. The next step is a proper sleep test; we can help you arrange one. Not a diagnosis.",
    "respiratory": "Start your agreed rescue plan and contact your GP or respiratory nurse. If you're fighting for breath or your lips look blue, call 999.",
    "fitness": "Rebuild gently — a short daily brisk walk restarts the trend. If you smoke, this is where quitting shows up fastest and we can talk through support.",
    "weight": "Small, steady changes help most — rebuild daily activity. If snoring or breathing pauses have started, ask your GP about a sleep check. Not a diagnosis.",
    "mood": "This isn't a diagnosis. Would a quick two-question mood check help? If you ever have thoughts of harming yourself, call 999 or Samaritans free on 116 123.",
}


def _raise(cur: str | None, level: str) -> str:
    if cur is None:
        return level
    return cur if RISK_ORDER[cur] >= RISK_ORDER[level] else level


def evaluate(ctx: Ctx) -> list[dict]:
    """Return exactly one card per area (locked / fired / green)."""
    cards = []
    for area, req in AREA_REQUIRES.items():
        if area == "cycle" and ctx.sex == "M":
            continue  # no cycle card for male users — omit entirely, don't show locked
        rule_id, fn = RULES[area]
        if not ctx.has(req):
            if area in LOCK_REASON:
                cards.append({"area": area, "title": AREA_TITLES[area], "locked": True,
                              "risk_level": "green", "trend": "unknown",
                              "headline": "Connect a wearable to unlock this.",
                              "action": None, "reason": LOCK_REASON[area],
                              "citation": None, "evidence": [], "technical_detail": None,
                              "source_rule": None})
            continue
        result = fn(ctx)
        if result is None:
            cards.append({"area": area, "title": AREA_TITLES[area], "locked": False,
                          "risk_level": "green", "trend": "stable",
                          "headline": GREEN_HEADLINES[area], "action": GREEN_ACTIONS[area],
                          "citation": None, "evidence": [], "technical_detail": None,
                          "source_rule": None})
        else:
            level, evidence, tech = result
            cards.append({"area": area, "title": AREA_TITLES[area], "locked": False,
                          "risk_level": level, "trend": "worsening",
                          "headline": None,  # DeepSeek narrative fills a friendly headline; evidence[0] is the fallback
                          "action": FIRED_ACTIONS[area], "citation": CITATIONS.get(rule_id),
                          "evidence": evidence, "technical_detail": tech, "source_rule": rule_id})
            cards[-1]["headline"] = evidence[0] + "."
    # stable card ordering: worst risk first, then by area
    cards.sort(key=lambda c: (-RISK_ORDER[c["risk_level"]] if not c["locked"] else 1, c["area"]))
    return cards
