# 06 · Voice Agent (Twilio + OpenAI Realtime)

A real phone number the product calls FROM and users call TO. This is the emotional core of the demo.

## Architecture
- Twilio number (UK or US, whatever provisions fastest) → Voice webhook `POST {PUBLIC_BASE_URL}/twilio/voice` returns TwiML `<Connect><Stream url="wss://.../twilio/media">`.
- FastAPI WebSocket `/twilio/media` bridges audio bidirectionally with OpenAI Realtime (G.711 μ-law both directions — set Realtime input/output format to `g711_ulaw`; forward Twilio media frames ↔ Realtime audio deltas; handle `mark`/interruption truncation). Mirror the public `openai-realtime-twilio-demo` pattern.
- Outbound calls: Twilio REST `calls.create(to=user.phone, from_=TWILIO_PHONE_NUMBER, url=voice_webhook?kind=...&user_id=...)`.
- Call state in Redis (`call:{sid}` → user, kind, context). Transcript accumulated from Realtime transcription events → PG on completion → DeepSeek post-processing (summary, clinician_summary, plan updates, labels).
- Barge-in must work (user can interrupt the agent). Latency target < 1s turn-taking.
- Fallback if Twilio provisioning fails at the venue: same Realtime session over browser WebRTC ("in-app call" button). Build the bridge so the transport is swappable.

## Call kinds (one system prompt file each in `agent/prompts/`)
1. **`interviewer`** — onboarding (~3 min). Warm, motivational-interviewing style. Collects: goals, main concern, conditions, medications (names only), sleep/activity habits, family history flags, preferred call times. It has ALREADY seen their data — it references it ("I noticed your walking pace dipped this spring — tell me about that"). Ends: "I'll put together your plan and keep an eye on things." → DeepSeek builds `plans` JSON.
2. **`verifier`** — the 60-second drift call. Opens with the finding in plain words, asks 1–2 verification questions ("have you been unwell / travelling / stressed?"), captures answer as a label, states one adjusted action, offers escalation. HARD LIMIT: agent wraps by 60–75s unless user keeps talking.
3. **`concierge`** — inbound anytime. Capabilities: explain any prediction ("why did you flag me?"), general medication INFO (never dosing changes — redirect to pharmacist/GP), order refill/test-kit via mock `place_order` tool, reschedule calls, update plan preferences, general health questions grounded in the user's own data.

## Realtime tools (function calling — implemented in `agent/tools.py`)
```
get_health_snapshot(user_id)        → last predictions + key 14d trends (compact JSON)
get_prediction_detail(area)         → evidence + citation for one card
log_symptom_or_context(text, area)  → writes labels/context
update_plan(change)                 → patches plan JSON (DeepSeek validates after call)
place_order(item)                   → mock pharmacy: writes orders row, returns confirmation number
schedule_call(kind, when)           → APScheduler job
escalate(reason)                    → flags for human clinician; if red-flag (R9) the PROMPT handles the 999/111 script first, then this logs it
end_call(summary_hint)
```

## Safety (in every system prompt, verbatim rules)
- Never diagnose; never advise starting/stopping/changing medication doses.
- Red-flag symptoms (chest pain, stroke signs, severe breathlessness, suicidal statements) → immediately advise calling 999 (or 111 if urgent-not-emergency), stop health-coaching content, then `escalate`.
- Open every call by identifying as an AI assistant; state that calls are recorded for their care summary.
- Uncertainty → say so and offer the human-escalation path.
- These rules are demoed deliberately (docs/07): safety is a scored feature.

## DeepSeek's role around calls
Realtime (OpenAI) does the talking; DeepSeek does the thinking before/after: pre-call context pack (compact briefing injected into the system prompt), post-call summary, clinician_summary (SBAR), plan diff, label extraction. Keeps OpenAI usage minimal and plays to each model's strength.
