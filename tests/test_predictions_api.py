"""Integration tests for the predictions API (app/api/predictions.py).

Covers: card contract, per-persona fired-rule expectations (mirrors scripts/g4_check.py),
locked cards for iphone-only users, model-score merge, grounded /ask (mocked LLM),
narrative SSE degradation, and the 404 / no-data paths.

Needs the docker-compose Postgres (5433) + Redis (6380); see tests/conftest.py.
Wall-clock <=2s assertions live in the live-stack scripts, NOT here — we only
assert the timing keys exist.
"""
import asyncio
import json

import pytest

pytestmark = pytest.mark.integration

AREAS = {"illness", "cardio", "mobility", "recovery", "sleep", "cycle", "fall_risk", "engagement",
         "metabolic", "hypertension", "afib", "sleep_apnea", "respiratory", "fitness", "weight", "mood"}
RISK_LEVELS = {"green", "amber", "red"}
REQUIRED_CARD_KEYS = {
    "area", "title", "locked", "risk_level", "trend", "headline",
    "action", "citation", "evidence", "technical_detail", "source_rule",
}
CITATION_KEYS = {"short", "url", "finding"}

# persona -> expected fired (non-green, non-locked) areas. MUST match scripts/g4_check.py:
#   david R2,R3 · sarah R1 · priya R5,R6 · james R3,R7 · tom R4 · maya none.
PERSONA_EXPECTED_FIRED = {
    "david": {"cardio", "mobility"},
    "sarah": {"illness"},
    "priya": {"sleep", "cycle"},
    "james": {"mobility", "fall_risk"},
    "tom": {"recovery"},
    "maya": set(),
}


def _fired_areas(cards: list[dict]) -> set[str]:
    return {c["area"] for c in cards if not c["locked"] and c["risk_level"] != "green"}


# ---------------------------------------------------------------- 1. card contract

async def test_card_contract_david(client, seeded_personas):
    uid = seeded_personas["david"]
    r = await client.get(f"/predictions/{uid}")
    assert r.status_code == 200
    body = r.json()

    assert body["user_id"] == uid
    assert isinstance(body["as_of"], str) and body["as_of"]  # ISO date of last data day
    assert isinstance(body["cards"], list) and body["cards"]

    for card in body["cards"]:
        missing = REQUIRED_CARD_KEYS - card.keys()
        assert not missing, f"card {card.get('area')} missing keys: {missing}"

        assert card["area"] in AREAS
        assert isinstance(card["title"], str) and card["title"]
        assert isinstance(card["locked"], bool)
        assert card["risk_level"] in RISK_LEVELS
        assert isinstance(card["trend"], str)
        assert isinstance(card["headline"], str) and card["headline"]
        assert card["action"] is None or isinstance(card["action"], str)
        assert isinstance(card["evidence"], list)
        assert card["technical_detail"] is None or isinstance(card["technical_detail"], str)
        if "model_score" in card and card["model_score"] is not None:
            assert isinstance(card["model_score"], (int, float))

        fired = not card["locked"] and card["risk_level"] != "green"
        if fired:
            assert isinstance(card["citation"], dict), f"fired card {card['area']} must cite research"
            assert CITATION_KEYS <= card["citation"].keys()
            assert isinstance(card["source_rule"], str) and card["source_rule"].startswith("R")
            assert card["evidence"], "fired card must carry evidence lines"
        elif card["risk_level"] == "green":
            assert card["citation"] is None
            assert card["source_rule"] is None

    timing = body["timing"]
    for key in ("fetch_ms", "rules_ms", "model_ms", "total_ms"):
        assert key in timing
    assert timing["total_ms"] >= 0


# ------------------------------------------------- 2. persona -> fired-area table

@pytest.mark.parametrize("persona", sorted(PERSONA_EXPECTED_FIRED))
async def test_persona_fired_areas(client, seeded_personas, persona):
    uid = seeded_personas[persona]
    r = await client.get(f"/predictions/{uid}")
    assert r.status_code == 200
    fired = _fired_areas(r.json()["cards"])
    assert fired == PERSONA_EXPECTED_FIRED[persona], (
        f"{persona}: fired {sorted(fired)}, expected {sorted(PERSONA_EXPECTED_FIRED[persona])}")


# ------------------------------------------------------ 3. locked cards (presenter)

async def test_presenter_locked_wearable_cards(client, seeded_personas):
    """iPhone-only user: wearable-dependent areas are locked, gait/activity still work."""
    uid = seeded_personas["presenter"]
    r = await client.get(f"/predictions/{uid}")
    assert r.status_code == 200
    cards = r.json()["cards"]

    locked = {c["area"] for c in cards if c["locked"]}
    assert {"illness", "cardio", "recovery", "sleep"} <= locked
    # presenter is male → the cycle card is omitted entirely, not shown locked
    assert "cycle" not in {c["area"] for c in cards}

    unlocked = {c["area"] for c in cards if not c["locked"]}
    assert {"mobility", "fall_risk"} <= unlocked  # phone gait metrics keep these alive

    for c in cards:
        if c["locked"]:
            assert c["risk_level"] == "green"
            assert c["citation"] is None


# ----------------------------------------------------------- 4. model-score merge

async def test_model_scores_merged(client, seeded_personas):
    """Session fixture loads models/*.joblib, so at least one card somewhere must
    carry a numeric model_score in [0, 1]."""
    scores = []
    for uid in seeded_personas.values():
        r = await client.get(f"/predictions/{uid}")
        assert r.status_code == 200
        for card in r.json().get("cards", []):
            ms = card.get("model_score")
            if ms is not None:
                scores.append(ms)
    assert scores, "expected at least one card with a model_score across personas"
    for ms in scores:
        assert isinstance(ms, (int, float))
        assert 0.0 <= ms <= 1.0


# ------------------------------------------------------------------ 5. /ask (mocked)

async def test_ask_endpoint(client, seeded_personas, mock_llm):
    uid = seeded_personas["david"]
    r = await client.post(f"/predictions/{uid}/ask",
                          json={"question": "why is my heart flagged?"})
    assert r.status_code == 200
    body = r.json()
    for key in ("answer", "grounded", "refused", "redirect"):
        assert key in body
    assert isinstance(body["answer"], str) and body["answer"]
    assert isinstance(body["grounded"], bool)
    assert isinstance(body["refused"], bool)


# --------------------------------------------------------------- 6. narrative SSE

async def test_narrative_sse_streams(client, seeded_personas, mock_llm):
    """With DeepSeek mocked the SSE stream must deliver at least one field/complete
    event. Bounded read + timeout so a regression can never hang the suite."""
    uid = seeded_personas["david"]
    events, data_lines = [], []

    async def consume():
        async with client.stream("GET", f"/predictions/{uid}/narrative") as resp:
            assert resp.status_code == 200
            assert resp.headers["content-type"].startswith("text/event-stream")
            lines_read = 0
            saw_complete = False
            async for line in resp.aiter_lines():
                lines_read += 1
                if line.startswith("event:"):
                    ev = line.split(":", 1)[1].strip()
                    events.append(ev)
                    saw_complete = saw_complete or ev == "complete"
                elif line.startswith("data:"):
                    data_lines.append(line.split(":", 1)[1].strip())
                    # only stop AFTER we've read the data line that follows `complete`,
                    # otherwise we break before its payload arrives.
                    if saw_complete:
                        break
                if lines_read > 200:
                    break

    await asyncio.wait_for(consume(), timeout=15)

    assert any(ev in ("field", "complete") for ev in events), f"no field/complete event in {events}"
    # the complete payload is JSON with the four narrative fields
    if "complete" in events:
        payload = json.loads(data_lines[-1])
        assert "headline" in payload and "narrative" in payload


# --------------------------------------------------------- 7. 404 + no-data paths

async def test_unknown_user_404(client):
    r = await client.get("/predictions/99999999")
    assert r.status_code == 404


async def test_no_data_user_empty_cards(client):
    """A freshly created user with no uploads gets {cards: [], message} — not an error."""
    created = await client.post("/users", json={"name": "Empty Test User"})
    assert created.status_code == 201
    uid = created.json()["user_id"]

    r = await client.get(f"/predictions/{uid}")
    assert r.status_code == 200
    body = r.json()
    assert body["cards"] == []
    assert isinstance(body["message"], str) and body["message"]
