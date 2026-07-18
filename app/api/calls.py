from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db import get_session
from app.logging_setup import log
from app.models import Call, Order, User

router = APIRouter(tags=["calls"])

ADD_REAL_MOBILE = "Add your real mobile in sign-up to get calls."

# Twilio error codes that mean "this number can't be dialled from our line" (fake
# persona numbers, trial-account unverified numbers, geo-blocked destinations) —
# a user problem we explain in plain English, not a 502.
_CANT_RING_CODES = {21210, 21211, 21215, 21216, 21217, 21219}


class CallIn(BaseModel):
    user_id: int


class SimulateIn(BaseModel):
    user_id: int
    transcript: str
    call_sid: str | None = None  # lets a scripted demo bundle pre-sent SMS links into the recap


@router.post("/calls/{kind}")
async def start_call(kind: str, body: CallIn, session: AsyncSession = Depends(get_session)):
    """Place an outbound call (onboarding|verify|now). Needs a PUBLIC_BASE_URL tunnel
    for Twilio webhooks; returns a clear error if not configured."""
    from app.services.sms import _is_fake_number

    user = (await session.execute(select(User).where(User.id == body.user_id))).scalar_one_or_none()
    if user is None:
        raise HTTPException(404, "We couldn't find that person.")
    if not user.phone_e164:
        raise HTTPException(400, f"We don't have a phone number for you yet. {ADD_REAL_MOBILE}")
    if _is_fake_number(user.phone_e164):
        raise HTTPException(400, f"This demo person has a pretend phone number, so we can't really ring it. {ADD_REAL_MOBILE}")
    call = Call(user_id=body.user_id, kind=kind, status="queued")
    session.add(call)
    await session.commit()
    await session.refresh(call)

    if not settings.public_base_url or not settings.twilio_phone_number:
        return {"call_id": call.id, "status": "not_dialed",
                "reason": "Set PUBLIC_BASE_URL (cloudflared tunnel) and TWILIO_PHONE_NUMBER to place live calls.",
                "would_call": user.phone_e164, "kind": kind}
    try:
        from twilio.rest import Client
        client = Client(settings.twilio_account_sid, settings.twilio_auth_token)
        tw = client.calls.create(
            to=user.phone_e164, from_=settings.twilio_phone_number,
            url=f"{settings.public_base_url}/twilio/voice?kind={kind}&user_id={body.user_id}&call_id={call.id}",
            method="POST",
            status_callback=f"{settings.public_base_url}/twilio/status",
            status_callback_event=["initiated", "ringing", "answered", "completed"])
        call.status = "initiated"
        await session.commit()
        log.info("outbound_call", call_sid=tw.sid, user_id=body.user_id, kind=kind)
        return {"call_id": call.id, "call_sid": tw.sid, "status": "initiated", "to": user.phone_e164}
    except Exception as e:
        call.status = "failed"
        await session.commit()
        code = getattr(e, "code", None)
        log.info("outbound_call_failed", user_id=body.user_id, kind=kind, code=code, error=str(e))
        if code in _CANT_RING_CODES:
            raise HTTPException(400, f"We can't ring that number from our line. {ADD_REAL_MOBILE}")
        raise HTTPException(502, "We couldn't start the call just now. Please try again in a moment.")


@router.post("/calls/{kind}/simulate")
async def simulate_call(kind: str, body: SimulateIn):
    """Offline path: run the post-call pipeline on a supplied transcript (no phone).
    Lets us verify summaries/labels/plan without a live answer."""
    from app.agent.summarize import finalize_call
    return await finalize_call(body.user_id, kind, body.transcript, call_sid=body.call_sid)


class WebrtcIn(BaseModel):
    user_id: int
    kind: str = "concierge"


@router.post("/realtime/webrtc-token")
async def webrtc_token(body: WebrtcIn, session: AsyncSession = Depends(get_session)):
    """Mint an ephemeral OpenAI Realtime client secret for the in-app (browser WebRTC)
    call button — the Twilio-free fallback transport (docs/06)."""
    from app.agent.pipeline_fallback import mint_webrtc_client_secret
    from app.agent.twilio_bridge import _load_call_context

    instructions, _ = await _load_call_context(body.user_id, body.kind, None)
    try:
        secret = await mint_webrtc_client_secret(instructions)
    except Exception as e:
        raise HTTPException(502, f"Could not mint WebRTC token: {e}")
    return secret


@router.get("/calls/{user_id}")
async def list_calls(user_id: int, session: AsyncSession = Depends(get_session)):
    rows = (await session.execute(
        select(Call).where(Call.user_id == user_id).order_by(Call.id.desc()))).scalars().all()
    return {"user_id": user_id, "calls": [{
        "call_id": c.id, "kind": c.kind, "status": c.status,
        "summary": c.summary, "clinician_summary": c.clinician_summary,
        "transcript": c.transcript,
        "started_at": c.started_at.isoformat() if c.started_at else None} for c in rows]}


@router.get("/orders/{user_id}")
async def list_orders(user_id: int, session: AsyncSession = Depends(get_session)):
    """Screen 5: mock-pharmacy orders placed via the concierge place_order tool."""
    rows = (await session.execute(
        select(Order).where(Order.user_id == user_id).order_by(Order.id.desc()))).scalars().all()
    return {"user_id": user_id, "orders": [{
        "order_id": o.id, "item": o.item, "status": o.status,
        "confirmation": o.confirmation,
        "product_key": o.product_key, "price_pence": o.price_pence,
        "payment_link": o.payment_link,
        "paid_at": o.paid_at.isoformat() if o.paid_at else None,
        "created_at": o.created_at.isoformat() if o.created_at else None} for o in rows]}


@router.api_route("/twilio/status", methods=["GET", "POST"])
async def twilio_status(request: Request):
    params = dict(request.query_params)
    try:
        form = await request.form()
        params = {**params, **{k: v for k, v in form.items()}}
    except Exception:
        pass
    log.info("twilio_status", status=params.get("CallStatus"), sid=params.get("CallSid"))
    return {"ok": True}
