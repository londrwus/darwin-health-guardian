"""Pytest bootstrap for the Darwin backend.

Two tiers of tests share this file:
  * pure unit tests (rules, features, prompts, tools schema, DSP) — no DB, run anywhere;
  * integration tests (marked `integration`) — need the docker-compose Postgres (5433)
    and Redis (6380) from docker-compose.yml, against a SEPARATE `beacon_test` database
    so a run never touches demo/dev data.

CRITICAL: env vars are set here, at import time, BEFORE anything under `app.*` is
imported — app.config freezes a settings singleton on first import and app.db /
app.ingest.store build their engines from it. Nothing in this module may import app.*
at top level.
"""
import os

# ---- env first, before any app import (config + engines freeze at import) ----
os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://beacon:beacon@localhost:5433/beacon_test")
os.environ.setdefault("REDIS_URL", "redis://localhost:6380/1")
os.environ.setdefault("DEMO_MODE", "false")
os.environ.setdefault("PUBLIC_BASE_URL", "")
os.environ.setdefault("TWILIO_PHONE_NUMBER", "")
os.environ.setdefault("DEEPSEEK_API_KEY", "sk-test-deepseek")
os.environ.setdefault("OPENAI_API_KEY", "sk-test-openai")

import pytest  # noqa: E402


def _admin_dsn(dbname: str) -> str:
    return f"postgresql+psycopg://beacon:beacon@localhost:5433/{dbname}"


def _ensure_test_db() -> None:
    """Create the beacon_test database if it does not exist (idempotent)."""
    from sqlalchemy import create_engine, text

    admin = create_engine(_admin_dsn("beacon"), isolation_level="AUTOCOMMIT")
    try:
        with admin.connect() as conn:
            exists = conn.execute(
                text("SELECT 1 FROM pg_database WHERE datname='beacon_test'")).scalar()
            if not exists:
                conn.execute(text("CREATE DATABASE beacon_test"))
    finally:
        admin.dispose()


@pytest.fixture(scope="session", autouse=True)
def _bootstrap_db():
    """Create the test DB + schema, load models once for the whole session."""
    from sqlalchemy import create_engine

    from app.models import Base
    from app.predict.model_runtime import load_models

    _ensure_test_db()
    # Build schema via the SYNC engine so we never fight pytest-asyncio's loop here.
    from sqlalchemy import text

    from app.db import SCHEMA_ALTERS

    eng = create_engine(_admin_dsn("beacon_test"))
    Base.metadata.create_all(eng)
    with eng.begin() as conn:  # columns added to pre-existing tables (no migrations)
        for stmt in SCHEMA_ALTERS:
            conn.execute(text(stmt))
    eng.dispose()
    load_models()  # committed models/*.joblib → model_score assertions work
    yield


@pytest.fixture(autouse=True)
async def _fresh_async_pool():
    """pytest-asyncio gives each test its own event loop, but app.db.engine caches
    asyncpg connections bound to whichever loop first opened them — reusing one on a
    later loop raises 'another operation is in progress'. Dispose the pool after each
    test so the next test always gets connections on its own loop. Same story for
    the lazy module-level Redis client in app.services.links."""
    yield
    from app.db import engine
    await engine.dispose()

    import app.services.links as links
    if links._redis is not None:
        try:
            await links._redis.aclose()
        except Exception:
            pass
        links._redis = None


@pytest.fixture()
async def redis_client():
    """Real Redis on db 1 (flushed per test) — cheaper and closer to prod than a fake."""
    import redis.asyncio as aioredis

    from app.config import settings

    r = aioredis.from_url(settings.redis_url, decode_responses=True)
    await r.flushdb()
    try:
        yield r
    finally:
        await r.aclose()


@pytest.fixture()
async def client(redis_client):
    """ASGI client with NO lifespan (skips APScheduler + Twilio webhook side effects).
    app.state.redis is wired manually so demo/prediction routes work."""
    from httpx import ASGITransport, AsyncClient

    from app.main import app

    app.state.redis = redis_client
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


# ---------- seeded demo personas (session-scoped, the fragile IDs live here only) ----------

_SEED_DAYS = 300


@pytest.fixture(scope="session")
def seeded_personas(_bootstrap_db):
    """Seed all demo personas once through the REAL ingest pipeline and return
    a {persona_key: user_id} map. Slow (~once per session); integration only."""
    from app.api.demo import _seed_all

    results = _seed_all(_SEED_DAYS)
    return {r["persona"]: r["user_id"] for r in results}


@pytest.fixture()
def person_id(seeded_personas):
    """Helper: look a persona's user_id up by key."""
    return lambda key: seeded_personas[key]


# ---------------- offline LLM mock (deterministic, no network) ----------------

# A superset record: each DeepSeek caller (summarize/ask/plan/context-pack) reads only
# the keys it needs, so one canned dict serves them all.
_CANNED = {
    "summary": "We had a quick chat about how you've been feeling. Thanks for picking up.",
    "clinician_summary": {
        "situation": "Routine check-in call.",
        "background": "Wearable drift flagged in one area.",
        "assessment": "Patient reports a recent cold; symptoms improving.",
        "recommendation": "Continue monitoring; no escalation needed.",
    },
    "labels": [{"area": "illness", "outcome": "illness_confirmed"}],
    "plan_updates": ["Prefers evening calls"],
    "escalate": False,
    # ask.py
    "answer": "Your resting heart rate has been a little higher than usual lately.",
    "grounded": True, "refused": False, "redirect": "",
    # build_plan
    "goals": ["Sleep more regularly", "Keep walking daily"],
    "weekly_actions": ["Walk 20 minutes on 5 days", "Keep a steady bedtime", "Drink water through the day"],
    "focus_areas": ["cardio"],
    "call_prefs": {"preferred_time": "18:00", "quiet_hours": {"start": "21:00", "end": "08:00"}, "frequency": "weekly"},
    # context pack
    "opening_line": "I noticed your resting heart rate has crept up a little.",
    "questions": ["Have you been unwell, travelling, or more stressed than usual?"],
    "adjusted_action": "Let's keep an eye on it together this week.",
    "citation_short": "Jouven, NEJM 2005", "risk_level": "amber",
}

_LLM_JSON_SITES = [
    "app.agent.summarize", "app.predict.ask", "app.scheduler.call_scheduler", "app.plan.build",
]


@pytest.fixture()
def mock_llm(monkeypatch):
    """Patch every deepseek_json / deepseek_stream call site with deterministic fakes.

    Returns a mutable dict test bodies can tweak (e.g. set escalate=True) before the
    call under test runs.
    """
    record = dict(_CANNED)

    async def fake_json(system, user, **kwargs):
        return dict(record)

    async def fake_stream(system, user, **kwargs):
        for part in ("###HEADLINE### You're doing well overall.\n",
                     "###ACTION### Keep up your daily walk.\n",
                     "###NARRATIVE### We looked at your recent data and things look steady. "
                     "We'll keep watching and let you know if anything drifts.\n",
                     "###CLINICIAN### S: routine. B: stable trends. A: no acute concern. R: monitor.\n"):
            yield part

    for mod in _LLM_JSON_SITES:
        monkeypatch.setattr(f"{mod}.deepseek_json", fake_json, raising=False)
    monkeypatch.setattr("app.predict.narrate.deepseek_stream", fake_stream, raising=False)
    return record
