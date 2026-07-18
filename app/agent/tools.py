"""Realtime function tools (docs/06 §5) — GA flat schema + async handlers.

Handlers are provider-agnostic (used by the Twilio bridge, the WebRTC fallback,
and unit tests). Each returns a JSON-serialisable dict; the caller stringifies it
into a function_call_output.
"""
from datetime import date
from urllib.parse import quote_plus

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.logging_setup import log
from app.models import Call, DriftEvent, Label, Order, Plan, User
from app.predict.ask import ask_question
from app.predict.model_runtime import apply_model
from app.predict.rules import evaluate
from app.predict.runtime import load_ctx

TOOL_SCHEMAS = [
    {"type": "function", "name": "get_health_snapshot",
     "description": "Get the caller's latest prediction cards and key recent trends.",
     "parameters": {"type": "object", "properties": {}, "required": []}},
    {"type": "function", "name": "get_prediction_detail",
     "description": "Get the evidence and research citation for one flagged area (e.g. cardio, illness).",
     "parameters": {"type": "object", "properties": {"area": {"type": "string"}}, "required": ["area"]}},
    {"type": "function", "name": "answer_health_question",
     "description": "Answer a health question grounded ONLY in the caller's own data; declines beyond-data questions.",
     "parameters": {"type": "object", "properties": {"question": {"type": "string"}}, "required": ["question"]}},
    {"type": "function", "name": "log_symptom_or_context",
     "description": "Record what the caller says about how they feel or why their data changed (becomes a label).",
     "parameters": {"type": "object", "properties": {
         "text": {"type": "string"}, "area": {"type": "string"},
         "outcome": {"type": "string", "description": "short tag e.g. illness_confirmed, travel, stress, false_alarm"}},
      "required": ["text"]}},
    {"type": "function", "name": "update_plan",
     "description": "Update a preference or add a note to the caller's plan.",
     "parameters": {"type": "object", "properties": {"change": {"type": "string"}}, "required": ["change"]}},
    {"type": "function", "name": "place_order",
     "description": "Order an over-the-counter self-care item (test kit, BP monitor, vitamin D, first aid). NEVER prescription medicines.",
     "parameters": {"type": "object", "properties": {"item": {"type": "string"}}, "required": ["item"]}},
    {"type": "function", "name": "send_sms",
     "description": "Text the caller a link or note right now: kind is one of payment_link (resend the latest order's payment link), gp_letter_link (their GP letter), calendar_invite (a diary invite), evidence_link (the research behind a flagged area — pass 'area'), or recap (a short note — pass 'note').",
     "parameters": {"type": "object", "properties": {
         "kind": {"type": "string", "enum": ["payment_link", "gp_letter_link", "calendar_invite", "evidence_link", "recap"]},
         "area": {"type": "string"}, "note": {"type": "string"}},
      "required": ["kind"]}},
    {"type": "function", "name": "send_calendar",
     "description": "Text the caller a calendar invite they can tap to add: kind review_call (a follow-up call), gp_prep (get ready for a GP visit), or weekly_action (their weekly health action). 'when' is free text like 'tomorrow 10am' or 'Friday'.",
     "parameters": {"type": "object", "properties": {
         "kind": {"type": "string", "enum": ["review_call", "gp_prep", "weekly_action"]},
         "when": {"type": "string"}},
      "required": ["kind"]}},
    {"type": "function", "name": "prepare_gp_letter",
     "description": "Prepare a letter summarising the caller's health trends for their GP and text them a link to the PDF.",
     "parameters": {"type": "object", "properties": {}, "required": []}},
    {"type": "function", "name": "check_payment",
     "description": "Check whether the caller's latest order has been paid.",
     "parameters": {"type": "object", "properties": {}, "required": []}},
    {"type": "function", "name": "schedule_call",
     "description": "Schedule a future call with the guardian.",
     "parameters": {"type": "object", "properties": {
         "kind": {"type": "string"}, "when": {"type": "string"}}, "required": ["kind", "when"]}},
    {"type": "function", "name": "escalate",
     "description": "Flag for a human clinician (used after the red-flag 999/111 script, or on request).",
     "parameters": {"type": "object", "properties": {"reason": {"type": "string"}}, "required": ["reason"]}},
    {"type": "function", "name": "end_call",
     "description": "End the call with a one-line summary hint.",
     "parameters": {"type": "object", "properties": {"summary_hint": {"type": "string"}}, "required": []}},
]


async def _cards(session: AsyncSession, user_id: int):
    ctx, user = await load_ctx(session, user_id)
    if ctx is None:
        return None, None, user
    cards = evaluate(ctx)
    apply_model(ctx, cards)
    return ctx, cards, user


async def _get_user(session: AsyncSession, user_id: int) -> User | None:
    return (await session.execute(select(User).where(User.id == user_id))).scalar_one_or_none()


async def dispatch(name: str, args: dict, user_id: int, session: AsyncSession,
                   call_sid: str | None = None) -> dict:
    """Execute a tool. Returns a JSON-serialisable result dict."""
    log.info("tool_call", tool=name, user_id=user_id, args=args)
    try:
        if name == "get_health_snapshot":
            ctx, cards, user = await _cards(session, user_id)
            if cards is None:
                return {"error": "no data yet"}
            fired = [{"area": c["area"], "risk_level": c["risk_level"], "headline": c.get("headline")}
                     for c in cards if not c["locked"] and c["risk_level"] != "green"]
            return {"name": user.name if user else "", "flagged": fired,
                    "all_clear": [c["area"] for c in cards if c["risk_level"] == "green" and not c["locked"]]}

        if name == "get_prediction_detail":
            ctx, cards, _ = await _cards(session, user_id)
            area = (args.get("area") or "").lower()
            card = next((c for c in (cards or []) if c["area"] == area), None)
            if not card:
                return {"error": f"no card for area {area}"}
            return {"area": area, "risk_level": card["risk_level"], "evidence": card.get("evidence"),
                    "action": card.get("action"), "citation": card.get("citation"),
                    "technical_detail": card.get("technical_detail")}

        if name == "answer_health_question":
            ctx, cards, _ = await _cards(session, user_id)
            from app.api.predictions import _snapshot
            plan_row = (await session.execute(select(Plan).where(Plan.user_id == user_id))).scalar_one_or_none()
            return await ask_question(args.get("question", ""), cards or [],
                                      _snapshot(ctx.f) if ctx else {}, plan_row.plan if plan_row else None)

        if name == "log_symptom_or_context":
            lbl = Label(user_id=user_id, date=date.today(), area=args.get("area", "general"),
                        outcome=args.get("outcome", args.get("text", "")[:60]), source="verification_call")
            session.add(lbl)
            await session.commit()
            return {"logged": True, "outcome": lbl.outcome}

        if name == "update_plan":
            plan_row = (await session.execute(select(Plan).where(Plan.user_id == user_id))).scalar_one_or_none()
            plan = dict(plan_row.plan) if plan_row else {}
            notes = plan.get("notes", [])
            notes.append(args.get("change", ""))
            plan["notes"] = notes
            if plan_row:
                plan_row.plan = plan
            else:
                session.add(Plan(user_id=user_id, plan=plan))
            await session.commit()
            return {"updated": True, "change": args.get("change")}

        if name == "place_order":
            from app.services.shop import place_order
            user = await _get_user(session, user_id)
            if user is None:
                return {"error": "unknown user"}
            return await place_order(session, user, args.get("item", ""), call_sid=call_sid)

        if name == "send_sms":
            return await _send_sms_tool(args, user_id, session, call_sid)

        if name == "send_calendar":
            from app.services.calendar_invite import send_invite
            user = await _get_user(session, user_id)
            if user is None:
                return {"error": "unknown user"}
            return await send_invite(session, user, args.get("kind", "review_call"),
                                     args.get("when"), call_sid=call_sid)

        if name == "prepare_gp_letter":
            from app.services.gp_letter import create_letter_link
            user = await _get_user(session, user_id)
            if user is None:
                return {"error": "unknown user"}
            res = await create_letter_link(session, user, call_sid=call_sid, send=True)
            return {"prepared": True, **res}

        if name == "check_payment":
            try:  # webhook drops a short-lived Redis note the moment payment lands
                from app.services.links import get_redis
                cached = await get_redis().get(f"beacon:paid:{user_id}")
            except Exception:
                cached = None
            if cached:
                return {"status": "paid", "item": cached, "paid": True}
            order = (await session.execute(
                select(Order).where(Order.user_id == user_id).order_by(Order.id.desc())
                .limit(1))).scalar_one_or_none()
            if order is None:
                return {"status": "none", "item": None, "paid": False}
            return {"status": order.status, "item": order.item, "paid": order.status == "paid"}

        if name == "schedule_call":
            session.add(Call(user_id=user_id, kind=args.get("kind", "verify"), status="queued"))
            await session.commit()
            return {"scheduled": True, "kind": args.get("kind"), "when": args.get("when")}

        if name == "escalate":
            evt = DriftEvent(user_id=user_id, area="escalation", status="new",
                             detail={"reason": args.get("reason"), "escalated": True})
            session.add(evt)
            await session.commit()
            log.warning("escalation", user_id=user_id, reason=args.get("reason"))
            return {"escalated": True, "message": "A human clinician will follow up."}

        if name == "end_call":
            return {"ended": True, "summary_hint": args.get("summary_hint", "")}

        return {"error": f"unknown tool {name}"}
    except Exception as e:  # never crash the call on a tool error
        log.error("tool_error", tool=name, error=str(e))
        return {"error": "tool failed"}


async def _send_sms_tool(args: dict, user_id: int, session: AsyncSession,
                         call_sid: str | None) -> dict:
    """send_sms tool: route each kind to the right service."""
    from app.services.links import shorten
    from app.services.sms import render_sms, send_action_sms

    kind = args.get("kind", "recap")
    user = await _get_user(session, user_id)
    if user is None:
        return {"error": "unknown user"}

    if kind == "evidence_link":
        area = (args.get("area") or "").lower()
        _, cards, _ = await _cards(session, user_id)
        card = next((c for c in (cards or []) if c["area"] == area), None)
        citation = (card or {}).get("citation") or {}
        url = citation.get("url") or f"https://pubmed.ncbi.nlm.nih.gov/?term={quote_plus((area or 'health') + ' wearable')}"
        link = await shorten("redirect", target_url=url, user_id=user_id)
        return await send_action_sms(session, user_id, "evidence_link",
                                     body=render_sms("evidence_link", area=area or "health"),
                                     link=link, call_sid=call_sid)

    if kind == "gp_letter_link":
        from app.services.gp_letter import create_letter_link
        return await create_letter_link(session, user, call_sid=call_sid, send=True)

    if kind == "calendar_invite":
        from app.services.calendar_invite import send_invite
        return await send_invite(session, user, "review_call", args.get("note"), call_sid=call_sid)

    if kind == "payment_link":
        order = (await session.execute(
            select(Order).where(Order.user_id == user_id).order_by(Order.id.desc())
            .limit(1))).scalar_one_or_none()
        if order is None:
            return {"sent": False, "status": "none", "error": "no orders to pay for"}
        if not order.payment_link:
            return {"sent": False, "status": order.status,
                    "note": "This order does not need a payment link — it is already " + order.status + "."}
        return await send_action_sms(session, user_id, "payment_link",
                                     body=render_sms("payment_link", item=order.item,
                                                     price=f"£{order.price_pence / 100:.2f}" if order.price_pence else ""),
                                     link=order.payment_link, call_sid=call_sid)

    # recap / default
    return await send_action_sms(session, user_id, "recap",
                                 body=render_sms("recap", note=args.get("note") or "Thanks for the chat. Speak soon."),
                                 call_sid=call_sid)
