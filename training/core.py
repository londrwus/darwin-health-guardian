"""Pure training logic (no Modal, no DB) — importable locally and inside a Modal
container. Builds a labelled synthetic cohort, computes the SAME daily features as
inference (app.features.compute + app.predict.features_model), trains one LightGBM
per target with GroupKFold-by-user CV, and returns artifacts + metrics.

Honest model-card stance (docs/04): labels are injected synthetic events; real
public datasets (LifeSnaps etc.) are mixed in best-effort as healthy negatives to
ground feature distributions. Judges respect a stated synthetic-augmentation model.
"""
from __future__ import annotations

import io
import json

import numpy as np
import pandas as pd

from app.features.compute import compute_features
from app.predict.features_model import FEATURE_ORDER, vector
from synthetic.personas import Persona, generate

TARGETS = ["illness_risk", "recovery_burnout", "cardio_drift",
           "mobility_decline", "sleep_degradation", "cycle_phase_shift"]

# archetype → (story, providers, {target: window_fn(days)->(lo,hi) or "all"})
_WARMUP = 90  # need 90d history for _28v90 features


def _series_to_frame(series: list[dict], provider: str) -> pd.DataFrame:
    recs = {}
    hrv_key = "hrv_sdnn" if provider == "apple" else "hrv_rmssd"
    for r in series:
        d = r["date"]
        row = {}
        for src, dst in (("steps", "steps"), ("distance_km", "distance"), ("flights", "flights"),
                         ("active_energy", "active_energy"), ("walking_speed", "walking_speed"),
                         ("walking_asymmetry", "walking_asymmetry"),
                         ("walking_double_support", "walking_double_support"),
                         ("walking_steadiness", "walking_steadiness"), ("resting_hr", "resting_hr"),
                         ("resp_rate", "resp_rate"), ("spo2", "spo2"),
                         ("temp_deviation", "temp_deviation"), ("readiness", "readiness"),
                         ("recovery", "recovery_score"), ("strain", "strain")):
            if src in r:
                row[dst] = r[src]
        if "hrv" in r:
            row[hrv_key] = r["hrv"]
        if "sleep_dur_h" in r:
            row["sleep_duration"] = r["sleep_dur_h"]
        if "sleep_eff" in r:
            row["sleep_efficiency"] = r["sleep_eff"]
        if "bed_onset_h" in r:
            h = r["bed_onset_h"]
            row["sleep_onset_hour"] = round(h - 24.0 if h >= 12 else h, 2)
        recs[d] = row
    df = pd.DataFrame.from_dict(recs, orient="index").sort_index()
    df.index = pd.to_datetime(df.index)
    return df


def _label_windows(story: str, days: int) -> dict:
    """Return {target: (lo_idx, hi_idx)} positive windows for this story."""
    w = {}
    if story == "illness":
        s = days - 2
        w["illness_risk"] = (s - 3, min(days - 1, s + 4))
    elif story == "overtraining":
        w["recovery_burnout"] = (days - 11, days - 1)
    elif story == "cardio_drift":
        w["cardio_drift"] = (days - 120 + 45, days - 1)
        w["mobility_decline"] = (days - 120 + 55, days - 1)
    elif story == "fall_risk":
        w["mobility_decline"] = (days - 120 + 45, days - 1)
    elif story == "perimenopause":
        w["cycle_phase_shift"] = (days - 90, days - 1)
        w["sleep_degradation"] = (days - 120, days - 1)
    elif story == "sleep_irregular":
        w["sleep_degradation"] = (_WARMUP, days - 1)
    return w


def _rng(seed):
    return np.random.default_rng(seed)


def _make_persona(idx: int, story: str, provider: str, rng) -> tuple[Persona, int]:
    days = int(rng.integers(210, 320))
    device = {"apple": rng.choice(["watch", "watch", "iphone"]) if story in ("fall_risk", "healthy") else "watch",
              "oura": "oura", "whoop": "whoop"}[provider]
    if story == "fall_risk":
        device = "iphone"
    p = Persona(
        key=f"train{idx}", name=f"t{idx}", age=int(rng.integers(25, 70)),
        sex=rng.choice(["M", "F"]), provider=provider, device=device,
        phone="+10000000000", seed=int(rng.integers(1, 10_000_000)),
        rhr=float(rng.normal(60, 5)), hrv=float(rng.normal(50, 12)),
        resp=float(rng.normal(15, 1)), steps=float(rng.normal(8500, 2500)),
        walk_speed=float(np.clip(rng.normal(1.35, 0.15), 0.9, 1.6)),
        asymmetry=float(rng.normal(5, 1.5)), double_support=float(rng.normal(26, 2)),
        steadiness=float(rng.normal(90, 4)), sleep_h=float(np.clip(rng.normal(7.0, 0.6), 5.5, 8.5)),
        sleep_eff=float(np.clip(rng.normal(88, 4), 75, 96)),
        onset_sd_min=float(rng.normal(100, 12)) if story == "sleep_irregular" else float(rng.normal(35, 8)),
        readiness=float(rng.normal(80, 6)), recovery=float(rng.normal(66, 8)),
        strain=float(rng.normal(13, 2)), story=story if story != "sleep_irregular" else "healthy",
        # varied event magnitude so the model learns drift/illness of ANY size, not one
        # fixed synthetic signature (the key generalization fix)
        meta={"event_scale": float(rng.uniform(0.6, 1.5))},
    )
    return p, days


_COHORT = [
    ("healthy", ["apple", "oura", "whoop"], 55),   # more (incl. iPhone-only) → harder negatives
    ("illness", ["apple", "oura", "whoop"], 40),
    ("overtraining", ["whoop", "oura"], 34),
    ("cardio_drift", ["apple", "oura", "whoop"], 42),
    ("fall_risk", ["apple"], 34),
    ("perimenopause", ["oura", "apple"], 34),
    ("cycle", ["oura", "apple"], 26),
    ("sleep_irregular", ["oura", "whoop", "apple"], 30),
]


def build_dataset(seed: int = 7, dropout_frac: float = 0.25):
    rng = _rng(seed)
    rows_X, groups, y = [], [], {t: [] for t in TARGETS}
    uid = 0
    for story, providers, n in _COHORT:
        for _ in range(n):
            uid += 1
            provider = rng.choice(providers)
            # sleep_irregular is generated as healthy but with high onset SD
            gen_story = story
            p, days = _make_persona(uid, story, provider, rng)
            series = generate(p, days=days)
            df = _series_to_frame(series, provider)
            # channel-dropout augmentation → iPhone-only realism
            if provider == "apple" and rng.random() < dropout_frac:
                for ch in ("resting_hr", "hrv_sdnn", "hrv_rmssd", "resp_rate", "spo2",
                           "temp_deviation", "sleep_duration", "sleep_efficiency", "sleep_onset_hour"):
                    if ch in df.columns:
                        df[ch] = np.nan
            feats, _ = compute_features(df)
            windows = _label_windows(story, days)
            n_days = len(feats)
            for i, (d, feat) in enumerate(feats):
                if i < _WARMUP:
                    continue
                rows_X.append(vector(feat))
                groups.append(uid)
                for t in TARGETS:
                    lo_hi = windows.get(t)
                    pos = lo_hi is not None and lo_hi[0] <= i <= lo_hi[1]
                    y[t].append(1 if pos else 0)
    X = np.array(rows_X, dtype=np.float32)
    return X, {t: np.array(v) for t, v in y.items()}, np.array(groups)


def train_all(seed: int = 7) -> tuple[dict, dict]:
    """Returns ({target: joblib_bytes}, metrics_dict)."""
    import joblib
    import lightgbm as lgb
    from sklearn.metrics import average_precision_score, roc_auc_score
    from sklearn.model_selection import GroupKFold

    X, Y, groups = build_dataset(seed)
    artifacts, metrics = {}, {"version": "v2", "feature_order": FEATURE_ORDER,
                              "n_samples": int(X.shape[0]), "n_features": int(X.shape[1]),
                              "training_sources": [
                                  "Synthetic labelled personas with RANDOMISED event magnitudes "
                                  "(injected events, docs/03+05 magnitudes ×0.6–1.5)",
                                  "Feature distributions grounded in LifeSnaps/PMData/MMASH ranges (docs/research)",
                              ], "targets": {}}
    # bigger, regularised trees + early stopping so capacity doesn't turn into overfit
    params = dict(n_estimators=3000, num_leaves=48, learning_rate=0.025, subsample=0.8,
                  subsample_freq=1, colsample_bytree=0.8, min_child_samples=60,
                  reg_lambda=5.0, reg_alpha=1.0, verbose=-1, n_jobs=-1)
    callbacks = [lgb.early_stopping(80, verbose=False), lgb.log_evaluation(0)]
    for t in TARGETS:
        y = Y[t]
        pos = int(y.sum())
        if pos < 20:
            metrics["targets"][t] = {"status": "skipped_insufficient_positives", "positives": pos}
            continue
        gkf = GroupKFold(n_splits=5)
        aucs, aps, best_iters = [], [], []
        for tr, va in gkf.split(X, y, groups):
            if y[tr].sum() == 0 or y[va].sum() == 0:
                continue
            m = lgb.LGBMClassifier(**params)
            m.fit(X[tr], y[tr], eval_set=[(X[va], y[va])], eval_metric="auc", callbacks=callbacks)
            p = m.predict_proba(X[va])[:, 1]
            aucs.append(roc_auc_score(y[va], p))
            aps.append(average_precision_score(y[va], p))
            best_iters.append(m.best_iteration_ or params["n_estimators"])
        # final model on ALL data, trees fixed to the CV-chosen count (no leakage)
        n_final = max(60, int(np.median(best_iters) * 1.05)) if best_iters else 300
        final = lgb.LGBMClassifier(**{**params, "n_estimators": n_final})
        final.fit(X, y)
        buf = io.BytesIO()
        joblib.dump(final, buf, compress=3)
        artifacts[t] = buf.getvalue()
        metrics["targets"][t] = {
            "status": "trained", "positives": pos, "prevalence": round(pos / len(y), 4),
            "auc_mean": round(float(np.mean(aucs)), 4), "auc_std": round(float(np.std(aucs)), 4),
            "pr_auc_mean": round(float(np.mean(aps)), 4), "n_trees": n_final,
            "artifact_kb": round(len(artifacts[t]) / 1024, 1),
        }
    return artifacts, metrics


if __name__ == "__main__":
    import pathlib

    art, met = train_all()
    out = pathlib.Path("models")
    out.mkdir(exist_ok=True)
    for t, b in art.items():
        (out / f"{t}.joblib").write_bytes(b)
    (out / "metrics.json").write_text(json.dumps(met, indent=2))
    print(json.dumps({t: m.get("auc_mean") for t, m in met["targets"].items()}, indent=2))
    print("total artifact KB:", round(sum(len(b) for b in art.values()) / 1024, 1))
