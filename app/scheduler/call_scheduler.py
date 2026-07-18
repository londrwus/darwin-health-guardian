"""Call scheduler (G5.3). Turns 'new' drift events into verification-call jobs,
respecting each user's quiet hours, and attaches a DeepSeek pre-call context pack
(compact briefing the verifier voice agent reads before dialing).
"""
import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.llm import deepseek_json
from app.logging_setup import log
from app.models import Call, DriftEvent, Plan, User

CONTEXT_SYSTEM = (
    "You are prepping a 60-second verification phone call for Darwin's voice agent. Given a "
    "drift finding, write a compact briefing the agent will read before calling a non-technical "
    "person (reading age ~11). Never diagnose or change medication. "
    'Respond in JSON: {"opening_line": one warm sentence stating the finding plainly, '
    '"questions": [1-2 short verification questions e.g. about illness/travel/stress], '
    '"adjusted_action": one concrete action, "citation_short": the research name if given, '
    '"risk_level": the level}.'
)


def _hhmm_to_min(s: str) -> int:
    h, m = s.split(":")
    return int(h) * 60 + int(m)


def in_quiet_hours(now_hhmm: str, quiet: dict) -> bool:
    if not quiet:
        return False
    now = _hhmm_to_min(now_hhmm)
    start = _hhmm_to_min(quiet.get("start", "21:00"))
    end = _hhmm_to_min(quiet.get("end", "08:00"))
    if start <= end:
        return start <= now < end
    return now >= start or now < end  # wraps midnight (e.g. 21:00–08:00)


async def build_context_pack(area: str, detail: dict) -> dict:
    user = json.dumps({"area": area, "risk_level": detail.get("risk_level"),
                       "evidence": detail.get("evidence"), "suggested_action": detail.get("action"),
                       "research": (detail.get("citation") or {}).get("short")})
    try:
        pack = await deepseek_json(CONTEXT_SYSTEM, f"Drift finding:\n{user}\nWrite the briefing.",
                                   max_tokens=400, temperature=0.3)
    except Exception:
        pack = {}
    pack.setdefault("opening_line", detail.get("headline") or "I noticed a small change in your health data.")
    pack.setdefault("questions", ["Have you been unwell, travelling, or more stressed than usual?"])
    pack.setdefault("adjusted_action", detail.get("action") or "Let's keep an eye on this together.")
    pack.setdefault("citation_short", (detail.get("citation") or {}).get("short"))
    pack.setdefault("risk_level", detail.get("risk_level"))
    pack["area"] = area
    return pack


async def schedule_calls(session: AsyncSession, redis, now_hhmm: str = "18:00") -> list[dict]:
    events = (await session.execute(
        select(DriftEvent).where(DriftEvent.status == "new").order_by(DriftEvent.id))).scalars().all()
    created = []
    for evt in events:
        user = (await session.execute(select(User).where(User.id == evt.user_id))).scalar_one()
        plan_row = (await session.execute(select(Plan).where(Plan.user_id == evt.user_id))).scalar_one_or_none()
        quiet = (plan_row.plan.get("call_prefs", {}).get("quiet_hours") if plan_row else None) or {}
        deferred = in_quiet_hours(now_hhmm, quiet)
        pack = await build_context_pack(evt.area, evt.detail or {})
        call = Call(user_id=evt.user_id, kind="verify", status="deferred" if deferred else "queued")
        session.add(call)
        await session.flush()  # get call.id
        await redis.set(f"call:context:{call.id}", json.dumps(pack), ex=7 * 86400)
        evt.status = "call_queued"
        created.append({"call_id": call.id, "user_id": evt.user_id, "persona": user.persona,
                        "area": evt.area, "status": call.status, "deferred": deferred,
                        "context_pack": pack})
    await session.commit()
    log.info("calls_scheduled", created=len(created), deferred=sum(c["deferred"] for c in created))
    return created
