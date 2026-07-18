"""Twilio Media Streams ⇄ OpenAI Realtime bridge (docs/06 §10, GA payloads).

Flow: POST /twilio/voice returns TwiML <Connect><Stream>; WS /twilio/media proxies
G.711 µ-law both ways, forwards tool calls to agent/tools.py, handles barge-in, and
captures the transcript for the post-call pipeline (G6.5).
"""
import asyncio
import base64
import json

from fastapi import APIRouter, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import PlainTextResponse

from app.config import settings
from app.logging_setup import log

try:
    import audioop  # deprecated in 3.13 but present in 3.12
except Exception:  # pragma: no cover
    audioop = None

router = APIRouter(tags=["voice"])
_FADE_MS = 220           # length of the trail-off when the caller interrupts
_FRAME = 160             # bytes per 20ms µ-law frame at 8kHz


def _fade_frames(mulaw_tail: bytes) -> list[str]:
    """Build a smooth volume ramp-to-silence from recent audio → base64 µ-law frames.
    Played right after a barge-in flush so the agent trails off instead of cutting dead."""
    if not mulaw_tail or audioop is None:
        return []
    import struct
    lin = audioop.ulaw2lin(mulaw_tail, 2)           # µ-law → 16-bit PCM
    samples = list(struct.unpack("<%dh" % (len(lin) // 2), lin))
    n = len(samples) or 1
    faded = bytearray()
    for i, s in enumerate(samples):
        gain = (1.0 - i / n) ** 1.6                  # ease-out to zero
        faded += struct.pack("<h", int(s * gain))
    out = audioop.lin2ulaw(bytes(faded), 2)
    return [base64.b64encode(out[i:i + _FRAME]).decode() for i in range(0, len(out), _FRAME)]


def _wss_host() -> str:
    base = settings.public_base_url or ""
    return base.replace("https://", "").replace("http://", "").rstrip("/")


async def _user_id_from_phone(from_number: str) -> int:
    """Resolve an inbound caller's phone (Twilio 'From') to a Darwin user id, 0 if unknown."""
    if not from_number:
        return 0
    from sqlalchemy import select

    from app.db import SessionLocal
    from app.models import User

    async with SessionLocal() as session:
        uid = (await session.execute(
            select(User.id).where(User.phone_e164 == from_number))).scalar_one_or_none()
    return int(uid or 0)


@router.api_route("/twilio/voice", methods=["GET", "POST"])
async def twilio_voice(request: Request):
    """Return TwiML that opens a media stream. kind/user_id/call_id come in as query
    params (from calls.create url) and are forwarded to the stream as <Parameter>.

    For INBOUND calls there is no user_id param, so we identify the caller by their
    phone number ('From') — otherwise the concierge would have no data to work with."""
    params = dict(request.query_params)
    form = {}
    if request.method == "POST":
        try:
            form = await request.form()
            params = {**params, **{k: v for k, v in form.items()}}
        except Exception:
            pass
    kind = params.get("kind", "concierge")
    user_id = params.get("user_id", "")
    call_id = params.get("call_id", "")
    if not user_id:  # inbound: no user_id on the URL → look the caller up by number
        resolved = await _user_id_from_phone(params.get("From", ""))
        if resolved:
            user_id = str(resolved)
            kind = params.get("kind", "concierge")
    host = _wss_host()
    twiml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        "<Response>\n  <Connect>\n"
        f'    <Stream url="wss://{host}/twilio/media">\n'
        f'      <Parameter name="kind" value="{kind}" />\n'
        f'      <Parameter name="user_id" value="{user_id}" />\n'
        f'      <Parameter name="call_id" value="{call_id}" />\n'
        "    </Stream>\n  </Connect>\n</Response>"
    )
    return PlainTextResponse(twiml, media_type="text/xml")


async def _build_memory(session, user_id: int) -> dict:
    """Everything Darwin should 'remember' about a person going into a call:
    plan goals + preferred call time, a short summary of recent calls, and the
    context labels they've already given us. Makes the agent feel like a guardian
    that knows them, not a cold-start bot."""
    from sqlalchemy import select

    from app.models import Call, Label, Plan

    memory: dict = {}
    plan_row = (await session.execute(select(Plan).where(Plan.user_id == user_id))).scalar_one_or_none()
    if plan_row and plan_row.plan:
        memory["goals"] = plan_row.plan.get("goals", [])
        prefs = plan_row.plan.get("call_prefs", {})
        if prefs.get("preferred_time"):
            memory["preferred_call_time"] = prefs["preferred_time"]
    recent_calls = (await session.execute(
        select(Call.summary).where(Call.user_id == user_id, Call.summary.isnot(None))
        .order_by(Call.id.desc()).limit(3))).scalars().all()
    if recent_calls:
        memory["history"] = [s for s in recent_calls if s]
    labels = (await session.execute(
        select(Label.area, Label.outcome).where(Label.user_id == user_id)
        .order_by(Label.id.desc()).limit(5))).all()
    if labels:
        memory["known_context"] = [f"{a}: {o}" for a, o in labels]
    return memory


async def _load_call_context(user_id: int, kind: str, redis, call_id: int | None = None):
    """Build the system prompt for this call from the user's cards + context pack + memory."""
    from app.agent.prompts import PROMPTS
    from app.db import SessionLocal
    from app.models import Call
    from app.predict.model_runtime import apply_model
    from app.predict.rules import evaluate
    from app.predict.runtime import load_ctx
    from app.api.predictions import _snapshot
    from sqlalchemy import select

    name, cards, snapshot, context_pack, memory = "there", None, None, None, {}
    async with SessionLocal() as session:
        ctx, user = await load_ctx(session, user_id) if user_id else (None, None)
        if user:
            name = user.name
        if ctx:
            cards = evaluate(ctx)
            apply_model(ctx, cards)
            snapshot = _snapshot(ctx.f)
        if user_id:
            memory = await _build_memory(session, user_id)
        # Prefer THIS call's context pack (bound by call_id); fall back to the most
        # recent verify call's pack if the id wasn't threaded through.
        if redis is not None and user_id:
            raw = None
            if call_id:
                raw = await redis.get(f"call:context:{call_id}")
            if raw is None:
                last = (await session.execute(
                    select(Call).where(Call.user_id == user_id, Call.kind == "verify")
                    .order_by(Call.id.desc()).limit(1))).scalar_one_or_none()
                if last:
                    raw = await redis.get(f"call:context:{last.id}")
            if raw:
                context_pack = json.loads(raw)
    builder = PROMPTS.get(kind, PROMPTS["concierge"])
    if kind in ("verify", "verifier"):
        return builder(name, context_pack, memory=memory), name
    return builder(name, cards, snapshot, memory=memory), name


@router.websocket("/twilio/media")
async def twilio_media(ws: WebSocket):
    from app.agent.realtime_session import (Transcript, connect_realtime,
                                            greeting_request, session_update)
    from app.agent.tools import TOOL_SCHEMAS, dispatch
    from app.db import SessionLocal

    await ws.accept()
    redis = ws.app.state.redis
    stream_sid = None
    twilio_call_sid = None    # Twilio CallSid — threads through tool dispatch → Message rows
    user_id = 0
    db_call_id = 0            # the Call row id, threaded from /calls/{kind} → TwiML → here
    kind = "concierge"
    transcript = Transcript()
    # each entry {name, audio, ms} is one chunk sent to Twilio but not yet acknowledged
    # as played → the front of this list is the playhead, so we can fade from where the
    # caller actually is when they interrupt. `played_ms` is how much of the CURRENT
    # assistant item Twilio has confirmed playing (via mark echoes) — the audio_end_ms
    # for conversation.item.truncate on barge-in, so OpenAI's state matches what was heard.
    pending: list[dict] = []
    mark_counter = 0
    played_ms = 0.0
    last_assistant_item = None
    openai_ws = None
    _tail_bytes = int(8000 * _FADE_MS / 1000)

    async def close_all():
        if openai_ws:
            await openai_ws.close()

    try:
        # 1) wait for Twilio 'start'
        while True:
            msg = json.loads(await ws.receive_text())
            if msg.get("event") == "start":
                stream_sid = msg["start"]["streamSid"]
                twilio_call_sid = msg["start"].get("callSid")
                cp = msg["start"].get("customParameters", {})
                kind = cp.get("kind", "concierge")
                user_id = int(cp.get("user_id") or 0)
                db_call_id = int(cp.get("call_id") or 0)
                break
            if msg.get("event") == "stop":
                await ws.close()
                return

        instructions, name = await _load_call_context(user_id, kind, redis, call_id=db_call_id)
        openai_ws = await connect_realtime()
        await openai_ws.send(json.dumps(session_update(instructions, TOOL_SCHEMAS)))
        # greeting is sent when the session is CONFIRMED configured (session.updated),
        # otherwise response.create races ahead of the audio-output config → silence
        greeted = False
        response_active = False
        log.info("call_bridge_started", user_id=user_id, kind=kind, stream_sid=stream_sid)

        async def twilio_to_openai():
            nonlocal last_assistant_item, played_ms
            try:
                while True:
                    data = json.loads(await ws.receive_text())
                    ev = data.get("event")
                    if ev == "media":
                        await openai_ws.send(json.dumps({
                            "type": "input_audio_buffer.append", "audio": data["media"]["payload"]}))
                    elif ev == "mark":
                        name = (data.get("mark") or {}).get("name")
                        for i, p in enumerate(pending):
                            if p["name"] == name:
                                # this chunk + anything before it has now played → advance the
                                # playhead counter so a later barge-in truncates at the right ms.
                                played_ms += sum(q["ms"] for q in pending[:i + 1])
                                del pending[:i + 1]
                                break
                    elif ev == "stop":
                        break
            except WebSocketDisconnect:
                pass

        async def openai_to_twilio():
            nonlocal last_assistant_item, greeted, response_active, mark_counter, played_ms
            async for raw in openai_ws:
                event = json.loads(raw)
                t = event.get("type")
                if t == "session.updated" and not greeted:
                    # greet ONLY once the audio-output config is confirmed applied; firing on
                    # session.created races ahead of the format config → a silent greeting.
                    greeted = True
                    await openai_ws.send(json.dumps(greeting_request(
                        "Say who you are (Darwin, an AI assistant), that the call is recorded for their "
                        "care summary, then begin warmly.")))
                    log.info("greeting_sent", user_id=user_id)
                elif t == "response.created":
                    response_active = True
                    played_ms = 0.0          # new assistant turn → reset the playhead counter
                    last_assistant_item = None
                elif t == "response.done":
                    response_active = False
                elif t == "response.output_audio.delta" and event.get("delta"):
                    await ws.send_json({"event": "media", "streamSid": stream_sid,
                                        "media": {"payload": event["delta"]}})
                    mark_counter += 1
                    mark_name = f"m{mark_counter}"
                    try:
                        chunk = base64.b64decode(event["delta"])
                    except Exception:
                        chunk = b""
                    # µ-law @ 8kHz mono → 1 byte/sample, 8 samples/ms.
                    pending.append({"name": mark_name, "audio": chunk, "ms": len(chunk) / 8.0})
                    await ws.send_json({"event": "mark", "streamSid": stream_sid,
                                        "mark": {"name": mark_name}})
                    if event.get("item_id"):
                        last_assistant_item = event["item_id"]
                elif t == "input_audio_buffer.speech_started":
                    # barge-in: (1) tell OpenAI to truncate the assistant item to exactly what
                    # the caller HEARD (audio_end_ms = confirmed-played ms) so its conversation
                    # state doesn't contain unheard speech; (2) flush Twilio's buffer; (3) play a
                    # fade-out built from the audio at the playhead so the agent trails off.
                    if last_assistant_item and played_ms > 0:
                        await openai_ws.send(json.dumps({
                            "type": "conversation.item.truncate",
                            "item_id": last_assistant_item, "content_index": 0,
                            "audio_end_ms": int(played_ms)}))
                    if pending:
                        buffered = b"".join(p["audio"] for p in pending)
                        await ws.send_json({"event": "clear", "streamSid": stream_sid})
                        pending.clear()
                        for frame in _fade_frames(buffered[:_tail_bytes]):
                            await ws.send_json({"event": "media", "streamSid": stream_sid,
                                                "media": {"payload": frame}})
                    if response_active:
                        await openai_ws.send(json.dumps({"type": "response.cancel"}))
                        response_active = False
                    last_assistant_item = None
                    played_ms = 0.0
                elif t == "conversation.item.input_audio_transcription.completed":
                    transcript.user(event.get("transcript", ""))
                elif t == "response.output_audio_transcript.done":
                    transcript.assistant(event.get("transcript", ""))
                elif t == "response.function_call_arguments.done":
                    call_id = event.get("call_id")
                    fn = event.get("name")
                    try:
                        fnargs = json.loads(event.get("arguments") or "{}")
                    except json.JSONDecodeError:
                        fnargs = {}
                    async with SessionLocal() as s:
                        result = await dispatch(fn, fnargs, user_id, s,
                                                call_sid=twilio_call_sid)
                    await openai_ws.send(json.dumps({
                        "type": "conversation.item.create",
                        "item": {"type": "function_call_output", "call_id": call_id,
                                 "output": json.dumps(result)}}))
                    await openai_ws.send(json.dumps({"type": "response.create"}))
                elif t == "error":
                    log.warning("realtime_error", payload=event.get("error"))

        # Race the two pumps: when the call ends, the Twilio pump returns (stop event /
        # disconnect) but the OpenAI socket stays open — gather() would hang forever and
        # the finally (transcript save) would never run. First pump done wins; cancel the other.
        pumps = {asyncio.create_task(twilio_to_openai()),
                 asyncio.create_task(openai_to_twilio())}
        done, still_running = await asyncio.wait(pumps, return_when=asyncio.FIRST_COMPLETED)
        for task in still_running:
            task.cancel()
        await asyncio.gather(*still_running, return_exceptions=True)
        for task in done:
            exc = task.exception()
            if exc is not None and not isinstance(exc, (WebSocketDisconnect, asyncio.CancelledError)):
                raise exc
    except WebSocketDisconnect:
        log.info("twilio_ws_disconnect", user_id=user_id)
    except Exception as e:
        log.error("bridge_error", error=str(e))
    finally:
        await close_all()
        if user_id and transcript.turns:
            from app.agent.summarize import finalize_call
            try:  # awaited so a post-call restart can't lose the record
                await finalize_call(user_id, kind, transcript.render(), redis,
                                    call_id=db_call_id or None, call_sid=twilio_call_sid)
            except Exception as e:
                log.error("finalize_failed", user_id=user_id, error=str(e))
        try:
            await ws.close()
        except Exception:
            pass
