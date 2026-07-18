"""DeepSeek narrative layer (docs/04 §3). Turns model scores + fired rules + recent
features into plain-English headline/action/narrative/clinician_note. Streams over
SSE so cards render first and prose fills in after; cached in Redis by a hash of the
fired cards so the same picture yields the same words (legit caching, docs/07).

DeepSeek NEVER invents a risk the rules/model didn't produce — the system prompt
forbids new risks and diagnosis language.
"""
import hashlib
import json

from app.llm import deepseek_stream
from app.logging_setup import log

SYSTEM = (
    "You are Darwin, a calm, warm health guardian speaking to a non-technical person "
    "(reading age about 11). You are given health prediction cards that were produced by "
    "research rules and a trained model. Your job is ONLY to explain them in plain English. "
    "Hard rules: never diagnose; never name a disease as a conclusion; never invent a risk "
    "that is not in the cards; never suggest starting or changing medication. Refer to the "
    "named research when it is provided. If something is serious, gently suggest contacting "
    "a GP or NHS 111 — never alarm."
)

TAGS = ["headline", "action", "narrative", "clinician_note"]
MARKERS = {"headline": "###HEADLINE###", "action": "###ACTION###",
           "narrative": "###NARRATIVE###", "clinician_note": "###CLINICIAN###"}


def _fired(cards: list[dict]) -> list[dict]:
    return [c for c in cards if not c["locked"] and c["risk_level"] != "green"]


def prediction_hash(cards: list[dict]) -> str:
    basis = [{"area": c["area"], "risk": c["risk_level"], "rule": c.get("source_rule"),
              "ev": c.get("evidence"), "ms": c.get("model_score")} for c in _fired(cards)]
    if not basis:
        basis = [{"area": c["area"], "risk": c["risk_level"]} for c in cards]
    return hashlib.sha256(json.dumps(basis, sort_keys=True).encode()).hexdigest()[:16]


def _prompt(cards: list[dict], recent: list[dict], plan: dict | None) -> str:
    fired = _fired(cards)
    focus = fired if fired else cards[:3]
    lines = ["Prediction cards (only explain these; do not add new risks):"]
    for c in focus:
        cite = c.get("citation") or {}
        lines.append(json.dumps({
            "area": c["area"], "risk_level": c["risk_level"],
            "evidence": c.get("evidence"), "suggested_action": c.get("action"),
            "research": cite.get("short"), "research_finding": cite.get("finding"),
            "technical_detail": c.get("technical_detail"),
        }))
    if plan:
        lines.append("User's current plan goals: " + json.dumps(plan.get("goals", []))[:400])
    if recent:
        lines.append("Recent 14-day trend snapshot: " + json.dumps(recent)[:800])
        lines.append(
            "Note: each card's technical_detail compares against that person's 90-day baseline; "
            "the 14-day snapshot uses a different, recent-days baseline, so their numbers will not "
            "match. Never contrast the two or call it a discrepancy — treat the card's delta as the "
            "figure to report.")
    lines.append(
        "\nWrite the reply using EXACTLY these four markers, each on its own line, in this order, "
        "with the content right after the marker:\n"
        "###HEADLINE### one plain sentence about the most important thing\n"
        "###ACTION### one concrete thing to do today\n"
        "###NARRATIVE### 3-5 warm sentences explaining what we noticed and naming the research\n"
        "###CLINICIAN### one SBAR-style technical paragraph for a clinician\n"
        "Output nothing except these four marked sections. If all cards are green, reassure briefly.")
    return "\n".join(lines)


def _parse_sections(text: str) -> dict:
    """Parse the marker format from a (possibly partial) buffer."""
    positions = []
    for field, marker in MARKERS.items():
        idx = text.find(marker)
        if idx != -1:
            positions.append((idx, field, marker))
    positions.sort()
    out = {}
    for i, (idx, field, marker) in enumerate(positions):
        start = idx + len(marker)
        end = positions[i + 1][0] if i + 1 < len(positions) else len(text)
        out[field] = text[start:end]
    return out


async def narrate_stream(cards: list[dict], recent: list[dict], plan: dict | None, redis, force: bool = False):
    """Async generator of SSE event dicts: {"event","data"}.

    Emits `field` deltas as tokens arrive and a final `complete` with the full object.
    """
    h = prediction_hash(cards)
    key = f"pred:narrative:{h}"
    if not force:
        cached = await redis.get(key)
        if cached:
            yield {"event": "complete", "data": cached}
            log.info("narrative_cache_hit", hash=h)
            return

    prompt = _prompt(cards, recent, plan)
    buf = ""
    emitted = {t: 0 for t in TAGS}
    degraded = False
    try:
        async for delta in deepseek_stream(SYSTEM, prompt, max_tokens=900, temperature=0.4):
            buf += delta
            fields = _parse_sections(buf)  # best-effort partial (only fires once JSON closes)
            for t in TAGS:
                val = fields.get(t, "")
                if len(val) > emitted[t]:
                    yield {"event": "field", "data": json.dumps({"field": t, "text": val[emitted[t]:]})}
                    emitted[t] = len(val)
    except Exception as e:
        log.warning("narrative_stream_error", error=str(e))
        degraded = True

    parsed = _parse_sections(buf)
    final = {t: parsed.get(t, "").strip() for t in TAGS}
    if not any(final.values()):  # markers missing; salvage raw text as narrative
        degraded = True
        head = ((_fired(cards) or cards)[0].get("headline") if cards else "") or "Here's your health summary."
        final = {"headline": head, "action": "", "narrative": buf.strip()[:600], "clinician_note": ""}
    payload = json.dumps(final)
    # A degraded payload (stream error / salvage) only lives briefly so the next
    # request retries; a good narrative is cached for a day.
    await redis.set(key, payload, ex=120 if degraded else 86400)
    yield {"event": "complete", "data": payload}
    log.info("narrative_generated", hash=h, chars=len(buf))
