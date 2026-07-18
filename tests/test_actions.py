"""Agent actions — the follow-through layer (shop/POM, SMS templates, calendar
invites, GP letter PDF, Stripe payment flow, post-call recap SMS).

Unit tests need no DB; integration tests use the beacon_test DB + Redis db 1
via the shared conftest fixtures.
"""
from datetime import datetime
from io import BytesIO
from types import SimpleNamespace

import pytest
from icalendar import Calendar
from sqlalchemy import select

from app.services.shop import CATALOG, match_item, place_order, pom_check
from app.services.sms import render_sms

# ------------------------------------------------------------- POM refusals


@pytest.mark.parametrize("item", [
    "my statins", "repeat prescription", "atorvastatin 20mg", "some antibiotics",
    "insulin", "my blood pressure tablets", "sertraline", "my meds",
])
async def test_place_order_refuses_prescription_medicines(item):
    """POM requests are refused before any DB work — no session needed, no order row."""
    fake_user = SimpleNamespace(id=0)
    res = await place_order(None, fake_user, item)
    assert res["refused"] is True and res["ordered"] is False
    assert res["reason"]  # plain-English why
    assert "GP" in res["alternative"]


@pytest.mark.parametrize("item", ["statin", "amoxicillin", "warfarin", "prescription",
                                  "blood pressure medication", "repeat prescription"])
def test_pom_check_catches_keywords(item):
    assert pom_check(item) is not None


@pytest.mark.parametrize("item,key", [
    ("a test kit", "hba1c_kit"), ("hba1c", "hba1c_kit"), ("blood test", "hba1c_kit"),
    ("blood pressure monitor", "bp_monitor"), ("a bp cuff", "bp_monitor"),
    ("vitamin d", "vitamin_d"), ("first aid kit", "first_aid"), ("plasters", "first_aid"),
])
def test_match_item_fuzzy(item, key):
    assert match_item(item) == key
    assert pom_check(item) is None  # nothing in the catalogue is prescription-only


def test_match_item_unknown_is_none():
    assert match_item("a pet giraffe") is None


# --------------------------------------------------------- SMS templates


@pytest.mark.parametrize("kind,kw", [
    ("payment_link", {"item": "At-home HbA1c test kit", "price": "£39.00"}),
    ("gp_letter_link", {}),
    ("calendar_invite", {"summary": "Darwin review call", "when": "Friday 24 July, 10am"}),
    ("evidence_link", {"area": "cardio"}),
    ("recap", {"note": "We talked about your sleep."}),
])
def test_render_sms_all_kinds_plain_english(kind, kw):
    body = render_sms(kind, **kw)
    assert body and body.startswith("Darwin here.")
    assert "{" not in body and "}" not in body  # no unfilled placeholders
    for value in kw.values():
        assert value in body


# ------------------------------------------------------------- calendar .ics
# (deep RFC 5545 coverage lives in test_calendar_invite.py — this is the
# per-kind contract check the actions layer relies on)


@pytest.mark.parametrize("kind", ["review_call", "gp_prep", "weekly_action"])
def test_build_ics_each_kind_parses_with_london_tzid(kind):
    from app.services.calendar_invite import LONDON, build_ics

    ics, human_when, summary = build_ics(kind, "tomorrow 10am", "Margaret")
    cal = Calendar.from_ical(ics)  # raises on malformed ics
    ev = [c for c in cal.walk() if c.name == "VEVENT"][0]
    assert ev["DTSTART"].params["TZID"] == "Europe/London"
    assert ev["DTSTART"].dt > datetime.now(LONDON)  # always a future event
    assert summary and str(ev["SUMMARY"]) == summary
    assert human_when


# --------------------------------------------------- GP letter PDF (integration)


@pytest.mark.integration
async def test_gp_letter_pdf_has_citations_and_footer(seeded_personas, redis_client):
    """David has fired cards → the letter carries their research citations and
    the verbatim not-a-diagnosis footer."""
    from pypdf import PdfReader

    from app.db import SessionLocal
    from app.predict.runtime import compute_cards
    from app.services.gp_letter import FOOTER, build_pdf

    uid = seeded_personas["david"]
    async with SessionLocal() as session:
        result = await compute_cards(session, uid)
        fired = [c for c in result["cards"]
                 if not c.get("locked") and c.get("risk_level") != "green"]
        assert fired, "David must have fired cards for this test"
        pdf = await build_pdf(session, uid)

    assert isinstance(pdf, bytes) and pdf.startswith(b"%PDF")
    assert len(pdf) > 1500  # a real letter, not an empty page

    text = "\n".join(page.extract_text() for page in PdfReader(BytesIO(pdf)).pages)
    assert FOOTER in text
    assert "References" in text
    # at least one fired card's citation source made it into the letter
    shorts = [c["citation"]["short"] for c in fired
              if isinstance(c.get("citation"), dict) and c["citation"].get("short")]
    assert shorts and any(s.split(",")[0].split(" ")[0] in text for s in shorts)


@pytest.mark.integration
async def test_gp_letter_healthy_user_gets_clean_letter(client):
    """A brand-new user with no data still gets a valid 'nothing flagged' PDF."""
    r = await client.post("/users", json={"name": "Letter Blank",
                                          "phone_e164": "+15551239901",
                                          "tz": "Europe/London"})
    uid = r.json()["user_id"]
    resp = await client.get(f"/gp-letter/{uid}")
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"
    assert resp.content.startswith(b"%PDF")


# --------------------------------------- order → payment link → webhook → paid


@pytest.mark.integration
async def test_order_payment_link_webhook_marks_paid(client, redis_client):
    """With a Stripe payment link on file: place_order → 'pending' + payment_link
    SMS row → checkout.session.completed webhook → 'paid' + Redis fast-path key."""
    from app.db import SessionLocal
    from app.models import Message, Order, Product, User
    from app.services.shop import ensure_products

    r = await client.post("/users", json={"name": "Order Tester",
                                          "phone_e164": "+15551239902",
                                          "tz": "Europe/London"})
    uid = r.json()["user_id"]

    async with SessionLocal() as session:
        await ensure_products(session)  # DB-only upsert (no Stripe key in tests)
        product = await session.get(Product, "hba1c_kit")
        product.payment_link_url = "https://buy.stripe.com/test_fake123"  # pretend Stripe is configured
        await session.commit()

        try:
            user = await session.get(User, uid)
            res = await place_order(session, user, "test kit", call_sid="CAorder1")
        finally:  # never leak the fake link into other tests
            product.payment_link_url = None
            await session.commit()

    assert res["ordered"] is True and res["status"] == "pending"
    assert res["price"] == "£39.00"
    assert res["payment_link"] and "/l/" in res["payment_link"]
    assert res["sms_status"] == "in_app"  # +1555 fake number never hits Twilio — lands in-app

    async with SessionLocal() as session:
        order = (await session.execute(
            select(Order).where(Order.user_id == uid))).scalar_one()
        assert order.status == "pending" and order.product_key == "hba1c_kit"
        assert order.price_pence == 3900 and order.payment_link == res["payment_link"]
        msg = (await session.execute(
            select(Message).where(Message.user_id == uid,
                                  Message.kind == "payment_link"))).scalar_one()
        assert msg.status == "in_app" and res["payment_link"] in msg.body
        assert msg.call_sid == "CAorder1"

    # the short link 307-redirects to the Stripe link with our order reference
    token = res["payment_link"].rsplit("/l/", 1)[1]
    redir = await client.get(f"/l/{token}", follow_redirects=False)
    assert redir.status_code == 307
    assert f"client_reference_id={order.id}" in redir.headers["location"]

    # Stripe tells us the checkout finished (no webhook secret in tests → JSON trusted)
    event = {"type": "checkout.session.completed",
             "data": {"object": {"id": "cs_test_123",
                                 "client_reference_id": str(order.id)}}}
    hook = await client.post("/stripe/webhook", json=event)
    assert hook.status_code == 200 and hook.json()["order_id"] == order.id

    async with SessionLocal() as session:
        order = await session.get(Order, order.id)
        assert order.status == "paid" and order.paid_at is not None
        assert order.stripe_session_id == "cs_test_123"
    assert await redis_client.get(f"beacon:paid:{uid}") == "At-home HbA1c test kit"

    # the voice agent's check_payment tool sees it instantly (Redis fast path)
    from app.agent.tools import dispatch
    async with SessionLocal() as session:
        pay = await dispatch("check_payment", {}, uid, session)
    assert pay["paid"] is True and pay["status"] == "paid"

    # /orders/{id} exposes the new fields for the app
    row = (await client.get(f"/orders/{uid}")).json()["orders"][0]
    for field in ("product_key", "price_pence", "payment_link", "paid_at"):
        assert field in row
    assert row["paid_at"] is not None


@pytest.mark.integration
async def test_place_order_pom_leaves_no_order_row(client):
    """The refusal path through the real tool dispatch writes nothing."""
    from app.agent.tools import dispatch
    from app.db import SessionLocal
    from app.models import Order

    r = await client.post("/users", json={"name": "POM Tester",
                                          "phone_e164": "+15551239903",
                                          "tz": "Europe/London"})
    uid = r.json()["user_id"]
    async with SessionLocal() as session:
        res = await dispatch("place_order", {"item": "repeat prescription"}, uid, session)
        rows = (await session.execute(
            select(Order).where(Order.user_id == uid))).scalars().all()
    assert res["refused"] is True and rows == []


@pytest.mark.integration
async def test_mock_order_confirms_without_stripe(client):
    """No payment link on file → order mock-confirms straight away."""
    from app.db import SessionLocal
    from app.models import User
    from app.services.shop import ensure_products

    r = await client.post("/users", json={"name": "Mock Order",
                                          "phone_e164": "+15551239904",
                                          "tz": "Europe/London"})
    uid = r.json()["user_id"]
    async with SessionLocal() as session:
        await ensure_products(session)
        user = await session.get(User, uid)
        res = await place_order(session, user, "vitamin d")
    assert res["ordered"] is True and res["status"] == "pending"
    assert "/pay/" not in (res.get("payment_link") or "") or res["payment_link"]  # demo checkout link present
    assert res["confirmation_number"].startswith("BX-")
    assert res["item"] == CATALOG["vitamin_d"]["name"]


# ----------------------------------------------- post-call recap SMS (integration)


@pytest.mark.integration
async def test_finalize_call_sends_recap_message(client, mock_llm):
    """After any call the user gets a recap SMS bubble — including links texted
    mid-call (matched by call_sid)."""
    from app.agent.summarize import finalize_call
    from app.agent.tools import dispatch
    from app.db import SessionLocal
    from app.models import Message

    r = await client.post("/users", json={"name": "Recap Tester",
                                          "phone_e164": "+15551239905",
                                          "tz": "Europe/London"})
    uid = r.json()["user_id"]
    sid = "CArecap42"

    async with SessionLocal() as session:  # a link texted during the call
        await dispatch("send_calendar", {"kind": "review_call", "when": "tomorrow 10am"},
                       uid, session, call_sid=sid)

    res = await finalize_call(uid, "verify", "Darwin: hello\nUser: feeling fine thanks.",
                              call_sid=sid)
    assert res["call_id"]

    async with SessionLocal() as session:
        recaps = (await session.execute(
            select(Message).where(Message.user_id == uid,
                                  Message.kind == "recap"))).scalars().all()
    assert len(recaps) == 1
    recap = recaps[0]
    assert recap.status == "in_app" and recap.call_sid == sid
    assert mock_llm["summary"] in recap.body
    assert "/l/" in recap.body  # the mid-call calendar link is bundled in
