"""Post-call pipeline (docs/06 §9, G6.5). Transcript → DeepSeek → plain summary +
SBAR clinician_summary + labels (ground truth) + plan updates. For onboarding calls,
also builds the plan (G6.6 end-to-end).
"""
import json
from datetime import date

from sqlalchemy import select

from app.db import SessionLocal
from app.llm import deepseek_json
from app.logging_setup import log
from app.models import Call, DriftEvent, Label, Plan

SYSTEM = (
    "You process a recorded health check-in call for Darwin. Read the transcript and produce a "
    "structured record. Never diagnose. Map what the caller said into outcome labels using SHORT "
    "snake_case tags such as: illness_confirmed, illness_denied, travel, stress, poor_sleep, "
    "overtraining, false_alarm, medication_query, resolved. "
    'Respond in JSON with keys: "summary" (2-3 plain sentences for the user), '
    '"clinician_summary" (object with "situation","background","assessment","recommendation" — SBAR), '
    '"labels" (list of {"area": one of illness/cardio/mobility/recovery/sleep/cycle/fall_risk/engagement/general, '
    '"outcome": a snake_case tag}), "plan_updates" (list of short strings), '
    '"escalate" (true only if a red-flag emergency was discussed).'
)


async def process_transcript(transcript: str, cards_brief: str) -> dict:
    user = f"Flagged findings going into the call:\n{cards_brief}\n\nCall transcript:\n{transcript}\n\nProduce the record."
    try:
        return await deepseek_json(SYSTEM, user, max_tokens=900, temperature=0.2)
    except Exception as e:
        log.warning("summarize_failed", error=str(e))
        return {"summary": "Call completed.", "clinician_summary": {}, "labels": [], "plan_updates": []}


async def _send_recap_sms(session, user_id: int, record: dict, cards: list[dict],
                          call_sid: str | None) -> None:
    """Text the caller a short recap: summary + the one most important action + any
    links already texted during this call. Best-effort — never breaks finalize."""
    from app.models import Message
    from app.services.sms import render_sms, send_action_sms

    note = (record.get("summary") or "Thanks for the chat.").strip()
    updates = record.get("plan_updates") or []
    action = (updates[0] if updates else "").strip() if updates else ""
    if not action:
        fired = [c for c in cards if not c.get("locked") and c.get("risk_level") in ("red", "amber")]
        fired.sort(key=lambda c: 0 if c.get("risk_level") == "red" else 1)
        if fired:
            action = (fired[0].get("action") or "").strip()
    if action:
        note += f" One thing to do: {action.rstrip('.')}."
    if call_sid:
        links = (await session.execute(
            select(Message.link).where(Message.call_sid == call_sid,
                                       Message.link.isnot(None),
                                       Message.kind != "recap")
            .order_by(Message.id))).scalars().all()
        links = list(dict.fromkeys(l for l in links if l))
        if links:
            note += " Links from our call: " + " ".join(links)
    await send_action_sms(session, user_id, "recap",
                          body=render_sms("recap", note=note), call_sid=call_sid)


async def finalize_call(user_id: int, kind: str, transcript: str, redis=None,
                        call_id: int | None = None, call_sid: str | None = None) -> dict:
    from app.agent.safety import scan_transcript
    from app.predict.model_runtime import apply_model
    from app.predict.rules import evaluate
    from app.predict.runtime import load_ctx

    async with SessionLocal() as session:
        ctx, user = await load_ctx(session, user_id)
        cards = []
        if ctx:
            cards = evaluate(ctx)
            apply_model(ctx, cards)
        brief = json.dumps([{"area": c["area"], "risk": c["risk_level"]} for c in cards
                            if not c["locked"] and c["risk_level"] != "green"])
        record = await process_transcript(transcript, brief)

        # DETERMINISTIC SAFETY NET (docs/06 R9): even if the live agent failed to run the
        # 999/111 script + escalate, a red-flag phrase in the transcript forces an escalation
        # here. Safety is checked twice, never left to the model alone.
        red_flags = scan_transcript(transcript)
        if red_flags and not record.get("escalate"):
            record["escalate"] = True
            log.warning("red_flag_safety_net", user_id=user_id, call_id=call_id,
                        categories=sorted({h["category"] for h in red_flags}))
        if red_flags:
            session.add(DriftEvent(user_id=user_id, area="escalation", status="new",
                                   detail={"reason": "red-flag detected in call transcript",
                                           "categories": sorted({h["category"] for h in red_flags}),
                                           "escalated": True, "source": "safety_net"}))

        if call_id:
            call = (await session.execute(select(Call).where(Call.id == call_id))).scalar_one_or_none()
        else:
            call = None
        if call is None:
            call = Call(user_id=user_id, kind=kind)
            session.add(call)
        call.status = "completed"
        call.transcript = transcript
        call.summary = record.get("summary")
        call.clinician_summary = record.get("clinician_summary")

        for lbl in record.get("labels", []):
            session.add(Label(user_id=user_id, date=date.today(),
                              area=lbl.get("area", "general"), outcome=lbl.get("outcome", "unknown"),
                              source="verification_call"))

        plan_row = (await session.execute(select(Plan).where(Plan.user_id == user_id))).scalar_one_or_none()
        if kind in ("onboarding", "interviewer"):
            from app.plan.build import build_plan
            plan = await build_plan(transcript, cards)
            if plan_row:
                plan_row.plan = plan
            else:
                session.add(Plan(user_id=user_id, plan=plan))
        elif record.get("plan_updates") and plan_row:
            p = dict(plan_row.plan)
            p["notes"] = p.get("notes", []) + record["plan_updates"]
            plan_row.plan = p

        await session.commit()
        await session.refresh(call)
        log.info("call_finalized", user_id=user_id, kind=kind, call_id=call.id,
                 labels=len(record.get("labels", [])), escalate=record.get("escalate"))

        try:  # recap SMS is best-effort: a texting failure must never break finalize
            await _send_recap_sms(session, user_id, record, cards, call_sid)
        except Exception as e:
            log.warning("recap_sms_failed", user_id=user_id, call_id=call.id, error=str(e))

        return {"call_id": call.id, "summary": call.summary,
                "clinician_summary": call.clinician_summary, "labels": record.get("labels", []),
                "escalate": bool(record.get("escalate"))}
