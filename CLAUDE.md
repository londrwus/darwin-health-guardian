# Beacon — AI Health Guardian (Hackathon Project)

> Working name "Beacon" — rename freely. One-liner: **connect your wearable/phone health data, get research-grounded predictions about where your health is heading, and a real AI health agent that phones you when something drifts — and that you can phone anytime.**

Built for the **Reimagine Health hackathon (eMed × OpenAI, AI Engine, London, 17–18 July 2026)**.
Official brief: https://aienginehack.com/emed · Registration: https://luma.com/aiengine-zado

## Workflow
`ROADMAP.md` is the execution plan. The `/goal` command (`.claude/commands/goal.md`) picks the next eligible task, implements it, runs its Verify, and checks it off — one task per invocation. Follow the roadmap order unless the user overrides.

## Read these docs before coding anything
| Doc | What it defines |
|---|---|
| `docs/01-product.md` | What we're building, for whom, challenge alignment, judging criteria |
| `docs/02-architecture.md` | System design, stack, environments, latency budgets, repo layout |
| `docs/03-data-layer.md` | Apple Health / Whoop / Oura ingestion, unified schema, synthetic data |
| `docs/04-prediction-engine.md` | Trained model + rules + LLM reasoning, Modal training, ≤2s constraint |
| `docs/05-research-rules.md` | The research-grounded rule set with citations (source of truth for logic) |
| `docs/05b-expanded-conditions.md` | Expanded areas R10–R17 (metabolic/hypertension/afib/apnea/respiratory/fitness/weight/mood) — top Western conditions as wearable-derivable cards |
| `docs/06-voice-agent.md` | Twilio + OpenAI Realtime calling agent: call types, tools, safety |
| `docs/07-demo-plan.md` | The 90-second demo script, precompute list, fallbacks |
| `docs/08-frontend-spec.md` | UI spec ONLY — do NOT build frontend unless explicitly asked |

## Hard rules (override any default habits)
1. **HACKATHON MODE.** Working prototype > production polish. Skip: exhaustive tests, migrations discipline, mypy --strict, phase-2 hardening. Keep: env-var config (no hardcoded secrets/URLs), type hints where cheap, structured logging at INFO for key events, graceful failure on the demo path. If code works and demos well, it's done.
2. **Backend runs on Ubuntu 24.04** (target server). Develop/test accordingly (uvloop OK, POSIX paths OK). Python 3.12, FastAPI, PostgreSQL 16, Redis 7.
3. **Do NOT build a frontend** unless the user explicitly asks. Frontend will be built separately (Windows machine, Paper MCP) against our API. Keep the API frontend-friendly per `docs/08-frontend-spec.md`.
4. **LLM split:** DeepSeek API (`deepseek-chat`) for ALL text reasoning (prediction narratives, plans, call summaries, interview analysis). OpenAI is ONLY for voice (Realtime API) + Whisper fallback. DeepSeek has NO voice — never route audio to it.
5. **Prediction latency:** after a data upload finishes parsing, model predictions + rule flags must render in **≤2 seconds**. LLM narrative streams in afterwards (non-blocking). See `docs/04`.
6. **Modal** is available (tokens provided) for: model training jobs, synthetic-data batch generation, and any heavy/parallel tasks. Inference for predictions is LOCAL (in-process) — never a network hop on the 2s path.
7. **Voice = Twilio (real phone number) bridged to OpenAI Realtime** via Media Streams WebSocket. In-app WebRTC voice is the fallback if Twilio blocks us. See `docs/06`.
8. **Safety is a feature we demo:** the agent never diagnoses, never changes medication dosing, reads a red-flag script (UK: 999/111) and escalates. Every prediction shows its research citation. These are selling points, not disclaimers.
9. **Non-technical audience.** Every user-facing string (API responses included) must be plain English, reading age ~11. No jargon like "HRV RMSSD z-score" in user-facing fields — put that in a `technical_detail` field instead.
10. **Demo runs on a laptop browser**, but the web app MUST also work in iPhone Safari (responsive web, same deployment, backend reachable via PUBLIC_BASE_URL). NO native iOS app, no PWA install flow, no device-specific code — if something is desktop-only and making it mobile-friendly is expensive, keep it desktop and note it. Cheap wins only.
11. **Ask the user** before adding scope not covered by these docs.

## Environment variables (single `.env`, loaded via pydantic-settings)
Real credentials live in `SECRETS.env` (repo root, gitignored) — copy it to `.env` on first setup. NEVER commit either file, never print keys in logs or responses. Twilio values arrive later; Modal spare accounts are listed inside it for credit switching.

```
DATABASE_URL=postgresql+asyncpg://...
REDIS_URL=redis://localhost:6379/0
DEEPSEEK_API_KEY=
OPENAI_API_KEY=
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=
TWILIO_PHONE_NUMBER=
PUBLIC_BASE_URL=          # https tunnel (cloudflared/ngrok) for Twilio webhooks in dev
MODAL_TOKEN_ID=
MODAL_TOKEN_SECRET=
OURA_ACCESS_TOKEN=        # optional, personal token
WHOOP_CLIENT_ID=          # optional
WHOOP_CLIENT_SECRET=      # optional
DEMO_MODE=true            # seeds synthetic personas, enables demo shortcuts
```

## Commands (once scaffolded)
```
make dev          # uvicorn app.main:app --reload
make seed         # load synthetic personas + user's real export if present
make train        # modal run training/train.py  (writes models/*.joblib)
make tunnel       # cloudflared tunnel --url http://localhost:8000
```
