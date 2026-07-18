# Darwin — your AI health guardian on the phone

**Your wearable already knows. Darwin makes sure you do.**

Darwin reads the health data your phone and wearables already record — heart rate, sleep, breathing, walking — and turns it into **research-cited predictions** about where your health is heading. When something drifts, **Darwin phones you**. You can phone it back any time, and it acts by voice: orders a test kit, drafts a letter for your GP, texts you a calendar invite, updates your plan.

Built in 48 hours for the **Reimagine Health hackathon (eMed × OpenAI, London 2026)**.

| Today — cited predictions | Timeline — the receipts | Calls — Darwin acts |
|---|---|---|
| ![Today](docs/screenshots/today.png) | ![Timeline](docs/screenshots/timeline.png) | ![Calls](docs/screenshots/calls.png) |

## What makes it different

- **It has a phone number.** A real outbound/inbound voice agent (Twilio ↔ OpenAI Realtime) with barge-in, mid-call tools, and post-call SBAR summaries — the call becomes the medical record.
- **Research-grounded, not vibes.** 150+ research papers analyzed into a clinical rule set (`docs/research/`) — every prediction card carries its citation (NEJM, JAMA, PLOS ONE…). A LightGBM model raises risk; it can never invent a warning the data doesn't corroborate.
- **16 prediction areas** from illness and cardio drift to sleep apnea, hypertension risk, and mood — computed against *your* 90-day personal baselines, in ~60 ms.
- **Safety as a feature.** Never diagnoses, never touches prescription medicines (UK POM rules, refusal built into every prompt), reads a 999/111 script on red-flag symptoms — backed by a deterministic transcript scanner that escalates even if the model misses it.
- **It acts.** Mid-call ordering with one-tap checkout, GP letter PDFs, `.ics` calendar invites, in-app message inbox, auto-drafted weekly plans rescored nightly.

## Quickstart

```bash
cp .env.example .env          # fill in your keys
docker compose up -d          # Postgres 16 + Redis 7
python -m venv .venv && .venv/bin/pip install -r requirements.txt
PYTHONPATH=. .venv/bin/uvicorn app.main:app --port 8000
curl -X POST localhost:8000/demo/seed        # 16 demo people, 300 days each
cd web && npm i && npm run dev               # app on :5173
```

Upload a real Apple Health `export.zip` (or the included `data/demo/export.zip`) and predictions render in under two seconds. Oura and Whoop JSON exports import too.

## Stack

FastAPI · PostgreSQL · Redis · LightGBM (trained on [Modal](https://modal.com)) · DeepSeek (all text reasoning) · OpenAI Realtime (voice only) · Twilio (calls/SMS) · Stripe payment links (optional) · React 19 + Vite + Tailwind.

See `docs/` for the full spec: architecture, data layer, prediction engine, research rules with citations, voice agent design, and the honest model card (`GET /about/model` — AUCs and training sources, synthetic labels stated plainly).

## Safety

Darwin is a hackathon prototype, **not a medical device**. It never diagnoses; every user-facing output says so, cites its research, and points to a clinician. Red-flag symptoms trigger emergency-services scripts (UK: 999/111) and human escalation.
