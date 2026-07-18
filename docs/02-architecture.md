# 02 · Architecture

## Stack
- **Backend**: Python 3.12, FastAPI (async), SQLAlchemy 2 async + asyncpg, PostgreSQL 16, Redis 7 (cache + queues + call-state), APScheduler (nightly scoring + call scheduling; no Celery — hackathon).
- **ML**: scikit-learn/LightGBM trained on Modal, serialized to `models/*.joblib`, loaded in-process at startup. NO network inference on the hot path.
- **LLMs**: DeepSeek `deepseek-chat` (OpenAI-compatible SDK, base_url https://api.deepseek.com) for all text. OpenAI Realtime (`gpt-realtime`/`gpt-4o-realtime-preview`) for voice only.
- **Voice**: Twilio Programmable Voice + Media Streams ⇄ FastAPI WebSocket bridge ⇄ OpenAI Realtime. Follow the well-known `openai/openai-realtime-twilio-demo` bridging pattern (bidirectional G.711 μ-law audio forwarding).
- **Modal**: training jobs, synthetic-data batch generation. Deployed via `modal run`.
- **Server**: Ubuntu 24.04. Dev tunnel for Twilio webhooks: cloudflared.

## Repo layout
```
app/
  main.py                 # FastAPI app, lifespan loads models
  config.py               # pydantic-settings
  db.py, models.py        # SQLAlchemy models (docs/03 schema)
  api/                    # routers: upload, predictions, plan, calls, demo
  ingest/                 # apple_export.py, whoop.py, oura.py, normalize.py
  features/               # daily feature builder, baselines
  predict/                # model_runtime.py, rules.py, narrate.py (DeepSeek)
  agent/                  # twilio_bridge.py, realtime_session.py, tools.py,
                          # prompts/ (interviewer, verifier, concierge), summarize.py
  scheduler/              # nightly_score.py, call_scheduler.py
synthetic/                # persona generator (docs/03)
training/                 # Modal training scripts (docs/04)
models/                   # trained artifacts (committed — small)
```

## Data flow
```
export.zip / Whoop / Oura ─▶ ingest (stream-parse, dedupe) ─▶ metric_samples (PG)
        └─▶ features.daily_features (incremental, built DURING parse)
upload complete ─▶ POST /predictions/run:
        features → joblib models + rules  ──────────── ≤2s ──▶ prediction cards (JSON)
        └─▶ DeepSeek narrative (SSE stream, after cards render)
nightly ─▶ rescore all users ─▶ drift? ─▶ enqueue verification call (Twilio outbound)
call ends ─▶ transcript ─▶ DeepSeek summary + plan update + label store
```

## Latency budget for the 2-second rule
Parse time is excluded (async with progress events). The 2s clock starts when features are ready:
feature vector fetch (PG, pre-built) ≤300ms · model inference (joblib, all targets) ≤100ms · rules ≤50ms · serialize ≤50ms. Leaves >1.4s headroom. DeepSeek narrative is NEVER awaited on this path — it streams to a `narrative` SSE channel.

## Key API surface (frontend contract)
```
POST /users                      → {user_id, phone_number?}
POST /uploads/apple-export       (multipart zip) → {upload_id}; progress via GET /uploads/{id}
POST /connect/oura|whoop         (token) → sync job
GET  /predictions/{user_id}      → [{area, headline, risk_level, trend, action,
                                     citation:{title,finding,url}, technical_detail}]
GET  /predictions/{user_id}/narrative   (SSE, DeepSeek stream)
GET  /plan/{user_id}             → plan JSON (goals, weekly actions, review date)
POST /calls/onboarding|verify|now {user_id} → initiates outbound call
GET  /calls/{user_id}            → call log incl. summaries + clinician_summary
POST /demo/seed                  → loads personas, returns persona list
```
All user-facing strings plain-English (CLAUDE.md rule 9).
