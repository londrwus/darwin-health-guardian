"""Pure daily-feature computation shared by DB ingest (build.py) and Modal
training (training/core.py) so the model sees IDENTICAL feature keys at train
and inference time. No DB, no I/O.
"""
import math
from datetime import timedelta

import pandas as pd

CUMULATIVE = {"steps", "distance", "flights", "active_energy", "basal_energy", "mindful_minutes"}
ROLLING_METRICS = [
    "resting_hr", "hrv_sdnn", "hrv_rmssd", "resp_rate", "spo2", "walking_speed",
    "walking_steadiness", "walking_asymmetry", "walking_double_support", "steps",
    "active_energy", "sleep_duration", "sleep_efficiency", "temp_deviation",
    "recovery_score", "readiness", "strain", "weight", "vo2max", "sleep_onset_hour",
    "afib_burden",  # % of time in irregular rhythm (Apple AFib History) — new-area channel
]
COMPLETENESS_CHANNELS = ("resting_hr", "hrv_sdnn", "hrv_rmssd", "resp_rate", "sleep_duration",
                         "temp_deviation", "recovery_score", "walking_speed", "steps")


def compute_features(df: pd.DataFrame) -> tuple[list[tuple], list[dict]]:
    """df: DatetimeIndex (daily), columns = canonical daily metric values.
    Returns (feature_rows, baseline_rows).
      feature_rows: [(date, feature_dict)]
      baseline_rows: [{metric, window, mean, std}]
    """
    df = df.sort_index().asfreq("D")

    if "temp_deviation" not in df.columns and "wrist_temp" in df.columns:
        base = df["wrist_temp"].rolling(28, min_periods=7).mean()
        df["temp_deviation"] = df["wrist_temp"] - base

    tpos = pd.Series(range(len(df)), index=df.index, dtype=float)  # day index for slope
    var90 = tpos.rolling(90, min_periods=45).var()
    var28 = tpos.rolling(28, min_periods=14).var()

    feats: dict = {}
    for col in [c for c in ROLLING_METRICS if c in df.columns]:
        v = df[col]
        m7 = v.rolling(7, min_periods=3).mean()
        m14 = v.rolling(14, min_periods=5).mean()
        m28 = v.rolling(28, min_periods=7).mean()
        s28 = v.rolling(28, min_periods=7).std()
        feats[f"{col}_7d"] = m7
        feats[f"{col}_14d"] = m14
        feats[f"{col}_28d"] = m28
        feats[f"{col}_std28"] = s28
        feats[f"{col}_std7"] = v.rolling(7, min_periods=3).std()          # short-term volatility
        feats[f"{col}_z"] = (v - m28) / s28.where(s28 > 1e-9)
        feats[f"{col}_7v28"] = m7 - m28
        feats[f"{col}_28v90"] = m28 - m28.shift(90)
        # trailing OLS slope (per-day drift rate) of the smoothed 28d mean — the direct
        # signal for drift targets; computed at ingest, never on the 2s path.
        m28f = m28.interpolate(limit_direction="both")
        feats[f"{col}_slope90"] = m28f.rolling(90, min_periods=45).cov(tpos) / var90.where(var90 > 0)
        feats[f"{col}_slope28"] = m28f.rolling(28, min_periods=14).cov(tpos) / var28.where(var28 > 0)
    roll = pd.DataFrame(feats, index=df.index)
    full = pd.concat([df, roll], axis=1)
    full["dow"] = full.index.dayofweek

    rows = []
    for ts, row in full.iterrows():
        feature = {}
        for k, val in row.items():
            if val is None or (isinstance(val, float) and (math.isnan(val) or math.isinf(val))):
                continue
            feature[k] = round(float(val), 4)
        for ch in COMPLETENESS_CHANNELS:
            feature[f"has_{ch}"] = ch in feature
        rows.append((ts.date(), feature))

    last = full.index.max()
    brows = []
    for col in [c for c in ROLLING_METRICS if c in df.columns]:
        for window, days in (("28d", 28), ("90d", 90)):
            win = df[col].loc[last - timedelta(days=days - 1):last]
            if win.notna().sum() >= max(3, days // 6):
                brows.append({"metric": col, "window": window,
                              "mean": round(float(win.mean()), 4), "std": round(float(win.std()), 4)})
    return rows, brows
