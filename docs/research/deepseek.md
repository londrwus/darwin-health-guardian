# DeepSeek API — Research Notes (as of 2026-07-17)

Text-reasoning layer for Beacon. DeepSeek handles ALL text reasoning (prediction
narratives, plans, call summaries, interview analysis). It has **no voice** — never
route audio to it (OpenAI Realtime + Whisper own voice per CLAUDE.md rule 4).

Primary source: official docs at <https://api-docs.deepseek.com/>. Everything below
that isn't from the official docs is flagged.

---

## 0. TL;DR for coding

```python
from openai import AsyncOpenAI  # DeepSeek is OpenAI-SDK drop-in
client = AsyncOpenAI(
    api_key=settings.DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com",   # NO /v1 needed (see §2)
    timeout=60.0,                          # see §9
    max_retries=0,                         # do our own backoff (see §9)
)

resp = await client.chat.completions.create(
    model="deepseek-chat",                 # WORKS during hackathon; see WARNING below
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT_WITH_WORD_json_AND_EXAMPLE},
        {"role": "user", "content": user_msg},
    ],
    response_format={"type": "json_object"},  # JSON mode (see §3)
    temperature=0.2,                          # low, per docs/04
    max_tokens=1024,                          # cap to avoid whitespace runaway (see §3)
    stream=True,                              # SSE streaming works WITH JSON mode (see §7)
)
```

> **WARNING (model name):** CLAUDE.md rule 4 and docs/04 mandate `deepseek-chat`.
> This name is a **legacy compatibility alias that is retired on 2026-07-24 15:59 UTC**
> — exactly ONE WEEK after the hackathon (17 July). It works fine during the event,
> but any deployment/demo after 24 July will return an error with **no fallback**.
> Recommended: use `deepseek-v4-flash` (the alias's real target) so nothing breaks
> post-hackathon. See §1.

---

## 1. Model names & the July-2026 rename (IMPORTANT)

DeepSeek's current generation is **V4** (open-weight MoE, MIT license). There are two
production models plus two legacy aliases.

| Model id | Params (total / active) | Role | Notes |
|---|---|---|---|
| `deepseek-v4-flash` | 284B / 13B | Fast, cheap default — chat, summaries, extraction, high-volume | ~83 tok/s; 79% SWE-bench (3rd-party) |
| `deepseek-v4-pro` | 1.6T / 49B | Heavy reasoning / agentic / hard math | 80.6% SWE-bench, Codeforces 3206 (3rd-party) |
| `deepseek-chat` | *(alias)* | → **non-thinking mode of `deepseek-v4-flash`** | **DEPRECATED 2026-07-24 15:59 UTC** |
| `deepseek-reasoner` | *(alias)* | → **thinking mode of `deepseek-v4-flash`** | **DEPRECATED 2026-07-24 15:59 UTC** |

Key facts (official pricing/deprecation notice):
- The pricing page states verbatim: *"The model names `deepseek-chat` and
  `deepseek-reasoner` will be deprecated on 2026/07/24 15:59 UTC."* After that they
  error with no fallback.
- **Gotcha:** `deepseek-reasoner` routes to Flash-tier reasoning, **NOT Pro**. If you
  actually want strong reasoning you must explicitly pass `deepseek-v4-pro`. The alias
  does not upgrade you. (Beacon's narrate.py wants cheap+fast → Flash is correct anyway.)
- Both V4 models support **thinking (default) and non-thinking modes**, JSON output, and
  tool calls. Both have **1M context** and **384K max output**.

For Beacon: `deepseek-v4-flash` is the right model everywhere (narratives, summaries,
interview analysis). Only reach for `deepseek-v4-pro` if a specific task needs deep
multi-step reasoning and can tolerate ~12× cost + higher latency.

Migration is a one-line change (swap the model string); base URL, auth, and request
format are unchanged.

Sources: <https://api-docs.deepseek.com/quick_start/pricing/> ·
<https://www.nxcode.io/resources/news/deepseek-api-pricing-complete-guide-2026> ·
<https://www.tldl.io/resources/deepseek-api-pricing>

---

## 2. OpenAI-SDK compatibility

- DeepSeek is **drop-in compatible with the OpenAI ChatCompletions format**. Use the
  official `openai` Python SDK, set `base_url` + `api_key`, done. Streaming, tool
  calling, and JSON mode all behave as with OpenAI.
- **Base URL:** `https://api.deepseek.com` (OpenAI-compatible). You may also use
  `https://api.deepseek.com/v1` — the `/v1` is a compatibility path and has **no
  relation to model version**. Either works; prefer the bare host.
- **Also available:** an Anthropic-Messages-compatible endpoint at
  `https://api.deepseek.com/anthropic` (not needed for us — we use the OpenAI SDK).
- Endpoint path: `POST /chat/completions`.
- Auth: `Authorization: Bearer <DEEPSEEK_API_KEY>` (the SDK handles this).

Sources: <https://api-docs.deepseek.com/> ·
<https://www.morphllm.com/deepseek-api>

---

## 3. JSON output mode (`response_format: {"type": "json_object"}`)

This is what docs/04 `predict/narrate.py` relies on. Official rules:

1. **Set** `response_format={"type": "json_object"}`.
2. **The word "json" MUST appear** in the system or user prompt — *and* you must
   include a concrete **example of the desired JSON shape** in the prompt. This is not
   optional; it's required for reliable valid JSON.
3. **Set `max_tokens` sensibly** to stop the JSON string being truncated mid-output.
4. **Empty-content quirk (official, still open):** *"When using the JSON Output feature,
   the API may occasionally return empty content."* DeepSeek says it's being optimized;
   the documented workaround is to modify the prompt. → Mitigation in §8.
5. **Whitespace-runaway quirk (official):** if you enable JSON mode but do NOT actually
   instruct the model to produce JSON, it can emit a long stream of whitespace until it
   hits the token limit. Always instruct + give an example + cap `max_tokens`.

**Schema enforcement / structured outputs:**
- The Create-Chat-Completion reference documents `response_format.type` as only
  **`text`** or **`json_object`**. There is **no native `json_schema` strict
  structured-output mode** on the DeepSeek endpoint (unlike OpenAI's
  `response_format: {"type":"json_schema", strict:true}`). Schema conformance comes from
  your prompt + example, not server enforcement.
- (Third-party gateways like DeepInfra expose a `json_schema` strict mode, but that is
  provider-specific, not native DeepSeek. Don't rely on it against `api.deepseek.com`.)

**Function / tool calling** (separate from JSON mode):
- Supported: tools returned as `tool_calls` with structured arguments.
- There is a **beta strict tool-calling mode** (`strict: true` on the tool) that
  validates arguments against a supported JSON Schema. Use tool calling for the voice
  agent's tools (docs/06); use plain JSON mode for one-shot narrate extraction.
- Rule of thumb from docs: JSON mode for one-shot extraction; function calling for
  agents/enums/typed signatures.

Sources: <https://api-docs.deepseek.com/guides/json_mode/> ·
<https://deepseekai.guide/api/deepseek-api-json-mode/> ·
<https://docs.deepinfra.com/chat/structured-outputs>

---

## 4. Context window & max output tokens

| | Value |
|---|---|
| Context window (both V4 models) | **1,000,000 tokens (1M)** |
| Max output tokens | **384,000 (384K)** |

For Beacon's narrate output (~4 short fields) keep `max_tokens` small, e.g. **512–1024**,
to bound latency and avoid whitespace runaway.

Source: <https://api-docs.deepseek.com/quick_start/pricing/>

---

## 5. Pricing (per 1M tokens, USD)

| Model | Input (cache miss) | Input (cache hit) | Output |
|---|---|---|---|
| `deepseek-v4-flash` | **$0.14** | **$0.0028** *(3rd-party; official page currently lists $0.14)* | **$0.28** |
| `deepseek-v4-pro` | **$0.435** | *(promo-dependent)* | **$0.87** |

Notes:
- Official pricing page lists Flash **$0.14 in / $0.28 out**, Pro **$0.435 in / $0.87
  out**. (Cache-hit rate on the official page currently shows equal to cache-miss;
  third-party trackers report a discounted cache-hit of ~$0.0028/M for Flash — treat
  cache-hit numbers as approximate.)
- **Context caching is automatic** — shared prompt prefixes are reused and billed
  cheaper. Response usage exposes `prompt_cache_hit_tokens` / `prompt_cache_miss_tokens`.
  Beacon puts a big fixed system prompt (+ JSON example) on every narrate call → keep
  that prefix byte-identical so caching kicks in.
- `deepseek-v4-pro` had/has a launch promo (up to 75% off) with shifting end dates; the
  $0.435/$0.87 figures are the intended steady-state. Verify at the pricing page before
  quoting numbers.
- **New accounts get 5M free tokens** on registration, no card required.
- Beacon is tiny-volume (a demo) → cost is negligible regardless. Use Flash.

Sources: <https://api-docs.deepseek.com/quick_start/pricing/> ·
<https://www.cloudzero.com/blog/deepseek-pricing/> ·
<https://deepseek.ai/pricing>

---

## 6. Rate limits

- DeepSeek limits by **concurrency (simultaneous in-flight requests)**, not RPM/TPM.
  - `deepseek-v4-flash`: **2,500** concurrent
  - `deepseek-v4-pro`: **500** concurrent
- Exceeding concurrency → **HTTP 429**.
- Limits are **dynamically adjustable**: you can request a capacity expansion (no extra
  cost). The optional `user_id` param gives per-user isolation with its own cap.
- These caps are far beyond anything the hackathon demo will hit.

Source: <https://api-docs.deepseek.com/quick_start/rate_limit/>

---

## 7. Streaming (SSE) + does it work WITH JSON mode?

- **Yes — SSE streaming and JSON mode work simultaneously.** Set `stream: true` and
  `response_format={"type":"json_object"}` together. This is exactly Beacon's narrate
  path (stream JSON fields in after the ≤2s model/rules render).
- Streaming details: `Content-Type: text/event-stream`; server pushes `data:` chunks,
  each a JSON object where `choices[0].delta.content` carries the new token text; ends
  with `data: [DONE]`. Append deltas (don't replace a buffer).
- **Thinking mode + streaming:** if thinking is enabled, chunks may carry a separate
  `delta.reasoning_content` field (the reasoning trace) BEFORE `delta.content` (the final
  answer). **Parse the JSON only from `content`; ignore `reasoning_content`.** For
  Beacon's Flash-non-thinking path (`deepseek-chat` alias) you generally won't get
  `reasoning_content`, but guard for it anyway.
- **Streaming a JSON object caveat:** you receive partial JSON until `[DONE]`. You can
  either (a) accumulate the full string then `json.loads` once complete, or (b) use a
  streaming/partial-JSON parser to reveal fields progressively. For narrate's 4 fields,
  option (a) is simplest and still feels instant.
- Under load the server sends **SSE keep-alive comment lines** (empty `: ` lines) for
  streaming requests, and empty lines for non-streaming. If inference hasn't started
  after **10 minutes** the server closes the connection.

Sources: <https://deepseekai.guide/api/deepseek-api-streaming/> ·
<https://api-docs.deepseek.com/guides/json_mode/>

---

## 8. Known quirks & mitigations

1. **Empty content in JSON mode (official, still open).** Occasionally `content` comes
   back empty even with valid config.
   - Mitigation: (a) always include the word "json" + a JSON example in the prompt;
     (b) detect empty/blank `content` and **retry once** (usually succeeds — it's
     non-deterministic); (c) have a hard-coded fallback narrative so the demo path never
     shows a blank card (CLAUDE.md rule 1: graceful failure on demo path).
2. **Whitespace runaway** if JSON mode is on but the prompt doesn't ask for JSON → cap
   `max_tokens` and always instruct/example.
3. **`reasoning_content` leakage** when thinking mode is on — never parse it as the
   answer; only `content` holds the JSON.
4. **Legacy alias retirement 2026-07-24** — see §1 WARNING. Prefer `deepseek-v4-flash`.
5. **No native `json_schema` strict mode** — validate the parsed JSON yourself
   (pydantic) after `json.loads`.
6. **Model can wrap JSON in prose despite JSON mode** rarely; validate + retry. A robust
   parser (strip ```json fences, find first `{`…last `}`) is cheap insurance.

Sources: <https://api-docs.deepseek.com/guides/json_mode/> ·
<https://api-docs.deepseek.com/quick_start/error_codes/>

---

## 9. Latency, retries, timeouts

**Typical latency (3rd-party benchmarks, treat as rough):**
- Flash output speed ~**83 tok/s**. For narrate's ~200–400 output tokens that's roughly
  **2.5–5s** to full completion, but **first token** arrives quickly — which is why
  narrate STREAMS and is explicitly OFF the ≤2s critical path (docs/04: model + rules
  render in ≤2s; LLM streams in after, non-blocking).
- Thinking/`deepseek-v4-pro` adds reasoning-trace latency before the answer — avoid on
  any latency-sensitive path.

**Error codes (for retry logic):**

| HTTP | Meaning | Action |
|---|---|---|
| 400 | Bad request body | Fix request; do NOT retry blindly |
| 401 | Bad API key | Fix key; no retry |
| 402 | Insufficient balance | Top up; no retry |
| 422 | Invalid params | Fix params; no retry |
| 429 | Rate/concurrency limit | Back off + retry; or fall back |
| 500 | Server error | Wait + retry |
| 503 | Server overloaded | Brief wait + retry |

**Recommended settings for Beacon:**
- **Timeout:** ~**60s** total for streaming narrate (connection can idle under load);
  for any blocking/non-stream call keep **20–30s**. Set an explicit connect timeout
  (~10s).
- **Retries:** disable the SDK's built-in retry (`max_retries=0`) and do our own:
  **retry only on 429 / 500 / 503 / network / empty-content**, max **2 attempts**,
  exponential backoff with jitter (e.g. 0.5s, 1.5s). Do **not** retry 400/401/402/422.
- **Demo safety:** wrap every DeepSeek call; on final failure return a pre-written
  fallback narrative/summary so the demo never blocks or shows an error (CLAUDE.md r1).
- **Caching:** keep the system prompt prefix identical across calls to hit context cache.

Source: <https://api-docs.deepseek.com/quick_start/error_codes/> ·
<https://api-docs.deepseek.com/quick_start/rate_limit/>

---

## 10. Temperature guidance

- DeepSeek historically documents recommended temperatures by use case (coding/math
  ~0.0, data analysis ~1.0, general conversation/translation ~1.3, creative ~1.5) and
  in the past applied an internal temperature mapping for `deepseek-chat`. The official
  current V4 docs I fetched did NOT restate a mapping table, and the quickstart uses
  `reasoning_effort` rather than temperature. **Treat any specific mapping as
  unverified.**
- For Beacon: docs/04 says temperature **low**. Use **0.1–0.3** for narrate/summary/
  extraction (deterministic, factual, no invented risks). This is safe regardless of any
  internal mapping.

Source (recommended-temperature table, older docs): <https://api-docs.deepseek.com/>

---

## 11. Reasoning / thinking mode (reference)

- Enable via `thinking={"type":"enabled"}` and/or `reasoning_effort` (e.g. `"high"`) on
  V4 models, or use the `deepseek-reasoner` alias (= Flash thinking).
- When enabled, responses expose a **`reasoning_content`** field separate from
  `content`. Parse answers from `content` only.
- **Beacon should keep thinking OFF** for narrate (latency + the empty/whitespace and
  reasoning-leak quirks add risk for little benefit on a constrained JSON task). Use
  plain non-thinking Flash.

Source: <https://api-docs.deepseek.com/guides/reasoning_model/> (partial;
details on unsupported params in reasoning mode were not fully documented on the fetched
page — verify in the live API reference if we ever enable it).
