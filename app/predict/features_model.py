"""Model feature vector spec — single source of truth for train & inference.

Coalesces Apple SDNN / Oura-Whoop RMSSD into a unified `hrv` channel so one model
serves all providers. FEATURE_ORDER is imported by both training/core.py and
predict/model_runtime.py; never redefine it elsewhere.
"""
MODEL_CHANNELS = [
    "resting_hr", "hrv", "resp_rate", "sleep_duration", "sleep_efficiency",
    "sleep_onset_hour", "temp_deviation", "steps", "walking_speed",
    "walking_steadiness", "walking_asymmetry", "walking_double_support", "recovery_score",
]
_SUFFIXES = ["z", "7v28", "28v90", "28d", "slope90", "slope28", "std7"]
COMPLETENESS = ["resting_hr", "hrv", "resp_rate", "sleep_duration", "temp_deviation",
                "recovery_score", "walking_speed", "steps"]

FEATURE_ORDER: list[str] = (
    [f"{ch}_{s}" for ch in MODEL_CHANNELS for s in _SUFFIXES]
    + [f"has_{ch}" for ch in COMPLETENESS]
    + ["dow"]
)


def to_model_features(feature: dict) -> dict:
    """Flatten a daily_features dict to the model's feature space (unified hrv)."""
    out = {}

    def hrv_key(suffix):
        return feature.get(f"hrv_sdnn_{suffix}", feature.get(f"hrv_rmssd_{suffix}"))

    for ch in MODEL_CHANNELS:
        for s in _SUFFIXES:
            key = f"{ch}_{s}"
            out[key] = hrv_key(s) if ch == "hrv" else feature.get(key)
    for ch in COMPLETENESS:
        if ch == "hrv":
            present = feature.get("hrv_sdnn_28d") is not None or feature.get("hrv_rmssd_28d") is not None
        else:
            present = bool(feature.get(f"has_{ch}", feature.get(f"{ch}_28d") is not None))
        out[f"has_{ch}"] = 1.0 if present else 0.0
    out["dow"] = feature.get("dow", 0)
    return out


def vector(feature: dict) -> list[float]:
    m = to_model_features(feature)
    return [float(m.get(k) or 0.0) for k in FEATURE_ORDER]
