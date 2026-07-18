"""Over-the-counter shop: catalogue, POM (prescription-only medicine) refusals,
order placement + Stripe payment link SMS.

Stripe is optional: with no STRIPE_SECRET_KEY everything mock-confirms (order goes
straight to 'confirmed', SMS says so). With a test key, ensure_products() creates a
Product + Price + Payment Link once per catalogue item, place_order() texts a short
payment link, and the /stripe/webhook flips the order to 'paid'.
"""
import asyncio
import random
import string
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.logging_setup import log
from app.models import Order, Product, User
from app.services.links import get_redis, shorten
from app.services.sms import render_sms, send_action_sms

PAID_KEY = "beacon:paid:{user_id}"  # Redis: recently-paid item name, ttl 600s

CATALOG = {
    "hba1c_kit": {"name": "At-home HbA1c test kit", "price_pence": 3900},
    "bp_monitor": {"name": "Validated blood-pressure monitor", "price_pence": 2499},
    "vitamin_d": {"name": "Vitamin D 10µg (90 tablets)", "price_pence": 650},
    "first_aid": {"name": "First-aid refill kit", "price_pence": 800},
}

# Prescription-only medicines (UK) — never order these. Keyword → why we refuse.
_POM_KEYWORDS = [
    "statin", "atorvastatin", "simvastatin", "rosuvastatin",
    "antibiotic", "amoxicillin", "penicillin", "doxycycline",
    "insulin", "metformin",
    "ramipril", "amlodipine", "lisinopril", "losartan", "bisoprolol",
    "sertraline", "citalopram", "fluoxetine", "antidepressant",
    "warfarin", "apixaban", "rivaroxaban", "blood thinner",
    "levothyroxine", "prednisolone", "tramadol", "codeine", "diazepam",
    "prescription", "my meds", "my medication", "my tablets", "repeat prescription",
    "blood pressure tablet", "blood pressure pill", "blood pressure medication",
    "blood pressure medicine", "heart tablet", "heart pill",
]


def pom_check(item_text: str) -> str | None:
    """Return a plain-English refusal reason if the item is prescription-only, else None."""
    text = (item_text or "").lower().replace("-", " ")
    # Omeprazole is OTC in small packs but Rx phrasing means a prescription request.
    if "omeprazole" in text and any(w in text for w in ("prescription", "repeat", "my ", "20mg", "40mg", "20 mg", "40 mg")):
        return "That strength of omeprazole needs a prescription from a doctor."
    for kw in _POM_KEYWORDS:
        if kw in text:
            return "That is a prescription-only medicine in the UK, so I cannot order it for you."
    return None


def match_item(item_text: str) -> str | None:
    """Fuzzy-map free text to a CATALOG key, or None if we do not stock it."""
    text = (item_text or "").lower().replace("-", " ")
    if any(w in text for w in ("blood pressure", "bp monitor", "bp cuff", "cuff", "pressure monitor")):
        return "bp_monitor"
    if any(w in text for w in ("hba1c", "hb a1c", "a1c", "test kit", "blood test", "blood sugar test", "glucose test", "diabetes test", "home test")):
        return "hba1c_kit"
    if any(w in text for w in ("vitamin d", "vit d", "vitamin")):
        return "vitamin_d"
    if any(w in text for w in ("first aid", "plaster", "bandage", "dressing")):
        return "first_aid"
    return None


def _confirmation() -> str:
    return "BX-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))


def _price_str(pence: int) -> str:
    return f"£{pence / 100:.2f}"


def _sync_ensure_stripe(key: str, name: str, price_pence: int,
                        product_id: str | None, price_id: str | None,
                        payment_link_url: str | None) -> dict:
    """Blocking Stripe calls — run via asyncio.to_thread. Verifies the ids we stored
    last time still exist in Stripe and only creates the missing pieces (idempotent)."""
    import stripe

    stripe.api_key = settings.stripe_secret_key

    if product_id:
        try:
            if not stripe.Product.retrieve(product_id).get("active", True):
                product_id = None
        except Exception:
            product_id = None
    if not product_id:
        product_id = stripe.Product.create(name=name, metadata={"beacon_key": key})["id"]
        price_id, payment_link_url = None, None  # price/link belonged to the old product

    if price_id:
        try:
            pr = stripe.Price.retrieve(price_id)
            if (not pr.get("active", True) or pr.get("product") != product_id
                    or pr.get("unit_amount") != price_pence):
                price_id = None
        except Exception:
            price_id = None
    if not price_id:
        price_id = stripe.Price.create(product=product_id, unit_amount=price_pence,
                                       currency="gbp")["id"]
        payment_link_url = None  # old link points at an old price

    if not payment_link_url:
        line_items = [{"price": price_id, "quantity": 1}]
        base = (settings.public_base_url or "").rstrip("/")
        try:
            if base.startswith("https://"):
                link = stripe.PaymentLink.create(
                    line_items=line_items,
                    after_completion={"type": "redirect",
                                      "redirect": {"url": f"{base}/paid"}})
            else:
                link = stripe.PaymentLink.create(line_items=line_items)
        except Exception:  # after_completion rejected → plain link still works
            link = stripe.PaymentLink.create(line_items=line_items)
        payment_link_url = link["url"]

    return {"product_id": product_id, "price_id": price_id,
            "payment_link_url": payment_link_url}


async def ensure_products(session: AsyncSession) -> None:
    """Idempotent startup upsert of the catalogue. With a Stripe key configured this
    also creates (once) a Stripe Product + GBP Price + Payment Link per item and
    stores the ids/url on the products row; with no key it stays DB-only."""
    for key, spec in CATALOG.items():
        row = await session.get(Product, key)
        if row is None:
            row = Product(key=key, name=spec["name"], price_pence=spec["price_pence"])
            session.add(row)
        else:
            row.name, row.price_pence = spec["name"], spec["price_pence"]

        if settings.stripe_secret_key:
            try:
                ids = await asyncio.to_thread(
                    _sync_ensure_stripe, key, spec["name"], spec["price_pence"],
                    row.stripe_product_id, row.stripe_price_id, row.payment_link_url)
                row.stripe_product_id = ids["product_id"]
                row.stripe_price_id = ids["price_id"]
                row.payment_link_url = ids["payment_link_url"]
            except Exception as e:  # Stripe down/bad key → keep the mock-confirm path
                log.warning("stripe_ensure_failed", key=key, error=str(e)[:200])
    await session.commit()
    log.info("products_ensured", count=len(CATALOG),
             stripe=bool(settings.stripe_secret_key))


async def place_order(session: AsyncSession, user: User, item_text: str,
                      call_sid: str | None = None) -> dict:
    """Order an OTC item. Refuses prescription-only medicines (no order row).
    With a Stripe payment link → 'pending' + pay-link SMS; without → mock 'confirmed'."""
    reason = pom_check(item_text)
    if reason:
        log.info("order_refused_pom", user_id=user.id, item=item_text)
        return {"ordered": False, "refused": True, "reason": reason,
                "alternative": "I can prepare a note for your GP instead."}

    key = match_item(item_text)
    spec = CATALOG.get(key) if key else None
    product = await session.get(Product, key) if key else None
    name = spec["name"] if spec else (item_text or "item")
    price_pence = spec["price_pence"] if spec else None
    price = _price_str(price_pence) if price_pence is not None else None
    conf = _confirmation()
    pay_url = product.payment_link_url if product else None

    order = Order(user_id=user.id, item=item_text or name,
                  status="pending",  # paid via Stripe webhook OR the demo /pay page
                  confirmation=conf, product_key=key, price_pence=price_pence)
    session.add(order)
    await session.commit()
    await session.refresh(order)

    short = None
    if pay_url:
        sep = "&" if "?" in pay_url else "?"
        short = await shorten("redirect", user_id=user.id,
                              target_url=f"{pay_url}{sep}client_reference_id={order.id}")
        order.payment_link = short
        await session.commit()
        sms = await send_action_sms(
            session, user.id, "payment_link",
            body=render_sms("payment_link", item=name, price=price or "price at checkout"),
            link=short, call_sid=call_sid)
    else:
        # No Stripe key → demo checkout (GET /pay/{id}): order stays 'pending' until
        # the one-tap pay page confirms it, so the paid flip still happens live on stage.
        app_base = settings.app_base_url.rstrip("/")
        short = await shorten("redirect", user_id=user.id,
                              target_url=f"{app_base}/pay/{order.id}")
        order.payment_link = short
        await session.commit()
        body = (f"Darwin here. Your {name}"
                f"{f' ({price})' if price else ''} is ready — tap to pay "
                f"(order {conf}):")
        sms = await send_action_sms(session, user.id, "payment_link",
                                    body=body, link=short, call_sid=call_sid)

    log.info("order_placed", user_id=user.id, order_id=order.id, item=name,
             status=order.status, stripe_link=bool(pay_url))
    return {"ordered": True, "item": name, "price": price, "status": order.status,
            "confirmation_number": conf, "payment_link": short, "sms_status": sms["status"]}


async def mark_paid(session: AsyncSession, stripe_event: dict) -> int | None:
    """Handle a checkout.session.completed webhook event → mark the order paid and
    drop a short-lived Redis note so the voice agent can confirm instantly."""
    if stripe_event.get("type") != "checkout.session.completed":
        return None
    obj = (stripe_event.get("data") or {}).get("object") or {}
    try:
        order_id = int(obj.get("client_reference_id"))
    except (TypeError, ValueError):
        return None
    order = await session.get(Order, order_id)
    if order is None:
        return None
    order.status = "paid"
    order.stripe_session_id = obj.get("id")
    order.paid_at = datetime.now(timezone.utc)
    if obj.get("receipt_url"):
        order.payment_link = obj["receipt_url"]
    await session.commit()

    item_name = (CATALOG.get(order.product_key or "") or {}).get("name") or order.item
    try:
        await get_redis().set(PAID_KEY.format(user_id=order.user_id), item_name, ex=600)
    except Exception as e:  # Redis hiccup must not fail the webhook
        log.warning("paid_redis_write_failed", order_id=order.id, error=str(e)[:200])
    log.info("order_paid", order_id=order.id, user_id=order.user_id, item=item_name)
    return order.id
