"""POST /stripe/webhook — Stripe checkout.session.completed → order becomes 'paid'.

Signature is verified only when STRIPE_WEBHOOK_SECRET is set (hackathon: with no
secret we trust the JSON body, which also makes local curl testing trivial).
GET /paid is the tiny page a Stripe Payment Link redirects to after checkout.
"""
import json

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db import get_session
from app.logging_setup import log
from app.services.shop import mark_paid

router = APIRouter(tags=["stripe"])


@router.post("/stripe/webhook")
async def stripe_webhook(request: Request, session: AsyncSession = Depends(get_session)):
    raw = await request.body()
    if settings.stripe_webhook_secret:
        import stripe

        try:
            event = stripe.Webhook.construct_event(
                raw, request.headers.get("stripe-signature", ""),
                settings.stripe_webhook_secret)
        except Exception as e:
            log.warning("stripe_webhook_bad_signature", error=str(e)[:200])
            raise HTTPException(400, "Bad signature.")
    else:
        try:
            event = json.loads(raw)
        except Exception:
            raise HTTPException(400, "Body must be JSON.")

    order_id = await mark_paid(session, event)
    log.info("stripe_webhook", type=event.get("type"), order_id=order_id)
    return {"received": True, "order_id": order_id}


@router.get("/paid", response_class=HTMLResponse)
async def paid_page():
    """Where the Stripe Payment Link sends people after they pay."""
    return HTMLResponse(
        "<html><head><title>Payment received</title>"
        '<meta name="viewport" content="width=device-width, initial-scale=1"></head>'
        '<body style="font-family:system-ui;margin:0;display:flex;min-height:100vh;'
        'align-items:center;justify-content:center;background:#0a0a0a;color:#fafafa">'
        '<div style="text-align:center;padding:24px"><h1 style="font-size:22px">'
        "Payment received &#10003;</h1>"
        '<p style="color:#a1a1aa">All done — you can close this page. '
        "Darwin has your order and will text you.</p></div></body></html>")
