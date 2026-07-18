"""Live smoke for the agent-actions layer (SMS / short links / shop / GP letter /
calendar). Exit 0 = demo-ready.

Run from the repo root against the RUNNING backend + live DB:
    PYTHONPATH=. .venv/bin/python scripts/actions_check.py

What it does:
  * products catalogue rows exist (and Stripe ids/links when a key is set — SKIPs otherwise)
  * makes a short link and fetches it THROUGH the public tunnel (PUBLIC_BASE_URL)
  * sends ONE real SMS to the presenter (user 9, verified number) — a recap-style
    'Darwin demo check' text with a working short link — and asserts the Message row
  * GET /gp-letter/9 returns a valid PDF
  * an .ics short link downloads and parses as a calendar

This is the ONLY place allowed to send a real SMS during verification.
"""
import asyncio
import sys

import httpx

PRESENTER_ID = 9
PRESENTER_PHONE = "+447700900123"  # the only real number we may text


def step(msg: str) -> None:
    print(f"• {msg}")


def skip(msg: str) -> None:
    print(f"○ SKIP: {msg}")


async def main() -> int:
    from sqlalchemy import select

    from app.config import settings
    from app.db import SessionLocal
    from app.models import Message, Product, User
    from app.services.calendar_invite import build_ics
    from app.services.links import shorten
    from app.services.shop import CATALOG
    from app.services.sms import send_action_sms

    base = (settings.public_base_url or "http://localhost:8000").rstrip("/")
    print(f"actions_check → backend via {base}\n")
    c = httpx.AsyncClient(base_url=base, timeout=60, follow_redirects=False)

    # 1) products catalogue -----------------------------------------------------
    step("products rows exist")
    async with SessionLocal() as s:
        products = (await s.execute(select(Product))).scalars().all()
    by_key = {p.key: p for p in products}
    missing = set(CATALOG) - set(by_key)
    assert not missing, f"missing products rows: {missing} (did the backend boot run ensure_products?)"
    for key, spec in CATALOG.items():
        assert by_key[key].price_pence == spec["price_pence"], key
    print(f"  {len(by_key)} catalogue items, prices match")

    # 2) Stripe (optional) ------------------------------------------------------
    if not settings.stripe_secret_key:
        skip("STRIPE_SECRET_KEY is empty — orders mock-confirm; Stripe live checks not run")
    else:
        step("stripe: payment links stored on products")
        missing_links = [k for k, p in by_key.items() if not p.payment_link_url]
        assert not missing_links, f"products missing Stripe payment links: {missing_links}"
        print("  all products carry a Stripe payment link")

    # 3) short link through the tunnel ------------------------------------------
    step("short link resolves through the public tunnel")
    link = await shorten("redirect", target_url="https://example.org/beacon-check",
                         user_id=PRESENTER_ID)
    assert link.startswith(base), f"short link {link} not on PUBLIC_BASE_URL"
    r = await c.get(link.removeprefix(base))
    assert r.status_code == 307, f"expected 307, got {r.status_code}"
    assert r.headers["location"] == "https://example.org/beacon-check"
    print(f"  {link} → 307 ✓")

    # 4) GP letter PDF -----------------------------------------------------------
    step(f"GET /gp-letter/{PRESENTER_ID} is a valid PDF")
    r = await c.get(f"/gp-letter/{PRESENTER_ID}")
    assert r.status_code == 200 and r.headers["content-type"] == "application/pdf", r.status_code
    assert r.content.startswith(b"%PDF") and len(r.content) > 1000
    print(f"  {len(r.content)} bytes of PDF ✓")

    # 5) .ics short link ---------------------------------------------------------
    step("calendar .ics short link downloads and parses")
    ics_text, human_when, summary = build_ics("review_call", "tomorrow 10am", "Presenter")
    ics_link = await shorten("ics", user_id=PRESENTER_ID,
                             payload={"ics": ics_text, "filename": "darwin.ics"})
    r = await c.get(ics_link.removeprefix(base))
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/calendar"), r.status_code
    from icalendar import Calendar
    cal = Calendar.from_ical(r.text)
    ev = [x for x in cal.walk() if x.name == "VEVENT"][0]
    assert ev["DTSTART"].params["TZID"] == "Europe/London"
    print(f"  '{summary}' at {human_when} ✓")

    # 6) THE one real SMS to the presenter ---------------------------------------
    step(f"ONE real SMS to the presenter (user {PRESENTER_ID})")
    async with SessionLocal() as s:
        user = await s.get(User, PRESENTER_ID)
        assert user is not None, f"user {PRESENTER_ID} missing — seed the demo first"
        assert user.phone_e164 == PRESENTER_PHONE, \
            f"user {PRESENTER_ID} phone is {user.phone_e164}, expected the verified presenter number — NOT texting"
        gp_link = await shorten("gp_letter", user_id=PRESENTER_ID)
        res = await send_action_sms(
            s, PRESENTER_ID, "recap",
            body="Darwin demo check: everything is wired up. Your letter for the doctor:",
            link=gp_link)
        row = (await s.execute(
            select(Message).where(Message.user_id == PRESENTER_ID)
            .order_by(Message.id.desc()).limit(1))).scalar_one()
    assert res["status"] == "sent", (
        f"SMS status was '{res['status']}' — presenter should be a real verified send. "
        "If Twilio returned error 21612 (US number → UK), a HUMAN must enable "
        "'United Kingdom' under Twilio Console → Messaging → Settings → Geo permissions "
        "(no API for this). The app still shows the bubble with an IN APP chip meanwhile.")
    assert row.status == "sent" and row.sid, "Message row not logged as sent"
    print(f"  sent, sid={row.sid}, link={gp_link} ✓")

    await c.aclose()
    print("\n✅ actions_check PASSED — actions layer is demo-ready")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(asyncio.run(main()))
    except AssertionError as e:
        print(f"\n❌ actions_check FAILED: {e}")
        sys.exit(1)
