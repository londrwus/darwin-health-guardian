"""Builders for pure rule/feature unit tests — no DB, no HTTP.

`make_ctx` fabricates the exact `Ctx` shape `app.predict.rules.evaluate` consumes so
every rule can be driven at / just-below / just-above its threshold without seeding a
whole persona through ingest. Keep this the ONLY place that knows the feature-key
naming convention for tests.
"""
from datetime import date

from app.predict.rules import Ctx

# a fully "healthy" wearable feature dict: every channel present, nothing drifting.
# Rule helpers read <m>, <m>_7d, <m>_28d, <m>_z, <m>_28v90 and baselines b[m][window].
HEALTHY = {
    "resting_hr": 58.0, "resting_hr_7d": 58.0, "resting_hr_28d": 58.0, "resting_hr_z": 0.0,
    "hrv_sdnn": 45.0, "hrv_sdnn_7d": 45.0, "hrv_sdnn_28d": 45.0, "hrv_sdnn_z": 0.0,
    "resp_rate": 14.0, "resp_rate_7d": 14.0, "resp_rate_28d": 14.0, "resp_rate_z": 0.0,
    "spo2": 97.5, "spo2_7d": 97.5, "spo2_28d": 97.5, "spo2_z": 0.0,
    "sleep_duration": 7.3, "sleep_duration_7d": 7.3, "sleep_duration_28d": 7.3,
    "sleep_efficiency": 91.0, "sleep_efficiency_28d": 91.0,
    "temp_deviation": 0.0, "temp_deviation_28d": 0.0,
    "steps": 9000.0, "steps_7d": 9000.0, "steps_28d": 9000.0,
    "walking_speed": 1.40, "walking_speed_7d": 1.40, "walking_speed_28d": 1.40,
    "walking_asymmetry": 4.0, "walking_asymmetry_28d": 4.0,
    "walking_double_support": 26.0, "walking_double_support_28d": 26.0,
    "walking_steadiness": 90.0, "walking_steadiness_28d": 90.0,
    "recovery_score": 68.0, "recovery_score_28d": 68.0,
    "vo2max": 42.0, "vo2max_7d": 42.0, "vo2max_28d": 42.0,
    "weight": 78.0, "weight_7d": 78.0, "weight_28d": 78.0,
    "dow": 2,
}

# baselines: {metric: {window: (mean, std)}}. Healthy => 28d == 90d, small std.
HEALTHY_BASELINES = {
    "resting_hr": {"28d": (58.0, 2.5), "90d": (58.0, 2.5)},
    "hrv_sdnn": {"28d": (45.0, 6.0), "90d": (45.0, 6.0)},
    "hrv_rmssd": {"28d": (60.0, 8.0), "90d": (60.0, 8.0)},
    "resp_rate": {"28d": (14.0, 0.5), "90d": (14.0, 0.5)},
    "spo2": {"28d": (97.5, 0.6), "90d": (97.5, 0.6)},
    "sleep_duration": {"28d": (7.3, 0.6), "90d": (7.3, 0.6)},
    "temp_deviation": {"28d": (0.0, 0.06), "90d": (0.0, 0.06)},
    "weight": {"28d": (78.0, 0.4), "90d": (78.0, 0.4)},
    "vo2max": {"28d": (42.0, 1.0), "90d": (42.0, 1.0)},
    "walking_speed": {"28d": (1.40, 0.05), "90d": (1.40, 0.05)},
    "sleep_onset_hour": {"28d": (23.0, 0.5), "90d": (23.0, 0.5)},
}


def make_ctx(overrides: dict | None = None, *, baselines: dict | None = None,
             age: int = 45, sex: str = "F",
             last: date = date(2026, 7, 17), today: date = date(2026, 7, 18)) -> Ctx:
    """A healthy Ctx with optional feature overrides.

    Pass `overrides` to bend one channel; the helper also patches the matching 28d /
    baseline entries so `rel90`, `z90`, `drop_vs_90` stay self-consistent unless the
    test supplies its own `baselines`.
    """
    f = dict(HEALTHY)
    if overrides:
        f.update(overrides)
    b = dict(HEALTHY_BASELINES)
    if baselines:
        for k, v in baselines.items():
            b[k] = v
    return Ctx(f=f, b=b, age=age, sex=sex, last_date=last, today=today)


def set_drift(f: dict, metric: str, *, mean28: float, delta_vs_90: float) -> dict:
    """Set a drift metric: 28d mean and 28d-vs-90d delta (for rel90 / d90 helpers)."""
    f[f"{metric}_28d"] = mean28
    f[f"{metric}_28v90"] = delta_vs_90
    f[f"{metric}_7d"] = mean28
    f[metric] = mean28
    return f
