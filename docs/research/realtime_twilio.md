# Realtime Voice Bridge: OpenAI Realtime API (GA) + Twilio Media Streams

**Researched: 17 July 2026.** For the `/twilio/voice` + `/twilio/media` FastAPI bridge in `docs/06-voice-agent.md`.

> ⚠️ **BIGGEST TAKEAWAY:** The public `openai-realtime-twilio-demo` and almost every blog/tutorial you'll find use the **beta** session shape (`input_audio_format: "g711_ulaw"`, `output_audio_format: "g711_ulaw"`, `modalities`, event `response.audio.delta`). This is **WRONG for the current GA API**. The GA API (since 28 Aug 2025) uses a **nested `audio: {input, output}` object**, format `type: "audio/pcmu"`, `output_modalities`, and the audio delta event is now **`response.output_audio.delta`**. Copy the demo's *architecture* (two-WebSocket proxy, mark queue, clear-on-barge-in), but use the GA payloads/events documented below.

---

## 1. Model + connection

### Current GA model names (July 2026)
From the OpenAI changelog:
- `gpt-realtime-2.1` — released **6 July 2026** (latest general realtime speech-to-speech). **Use this.**
- `gpt-realtime-2.1-mini` — released 6 July 2026 (cheaper/faster; good fallback for demo cost control).
- `gpt-realtime-2` — 7 May 2026 (previous).
- `gpt-realtime` — original GA alias (28 Aug 2025), still resolvable.
- Specialized: `gpt-realtime-translate`, `gpt-realtime-whisper` (streaming STT), `gpt-4o-transcribe`, `gpt-4o-mini-transcribe`.

**Recommendation:** put the model in an env var / config constant, default `gpt-realtime-2.1`, so we can downgrade to `-mini` if credits run low at the venue. The base alias `gpt-realtime` also works if `2.1` misbehaves.

Sources: [OpenAI changelog](https://developers.openai.com/api/docs/changelog), [gpt-realtime model page](https://platform.openai.com/docs/models/gpt-realtime).

### WebSocket URL + auth (server-to-server)
```
wss://api.openai.com/v1/realtime?model=gpt-realtime-2.1
```
Headers:
```
Authorization: Bearer ${OPENAI_API_KEY}
```
- **Do NOT send** `OpenAI-Beta: realtime=v1` — that header is beta-only and must be **removed** for GA.
- Optional: `OpenAI-Safety-Identifier: <hashed-user-id>` (safety tracking, not required).
- For **server-to-server** (our case) use the standard API key directly. Ephemeral `client_secrets` (`POST /v1/realtime/client_secrets`) are only for browser/mobile WebRTC — relevant only if we build the in-app WebRTC fallback.
- Max session length: **60 minutes** (fine for our 60–75s calls).

Python (`websockets` lib, note `additional_headers` in modern versions):
```python
import websockets, json
async with websockets.connect(
    f"wss://api.openai.com/v1/realtime?model={REALTIME_MODEL}",
    additional_headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
) as openai_ws:
    ...
```

Sources: [Realtime WebSocket guide](https://developers.openai.com/api/docs/guides/realtime-websocket), [Beta→GA migration notes](https://developers.openai.com/api/docs/changelog).

---

## 2. `session.update` payload — GA shape for Twilio (g711 µ-law)

Twilio audio is **G.711 µ-law, 8 kHz, mono, base64**. In GA this is format `type: "audio/pcmu"` (PCMU == G.711 µ-law). Send this immediately after you receive `session.created` (or right after opening the socket / on Twilio `start`):

```python
session_update = {
    "type": "session.update",
    "session": {
        "type": "realtime",
        "model": "gpt-realtime-2.1",
        "instructions": SYSTEM_PROMPT,      # per call kind (interviewer/verifier/concierge)
        "output_modalities": ["audio"],     # GA name (was "modalities": ["text","audio"])
        "audio": {
            "input": {
                "format": {"type": "audio/pcmu"},   # G.711 µ-law 8kHz (Twilio inbound)
                "turn_detection": {
                    "type": "server_vad",
                    "threshold": 0.5,
                    "prefix_padding_ms": 300,
                    "silence_duration_ms": 500,
                    "create_response": True,
                    "interrupt_response": True
                },
                "transcription": {                    # enables user-speech transcription
                    "model": "gpt-4o-transcribe",
                    "language": "en"
                }
            },
            "output": {
                "format": {"type": "audio/pcmu"},    # G.711 µ-law 8kHz (back to Twilio)
                "voice": "marin"                      # e.g. marin, cedar, alloy, echo, shimmer
            }
        },
        "tools": [ ... ],           # see §5
        "tool_choice": "auto"
    }
}
await openai_ws.send(json.dumps(session_update))
```

Key GA vs beta differences to remember:
| Beta (demo/tutorials) | GA (use this) |
|---|---|
| `input_audio_format: "g711_ulaw"` | `audio.input.format: {"type": "audio/pcmu"}` |
| `output_audio_format: "g711_ulaw"` | `audio.output.format: {"type": "audio/pcmu"}` |
| `modalities: ["text","audio"]` | `output_modalities: ["audio"]` |
| `voice: "alloy"` (top level) | `audio.output.voice` |
| `turn_detection` (top level) | `audio.input.turn_detection` |
| `input_audio_transcription: {model}` | `audio.input.transcription: {model, language}` |
| `temperature` supported | **`temperature` removed in GA** (don't send it) |
| session has no `type` | `session.type: "realtime"` **required** |

- **Gotcha (still true):** you MUST set BOTH input and output format to µ-law/pcmu or you get screeching / wrong sample-rate garbage.
- `turn_detection` options: `server_vad` (volume-based, simplest — recommended for demo) or `semantic_vad` (uses a turn model to decide end-of-turn; smoother barge-in but slightly more latency). Set `create_response:false, interrupt_response:false` if you ever want VAD detection without auto-responding.
- Server responds `session.updated` with the full effective config.
- To clear a field later: empty string for strings, `[]` for `tools`, `null` for `turn_detection`.

Sources: [Realtime conversations guide](https://developers.openai.com/api/docs/guides/realtime-conversations), [Realtime transcription guide](https://developers.openai.com/api/docs/guides/realtime-transcription), [Twilio×OpenAI Python blog](https://www.twilio.com/en-us/blog/voice-ai-assistant-openai-realtime-api-python).

---

## 3. Event names (GA)

### Client → server (we send)
| Event | Purpose |
|---|---|
| `session.update` | configure session (§2) |
| `input_audio_buffer.append` | send base64 audio chunk: `{"type":"input_audio_buffer.append","audio":"<b64>"}` |
| `input_audio_buffer.commit` | manual commit (only if turn_detection off) |
| `input_audio_buffer.clear` | clear input buffer |
| `response.create` | request a response (e.g. after returning tool output; also for an opening greeting) |
| `response.cancel` | cancel in-flight response (barge-in) |
| `conversation.item.create` | add an item (e.g. `function_call_output`, or a text seed) |
| `conversation.item.truncate` | truncate assistant audio already played (barge-in, §4) |

### Server → client (we receive)
| Event | Purpose |
|---|---|
| `session.created` | session ready — send `session.update` now |
| `session.updated` | config applied |
| `input_audio_buffer.speech_started` | **VAD detected caller started talking → BARGE-IN trigger** |
| `input_audio_buffer.speech_stopped` | caller stopped |
| `input_audio_buffer.committed` | a user turn item was committed |
| `conversation.item.added` / `conversation.item.done` | item lifecycle (GA additions) |
| `conversation.item.input_audio_transcription.delta` | partial transcript of USER speech |
| `conversation.item.input_audio_transcription.completed` | final USER transcript: `{item_id, content_index, transcript}` |
| `response.created` | response started |
| `response.output_audio.delta` | **assistant audio chunk (base64 µ-law) → forward to Twilio.** (was `response.audio.delta` in beta) |
| `response.output_audio.done` | assistant audio finished |
| `response.output_audio_transcript.delta` | partial transcript of ASSISTANT speech |
| `response.output_audio_transcript.done` | final assistant-speech transcript |
| `response.function_call_arguments.delta` | streaming tool-call args |
| `response.function_call_arguments.done` | tool-call args complete: `{call_id, name, arguments}` |
| `response.done` | response complete (contains output items incl. any `function_call` + `call_id`) |
| `error` | error payload — **log these; the demo hides them** |

**Transcript accumulation for our PG store / DeepSeek post-processing (`docs/06` §9):**
- User turns ← `conversation.item.input_audio_transcription.completed.transcript`
- Assistant turns ← `response.output_audio_transcript.done` (or accumulate `.delta`)

Sources: [Realtime conversations guide](https://developers.openai.com/api/docs/guides/realtime-conversations), [Realtime transcription guide](https://developers.openai.com/api/docs/guides/realtime-transcription).

---

## 4. Barge-in handling (critical for demo — `docs/06` "Barge-in must work")

Two things must happen when the caller interrupts mid-utterance:

**A. Tell OpenAI to stop + truncate what it thinks it already said.** On `input_audio_buffer.speech_started` from OpenAI:
```python
# 1. cancel the in-flight response
await openai_ws.send(json.dumps({"type": "response.cancel"}))
# 2. truncate the assistant item at the point the caller actually heard
await openai_ws.send(json.dumps({
    "type": "conversation.item.truncate",
    "item_id": last_assistant_item_id,   # from response.output_audio.delta / response.created
    "content_index": 0,
    "audio_end_ms": elapsed_ms_of_audio_played   # how much audio Twilio actually played
}))
```
`audio_end_ms` = how many ms of the assistant's audio the caller actually heard. Track this from Twilio media `timestamp` deltas or from mark acknowledgements (see below). Truncation keeps OpenAI's server-side conversation state aligned with what the human heard, so it doesn't "believe" it said sentences the caller never got.

**B. Tell Twilio to drop buffered audio it hasn't played yet.** Twilio buffers the µ-law you sent; you must flush it:
```python
await twilio_ws.send_json({"event": "clear", "streamSid": stream_sid})
```

### The mark queue pattern (from the demo — reuse it)
- Each time you forward an OpenAI audio delta to Twilio, also send a `mark` and push its name onto a queue.
- Twilio echoes back a `mark` message with the same `name` when that audio finishes playing → pop the queue. The queue length ≈ audio still buffered/playing.
- On barge-in, after sending `clear`, empty your local mark queue.
- Use the number of processed marks (or the Twilio media `timestamp`) to compute `audio_end_ms` for the truncate.

Sources: [Realtime conversations guide](https://developers.openai.com/api/docs/guides/realtime-conversations), [Twilio Media Streams WebSocket messages](https://www.twilio.com/docs/voice/media-streams/websocket-messages).

---

## 5. Function calling (our `agent/tools.py` — `get_health_snapshot`, `escalate`, etc.)

### Tool definition in `session.tools` (GA — flat, no `{"type":"function","function":{...}}` nesting)
```json
{
  "type": "function",
  "name": "get_health_snapshot",
  "description": "Get the user's latest predictions and key 14-day trends.",
  "parameters": {
    "type": "object",
    "properties": {
      "user_id": {"type": "string", "description": "The user's id"}
    },
    "required": ["user_id"]
  }
}
```
`tools` is an array of these; set `"tool_choice": "auto"`.

### When the model calls a tool
The args arrive via `response.function_call_arguments.delta` (stream) then `response.function_call_arguments.done`:
```json
{ "type": "response.function_call_arguments.done",
  "call_id": "call_sHlR7iaFwQ2YQOqm",
  "name": "get_health_snapshot",
  "arguments": "{\"user_id\":\"u_123\"}" }
```
The same call also appears as a `function_call` item inside the final `response.done`. Either is fine to trigger on; `.done` is simplest.

### Returning the result — two steps, then re-request a response
```python
# 1. add the tool output as a conversation item
await openai_ws.send(json.dumps({
    "type": "conversation.item.create",
    "item": {
        "type": "function_call_output",
        "call_id": call_id,                 # exact call_id from the call event
        "output": json.dumps(result_dict)    # MUST be a string
    }
}))
# 2. ask the model to continue speaking with the result
await openai_ws.send(json.dumps({"type": "response.create"}))
```
- `output` must be a JSON **string**, not an object.
- GA auto-inserts graceful placeholder speech ("I'm still checking on that…") while it awaits your `function_call_output` — no extra work needed, but keep tool handlers fast.

Sources: [Realtime conversations guide — function calling](https://developers.openai.com/api/docs/guides/realtime-conversations).

---

## 6. Twilio Media Streams — WebSocket protocol

Bidirectional stream (`<Connect><Stream>`). Twilio → us, and us → Twilio.

### Messages Twilio SENDS to us
**connected** (first):
```json
{ "event": "connected", "protocol": "Call", "version": "1.0.0" }
```
**start** (once, right after connected — grab `streamSid` + `customParameters`):
```json
{
  "event": "start",
  "sequenceNumber": "1",
  "start": {
    "accountSid": "AC...",
    "streamSid": "MZ...",
    "callSid": "CA...",
    "tracks": ["inbound"],
    "mediaFormat": { "encoding": "audio/x-mulaw", "sampleRate": 8000, "channels": 1 },
    "customParameters": { "kind": "verifier", "user_id": "u_123" }
  },
  "streamSid": "MZ..."
}
```
**media** (inbound caller audio, ~20ms frames, base64 µ-law in `media.payload`):
```json
{ "event": "media", "sequenceNumber": "3",
  "media": { "track": "inbound", "chunk": "1", "timestamp": "5", "payload": "<base64 µ-law>" },
  "streamSid": "MZ..." }
```
**mark** (echo of a mark we sent, when playback finished): `{"event":"mark","streamSid":"MZ...","mark":{"name":"my label"}}`
**stop** (call ended): `{"event":"stop","stop":{"accountSid":"AC...","callSid":"CA..."},"streamSid":"MZ..."}`
**dtmf** (keypad, inbound only): `{"event":"dtmf","dtmf":{"digit":"1"},...}`

### Messages we SEND to Twilio (bidirectional only)
**media** (assistant audio back to caller — base64 µ-law 8kHz):
```json
{ "event": "media", "streamSid": "MZ...", "media": { "payload": "<base64 µ-law>" } }
```
**mark** (send after each media to get a completion callback):
```json
{ "event": "mark", "streamSid": "MZ...", "mark": { "name": "resp-42" } }
```
**clear** (flush Twilio's buffered audio — barge-in):
```json
{ "event": "clear", "streamSid": "MZ..." }
```

### Notes
- `streamSid` is **required on every message we send back.**
- OpenAI's `response.output_audio.delta` is already base64 µ-law (because we set output format `audio/pcmu`), so it can be **passed straight through** into Twilio's `media.payload` — no transcoding needed. (Some demos re-`b64decode`/`b64encode` as a no-op; unnecessary but harmless.)
- With `<Connect><Stream>` you can only receive the **inbound** track.
- Validate the `X-Twilio-Signature` header on the webhook for auth (optional for hackathon; note it).

Sources: [Twilio Media Streams WebSocket messages](https://www.twilio.com/docs/voice/media-streams/websocket-messages), [Media Streams overview](https://www.twilio.com/docs/voice/media-streams).

---

## 7. TwiML `<Connect><Stream>` — the `/twilio/voice` webhook response

Return `Content-Type: text/xml`. Pass call context via `<Parameter>` (query strings on `url` are **NOT supported** — must use `<Parameter>`):
```xml
<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Connect>
    <Stream url="wss://PUBLIC_BASE_URL/twilio/media">
      <Parameter name="kind" value="verifier" />
      <Parameter name="user_id" value="u_123" />
    </Stream>
  </Connect>
</Response>
```
- `url` **must** be `wss://` (secure) — use the cloudflared/ngrok host from `PUBLIC_BASE_URL` (strip `https://`, prefix `wss://`).
- Each `<Parameter>` name+value combined must be < 500 chars.
- These arrive in the Twilio `start` message's `customParameters` — read `kind` / `user_id` there (do NOT rely on query params).
- `<Connect><Stream>` **blocks** further TwiML until the WebSocket closes; the call ends when either side closes.
- Optional `<Stream>` attrs: `name` (unique per call), `track` (for `<Connect>` only `inbound_track` supported).
- Optionally `<Say>` a greeting before `<Connect>` — but for lowest latency let the OpenAI agent speak first (trigger with an initial `response.create` after session setup).

You can build this with `twilio.twiml.voice_response` (`VoiceResponse`, `Connect`, `Stream`) or just return the XML string directly.

Sources: [TwiML `<Stream>`](https://www.twilio.com/docs/voice/twiml/stream).

---

## 8. Outbound call creation (Twilio REST, Python)

For our verifier / interviewer outbound calls (`docs/06` §Architecture):
```python
from twilio.rest import Client

client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
call = client.calls.create(
    to=user_phone,                       # E.164, e.g. "+447700900123"
    from_=TWILIO_PHONE_NUMBER,           # our Twilio number (E.164)
    url=f"{PUBLIC_BASE_URL}/twilio/voice?kind=verifier&user_id=u_123",
    # ^ webhook is fetched with GET/POST; query params here ARE fine (this is the
    #   voice webhook URL, NOT the <Stream url>). Twilio POSTs call params to it.
    method="POST",
    # optional:
    status_callback=f"{PUBLIC_BASE_URL}/twilio/status",
    status_callback_event=["initiated", "ringing", "answered", "completed"],
)
print(call.sid)   # "CA..."  -> key Redis state call:{sid}
```
- `to`/`from_` in **E.164**. `from_` (trailing underscore) because `from` is a Python keyword.
- The webhook `url` returns the TwiML from §7. Query params on THIS url are fine (unlike the `<Stream url>`), but the cleaner pattern is to read `kind`/`user_id` in the voice handler and pass them as `<Parameter>` into the stream.
- The returned `call.sid` (`CA...`) → our `call:{sid}` Redis key.

Sources: [Twilio Voice API — calls.create (Python)](https://www.twilio.com/docs/voice/api/call-resource).

---

## 9. Twilio TRIAL account limitations (⚠️ affects the live demo)

If the account is still on **free trial** (not upgraded):
- **Outbound + inbound only to/from VERIFIED numbers.** Every phone we call (and every phone that calls in) must be verified in the console first. Up to **5 verified caller IDs** per account (shared across Voice/SMS). The signup number is auto-verified.
  - Trial verification is **SMS-only** (can't verify by call).
  - Unverified `to` → **error 21608**; unverified `from` → **error 21264**.
- **Trial preamble:** a short "trial account" recorded message plays **before your TwiML executes**, on BOTH inbound and outbound calls. This will be heard at the start of the demo call. **Removing it requires upgrading to a paid account.**
- `from` (caller ID) must be your Twilio number or a verified caller ID.
- Trial accounts: **max 1 active phone number**, 3 unique numbers over account lifetime.
- Concurrency: **max 4 concurrent inbound+outbound calls** (older docs; fine for demo).
- Trial expires after 30 days.

**Recommendation for the hackathon (17–18 July):** **UPGRADE the Twilio account to paid** before the demo. It (a) removes the trial preamble (which otherwise plays over the "emotional core" opening), (b) removes the verified-numbers restriction so we can call judges/arbitrary demo phones, and (c) lifts concurrency/number limits. A small top-up is enough. If we stay on trial, **pre-verify every demo phone number** and warn the presenter about the preamble.

Sources: [Twilio free trial limitations](https://help.twilio.com/articles/360036052753-Twilio-Free-Trial-Limitations), [Twilio trials doc](https://www.twilio.com/docs/usage/trials), [Inbound calls to trial accounts must use verified CallerID](https://www.twilio.com/en-us/changelog/inbound-calls-to-trial-accounts-must-use-verified-callerid), [error 21608](https://www.twilio.com/docs/api/errors/21608), [error 21264](https://www.twilio.com/docs/api/errors/21264).

---

## 10. End-to-end bridge flow (implementation checklist)

1. **Outbound**: `calls.create(url=.../twilio/voice?kind=...&user_id=...)`; save `call.sid` → Redis `call:{sid}`.
2. **`POST /twilio/voice`** returns TwiML `<Connect><Stream url="wss://.../twilio/media">` with `<Parameter>` for `kind`, `user_id`.
3. **`WS /twilio/media`** accepts Twilio WS. Also open OpenAI WS (`wss://api.openai.com/v1/realtime?model=gpt-realtime-2.1`, Bearer auth).
4. On Twilio **`start`**: read `streamSid` + `customParameters` (`kind`,`user_id`). Load DeepSeek pre-call context pack + the right system prompt. Send OpenAI **`session.update`** (§2) with tools + µ-law formats + transcription. Optionally send `response.create` so the agent greets first.
5. **Twilio `media`** → `input_audio_buffer.append` (payload passes straight through, it's already base64 µ-law).
6. **OpenAI `response.output_audio.delta`** → Twilio `media` (`streamSid` + payload) + a `mark`; push mark name to queue.
7. **Twilio `mark`** echoes → pop queue; track played-ms for truncate.
8. **OpenAI `input_audio_buffer.speech_started`** → barge-in: `response.cancel` + `conversation.item.truncate` (with `audio_end_ms`) to OpenAI, `clear` to Twilio, empty mark queue.
9. **Tool events** (`response.function_call_arguments.done`) → run `agent/tools.py` handler → `conversation.item.create`(`function_call_output`) + `response.create`.
10. **Transcripts**: accumulate `conversation.item.input_audio_transcription.completed` (user) + `response.output_audio_transcript.done` (assistant) → PG on `stop`/close → DeepSeek post-processing (summary, SBAR, plan diff, labels).
11. Twilio **`stop`** or WS close → tear down OpenAI WS, finalize transcript, clear Redis.

Keep the transport swappable (WebRTC fallback per `docs/06` §Architecture): only steps 2–3, 5–8 are Twilio-specific; the OpenAI session/event handling is identical over browser WebRTC.

---

## 11. Reference repos (architecture only — patch to GA payloads/events)

- `openai/openai-realtime-twilio-demo` — original TS reference. **Beta payloads.** Copy the mark-queue + clear-on-`speech_started` + truncate pattern, not the session JSON.
- `51bitquant/openai_voice_agent_twilio` — FastAPI Python port of the demo (also beta-era; check for GA updates).
- `mariotrerotola/twilio-openai-bridge` — production Python bridge (LangChain tools, multi-tenant); does explicit µ-law↔PCM16 24k transcode — **we don't need transcode** since we set OpenAI output to `audio/pcmu`.
- [Twilio official Python/FastAPI blog](https://www.twilio.com/en-us/blog/voice-ai-assistant-openai-realtime-api-python) — closest to our stack; some snippets already show the GA `audio/pcmu` nested shape.

---

## 12. Warnings / contradictions vs project docs

1. **`docs/06` says set Realtime input/output format to `g711_ulaw`.** That's the **beta** field name. In GA it's `audio.input.format = {"type":"audio/pcmu"}` / `audio.output.format = {"type":"audio/pcmu"}`. Same codec, different JSON. Code to the GA shape.
2. **`docs/06` says "Mirror the public openai-realtime-twilio-demo pattern."** Fine for architecture, but that demo's `session.update`/events are beta and will fail or misbehave against GA (`modalities`, `input_audio_format`, `response.audio.delta`, top-level `voice`, `temperature`). Use the GA payloads/events in this doc.
3. **Twilio TRIAL preamble + verified-number restriction** directly threaten the demo ("emotional core"). Not mentioned in docs. Strongly recommend upgrading the Twilio account to paid before 17–18 July (task #2 "Buy Twilio UK number" is marked done — confirm it's a PAID account, not trial).
4. **`temperature` removed in GA** — the demo/tutorials pass it; don't (it'll be ignored or error). Model behavior is tuned via `instructions` and prompts instead.
5. Model pinning: default `gpt-realtime-2.1` but keep it in config; `-mini` variant is the cost/latency fallback for the venue.
</content>
</invoke>
