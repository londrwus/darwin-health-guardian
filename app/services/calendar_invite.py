"""Calendar invites (.ics) texted as short links — RFC 5545 with a full
Europe/London VTIMEZONE so iPhone/Google/Outlook all show the right local time.

`build_ics` makes the calendar text; `send_invite` shortens it (GET /l/{token}
serves it as text/calendar) and texts the link to the user.
"""
import re
from datetime import datetime, timedelta, timezone
from uuid import uuid4
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Plan, User
from app.services.links import shorten
from app.services.sms import render_sms, send_action_sms

LONDON = ZoneInfo("Europe/London")

_KIND_SUMMARY = {
    "review_call": "Darwin review call",
    "gp_prep": "Prepare for your GP appointment",
    "weekly_action": "Your weekly health action",
}

_KIND_DESCRIPTION = {
    "review_call": "A short phone call with Darwin to talk about how you are doing.",
    "gp_prep": ("Time to get ready for your doctor visit. Write down your questions "
                "and bring your Darwin letter if you have one."),
    "weekly_action": "A friendly reminder from Darwin to do your weekly health action.",
}

# review calls are quick; everything else gets a comfortable 45 minutes.
_KIND_MINUTES = {"review_call": 15}
_DEFAULT_MINUTES = 45

_WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

# Full Europe/London VTIMEZONE block (GMT <-> BST) so every client shows local time.
_VTIMEZONE_LINES = [
    "BEGIN:VTIMEZONE",
    "TZID:Europe/London",
    "BEGIN:DAYLIGHT",
    "TZOFFSETFROM:+0000",
    "TZOFFSETTO:+0100",
    "TZNAME:BST",
    "DTSTART:19700329T010000",
    "RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU",
    "END:DAYLIGHT",
    "BEGIN:STANDARD",
    "TZOFFSETFROM:+0100",
    "TZOFFSETTO:+0000",
    "TZNAME:GMT",
    "DTSTART:19701025T020000",
    "RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU",
    "END:STANDARD",
    "END:VTIMEZONE",
]


# ---------------------------------------------------------------- when parsing

def _parse_time(text: str) -> tuple[int, int] | None:
    """Find a time like '10am', '10.30 pm', '14:30' in free text."""
    m = re.search(r"\b(\d{1,2})(?:[:.](\d{2}))?\s*(am|pm)?\b", text)
    if not m:
        return None
    hour = int(m.group(1))
    minute = int(m.group(2) or 0)
    ampm = m.group(3)
    if ampm == "pm" and hour < 12:
        hour += 12
    if ampm == "am" and hour == 12:
        hour = 0
    if ampm is None and m.group(2) is None:
        return None  # a bare number ('in 2 days', 'July 3') is probably not a time
    return (hour, minute) if 0 <= hour <= 23 and 0 <= minute <= 59 else None


def parse_when(when_text: str | None) -> datetime:
    """Robust simple parsing: ISO date/datetime, 'tomorrow 10am', 'next friday at
    14:30', weekday names, 'in N days'. Default: 7 days ahead, 10:00 Europe/London.
    Always returns a FUTURE datetime (past results get bumped forward a day at a time).
    """
    now = datetime.now(LONDON)
    default = (now + timedelta(days=7)).replace(hour=10, minute=0, second=0, microsecond=0)
    result: datetime | None = None

    if when_text and when_text.strip():
        raw = when_text.strip()
        text = raw.lower()

        # 1) ISO datetime / date ('2026-07-25T14:30', '2026-07-25 14:30', '2026-07-25')
        for candidate in (raw, raw[:19], raw[:16], raw[:10]):
            try:
                dt = datetime.fromisoformat(candidate)
            except ValueError:
                continue
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=LONDON)
            if len(candidate) <= 10:  # bare date → sensible mid-morning slot
                dt = dt.replace(hour=10)
            result = dt
            break

        if result is None:
            time_part = _parse_time(text)
            hour, minute = time_part if time_part else (10, 0)
            day: datetime | None = None

            if "today" in text or "tonight" in text:
                day = now
                if "tonight" in text and not time_part:
                    hour = 19
            elif "tomorrow" in text or "tmrw" in text:
                day = now + timedelta(days=1)
            else:
                for i, wd in enumerate(_WEEKDAYS):
                    if wd in text or re.search(rf"\b{wd[:3]}\b", text):
                        ahead = (i - now.weekday()) % 7 or 7  # bare weekday → the next one
                        if "next" in text and ahead < 7:
                            ahead += 7
                        day = now + timedelta(days=ahead)
                        break
                if day is None:
                    m = re.search(r"in\s+(\d+)\s+days?", text)
                    if m:
                        day = now + timedelta(days=int(m.group(1)))
                    elif "next week" in text:
                        day = now + timedelta(days=7)
                    elif time_part:  # just a time → today if still ahead, else tomorrow
                        candidate_dt = now.replace(hour=hour, minute=minute,
                                                   second=0, microsecond=0)
                        day = candidate_dt if candidate_dt > now else now + timedelta(days=1)
            if day is not None:
                result = day.replace(hour=hour, minute=minute, second=0, microsecond=0)

    if result is None:
        result = default
    while result <= now:  # invites in the past are useless — roll to the next day
        result += timedelta(days=1)
    return result


# ------------------------------------------------------------------ ics build

def _ics_escape(s: str) -> str:
    return (s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
            .replace("\r\n", "\\n").replace("\n", "\\n"))


def _fold(line: str) -> str:
    """RFC 5545 3.1 line folding: content lines longer than 75 octets are split
    with CRLF + one space, never in the middle of a UTF-8 character."""
    encoded = line.encode("utf-8")
    if len(encoded) <= 75:
        return line
    parts: list[str] = []
    limit = 75
    while encoded:
        cut = min(limit, len(encoded))
        while cut < len(encoded) and (encoded[cut] & 0xC0) == 0x80:
            cut -= 1  # step back off a UTF-8 continuation byte
        parts.append(encoded[:cut].decode("utf-8"))
        encoded = encoded[cut:]
        limit = 74  # continuation lines lose one octet to the leading space
    return "\r\n ".join(parts)


def _human_when(start: datetime) -> str:
    """'Saturday 25 July, 10am' / 'Friday 24 July, 2:30pm' — reading age ~11."""
    time_txt = start.strftime("%I:%M%p").lstrip("0").replace(":00", "").lower()
    return start.strftime("%A %-d %B") + ", " + time_txt


def build_ics(kind: str, when_text: str | None, user_name: str,
              plan: dict | None = None) -> tuple[str, str, str]:
    """Build the .ics text. Returns (ics_text, human_when, event_summary)."""
    start = parse_when(when_text)
    minutes = _KIND_MINUTES.get(kind, _DEFAULT_MINUTES)
    end = start + timedelta(minutes=minutes)

    summary = _KIND_SUMMARY.get(kind, "Darwin health check-in")
    description = _KIND_DESCRIPTION.get(
        kind, "A health check-in set up by Darwin, your AI health guardian.")
    if kind == "weekly_action" and plan:
        actions = plan.get("weekly_actions") or []
        if actions and str(actions[0]).strip():
            summary = str(actions[0]).strip()
            description = f"A friendly reminder from Darwin to do this: {summary}."
    description += f" For {user_name}."

    dtstamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Darwin//Health Guardian//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        *_VTIMEZONE_LINES,
        "BEGIN:VEVENT",
        f"UID:{uuid4()}@beacon",
        f"DTSTAMP:{dtstamp}",
        f"DTSTART;TZID=Europe/London:{start.strftime('%Y%m%dT%H%M%S')}",
        f"DTEND;TZID=Europe/London:{end.strftime('%Y%m%dT%H%M%S')}",
        f"SUMMARY:{_ics_escape(summary)}",
        f"DESCRIPTION:{_ics_escape(description)}",
        "END:VEVENT",
        "END:VCALENDAR",
    ]
    ics_text = "\r\n".join(_fold(line) for line in lines) + "\r\n"
    return ics_text, _human_when(start), summary


# ---------------------------------------------------------------- send invite

async def send_invite(session: AsyncSession, user: User, kind: str,
                      when_text: str | None = None, call_sid: str | None = None) -> dict:
    """Build the invite, shorten it, text it to the user."""
    plan_dict: dict | None = None
    if kind == "weekly_action":
        row = (await session.execute(
            select(Plan).where(Plan.user_id == user.id))).scalar_one_or_none()
        plan_dict = row.plan if row else None

    ics_text, human_when, summary = build_ics(kind, when_text, user.name, plan=plan_dict)
    link = await shorten("ics", user_id=user.id,
                         payload={"ics": ics_text, "filename": "darwin.ics"})
    sms = await send_action_sms(session, user.id, "calendar_invite",
                                body=render_sms("calendar_invite", summary=summary,
                                                when=human_when),
                                link=link, call_sid=call_sid)
    return {"link": link, "when": human_when, "summary": summary, "sms_status": sms["status"]}
