"""Integration tests for the expanded top-Western-condition areas (docs/05b).

Each new persona is engineered to trip one primary card through the FULL pipeline
(synthetic writer → ingest → features → rules), so these assert the real end-to-end
behaviour, not just the rule maths. Primary card must be present; medically-coherent
cluster comorbidities (e.g. rising RHR also lighting the cardio card) are allowed.
"""
import pytest

pytestmark = pytest.mark.integration

# persona key → the area that MUST fire (and at what minimum severity)
PRIMARY = {
    "marcus": ("metabolic", "red"),
    "daniel": ("hypertension", "red"),
    "margaret": ("afib", "red"),
    "raymond": ("respiratory", "red"),
    "nigel": ("sleep_apnea", "red"),
    "gary": ("weight", "red"),
    "alan": ("fitness", "red"),
    "hannah": ("mood", "red"),
}
_ORDER = {"green": 0, "amber": 1, "red": 2}


async def _cards(client, uid):
    r = await client.get(f"/predictions/{uid}")
    assert r.status_code == 200
    return {c["area"]: c for c in r.json()["cards"]}


@pytest.mark.parametrize("persona,expected", PRIMARY.items())
async def test_new_persona_fires_primary_card(client, seeded_personas, persona, expected):
    area, min_level = expected
    cards = await _cards(client, seeded_personas[persona])
    assert area in cards, f"{persona} should have a {area} card"
    card = cards[area]
    assert not card["locked"]
    assert _ORDER[card["risk_level"]] >= _ORDER[min_level], \
        f"{persona}/{area} expected ≥{min_level}, got {card['risk_level']}"
    # fired new-area cards must carry their research citation + rule id
    assert card["citation"] and card["citation"]["short"] and card["citation"]["url"]
    assert card["source_rule"] and card["source_rule"].startswith("R")
    assert card["evidence"]


async def test_existing_personas_unchanged(client, seeded_personas):
    """The 8 new areas must NOT disturb the original personas' expected firings."""
    expected = {
        "david": {"cardio", "mobility"},
        "sarah": {"illness"},
        "tom": {"recovery"},
        "priya": {"sleep", "cycle"},
        "james": {"mobility", "fall_risk"},
        "maya": set(),
    }
    for persona, exp in expected.items():
        cards = await _cards(client, seeded_personas[persona])
        fired = {a for a, c in cards.items() if not c["locked"] and c["risk_level"] != "green"}
        assert fired == exp, f"{persona}: expected {exp}, got {fired}"


async def test_iphone_only_locks_new_wearable_areas(client, seeded_personas):
    cards = await _cards(client, seeded_personas["presenter"])
    for area in ("metabolic", "hypertension", "afib", "sleep_apnea", "respiratory", "mood"):
        assert cards[area]["locked"] is True, f"{area} should be locked for an iPhone-only user"
    # fitness (needs VO2max) and weight (needs a scale) are omitted entirely, not locked
    assert "fitness" not in cards or cards["fitness"].get("locked") is not True


async def test_afib_persona_has_burden_channel(client, seeded_personas):
    """Margaret's AFib card is the direct (device-burden) signal, not the proxy."""
    cards = await _cards(client, seeded_personas["margaret"])
    afib = cards["afib"]
    assert afib["risk_level"] == "red"
    assert "irregular" in " ".join(afib["evidence"]).lower()
