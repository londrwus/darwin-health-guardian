"""Harness smoke test: proves the pure tier and the integration tier both wire up."""
import pytest

from app.predict.rules import evaluate
from tests.factories import make_ctx


def test_healthy_ctx_is_all_green():
    cards = evaluate(make_ctx())
    assert cards, "evaluate should return one card per area"
    fired = [c for c in cards if not c["locked"] and c["risk_level"] != "green"]
    assert fired == [], f"a healthy person should have no fired cards, got {fired}"


@pytest.mark.integration
async def test_healthz(client):
    r = await client.get("/healthz")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


@pytest.mark.integration
async def test_seed_and_predict(client, seeded_personas):
    # David (cardio_drift) should exist and expose cards over the API.
    uid = seeded_personas["david"]
    r = await client.get(f"/predictions/{uid}")
    assert r.status_code == 200
    body = r.json()
    assert body["cards"], "seeded persona should have cards"
    assert "timing" in body and body["timing"]["total_ms"] >= 0
