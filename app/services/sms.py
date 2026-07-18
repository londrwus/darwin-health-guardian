"""Action SMS — the agent's follow-through channel (payment links, GP letters,
calendar invites, evidence links, call recaps).

Every send attempt writes a Message row so the UI always has a bubble to show:
  * 'sent'   — Twilio accepted it (real phone, verified on the trial account);
  * 'in_app' — delivered inside the Darwin app instead of by text (fake +1555
               persona numbers, unverified trial numbers, geo-blocked routes,
               no phone, no Twilio creds). This is a feature, not a failure:
               Darwin's messages land in the app's Calls feed.
  * 'failed' — a real, unexpected Twilio error.

We always try Twilio FIRST when the number is real — if a blocked route (e.g.
US trial number → UK, error 21612) ever opens up, real SMS resumes automatically
with status 'sent'.
"""
import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.logging_setup import log
from app.models import Message, User

# Twilio error codes that mean "this number can't receive SMS from us" (fake persona
# numbers, trial-account unverified numbers, geo-blocked routes like 21612) rather
# than a real infrastructure failure — the message is delivered in-app instead.
_IN_APP_ERROR_CODES = {21211, 21408, 21606, 21608, 21610, 21612, 21614, 21617}

_TEMPLATES = {
    "payment_link": "Darwin here. Your {item} ({price}) is ready to order. Pay safely with this link:",
    "gp_letter_link": "Darwin here. Your letter for the doctor is ready. Open it here to read, print or share:",
    "calendar_invite": "Darwin here. Tap to add “{summary}” ({when}) to your calendar:",
    "evidence_link": "Darwin here. This is the research behind what we said about your {area}:",
    "recap": "Darwin here. Quick recap of our call: {note}",
}


def render_sms(kind: str, **kw) -> str:
    """Plain-English SMS body for a kind (reading age ~11). Unknown keys fall back safely."""
    template = _TEMPLATES.get(kind, "Darwin here. {note}")
    defaults = {"item": "item", "price": "", "summary": "your appointment",
                "when": "soon", "area": "health", "note": ""}
    defaults.update({k: v for k, v in kw.items() if v is not None})
    return template.format(**defaults).replace("()", "").replace("  ", " ").strip()


def _is_fake_number(phone: str) -> bool:
    return phone.startswith("+1555") or phone.startswith("+15555")


def _send_via_twilio(to: str, body: str) -> str:
    """Blocking Twilio REST send — run via asyncio.to_thread. Returns the message SID."""
    from twilio.rest import Client

    client = Client(settings.twilio_account_sid, settings.twilio_auth_token)
    msg = client.messages.create(to=to, from_=settings.twilio_phone_number, body=body)
    return msg.sid


async def send_action_sms(session: AsyncSession, user_id: int, kind: str, *,
                          body: str, link: str | None = None,
                          call_sid: str | None = None) -> dict:
    """Send an SMS and ALWAYS log a Message row, whatever happens."""
    full_body = f"{body} {link}".strip() if link else body
    user = (await session.execute(select(User).where(User.id == user_id))).scalar_one_or_none()

    status, sid = "in_app", None
    if user is None or not user.phone_e164:
        status = "in_app"  # nobody to text — still log so the UI shows the bubble
    elif _is_fake_number(user.phone_e164):
        status = "in_app"  # persona fake numbers: never hit Twilio at all
    elif not (settings.twilio_account_sid and settings.twilio_auth_token and settings.twilio_phone_number):
        status = "in_app"
    else:
        try:
            sid = await asyncio.to_thread(_send_via_twilio, user.phone_e164, full_body)
            status = "sent"
        except Exception as e:
            code = getattr(e, "code", None)
            status = "in_app" if code in _IN_APP_ERROR_CODES else "failed"
            log.warning("sms_send_error", user_id=user_id, kind=kind, code=code,
                        status=status, error=str(e)[:200])

    session.add(Message(user_id=user_id, call_sid=call_sid, kind=kind,
                        body=full_body, link=link, sid=sid, status=status))
    await session.commit()
    log.info("sms_logged", user_id=user_id, kind=kind, status=status, has_link=bool(link))
    return {"sent": status == "sent", "status": status, "sid": sid, "body": full_body}
