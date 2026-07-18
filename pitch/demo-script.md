# 07 · Demo Plan (build backwards from this)

## The 90-second moment (judging: demo quality)
1. (0–15s) "Everyone's phone already records this. Nobody reads it." → upload the presenter's REAL Apple Health export.zip live.
2. (15–30s) Prediction cards appear **within 2 seconds** of parse completion — point at the timer. One card cites its research paper on screen.
3. (30–45s) Switch to persona "Sarah": show the illness flag firing 2 days before her symptom day on the timeline. "We saw it before she felt it."
4. (45–75s) **The phone rings on stage.** Speaker (or a judge) answers on speakerphone: the 60-second verification call — agent states the drift, asks one question, adjusts the plan, hangs up. Show the auto-generated clinician summary appear.
5. (75–90s) Call the number BACK live: ask "why did you flag me?" and "order my test kit" → confirmation number appears. Close: "A health guardian that reads your data, calls you when it matters, and answers when you call — built on published research, with a clinician always in the loop."

## Optional iPhone beat (only if the responsive build came free)
After step 5, hold up the iPhone: same app in Safari — export uploaded from the phone itself, and it's the same phone the guardian just called. One sentence: "the whole thing lives where your data lives." Skip without hesitation if mobile layout is rough — the laptop demo carries the pitch alone.

## Precompute / rehearse list
- Presenter's own export parsed once beforehand (live upload re-parses but cache warm).
- Personas seeded (`POST /demo/seed`); Sarah's timeline screenshot as backup.
- Twilio number verified working on venue wifi + 4G hotspot fallback; cloudflared tunnel scripted (`make tunnel`).
- Canned narrative cache if DeepSeek is slow on stage (Redis cache keyed by prediction hash — legitimate caching, same content).
- Fallback chain: Twilio fails → in-app WebRTC call; Realtime fails → Whisper→DeepSeek→TTS pipeline pre-built as `agent/pipeline_fallback.py` (2–3s latency, still demos); network dies → recorded call video (record during rehearsal).

## Judge Q&A prep (have answers in the app, not slides)
- "Is the model real?" → show `models/metrics.json` AUCs + training sources (public datasets + labelled synthetic augmentation, stated honestly).
- "Hallucinations?" → predictions only from model+rules; LLM explains, never invents (show the merge contract).
- "Safety?" → trigger R9 live on request: say "chest pain" to the agent → it does the 999 script.
- "Business fit?" → maps to eMed's five prompts (docs/01 table); clinician_summary = their async-clinical-team ask; R8 = their adherence economics.
