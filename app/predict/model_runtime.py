"""In-process model runtime. Loads LightGBM artifacts once at startup and merges
model scores into rule cards (rules RAISE risk, never lower — docs/05).

Until models/ is populated by G4.2 training, this is a graceful no-op: rule cards
pass through unchanged. The feature-vector build + predict stay sub-100ms.
"""
import json
import time
import warnings
from pathlib import Path

import numpy as np

# LightGBM sklearn wrapper warns when predicting from a bare ndarray on a model
# whose booster carries auto feature names — harmless; keep inference logs clean.
warnings.filterwarnings("ignore", message="X does not have valid feature names")

from app.config import settings
from app.logging_setup import log
from app.predict.citations import CITATIONS
from app.predict.features_model import FEATURE_ORDER, vector
from app.predict.rules import FIRED_ACTIONS, RISK_ORDER, RULES

# model target → card area it can raise
TARGET_AREA = {
    "illness_risk": "illness",
    "recovery_burnout": "recovery",
    "cardio_drift": "cardio",
    "mobility_decline": "mobility",
    "sleep_degradation": "sleep",
    "cycle_phase_shift": "cycle",
}

# Plain-English headlines for cards raised by the model alone (no rule threshold
# crossed). Area-specific so a red card never reads as a vague "adverse trend".
# A model-only raise must be corroborated by the area's own signals moving the
# wrong way over the trailing 90d (feature `X_28v90` = 28d mean minus the same
# mean 90 days earlier, in the metric's units). Areas not listed need no guard.
MODEL_RAISE_GUARDS = {
    "mobility": (("walking_speed_28v90", -1, -0.05), ("walking_steadiness_28v90", -1, -3.0),
                 ("steps_28v90", -1, -1000.0), ("walking_double_support_28v90", 1, 2.0)),
}


def _area_corroborated(area: str, f: dict) -> bool:
    guards = MODEL_RAISE_GUARDS.get(area)
    if guards is None:
        return True
    for name, sign, thresh in guards:
        v = f.get(name)
        if v is None:
            continue
        if (sign < 0 and v < thresh) or (sign > 0 and v > thresh):
            return True
    return False


MODEL_HEADLINES = {
    "illness": "Early signs you may be coming down with something.",
    "recovery": "Your recovery signals have been slipping lately.",
    "cardio": "Your heart signals have been drifting in the wrong direction lately.",
    "mobility": "Your walking pattern has been drifting downward lately.",
    "sleep": "Your sleep pattern has been less steady lately.",
    "cycle": "Your temperature pattern has been less regular lately.",
}


def _top_signal(model, vec) -> str | None:
    """Name the feature contributing most to the risk score (LightGBM pred_contrib)."""
    try:
        contrib = model.booster_.predict(vec, pred_contrib=True)[0]
        i = int(np.argmax(contrib[:-1]))  # last column is the bias term
        return f"{FEATURE_ORDER[i]} (contribution {contrib[i]:+.2f})"
    except Exception:
        return None

_MODELS: dict = {}
_METADATA: dict = {}


def load_models() -> None:
    """Called at app startup. Safe to call when no artifacts exist yet."""
    global _MODELS, _METADATA
    import joblib

    mdir = Path(settings.models_dir)
    manifest = mdir / "metrics.json"
    if not manifest.exists():
        log.info("model_runtime_no_artifacts", dir=str(mdir))
        return
    _METADATA = json.loads(manifest.read_text())
    _MODELS = {}
    for target in TARGET_AREA:
        p = mdir / f"{target}.joblib"
        if p.exists():
            _MODELS[target] = joblib.load(p)
    log.info("models_loaded", targets=list(_MODELS), features=len(FEATURE_ORDER))


def _score_to_level(p: float) -> str:
    return "red" if p >= 0.66 else "amber" if p >= 0.4 else "green"


def apply_model(ctx, cards: list[dict]) -> None:
    """Merge model probabilities into cards in place. Rules raise, model can also
    raise (never lower). Adds `model_score` to each area it covers."""
    if not _MODELS:
        return
    t0 = time.perf_counter()
    vec = np.array([vector(ctx.f)], dtype=np.float32)
    by_area = {c["area"]: c for c in cards}
    for target, model in _MODELS.items():
        area = TARGET_AREA[target]
        card = by_area.get(area)
        if card is None or card.get("locked"):
            continue
        try:
            prob = float(model.predict_proba(vec)[0, 1])
        except Exception as e:  # never break the demo path on a model error
            log.warning("model_predict_failed", target=target, error=str(e))
            continue
        card["model_score"] = round(prob, 3)
        mlevel = _score_to_level(prob)
        if (RISK_ORDER[mlevel] > RISK_ORDER[card["risk_level"]]
                and not card.get("source_rule") and not card.get("evidence")
                and not _area_corroborated(area, ctx.f)):
            # Model-only raise with the area's OWN signals flat: cross-signal
            # generalisation (e.g. an RHR drift scoring as mobility decline) would
            # fire a red the user's chart contradicts. Keep the score, skip the raise.
            log.info("model_raise_suppressed", target=target, score=round(prob, 3))
            continue
        if card.get("source_rule") == "R1":
            # R1's tiers are semantic: amber = breathing-only early warning; red
            # requires a second physiological signal (heart rate / HRV). The model
            # reads the same channels, so its score can't stand in for that
            # corroboration — keep the fired rule's tier (docs/05 R1, docs/07).
            continue
        if RISK_ORDER[mlevel] > RISK_ORDER[card["risk_level"]]:
            card["risk_level"] = mlevel
            card["trend"] = "worsening"
            if not card.get("source_rule") and not card.get("evidence"):
                # Model-only card: still area-specific + research-cited (CLAUDE.md rule 8).
                rule_id = RULES[area][0]
                headline = MODEL_HEADLINES.get(area, "An early pattern shift is showing in your recent data.")
                card["headline"] = headline
                card["evidence"] = [headline.rstrip("."),
                                    "No single number crossed a line — it's the overall pattern that shifted"]
                card["citation"] = CITATIONS.get(rule_id)
                card["source_rule"] = rule_id
                card["action"] = FIRED_ACTIONS[area]
                top = _top_signal(model, vec)
                card["technical_detail"] = (f"Model {target} score {prob:.2f} (no rule threshold crossed)"
                                            + (f"; top signal {top}." if top else "."))
    log.info("model_applied", ms=round((time.perf_counter() - t0) * 1000, 2))


def model_metadata() -> dict:
    return _METADATA
