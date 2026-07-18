"""Calendar invite service — RFC 5545 correctness (validated with the icalendar
lib), when-text parsing, and the short-link → text/calendar download path."""
from datetime import datetime, timedelta

import pytest
from icalendar import Calendar

from app.services.calendar_invite import LONDON, build_ics, parse_when

# ---------------------------------------------------------------- parse_when


def test_parse_when_default_is_seven_days_ahead_ten_am():
    dt = parse_when(None)
    now = datetime.now(LONDON)
    assert dt.tzinfo is not None
    assert (dt.hour, dt.minute) == (10, 0)
    assert timedelta(days=6) < dt - now < timedelta(days=8)


def test_parse_when_tomorrow_with_time():
    dt = parse_when("tomorrow 10am")
    expected_day = (datetime.now(LONDON) + timedelta(days=1)).date()
    assert dt.date() == expected_day
    assert (dt.hour, dt.minute) == (10, 0)


def test_parse_when_24h_clock():
    dt = parse_when("tomorrow at 14:30")
    assert (dt.hour, dt.minute) == (14, 30)


def test_parse_when_next_weekday():
    dt = parse_when("next friday at 2pm")
    assert dt.weekday() == 4
    assert dt.hour == 14
    assert dt > datetime.now(LONDON)


def test_parse_when_bare_weekday_is_upcoming():
    dt = parse_when("monday")
    assert dt.weekday() == 0
    assert (dt.hour, dt.minute) == (10, 0)
    assert datetime.now(LONDON) < dt <= datetime.now(LONDON) + timedelta(days=7, minutes=1)


def test_parse_when_iso_datetime_and_date():
    future = datetime.now(LONDON) + timedelta(days=30)
    dt = parse_when(future.strftime("%Y-%m-%dT14:30"))
    assert dt.date() == future.date() and (dt.hour, dt.minute) == (14, 30)
    dt2 = parse_when(future.strftime("%Y-%m-%d"))  # bare date → 10:00
    assert dt2.date() == future.date() and dt2.hour == 10


def test_parse_when_gibberish_falls_back_and_is_future():
    dt = parse_when("whenever suits, honestly")
    assert dt > datetime.now(LONDON)


def test_parse_when_never_returns_past():
    yesterday = (datetime.now(LONDON) - timedelta(days=1)).strftime("%Y-%m-%d")
    assert parse_when(yesterday) > datetime.now(LONDON)


# ------------------------------------------------------------------ build_ics


def _event(ics_text: str):
    cal = Calendar.from_ical(ics_text)  # raises if the ics is malformed
    events = [c for c in cal.walk() if c.name == "VEVENT"]
    assert len(events) == 1
    return cal, events[0]


def test_build_ics_is_valid_rfc5545_with_london_tzid():
    ics, human_when, summary = build_ics("review_call", "tomorrow 10am", "Margaret")
    cal, ev = _event(ics)

    assert cal["PRODID"] and str(cal["VERSION"]) == "2.0"
    tzs = [c for c in cal.walk() if c.name == "VTIMEZONE"]
    assert len(tzs) == 1 and str(tzs[0]["TZID"]) == "Europe/London"

    assert str(ev["UID"]).endswith("@beacon")
    assert ev["DTSTART"].params["TZID"] == "Europe/London"
    start = ev["DTSTART"].dt
    assert start.tzinfo is not None
    assert start > datetime.now(LONDON)  # event is in the future
    assert summary == "Darwin review call" and str(ev["SUMMARY"]) == summary
    assert human_when  # plain-English when for the SMS


def test_build_ics_durations_per_kind():
    for kind, minutes in (("review_call", 15), ("gp_prep", 45), ("weekly_action", 45)):
        ics, _, _ = build_ics(kind, None, "Margaret")
        _, ev = _event(ics)
        assert ev["DTEND"].dt - ev["DTSTART"].dt == timedelta(minutes=minutes), kind


def test_build_ics_summaries_per_kind():
    assert build_ics("gp_prep", None, "M")[2] == "Prepare for your GP appointment"
    assert build_ics("weekly_action", None, "M")[2] == "Your weekly health action"


def test_build_ics_weekly_action_uses_plan_first_action():
    plan = {"weekly_actions": ["Walk 20 minutes on 5 days", "Keep a steady bedtime"]}
    ics, _, summary = build_ics("weekly_action", None, "Margaret", plan=plan)
    assert summary == "Walk 20 minutes on 5 days"
    _, ev = _event(ics)
    assert str(ev["SUMMARY"]) == "Walk 20 minutes on 5 days"
    assert "Margaret" in str(ev["DESCRIPTION"])


def test_build_ics_crlf_endings_and_75_octet_folding():
    plan = {"weekly_actions": ["Take a gentle twenty-minute walk before breakfast on at "
                               "least five mornings this week, and note how you feel"]}
    ics, _, _ = build_ics("weekly_action", None, "Margaret Featherstonehaugh-Smythe",
                          plan=plan)
    assert "\r\n" in ics and "\n" not in ics.replace("\r\n", "")
    for raw_line in ics.split("\r\n"):
        assert len(raw_line.encode("utf-8")) <= 75, raw_line
    # folding must round-trip: the long summary survives parsing intact
    _, ev = _event(ics)
    assert str(ev["SUMMARY"]).startswith("Take a gentle twenty-minute walk")


def test_build_ics_escapes_special_characters():
    plan = {"weekly_actions": ["Stretch; breathe, relax\nrepeat"]}
    ics, _, _ = build_ics("weekly_action", None, "M", plan=plan)
    _, ev = _event(ics)
    assert "Stretch; breathe, relax" in str(ev["SUMMARY"])


# ------------------------------------------- send_invite + /l/{token} download


@pytest.mark.integration
async def test_send_invite_texts_a_working_calendar_link(client):
    r = await client.post("/users", json={"name": "Cal Tester",
                                          "phone_e164": "+15551230001",
                                          "tz": "Europe/London"})
    assert r.status_code == 201
    user_id = r.json()["user_id"]

    from app.db import SessionLocal
    from app.models import User
    from app.services.calendar_invite import send_invite

    async with SessionLocal() as session:
        user = await session.get(User, user_id)
        out = await send_invite(session, user, "review_call", "tomorrow 10am",
                                call_sid="CAtest123")

    assert out["summary"] == "Darwin review call"
    assert out["sms_status"] == "in_app"  # +1555 fake number never hits Twilio — lands in-app
    assert "/l/" in out["link"]

    token = out["link"].rsplit("/l/", 1)[1]
    resp = await client.get(f"/l/{token}")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/calendar")
    assert "filename" in resp.headers.get("content-disposition", "")

    cal = Calendar.from_ical(resp.text)
    ev = [c for c in cal.walk() if c.name == "VEVENT"][0]
    assert str(ev["SUMMARY"]) == "Darwin review call"
    assert ev["DTSTART"].params["TZID"] == "Europe/London"
    assert ev["DTSTART"].dt > datetime.now(LONDON)

    # the SMS bubble was logged with the link
    msgs = (await client.get(f"/messages/{user_id}")).json()["messages"]
    assert msgs and msgs[0]["kind"] == "calendar_invite"
    assert msgs[0]["status"] == "in_app" and out["link"] in msgs[0]["body"]
