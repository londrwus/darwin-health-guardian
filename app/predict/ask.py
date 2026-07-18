"""Grounded Q&A over a user's own predictions + data (docs/04 G4.5).

DeepSeek answers ONLY from the cards + feature snapshot it is given. Questions that
ask for a diagnosis, or for anything not in the data, are politely declined and
redirected (GP / pharmacist / NHS 111). Reused by the concierge voice tool (G6.3).
"""
import json

from app.llm import deepseek_json

SYSTEM = (
    "You are Darwin, a warm health guardian talking to a non-technical person (reading age ~11). "
    "You may ONLY use the health data and prediction cards provided in the user's message to answer. "
    "Rules: (1) never diagnose or name a disease as a conclusion; (2) if the question asks whether they "
    "have a condition, or asks for anything the provided data does not cover, DECLINE warmly and redirect "
    "to their GP, pharmacist, or NHS 111 as appropriate — do not guess; (3) when you can answer, quote the "
    "person's own numbers from the data; (4) never advise starting or changing medication. "
    'Respond in JSON with keys: "answer" (plain English), "grounded" (true if answered from the data), '
    '"refused" (true if you declined), "redirect" (who to see, or empty).'
)


def _context(cards: list[dict], snapshot: dict, plan: dict | None) -> str:
    fired = [c for c in cards if not c["locked"] and c["risk_level"] != "green"]
    payload = {
        "flagged_cards": [{
            "area": c["area"], "risk_level": c["risk_level"], "evidence": c.get("evidence"),
            "action": c.get("action"), "research": (c.get("citation") or {}).get("short"),
            "technical_detail": c.get("technical_detail"),
        } for c in fired],
        "all_areas": [{"area": c["area"], "risk_level": c["risk_level"], "locked": c["locked"]} for c in cards],
        "recent_metrics": snapshot,
        "plan_goals": (plan or {}).get("goals", []),
    }
    return "Here is EVERYTHING you know about this person:\n" + json.dumps(payload)


async def ask_question(question: str, cards: list[dict], snapshot: dict, plan: dict | None) -> dict:
    user = _context(cards, snapshot, plan) + f"\n\nThe person asks: \"{question}\"\nAnswer using only the data above."
    try:
        result = await deepseek_json(SYSTEM, user, max_tokens=600, temperature=0.2)
    except Exception:
        return {"answer": "Sorry, I couldn't look that up right now. Please try again in a moment.",
                "grounded": False, "refused": True, "redirect": ""}
    return {
        "answer": result.get("answer", "I'm not sure how to answer that from your data."),
        "grounded": bool(result.get("grounded", False)),
        "refused": bool(result.get("refused", False)),
        "redirect": result.get("redirect", ""),
    }
