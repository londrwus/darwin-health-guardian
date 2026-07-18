"""Plan builder (docs/05 G5.1). DeepSeek turns the onboarding interview transcript
+ current predictions into a structured longevity/improvement plan.
"""
import json
from datetime import date, timedelta

from app.llm import deepseek_json

_JSON_SHAPE = (
    'Respond in JSON with keys: "goals" (list of 2-4 short goals), "weekly_actions" '
    '(list of at least 3 concrete weekly actions, each a short imperative sentence), '
    '"focus_areas" (list of card areas you are watching), "call_prefs" '
    '(object: {"preferred_time":"HH:MM","quiet_hours":{"start":"HH:MM","end":"HH:MM"},'
    '"frequency":"weekly|fortnightly"}), "summary" (one warm sentence).'
)

SYSTEM = (
    "You are Darwin, a health guardian building a simple, encouraging health plan for a "
    "non-technical person (reading age ~11). Use the interview transcript and their current "
    "health cards. Rules: never diagnose; never prescribe or change medication; keep actions "
    "small, concrete and doable; tie actions to what their data actually showed. "
    + _JSON_SHAPE
)

SYSTEM_AUTO = (
    "You are Darwin, a health guardian drafting a first health plan for a non-technical "
    "person (reading age ~11). There has been NO call yet — you only have their health "
    "cards and a 14-day snapshot of their wearable data, so every goal and action must be "
    "grounded in that data (e.g. if the heart card fired, suggest something like a "
    "20-minute walk on 5 days a week). Rules: never diagnose; never prescribe or change "
    "medication; keep actions small, concrete and doable; pick 2-3 goals. "
    + _JSON_SHAPE
)

DEFAULT_CALL_PREFS = {"preferred_time": "18:00", "quiet_hours": {"start": "21:00", "end": "08:00"},
                      "frequency": "weekly"}


def _context(cards: list[dict]) -> str:
    fired = [c for c in cards if not c["locked"] and c["risk_level"] != "green"]
    focus = fired or [c for c in cards if not c["locked"]][:3]
    return json.dumps([{"area": c["area"], "risk_level": c["risk_level"],
                        "evidence": c.get("evidence"), "action": c.get("action")} for c in focus])


def _finalise(plan: dict, cards: list[dict], review_days: int) -> dict:
    """Fill gaps so the plan always has the full shape, even when DeepSeek fails."""
    plan.setdefault("goals", ["Stay active", "Sleep well"])
    plan.setdefault("weekly_actions", ["Walk 20 minutes on 5 days",
                                       "Keep a steady bedtime", "Drink water through the day"])
    plan.setdefault("focus_areas", [c["area"] for c in cards if not c["locked"] and c["risk_level"] != "green"])
    plan.setdefault("summary", "A simple plan to keep you on track.")
    cp = {**DEFAULT_CALL_PREFS, **(plan.get("call_prefs") or {})}
    cp["quiet_hours"] = {**DEFAULT_CALL_PREFS["quiet_hours"], **(cp.get("quiet_hours") or {})}
    plan["call_prefs"] = cp
    plan["review_date"] = (date(2026, 7, 18) + timedelta(days=review_days)).isoformat()
    return plan


async def build_plan(transcript: str, cards: list[dict], review_days: int = 7) -> dict:
    user = (f"Interview transcript:\n{transcript}\n\n"
            f"Current health cards:\n{_context(cards)}\n\n"
            "Build the plan now.")
    try:
        plan = await deepseek_json(SYSTEM, user, max_tokens=900, temperature=0.4)
    except Exception:
        plan = {}
    return _finalise(plan, cards, review_days)


async def build_plan_from_data(cards: list[dict], snapshot: dict) -> dict:
    """Auto-draft a plan for someone who never had an onboarding call: fired + green
    cards plus the 14-day snapshot stand in for the interview transcript."""
    visible = [{"area": c["area"], "risk_level": c["risk_level"],
                "headline": c.get("headline"), "action": c.get("action")}
               for c in cards if not c["locked"]]
    user = (f"Their health cards (fired and green):\n{json.dumps(visible)}\n\n"
            f"Their 14-day data snapshot (now vs baseline):\n{json.dumps(snapshot)}\n\n"
            "Draft the plan now, grounded only in this data.")
    try:
        plan = await deepseek_json(SYSTEM_AUTO, user, max_tokens=900, temperature=0.4)
    except Exception:
        plan = {}
    return _finalise(plan, cards, review_days=7)
