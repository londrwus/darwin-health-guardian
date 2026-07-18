"""Scheduler tests (G5): quiet-hours logic, nightly drift scoring, and call scheduling.

Pure tier: in_quiet_hours — especially the overnight midnight-wrap branch
(now >= start OR now < end), which nothing else covers.

Integration tier (marked): drives POST /demo/run-nightly through the real app
against the seeded personas, with the LLM mocked so context packs are
deterministic and offline. Mirrors scripts/g5_check.py: David (cardio_drift)
gets a queued verify call with a context pack, greg's engagement lapse is
flagged, quiet hours defer, and a re-run doesn't duplicate events.
"""
import json

import pytest

from app.scheduler.call_scheduler import in_quiet_hours

# ---------------------------------------------------------------- pure tier --


@pytest.mark.parametrize("now,expected", [
    ("11:00", False),   # before window
    ("12:00", True),    # inclusive start boundary (start <= now)
    ("13:00", True),    # inside
    ("14:00", False),   # exclusive end boundary (now < end)
    ("15:00", False),   # after window
])
def test_quiet_hours_same_day_window(now, expected):
    quiet = {"start": "12:00", "end": "14:00"}
    assert in_quiet_hours(now, quiet) is expected


@pytest.mark.parametrize("now,expected", [
    ("20:00", False),   # evening, before quiet starts
    ("20:59", False),   # just before start
    ("21:00", True),    # inclusive start boundary (now >= start)
    ("22:00", True),    # late evening, pre-midnight side
    ("23:59", True),    # last minute of the day
    ("00:00", True),    # midnight itself (now < end side)
    ("02:00", True),    # small hours, post-midnight side
    ("07:59", True),    # just before end
    ("08:00", False),   # exclusive end boundary
    ("12:00", False),   # daytime, well outside
])
def test_quiet_hours_wraps_midnight(now, expected):
    quiet = {"start": "21:00", "end": "08:00"}
    assert in_quiet_hours(now, quiet) is expected


def test_quiet_hours_empty_or_none_is_never_quiet():
    assert in_quiet_hours("23:00", {}) is False
    assert in_quiet_hours("23:00", None) is False


# --------------------------------------------------------- integration tier --

DAYTIME_QUIET = {"start": "21:00", "end": "08:00"}   # does NOT cover 18:00
COVERS_1800 = {"start": "17:00", "end": "19:00"}     # DOES cover 18:00


async def _set_quiet_hours(client, user_id: int, quiet: dict) -> None:
    r = await client.patch(f"/plan/{user_id}",
                           json={"plan": {"call_prefs": {"quiet_hours": quiet}}})
    assert r.status_code == 200, r.text


async def _run_nightly(client, now: str = "18:00") -> dict:
    r = await client.post("/demo/run-nightly", params={"now": now, "schedule": "true"})
    assert r.status_code == 200, r.text
    return r.json()


@pytest.mark.integration
async def test_nightly_queues_david_verify_call_with_context_pack(
        client, seeded_personas, mock_llm, redis_client):
    """David (cardio drift) -> drift event + queued verify call with a context pack;
    greg (data stopped 9 days ago) -> engagement lapse flagged."""
    await client.post("/demo/reset-events")
    # Order-independence: make sure David's quiet hours do NOT cover 18:00,
    # whatever earlier tests patched (Plan rows survive reset-events).
    await _set_quiet_hours(client, seeded_personas["david"], DAYTIME_QUIET)

    out = await _run_nightly(client, now="18:00")

    drift_by_persona: dict[str, set[str]] = {}
    for e in out["drift_events"]:
        drift_by_persona.setdefault(e["persona"], set()).add(e["area"])
    assert "cardio" in drift_by_persona.get("david", set()), \
        f"David cardio drift not flagged, got {drift_by_persona}"
    assert "engagement" in drift_by_persona.get("greg", set()), \
        f"greg engagement lapse not flagged, got {drift_by_persona}"

    calls = {(c["persona"], c["area"]): c for c in out["scheduled_calls"]}
    david = calls.get(("david", "cardio"))
    assert david is not None, f"no scheduled call for david/cardio, got {sorted(calls)}"
    assert david["status"] == "queued"
    assert david["deferred"] is False
    assert david["user_id"] == seeded_personas["david"]

    # Context pack: deterministic via mock_llm, area stamped by build_context_pack.
    pack = david["context_pack"]
    assert pack["opening_line"] == mock_llm["opening_line"]
    assert pack["questions"] == mock_llm["questions"]
    assert pack["questions"], "questions must be non-empty"
    assert pack["area"] == "cardio"

    # The scheduler stored the same pack in redis for the voice agent to pick up.
    raw = await redis_client.get(f"call:context:{david['call_id']}")
    assert raw is not None, "call:context:{id} missing from redis"
    assert json.loads(raw)["opening_line"] == pack["opening_line"]


@pytest.mark.integration
async def test_quiet_hours_defer_the_call(client, seeded_personas, mock_llm):
    """A user whose quiet hours cover 18:00 gets their verify call deferred, not queued."""
    await client.post("/demo/reset-events")
    david_id = seeded_personas["david"]
    await _set_quiet_hours(client, david_id, COVERS_1800)
    try:
        out = await _run_nightly(client, now="18:00")
        calls = {(c["persona"], c["area"]): c for c in out["scheduled_calls"]}
        david = calls.get(("david", "cardio"))
        assert david is not None, f"no scheduled call for david/cardio, got {sorted(calls)}"
        assert david["deferred"] is True
        assert david["status"] == "deferred"
    finally:
        # Plans persist across tests in the session-scoped DB — restore.
        await _set_quiet_hours(client, david_id, DAYTIME_QUIET)


@pytest.mark.integration
async def test_second_nightly_run_does_not_duplicate(client, seeded_personas, mock_llm):
    """Rescoring dedups per (user, area) while an event is 'new'/'call_queued':
    a second run at the same time creates no repeat drift events or calls."""
    await client.post("/demo/reset-events")

    first = await _run_nightly(client, now="18:00")
    pairs1 = {(e["user_id"], e["area"]) for e in first["drift_events"]}
    assert (seeded_personas["david"], "cardio") in pairs1, \
        "expected David's cardio drift on the first run"
    assert first["scheduled_calls"], "first run should schedule at least one call"

    second = await _run_nightly(client, now="18:00")
    pairs2 = {(e["user_id"], e["area"]) for e in second["drift_events"]}
    assert pairs1 & pairs2 == set(), \
        f"second run recreated drift events: {pairs1 & pairs2}"
    call_pairs2 = {(c["user_id"], c["area"]) for c in second["scheduled_calls"]}
    assert pairs1 & call_pairs2 == set(), \
        f"second run re-scheduled calls for: {pairs1 & call_pairs2}"
