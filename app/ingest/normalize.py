"""Canonical metric mapping. normalize.py owns the mapping table (docs/03).

Canonical units: hr bpm, hrv ms, resp /min, temp °C, speed m/s, distance km,
energy kcal, weight kg, percentages 0-100, sleep stage = coded category.
"""

# sleep stage codes stored in metric_samples.value for metric='sleep_stage'
SLEEP_STAGE_CODES = {
    "HKCategoryValueSleepAnalysisInBed": 0,
    "HKCategoryValueSleepAnalysisAsleepUnspecified": 1,
    "HKCategoryValueSleepAnalysisAsleep": 1,  # legacy
    "HKCategoryValueSleepAnalysisAwake": 2,
    "HKCategoryValueSleepAnalysisAsleepCore": 3,
    "HKCategoryValueSleepAnalysisAsleepDeep": 4,
    "HKCategoryValueSleepAnalysisAsleepREM": 5,
}
ASLEEP_CODES = {1, 3, 4, 5}

_MI_KM = 1.609344
_LB_KG = 0.45359237


def _f_to_c(v: float) -> float:
    return (v - 32.0) * 5.0 / 9.0


def _speed_to_ms(v: float, unit: str) -> float:
    if unit in ("km/hr", "km/h"):
        return v / 3.6
    if unit == "mi/hr":
        return v * _MI_KM / 3.6
    return v  # m/s


# HK identifier → (canonical_metric, converter(value, unit) -> value_in_canonical_unit, canonical_unit)
APPLE_QUANTITY_MAP: dict[str, tuple] = {
    "HKQuantityTypeIdentifierStepCount": ("steps", lambda v, u: v, "count"),
    "HKQuantityTypeIdentifierDistanceWalkingRunning": ("distance", lambda v, u: v * _MI_KM if u == "mi" else v, "km"),
    "HKQuantityTypeIdentifierFlightsClimbed": ("flights", lambda v, u: v, "count"),
    "HKQuantityTypeIdentifierActiveEnergyBurned": ("active_energy", lambda v, u: v * 0.239006 if u == "kJ" else v, "kcal"),
    "HKQuantityTypeIdentifierBasalEnergyBurned": ("basal_energy", lambda v, u: v * 0.239006 if u == "kJ" else v, "kcal"),
    "HKQuantityTypeIdentifierWalkingSpeed": ("walking_speed", _speed_to_ms, "m/s"),
    "HKQuantityTypeIdentifierWalkingStepLength": ("walking_step_length", lambda v, u: v * 2.54 if u == "in" else v, "cm"),
    "HKQuantityTypeIdentifierWalkingAsymmetryPercentage": ("walking_asymmetry", lambda v, u: v * 100 if v <= 1 else v, "%"),
    "HKQuantityTypeIdentifierWalkingDoubleSupportPercentage": ("walking_double_support", lambda v, u: v * 100 if v <= 1 else v, "%"),
    "HKQuantityTypeIdentifierAppleWalkingSteadiness": ("walking_steadiness", lambda v, u: v * 100 if v <= 1 else v, "%"),
    "HKQuantityTypeIdentifierSixMinuteWalkTestDistance": ("six_min_walk", lambda v, u: v, "m"),
    "HKQuantityTypeIdentifierHeartRate": ("hr", lambda v, u: v, "bpm"),
    "HKQuantityTypeIdentifierRestingHeartRate": ("resting_hr", lambda v, u: v, "bpm"),
    "HKQuantityTypeIdentifierHeartRateVariabilitySDNN": ("hrv_sdnn", lambda v, u: v, "ms"),
    "HKQuantityTypeIdentifierRespiratoryRate": ("resp_rate", lambda v, u: v, "/min"),
    "HKQuantityTypeIdentifierOxygenSaturation": ("spo2", lambda v, u: v * 100 if v <= 1 else v, "%"),
    "HKQuantityTypeIdentifierBodyMass": ("weight", lambda v, u: v * _LB_KG if u == "lb" else v, "kg"),
    "HKQuantityTypeIdentifierBodyTemperature": ("body_temp", lambda v, u: _f_to_c(v) if u == "degF" else v, "C"),
    "HKQuantityTypeIdentifierAppleSleepingWristTemperature": ("wrist_temp", lambda v, u: _f_to_c(v) if u == "degF" else v, "C"),
    "HKQuantityTypeIdentifierVO2Max": ("vo2max", lambda v, u: v, "mL/kg/min"),
    "HKQuantityTypeIdentifierHeadphoneAudioExposure": ("audio_exposure", lambda v, u: v, "dBASPL"),
    "HKQuantityTypeIdentifierAtrialFibrillationBurden": ("afib_burden", lambda v, u: v * 100 if v <= 1 else v, "%"),
}

APPLE_CATEGORY_TYPES = {
    "HKCategoryTypeIdentifierSleepAnalysis": "sleep_stage",
    "HKCategoryTypeIdentifierMindfulSession": "mindful_minutes",
    "HKCategoryTypeIdentifierIrregularHeartRhythmEvent": "irregular_rhythm",
}

ALL_APPLE_TYPES = set(APPLE_QUANTITY_MAP) | set(APPLE_CATEGORY_TYPES)


def source_priority(source_name: str | None, provider: str = "apple") -> int:
    """Dedup rank: Watch > iPhone > third-party apps (docs/03). Oura/Whoop rank as devices."""
    if provider in ("oura", "whoop"):
        return 3
    s = (source_name or "").lower()
    if "watch" in s:
        return 3
    if "iphone" in s:
        return 2
    return 1
