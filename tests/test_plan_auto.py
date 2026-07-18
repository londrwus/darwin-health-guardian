"""POST /plan/{user_id}/build-auto — Darwin drafts a plan straight from data
(no onboarding call). LLM mocked via mock_llm; personas seeded once per session."""
import pytest


@pytest.mark.integration
async def test_build_auto_drafts_and_persists_plan(client, seeded_personas, mock_llm):
    uid = seeded_personas["maya"]
    r = await client.post(f"/plan/{uid}/build-auto")
    assert r.status_code == 200, r.text
    plan = r.json()["plan"]

    assert len(plan["weekly_actions"]) >= 3
    assert plan["goals"]
    assert plan["auto_drafted"] is True
    assert plan["call_prefs"]["preferred_time"]
    assert plan["call_prefs"]["quiet_hours"]["start"]
    assert plan["review_date"]

    # Persisted: GET /plan now returns the same plan (no more 404 empty state).
    g = await client.get(f"/plan/{uid}")
    assert g.status_code == 200
    assert g.json()["plan"]["weekly_actions"] == plan["weekly_actions"]


@pytest.mark.integration
async def test_build_auto_404s_without_any_data(client, seeded_personas, mock_llm):
    # Unknown person
    assert (await client.post("/plan/999999/build-auto")).status_code == 404
    # Real person, zero health data
    r = await client.post("/users", json={"name": "No Data Nadia", "phone_e164": "+15550109999"})
    assert r.status_code in (200, 201), r.text
    uid = r.json()["user_id"]
    r = await client.post(f"/plan/{uid}/build-auto")
    assert r.status_code == 404
