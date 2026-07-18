"""Voice-agent tests — exercised WITHOUT placing a real phone call.

Covers the call model and its safety machinery through the offline seams the bridge
is built on: pure prompt/DSP/session-config functions, the Realtime tool dispatcher
against the DB, the TwiML webhook + inbound caller identification, and the post-call
pipeline (with the LLM mocked) including the deterministic red-flag safety net.
"""
import base64

import pytest

from app.agent.prompts import concierge_prompt, interviewer_prompt, verifier_prompt
from app.agent.safety import has_red_flag, scan_transcript
from app.agent.tools import TOOL_SCHEMAS
from app.agent.realtime_session import Transcript, greeting_request, session_update


# ---------------- red-flag safety net (pure, deterministic) ----------------

@pytest.mark.parametrize("phrase,category", [
    ("I've got really bad chest pain", "cardiac"),
    ("the pain is spreading to my arm", "cardiac"),
    ("one side of my face is drooping", "stroke"),
    ("I'm slurring my words and can't speak properly", "stroke"),
    ("I can't breathe", "breathing"),
    ("I want to kill myself", "mental_health"),
    ("my throat is closing", "anaphylaxis"),
])
def test_red_flag_positives(phrase, category):
    hits = scan_transcript(f"User: {phrase}")
    assert hits and any(h["category"] == category for h in hits)


@pytest.mark.parametrize("phrase", [
    "no chest pain at all, just a bit tired",
    "I don't have any chest pain",
    "I had a mild cold last week but I'm fine now",
    "my sleep has been a bit off",
])
def test_red_flag_negatives(phrase):
    assert not has_red_flag(f"User: {phrase}")


def test_agent_reading_script_does_not_self_trigger():
    # the assistant reciting the 999 script must NOT be treated as the caller's symptom
    t = "Assistant: if you ever get chest pain or trouble breathing, call 999 immediately."
    assert not has_red_flag(t)


def test_unlabelled_line_still_scanned():
    assert has_red_flag("I think I'm having chest pain right now")


# ---------------- prompt builders (pure) ----------------

def _all_prompts():
    mem = {"goals": ["sleep better"], "preferred_call_time": "evenings",
           "history": ["talked about a cold"], "known_context": ["illness: illness_confirmed"]}
    return [
        interviewer_prompt("David", cards=[], snapshot={"resting_hr": {"now": 60}}, memory=mem),
        verifier_prompt("David", context_pack={"opening_line": "hi"}, memory=mem),
        concierge_prompt("David", cards=[], snapshot={}, memory=mem),
    ]


def test_every_prompt_embeds_safety_and_identity():
    for p in _all_prompts():
        assert "999" in p and "111" in p, "R9 red-flag script must be present"
        assert "escalate" in p
        assert "AI" in p, "must identify as an AI assistant"
        assert "recorded" in p, "must disclose recording"


def test_prompts_are_personalised_from_memory():
    for p in _all_prompts():
        assert "sleep better" in p          # plan goal
        assert "evenings" in p              # preferred call time
        assert "David" in p                 # name


def test_data_brief_all_clear_message():
    # no fired cards → reassuring "nothing flagged" framing, not an empty blob
    p = concierge_prompt("Sam", cards=[{"area": "cardio", "locked": False, "risk_level": "green"}],
                         snapshot={}, memory=None)
    assert "steady" in p.lower() or "none of their" in p.lower()


# ---------------- Realtime session config (pure) ----------------

def test_session_update_ga_shape():
    su = session_update("hello instructions", TOOL_SCHEMAS)["session"]
    assert su["type"] == "realtime"
    assert su["audio"]["input"]["format"]["type"] == "audio/pcmu"
    assert su["audio"]["output"]["format"]["type"] == "audio/pcmu"
    vad = su["audio"]["input"]["turn_detection"]
    assert vad["type"] == "server_vad"
    assert vad["interrupt_response"] is True and vad["create_response"] is True
    assert su["instructions"] == "hello instructions"
    assert su["tools"] == TOOL_SCHEMAS


def test_greeting_request_shape():
    g = greeting_request("open warmly")
    assert g["type"] == "response.create"
    assert "open warmly" in g["response"]["instructions"]


def test_tool_schemas_wellformed():
    names = {t["name"] for t in TOOL_SCHEMAS}
    for required in ("get_health_snapshot", "escalate", "place_order", "end_call",
                     "log_symptom_or_context", "schedule_call"):
        assert required in names
    for t in TOOL_SCHEMAS:
        assert t["type"] == "function" and "parameters" in t


def test_transcript_accumulates_turns_in_order():
    t = Transcript()
    t.user("hi")
    t.assistant("hello there")
    t.user("  ")  # blank ignored
    rendered = t.render()
    assert "User: hi" in rendered and "Assistant: hello there" in rendered
    assert len(t.turns) == 2


# ---------------- barge-in fade DSP (pure) ----------------

def test_fade_frames_decays_to_silence():
    from app.agent.twilio_bridge import _fade_frames
    import audioop
    import struct

    # 200ms of constant-amplitude µ-law tone
    pcm = struct.pack("<%dh" % 1600, *([8000] * 1600))
    mulaw = audioop.lin2ulaw(pcm, 2)
    frames = _fade_frames(mulaw)
    assert frames, "should produce fade frames"
    # decode first vs last frame → amplitude must decrease (ease-out to zero)
    first = audioop.ulaw2lin(base64.b64decode(frames[0]), 2)
    last = audioop.ulaw2lin(base64.b64decode(frames[-1]), 2)
    amp = lambda b: max(abs(x) for x in struct.unpack("<%dh" % (len(b) // 2), b)) if b else 0
    assert amp(last) < amp(first)


def test_fade_frames_empty_input():
    from app.agent.twilio_bridge import _fade_frames
    assert _fade_frames(b"") == []


# ---------------- TwiML webhook + inbound identification (integration) ----------------

@pytest.mark.integration
async def test_twiml_contains_stream_and_call_id(client):
    r = await client.post("/twilio/voice", data={"kind": "verify", "user_id": "5", "call_id": "42"})
    assert r.status_code == 200
    body = r.text
    assert "<Connect>" in body and "<Stream" in body
    assert 'name="call_id" value="42"' in body
    assert 'name="user_id" value="5"' in body


@pytest.mark.integration
async def test_inbound_caller_identified_by_phone(client, seeded_personas):
    from sqlalchemy import select

    from app.db import SessionLocal
    from app.models import User

    david_id = seeded_personas["david"]
    async with SessionLocal() as s:
        phone = (await s.execute(select(User.phone_e164).where(User.id == david_id))).scalar_one()
    # inbound: no user_id param, only Twilio 'From' → should resolve to david's id
    r = await client.post("/twilio/voice", data={"From": phone})
    assert f'name="user_id" value="{david_id}"' in r.text


@pytest.mark.integration
async def test_inbound_unknown_number_is_anonymous(client):
    r = await client.post("/twilio/voice", data={"From": "+15550000000"})
    assert 'name="user_id" value=""' in r.text


# ---------------- Realtime tool dispatch (integration, no telephony) ----------------

@pytest.mark.integration
async def test_dispatch_health_snapshot_flags_cardio(seeded_personas):
    from app.agent.tools import dispatch
    from app.db import SessionLocal

    uid = seeded_personas["david"]
    async with SessionLocal() as s:
        res = await dispatch("get_health_snapshot", {}, uid, s)
    areas = {f["area"] for f in res.get("flagged", [])}
    assert "cardio" in areas


@pytest.mark.integration
async def test_dispatch_place_order_persists(client, seeded_personas):
    from app.agent.tools import dispatch
    from app.db import SessionLocal

    uid = seeded_personas["david"]
    async with SessionLocal() as s:
        res = await dispatch("place_order", {"item": "blood pressure test kit"}, uid, s)
    assert res["ordered"] and res["confirmation_number"].startswith("BX-")
    r = await client.get(f"/orders/{uid}")
    items = [o["item"] for o in r.json()["orders"]]
    assert "blood pressure test kit" in items


@pytest.mark.integration
async def test_dispatch_escalate_and_unknown_tool(seeded_personas):
    from app.agent.tools import dispatch
    from app.db import SessionLocal

    uid = seeded_personas["david"]
    async with SessionLocal() as s:
        esc = await dispatch("escalate", {"reason": "patient worried"}, uid, s)
        bad = await dispatch("no_such_tool", {}, uid, s)
    assert esc["escalated"] is True
    assert "error" in bad


# ---------------- outbound call endpoint: friendly failures ----------------

@pytest.mark.integration
async def test_call_now_fake_number_is_friendly_400(client, seeded_personas):
    """Personas carry pretend +1555 numbers — POST /calls/now must explain that
    in plain English (4xx), never a raw Twilio 502."""
    uid = seeded_personas["david"]
    r = await client.post("/calls/now", json={"user_id": uid})
    assert r.status_code == 400
    assert "Add your real mobile" in r.json()["detail"]


@pytest.mark.integration
async def test_call_now_unknown_user_is_404(client, seeded_personas):
    r = await client.post("/calls/now", json={"user_id": 999999})
    assert r.status_code == 404


# ---------------- post-call pipeline + safety net (integration, LLM mocked) ----------------

@pytest.mark.integration
async def test_simulate_call_extracts_labels(client, seeded_personas, mock_llm):
    uid = seeded_personas["sarah"]
    r = await client.post("/calls/verify/simulate",
                          json={"user_id": uid, "transcript": "User: I had a cold this week."})
    assert r.status_code == 200
    body = r.json()
    assert body["summary"]
    assert any(lbl.get("area") == "illness" for lbl in body["labels"])


@pytest.mark.integration
async def test_safety_net_forces_escalation(seeded_personas, mock_llm):
    from sqlalchemy import select

    from app.agent.summarize import finalize_call
    from app.db import SessionLocal
    from app.models import DriftEvent

    mock_llm["escalate"] = False  # model missed it...
    uid = seeded_personas["david"]
    transcript = "Darwin: how are you?\nUser: honestly I've got crushing chest pain right now."
    res = await finalize_call(uid, "verify", transcript, redis=None)
    assert res["escalate"] is True, "safety net must escalate even when the model didn't"
    async with SessionLocal() as s:
        evts = (await s.execute(
            select(DriftEvent).where(DriftEvent.user_id == uid, DriftEvent.area == "escalation")
        )).scalars().all()
    assert any((e.detail or {}).get("source") == "safety_net" for e in evts)
