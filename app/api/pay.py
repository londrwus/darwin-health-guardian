"""Demo checkout (no Stripe): GET /pay/{order_id} shows a one-tap payment page,
POST confirms it — order flips to 'paid', Redis fast-path set so the voice agent's
check_payment tool can say "payment came through" mid-call. Swap to real Stripe by
setting STRIPE_SECRET_KEY (payment links then take over automatically)."""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.logging_setup import log
from app.models import Order
from app.services.links import get_redis

router = APIRouter(tags=["pay"])

_PAGE = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Darwin — Checkout</title>
<style>
  body {{ font-family: -apple-system, Inter, system-ui, sans-serif; background: #fafaf8;
         color: #111; display: flex; justify-content: center; padding: 48px 20px; }}
  .card {{ width: 100%; max-width: 380px; background: #fff; border: 1px solid #e5e5e0;
          border-radius: 16px; padding: 28px; }}
  .brand {{ font-size: 12px; letter-spacing: 0.12em; color: #888; text-transform: uppercase; }}
  h1 {{ font-size: 20px; margin: 10px 0 2px; }}
  .price {{ font-size: 34px; font-weight: 700; margin: 14px 0 22px; }}
  .row {{ display: flex; justify-content: space-between; font-size: 13px; color: #666;
         border-top: 1px solid #eee; padding: 10px 0; }}
  button {{ width: 100%; padding: 15px; border: 0; border-radius: 999px; background: #111;
           color: #fff; font-size: 16px; font-weight: 600; cursor: pointer; }}
  .paid {{ color: #157f3d; font-weight: 700; font-size: 18px; margin: 16px 0; }}
  .note {{ font-size: 12px; color: #999; margin-top: 16px; text-align: center; }}
</style></head><body><div class="card">
  <div class="brand">Darwin · secure checkout</div>
  <h1>{item}</h1>
  <div class="price">{price}</div>
  <div class="row"><span>Delivery</span><span>Free — 2 working days</span></div>
  <div class="row"><span>Order number</span><span>{conf}</span></div>
  {body}
  <div class="note">Demo checkout — no real payment is taken.</div>
</div></body></html>"""

_PAY_FORM = """<form method="post" action="/pay/{oid}/confirm">
  <button type="submit">Pay {price}</button></form>"""
_PAID = """<div class="paid">✓ Payment received</div>
  <div style="font-size:14px;color:#555">You're all set — Darwin will confirm it with you.
  You can close this page.</div>"""


def _price(o: Order) -> str:
    return f"£{o.price_pence / 100:.2f}" if o.price_pence else "£0.00"


@router.get("/pay/{order_id}", response_class=HTMLResponse)
async def checkout(order_id: int, session: AsyncSession = Depends(get_session)):
    o = await session.get(Order, order_id)
    if o is None:
        raise HTTPException(404, "We couldn't find that order.")
    body = _PAID if o.status == "paid" else _PAY_FORM.format(oid=o.id, price=_price(o))
    return _PAGE.format(item=o.item, price=_price(o), conf=o.confirmation or "—", body=body)


@router.post("/pay/{order_id}/confirm")
async def confirm(order_id: int, session: AsyncSession = Depends(get_session)):
    o = await session.get(Order, order_id)
    if o is None:
        raise HTTPException(404, "We couldn't find that order.")
    if o.status != "paid":
        o.status = "paid"
        o.paid_at = datetime.now(timezone.utc)
        await session.commit()
        try:
            r = get_redis()
            await r.set(f"beacon:paid:{o.user_id}", o.item, ex=600)
        except Exception:  # never fail the payment page on a redis hiccup
            pass
        log.info("demo_payment", order_id=o.id, user_id=o.user_id, item=o.item)
    return RedirectResponse(f"/pay/{order_id}", status_code=303)
