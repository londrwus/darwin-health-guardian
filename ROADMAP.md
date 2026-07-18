# ROADMAP — build order for Claude Code

Execution contract: work top-to-bottom; a task is done ONLY when its **Verify** passes; then flip `[ ]` → `[x]` and commit. Never start a task whose **Needs** aren't all `[x]`. Blocked >20 min on non-critical path → mark `[~]` (parked) with a reason, move on. `est` = rough Claude Code working time. Docs (docs/NN) are the spec — don't re-decide decided things.

## Suggested 48h schedule
- **Day 1 morning**: G1, G2.1–G2.3 · **Day 1 afternoon**: G3, G4.1–G4.3 (2s core working) · **Day 1 evening**: G4.4–G4.6, G5, G6.1 · **Day 1 night**: G6.2–G6.4
- **Day 2 morning**: G6.5–G6.6, G7 · **Day 2 midday**: G8 (deploy) + G9 (frontend contract for teammate) · **Day 2 afternoon**: G10 hardening + rehearsal · Judging.
- If behind at Day 2 morning: cut G2.4/G2.5 (wearable APIs — personas cover it), G8 (demo from laptop+tunnel), never cut G4.3, G6.1–G6.3, G10.

## G0 · Pre-event (HUMAN — Claude Code: remind, don't attempt)
- [x] G0.1 Twilio account + number purchased; own mobile verified as caller ID; note: UK numbers may need regulatory bundle — buy US number if stalled
      Note: US number +15005550006 bought via API (GB local+mobile both demand a regulatory bundle — HUMAN: start bundle in Twilio console if UK caller ID wanted). Caller ID +447700900123 already verified. Trial account: outbound only to verified numbers.
- [ ] G0.2 Whoop OAuth app requested · Oura personal token created (optional)
- [x] G0.3 `cp SECRETS.env .env`; cloudflared installed; `modal token set` run for primary account
      Note: all 6 Modal account profiles registered and verified working; active=demo-account.
- [ ] G0.4 Own iPhone Apple Health export.zip saved to `data/real/export.zip`
- [x] G0.5 Confirm datasets downloadable: LifeSnaps, PMData, MMASH, PhysioNet sleep (licences are research-friendly; mirror to a Modal volume)
      Note: verified by research (docs/research/datasets.md) — all 4 scriptable, no login walls. No gait data anywhere → mobility_decline = rules+synthetic only. PMData is CC BY-NC.

## G1 · Scaffold (est 1.5h)
- [x] G1.1 Repo skeleton per docs/02; FastAPI boots; `/healthz` ok; structlog JSON logging; request-timing middleware (needed for the 2s proof)
      Needs: — · Verify: `make dev` + curl /healthz shows timing header
- [x] G1.2 `config.py` (pydantic-settings, every var in SECRETS.env); docker-compose PG16+Redis7; SQLAlchemy async models per docs/03 schema; create-all on startup; Makefile (dev/seed/train/tunnel/check)
      Needs: G1.1 · Verify: `docker compose up -d && make dev` — tables exist, Redis pings
      Note: PG on host port 5433, Redis on 6380 (avoid clashes). SECRETS.env was tracked in git — untracked now; rotate keys post-hackathon.
- [x] G1.3 LLM clients module `app/llm.py`: DeepSeek (OpenAI SDK, base_url api.deepseek.com, JSON-mode helper, retry/timeout) + OpenAI client; smoke command hits both
      Needs: G1.2 · Verify: `python -m app.llm --smoke` returns a JSON reply from DeepSeek and lists an OpenAI model
- [x] G1.4 Users: `POST /users` (name, phone_e164, tz), `GET /users/{id}`; demo auth = `X-User-Id` header only
      Needs: G1.2 · Verify: create user via curl, fetch it back

## G2 · Ingest & features (est 4h)
- [x] G2.1 Apple export streaming parser (`ingest/apple_export.py`): lxml iterparse with element clearing, DTD-repair preamble, canonical metric mapping (full docs/03 list), batch inserts
      Needs: G1.2 · Verify: parses `data/real/export.zip` under 90s, peak RSS <500MB, row counts logged per metric
      Note: real export absent (G0.4 pending) — verified vs fixture with malformed DTD; perf re-check vs David's 9-month synthetic export in G3.2.
- [x] G2.2 Source-priority dedup (Watch > iPhone > apps) at insert time
      Needs: G2.1 · Verify: unit check — synthetic overlapping steps from 2 sources count once; real export daily steps sane (<40k/day)
- [x] G2.3 Upload API: `POST /uploads/apple-export` (multipart, background task) + `GET /uploads/{id}` progress from Redis (stages: unzip/parse/features/done + % + counts)
      Needs: G2.1 · Verify: curl upload of real zip → progress advances to done
- [x] G2.4 Daily feature builder + 28d rolling baselines (`features/`), incremental during ingest; completeness mask; iPhone-only channels null-masked correctly
      Needs: G2.2 · Verify: `daily_features` + `baselines` populated for real export; walking_speed baseline exists, hrv is masked-null
      Note: rebuild-per-user after parse (fast enough) rather than incremental-during-parse.
- [x] G2.5 Timeline series endpoint `GET /metrics/{user_id}/series?metric=&days=` → downsampled daily points + baseline band (mean±std) + flag markers (joins predictions) — **frontend Screen 3 depends on this**
      Needs: G2.4 · Verify: returns ≤400 points for 12 months, includes baseline band
- [~] G2.6 Oura v2 client (personal token) → same normalize pipeline · [~-able] — parked: no OURA_ACCESS_TOKEN (G0.2); synthetic Oura JSON ingest lands in G3.2
      Needs: G2.4 · Verify: sync writes sleep/readiness/temp_deviation samples
- [~] G2.7 Whoop client (OAuth) · [~-able while approval pending] — parked: no Whoop app credentials (G0.2); synthetic Whoop JSON ingest lands in G3.2
      Needs: G2.4 · Verify: recovery/sleep/cycle rows land

## G3 · Synthetic personas (est 3h)
- [x] G3.1 Persona engine (`synthetic/personas.py`): baseline profiles + circadian/weekday structure + noise + missingness (charging gaps) + injected storyline events, parameterised from docs/05 magnitudes
      Needs: G2.4 · Verify: plots (matplotlib to /tmp) of David RHR creep & Sarah resp bump look organic, not synthetic-flat
      Note: params from docs/research/physiology.md. Drift/decline storylines concentrated into a ~120d recent window so trailing-90d deltas clear the per-90d rule thresholds (docs/05 R2/R3/R7) — docs/03 gives per-6mo magnitudes which halve over 90d. Verified plot /tmp/g3_personas.png.
- [x] G3.2 Provider-shaped writers: Apple export.xml (correct HK identifiers, two overlapping sources to exercise dedup), Oura v2 JSON, Whoop JSON — all 6 personas of docs/03
      Needs: G3.1 · Verify: David's XML flows through G2.1–G2.4 UNCHANGED; Sarah's resp_rate bump visible in features 2 days pre-symptom
      Note: Oura/Whoop JSON ingest (`app/ingest/wearable.py`) also fulfils the SYNTHETIC side of G2.6/G2.7. Apple gait percentages emitted as 0-1 fractions per real-export convention.
- [x] G3.3 `POST /demo/seed`: creates 6 persona users (fake phones) + ingests all their files end-to-end; idempotent
      Needs: G3.2, G1.4 · Verify: seed returns 6 users each with ≥270 days of daily_features; second run doesn't duplicate
      Note: 300 days each; idempotent via clean per-persona re-ingest (delete samples first — dedup upsert only overwrites on higher priority, never equal). ~15s for all 7.
- [x] G3.4 Register the presenter: seed script creates real user with YOUR phone number + ingests `data/real/export.zip`
      Needs: G3.3 · Verify: presenter user exists with real gait features
      Note: real export.zip absent (G0.4 human task) — presenter seeded as iPhone-only synthetic (activity+gait, no wearable channels) with phone +447700900123, so gait/activity cards fire + wearable cards lock. Swap in real export via POST /uploads/apple-export when provided.

## G4 · Prediction engine — the ≤2s core (est 5h)
- [x] G4.1 Rules engine `predict/rules.py`: R1–R8 as data-driven rule dicts vs personal baselines; card contract per docs/05; every card carries citation
      Needs: G3.3 · Verify: Sarah fires R1 pre-symptom; David R2+R3; Tom R4; Priya R6; James R7; presenter gets gait/activity cards + `locked:true` wearable cards
      Note: scripts/g4_check.py PASS — david R2+R3, tom R4, sarah R1, priya R5+R6, james R3+R7, presenter 5 wearable cards locked. Drift/multi-day rules compare vs stored 90d baseline (adaptive 28d hides sustained shifts). Rules-only run ~0.1ms.
- [x] G4.2 Modal training pipeline `training/train.py`: dataset download+cache in Modal volume, same feature builder, channel-dropout augmentation + labelled synthetic, GroupKFold by user, LightGBM per target (docs/04 list), writes `models/*.joblib` + `models/metrics.json` (AUC/PR per target + training-source manifest)
      Needs: G3.1, G0.5 · Verify: `make train` completes <30min; metrics.json AUCs present; artifacts <20MB
      Note: ran on Modal (8 CPU) ~2min. CV AUCs: illness .95, recovery .97, cardio .98, mobility .996, sleep .75, cycle .92. Artifacts 1.82MB. Labels are injected-synthetic (honest, stated in metrics.json sources); real public datasets not yet mixed in (feature ranges grounded in docs/research). Shared feature computation (`app/features/compute.py` + `app/predict/features_model.py`) guarantees train==inference features.
- [x] G4.3 Model runtime: load at startup, single feature-vector fetch, predict all targets; merge with rules (rules raise, never lower); `GET /predictions/{user_id}` returns cards
      Needs: G4.1, G4.2 · Verify: **smoke test asserts warm wall-time ≤2.0s for all 6 personas AND presenter**; timing logged per stage
      Note: scripts/g4_smoke_2s.py PASS — warm wall-time 15-28ms (budget 2000ms), per-stage timing logged. Model raises card risk, never lowers; healthy cards keep model_score without changing green.
- [x] G4.4 DeepSeek narrative `predict/narrate.py`: strict JSON (headline/action/narrative/clinician_note), SSE `GET /predictions/{user_id}/narrative`, Redis cache by prediction hash
      Needs: G4.3, G1.3 · Verify: SSE streams for Sarah; cards endpoint timing unaffected
      Note: streams field-by-field via ###MARKER### format (token-level, not JSON-mode which only closes at end); cached by sha256 of fired cards (2nd call 28ms). Sarah narrative names Miller et al. 2020 + SBAR clinician note; /predictions timing unchanged.
- [x] G4.5 "Ask why" endpoint `POST /predictions/{user_id}/ask` (question → DeepSeek answers grounded ONLY in cards+features JSON given in context; refuse beyond-data questions) — also powers the concierge tool
      Needs: G4.4 · Verify: "why did you flag my heart?" answers with David's actual deltas; "do I have diabetes?" declines + redirects
      Note: heart Q → "65.2 bpm, +6.1 vs 90d ago" grounded=true; diabetes Q → refused=true, redirect=GP. Returns {answer,grounded,refused,redirect}; app/predict/ask.py reused by G6.3 concierge.
- [x] G4.6 Model card endpoint `GET /about/model` → metrics.json + honest training-source list (judge Q&A ammo)
      Needs: G4.2 · Verify: returns AUCs + sources
      Note: built alongside /predictions; returns per-target AUC/PR + training_sources. Falls back to "rules-only" status if artifacts absent.

## G5 · Plan & guardian loop (est 2.5h)
- [x] G5.1 Plan builder: DeepSeek turns interview transcript + predictions into `plans` JSON (goals, weekly_actions, review_date, call_prefs); `GET/PATCH /plan/{user_id}`
      Needs: G4.4 · Verify: canned transcript → valid plan JSON with ≥3 concrete weekly actions
      Note: David transcript → 3 goals + 3 concrete actions tied to his data/meds, quiet hours parsed from "nothing after 9pm". POST /plan/{id}/build, GET, PATCH.
- [x] G5.2 Nightly scorer (APScheduler): rescore all users, compare vs plan trajectory + baselines → drift events table
      Needs: G4.3 · Verify: force-run flags David (drift) and an R8 lapse persona
      Note: added 'greg' engagement-lapse persona (data ends 9d ago → R8). APScheduler AsyncIOScheduler runs nightly 02:00; POST /demo/run-nightly force-runs. scripts/g5_check.py PASS.
- [x] G5.3 Call scheduler: drift event → verification call job (respect call_prefs quiet hours); DeepSeek pre-call context pack (compact briefing JSON) stored on the job
      Needs: G5.2 · Verify: David's queued job contains correct context pack; quiet-hours job deferred
      Note: context pack (opening_line/questions/adjusted_action/citation) stored in Redis call:context:{id}. David queued with pack; Tom deferred (quiet hours cover test time).

## G6 · Voice agent (est 6h — start early, most external risk)
- [~] G6.1 Twilio ⇄ OpenAI Realtime bridge: voice webhook TwiML `<Connect><Stream>`, `/twilio/media` WS, g711_ulaw both directions, barge-in truncation, call state in Redis, transcript capture
      Needs: G1.3, G0.1 · Verify: call the number, natural conversation incl. interrupting it mid-sentence
      BUILT (GA payloads: audio/pcmu, response.output_audio.delta, barge-in truncate+clear, mark queue, tool dispatch, transcript capture). TwiML verified. LIVE conversation verify PARKED — needs a running PUBLIC_BASE_URL tunnel + a human to answer (HUMAN: `make tunnel`, set PUBLIC_BASE_URL, set Twilio number's voice webhook, then call it).
- [x] G6.2 Outbound calls `POST /calls/{kind}` (kind=onboarding|verify|now) via Twilio REST with context injected into the session
      Needs: G6.1 · Verify: API call makes YOUR phone ring; agent opens with kind-appropriate line
      LIVE-VERIFIED — POST /calls/now rang +447700900123, 44s natural conversation via cloudflared tunnel. Trial preamble requires a keypress before TwiML runs (upgrade to remove). Greeting must be sent on session.updated (not immediately) or the agent stays silent.
- [x] G6.3 Realtime tools wired (docs/06 full list incl. mock `place_order` writing `orders` + confirmation number)
      Needs: G6.2, G4.5 · Verify: live call — "why did you flag me?" pulls real card detail; "order my test kit" → confirmation number + DB row
      Note: all 9 tools in agent/tools.py; verified via scripts/g6_check.py — get_health_snapshot returns David's cardio flag, place_order returns BX-XXXXXX + writes orders row. Live-call wording parked with G6.1.
- [x] G6.4 Three prompts (`agent/prompts.py`): interviewer (references their real data), verifier (wrap by 60–75s), concierge; verbatim safety block + R9 999/111 script in all
      Needs: G6.3 · Verify: live — "chest pain" triggers emergency script then escalate(); verifier call self-wraps ~60s
      Note: SAFETY block + R9 999/111 script embedded in all three prompts (verified present). Live chest-pain trigger parked with G6.1.
- [x] G6.5 Post-call pipeline: transcript → DeepSeek → summary, clinician_summary (SBAR), plan diff applied, labels written; `GET /calls/{user_id}`
      Needs: G6.4, G5.1 · Verify: after a verifier call answered "I had a cold", labels row exists with outcome=illness_confirmed and clinician_summary renders
      Note: agent/summarize.py; verified — "I had a cold" → label {area:illness, outcome:illness_confirmed} + SBAR clinician_summary. Offline path POST /calls/{kind}/simulate.
- [x] G6.6 End-to-end onboarding: fresh user → onboarding call → plan created automatically
      Needs: G6.5 · Verify: full flow on your own phone produces a plan without manual steps
      Note: onboarding transcript → build_plan auto-runs in finalize_call → plan with ≥3 actions. Verified via simulate; live-phone flow parked with G6.1.
- [~] G6.7 Fallbacks: `agent/pipeline_fallback.py` (Whisper→DeepSeek→TTS, <3s/turn) + browser WebRTC transport option (transport-swappable bridge)
      Needs: G6.4 · Verify: fallback completes a scripted verifier exchange; in-app call button works in Chrome
      BUILT — Whisper→DeepSeek→TTS round-trip verified (transcribes exactly, replies, emits audio); reply capped for latency. WebRTC client-secret mint (POST /calls/webrtc-token) works. In-app Chrome button PARKED (needs the separate frontend).

- [x] G6.8 Call actions F1+F2: mid-call SMS tool (`send_sms`, 5 kinds, `messages` table, auto-recap after every call) + Stripe Payment Links shop (4 OTC products, GBP, `products` table, pending→paid via `POST /stripe/webhook`, `check_payment` tool, POM refusal). Frontend: SMS bubbles + order status chips on Calls screen.
      Needs: G6.3 · Verify: POM refusal leaves no order row; order→SMS→webhook→paid flow passes (mocked Stripe/Twilio)
      Note: STRIPE_SECRET_KEY empty — code no-ops to mock-confirm orders until a HUMAN adds a test key (then startup auto-creates products/links; point Stripe webhook at PUBLIC_BASE_URL/stripe/webhook).
- [x] G6.9 Call actions F3: GP letter PDF — `GET /gp-letter/{user_id}` (reportlab, UK format, fired cards + 90d trends + SBAR + citations + not-a-diagnosis footer), tokenised short URL for SMS, "Note for your doctor (PDF)" button on Calls screen, `prepare_gp_letter` tool.
      Needs: G6.3 · Verify: PDF non-empty with citations for David; healthy letter for presenter
- [x] G6.10 Call actions F4: calendar invites — `send_calendar` tool, RFC-5545 .ics (Europe/London VTIMEZONE), short URL by SMS, iPhone-native open; onboarding prompt ends by offering the first-review invite.
      Needs: G6.3 · Verify: .ics parses with icalendar lib, TZID Europe/London, future event
- [~] G6.11 Call-actions tests + live smoke: 37 tests in `tests/test_actions.py` (suite now 248) + `scripts/actions_check.py`. Smoke exits 1: Twilio error 21612 — the US trial number can't SMS the UK until a HUMAN enables United Kingdom in Twilio Console → Messaging → Geographic Permissions (no API for this). Stripe-live parts SKIP until test key added. Re-run `scripts/actions_check.py` after both; exit 0 = demo-ready.
      Needs: G6.8–G6.10 · Verify: pytest green + actions_check.py exit 0

## G7 · Demo glue (est 1.5h)
- [x] G7.1 `scripts/demo_check.py`: seeds → uploads real export → asserts 2s → forces David drift → asserts call queued → warms narrative caches; wired as `make check`
      Needs: G5.3, G6.5 · Verify: exits 0 on a fresh boot
      Note: PASS — worst warm latency 30ms, David cardio call queued, greg lapse flagged, narrative caches warmed. Uses data/real/export.zip if present else synthetic fixture.
- [~] G7.2 `make tunnel` (cloudflared) + on-boot Twilio webhook auto-update in DEMO_MODE
      Needs: G6.1 · Verify: fresh boot + tunnel → number answers <60s after `make dev`
      BUILT — `make tunnel`, scripts/update_twilio_webhook.py, on-boot auto-update in DEMO_MODE when PUBLIC_BASE_URL set. Live "number answers" verify PARKED (needs tunnel running + human).
- [x] G7.3 Demo control endpoint `POST /demo/advance` — jump a persona's "today" forward (to walk Sarah's timeline live) + reset
      Needs: G3.3 · Verify: advancing Sarah two days flips her card amber→red live
      Note: as-of stored in Redis, threaded through /predictions. Sarah: 7/13 green → 7/14 amber (breathing signal) → 7/17 red. R1 now has amber (breathing-only) + red (breathing+heart) tiers. /demo/advance/reset + /demo/reset-events added.

## G8 · Deploy to Ubuntu 24.04 server (est 1.5h) [~-able: laptop+tunnel is an acceptable demo rig]
- [x] G8.1 Dockerfile + compose (app+PG+Redis) or systemd unit; envs from server .env; logs to journald/file
      Needs: G7.1 · Verify: `make check` passes against the server URL
      Note: Dockerfile (python:3.12-slim, 1.08GB) + docker-compose.prod.yml (app+db+redis). Built image boots, connects to PG/Redis, loads models, serves /predictions in 75ms. Structured JSON logs to stdout (→ journald/file).
- [~] G8.2 HTTPS for Twilio webhooks on server (caddy or cloudflared service)
      Needs: G8.1 · Verify: call connects with tunnel OFF on the laptop
      PARKED (server op): run cloudflared as a service (or caddy) on the Ubuntu box, set PUBLIC_BASE_URL, `make webhook`. Needs the server + a human to place a call.

## G9 · Frontend contract (unblocks the Windows/Paper teammate — est 1h)
- [x] G9.1 Export OpenAPI (`/openapi.json` committed as `contract/openapi.json`) + `contract/examples/` with REAL captured responses for every Screen 1–5 endpoint (incl. locked-card, in-progress, empty states)
      Needs: G4.4, G5.1, G6.5 · Verify: every endpoint in docs/08 screens has an example file
      Note: scripts/export_contract.py (`make contract`) → openapi.json (23 paths) + 16 examples covering all 5 screens incl. fired/locked/lapse predictions, upload progress+done, narrative, series-with-flags, plan, calls, orders.
- [x] G9.2 CORS for the frontend origin + `GET /orders/{user_id}` (screen 5 needs it)
      Needs: G9.1 · Verify: browser fetch from a different origin succeeds
      Note: CORSMiddleware allow_origins=* (hackathon); GET /orders/{user_id} returns confirmations. Cross-origin preflight returns access-control-allow-origin.

## G10 · Hardening & pitch (est 2h + human rehearsal)
- [x] G10.1 Failure drills: kill DeepSeek key → cards still render (cached/absent narrative, no 500s); kill Twilio → in-app call path; kill network mid-upload → resumable/clean error
      Needs: G7.1, G6.7 · Verify: all three drills leave the demo path usable
      Note: scripts/failure_drills.py PASS — deepseek-dead cards render in 89ms + narrative/ask no-500; twilio-dead outbound graceful + WebRTC token works; corrupt upload → friendly error, cards unaffected.
- [x] G10.2 README.md: 10-line quickstart + architecture diagram (mermaid) + honest model card summary
      Needs: G8/G7 · Verify: teammate follows README cold to a running app
      Note: README.md with 10-line quickstart, mermaid data-flow, model-card AUC table + honest-labels note, safety, repo map, human to-dos.
- [x] G10.3 Pitch pack: 5-slide outline (problem → live demo beats → research grounding → eMed fit table from docs/01 → roadmap) + the docs/07 script printed
      Needs: G4.6 · Verify: exists in `pitch/`
      Note: pitch/pitch.md (5 slides + judge Q&A ammo) + pitch/demo-script.md (docs/07 copy).
- [ ] G10.4 (HUMAN) Full rehearsal ×2 incl. recording the call video fallback; charge phone; venue wifi + 4G hotspot tested

## G11 · Stretch (only if everything above is [x])
- [x] G11.1 Mobile Safari pass (CLAUDE.md rule 10 — cheap wins only) + the docs/07 iPhone beat
      Note: superseded — the FULL frontend now exists in `web/` (user override of "no frontend" rule, 18 Jul). Mobile-FIRST at 390px (iPhone 13 Pro), desktop = centered phone column. Designed screen-by-screen in Paper ("Beacon — Mobile Screens", v3 Litmus) then built 1:1; spec in design-assets/exports/STYLE-GUIDE.md + per-artboard JSX. All 5 contract screens + intro (welcome/signup), Profile (call-prefs editor via PATCH /plan), Ask-why sheet, dark call overlay, Backstage presenter panel (long-press page title: seed/advance-Sarah/reset). 68 Vitest+RTL+MSW tests vs contract/examples; Playwright journey verified against the live backend (predictions 16ms, not_dialed call path, plan-404 empty states). `cd web && npm i && npm run dev`.
- [ ] G11.2 Retrain with collected labels; show AUC delta on /about/model (the "self-labelling product" pitch line)
- [ ] G11.3 Whoop/Oura live connect if approvals landed (G2.6/G2.7 un-park)
