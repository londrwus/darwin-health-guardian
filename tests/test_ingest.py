"""Ingest tests (docs/03): normalize mapping table + the full Apple-export upload path.

Tier A — pure unit tests on app/ingest/normalize.py (no DB, no marks).
Tier B — integration (marked): make_fixture_zip() from scripts/g2_verify.py posted to
/uploads/apple-export, then dedup / daily_features / baselines asserted through the
app's own API and async DB session (never a raw psycopg connection).
"""
import asyncio

import pytest

from app.ingest.normalize import (
    _LB_KG,
    _MI_KM,
    APPLE_CATEGORY_TYPES,
    APPLE_QUANTITY_MAP,
    ASLEEP_CODES,
    SLEEP_STAGE_CODES,
    source_priority,
)
from scripts.g2_verify import make_fixture_zip

# ---------------------------------------------------------------------------
# Tier A: source priority (dedup rank — Watch > iPhone > third-party)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("source_name", "provider", "expected"),
    [
        ("Bernar’s Apple Watch", "apple", 3),
        ("Apple Watch", "apple", 3),
        ("iPhone", "apple", 2),
        ("Bernar’s iPhone", "apple", 2),
        ("Strava", "apple", 1),  # third-party app
        ("", "apple", 1),
        (None, "apple", 1),
        # oura/whoop rank as devices regardless of source name
        ("Oura Ring", "oura", 3),
        ("anything", "whoop", 3),
        (None, "oura", 3),
    ],
)
def test_source_priority(source_name, provider, expected):
    assert source_priority(source_name, provider) == expected


def test_source_priority_watch_beats_iphone_beats_third_party():
    watch = source_priority("Apple Watch", "apple")
    iphone = source_priority("iPhone", "apple")
    other = source_priority("Fitness++", "apple")
    assert watch > iphone > other


# ---------------------------------------------------------------------------
# Tier A: unit conversions via the APPLE_QUANTITY_MAP converter lambdas
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("hk_type", "value", "unit", "expected"),
    [
        # BodyMass: lb -> kg, kg passthrough
        ("HKQuantityTypeIdentifierBodyMass", 150.0, "lb", 150.0 * _LB_KG),
        ("HKQuantityTypeIdentifierBodyMass", 70.0, "kg", 70.0),
        # DistanceWalkingRunning: mi -> km, km passthrough
        ("HKQuantityTypeIdentifierDistanceWalkingRunning", 2.0, "mi", 2.0 * _MI_KM),
        ("HKQuantityTypeIdentifierDistanceWalkingRunning", 3.0, "km", 3.0),
        # WalkingSpeed: km/hr, km/h, mi/hr -> m/s; m/s passthrough
        ("HKQuantityTypeIdentifierWalkingSpeed", 3.6, "km/hr", 1.0),
        ("HKQuantityTypeIdentifierWalkingSpeed", 3.6, "km/h", 1.0),
        ("HKQuantityTypeIdentifierWalkingSpeed", 1.0, "mi/hr", _MI_KM / 3.6),
        ("HKQuantityTypeIdentifierWalkingSpeed", 1.4, "m/s", 1.4),
        # OxygenSaturation: fraction <= 1 -> percent; already-percent passthrough
        ("HKQuantityTypeIdentifierOxygenSaturation", 0.97, "%", 97.0),
        ("HKQuantityTypeIdentifierOxygenSaturation", 98.0, "%", 98.0),
        # BodyTemperature: degF -> C; degC passthrough
        ("HKQuantityTypeIdentifierBodyTemperature", 98.6, "degF", 37.0),
        ("HKQuantityTypeIdentifierBodyTemperature", 36.6, "degC", 36.6),
        # Gait percentages: fraction -> percent, already-percent left alone
        ("HKQuantityTypeIdentifierWalkingAsymmetryPercentage", 0.28, "%", 28.0),
        ("HKQuantityTypeIdentifierWalkingDoubleSupportPercentage", 0.31, "%", 31.0),
        ("HKQuantityTypeIdentifierAppleWalkingSteadiness", 0.85, "%", 85.0),
        ("HKQuantityTypeIdentifierAppleWalkingSteadiness", 85.0, "%", 85.0),
        # VO2Max: passthrough
        ("HKQuantityTypeIdentifierVO2Max", 41.5, "mL/min·kg", 41.5),
    ],
)
def test_quantity_converters(hk_type, value, unit, expected):
    _canonical, conv, _unit = APPLE_QUANTITY_MAP[hk_type]
    assert conv(value, unit) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("hk_type", "canonical", "unit"),
    [
        ("HKQuantityTypeIdentifierBodyMass", "weight", "kg"),
        ("HKQuantityTypeIdentifierDistanceWalkingRunning", "distance", "km"),
        ("HKQuantityTypeIdentifierWalkingSpeed", "walking_speed", "m/s"),
        ("HKQuantityTypeIdentifierOxygenSaturation", "spo2", "%"),
        ("HKQuantityTypeIdentifierBodyTemperature", "body_temp", "C"),
        ("HKQuantityTypeIdentifierVO2Max", "vo2max", "mL/kg/min"),
    ],
)
def test_canonical_names_and_units(hk_type, canonical, unit):
    got_canonical, _conv, got_unit = APPLE_QUANTITY_MAP[hk_type]
    assert (got_canonical, got_unit) == (canonical, unit)


# ---------------------------------------------------------------------------
# Tier A: sleep stage codes
# ---------------------------------------------------------------------------


def test_sleep_stage_codes():
    assert SLEEP_STAGE_CODES["HKCategoryValueSleepAnalysisInBed"] == 0
    assert SLEEP_STAGE_CODES["HKCategoryValueSleepAnalysisAsleepUnspecified"] == 1
    assert SLEEP_STAGE_CODES["HKCategoryValueSleepAnalysisAsleep"] == 1  # legacy alias
    assert SLEEP_STAGE_CODES["HKCategoryValueSleepAnalysisAwake"] == 2
    assert SLEEP_STAGE_CODES["HKCategoryValueSleepAnalysisAsleepCore"] == 3
    assert SLEEP_STAGE_CODES["HKCategoryValueSleepAnalysisAsleepDeep"] == 4
    assert SLEEP_STAGE_CODES["HKCategoryValueSleepAnalysisAsleepREM"] == 5


def test_asleep_codes_membership():
    # asleep: unspecified/legacy, core, deep, REM
    for stage in ("AsleepUnspecified", "Asleep", "AsleepCore", "AsleepDeep", "AsleepREM"):
        assert SLEEP_STAGE_CODES[f"HKCategoryValueSleepAnalysis{stage}"] in ASLEEP_CODES
    # not asleep: awake, in bed
    assert SLEEP_STAGE_CODES["HKCategoryValueSleepAnalysisAwake"] not in ASLEEP_CODES
    assert SLEEP_STAGE_CODES["HKCategoryValueSleepAnalysisInBed"] not in ASLEEP_CODES


def test_sleep_analysis_maps_to_sleep_stage_metric():
    assert APPLE_CATEGORY_TYPES["HKCategoryTypeIdentifierSleepAnalysis"] == "sleep_stage"


# ---------------------------------------------------------------------------
# Tier B: integration — fixture zip through the real upload pipeline
# ---------------------------------------------------------------------------

# The g2 fixture: 30 days, 4 step windows/day written by BOTH Watch and iPhone
# over identical (ts_start, ts_end) windows — the classic dedup trap.
_FIXTURE_DAYS = 30
_STEP_WINDOWS_PER_DAY = 4
# Watch steps are random.randint(800, 1500) per window -> daily total 3200..6000.
# If iPhone duplicates survive, dailies roughly double (~up to 11840).
_MAX_SANE_DAILY_STEPS = _STEP_WINDOWS_PER_DAY * 1500


async def _poll_upload(client, upload_id: str) -> dict:
    """Poll /uploads/{id} until the ingest settles (done or error)."""
    progress: dict = {}
    for _ in range(60):
        r = await client.get(f"/uploads/{upload_id}")
        assert r.status_code == 200, r.text
        progress = r.json()
        if progress.get("status") in ("done", "error"):
            break
        await asyncio.sleep(0.5)
    return progress


async def _upload_and_wait(client, uid: int) -> dict:
    """Post the fixture zip and poll /uploads/{id} until the ingest settles."""
    resp = await client.post(
        "/uploads/apple-export",
        files={"file": ("export.zip", make_fixture_zip(), "application/zip")},
        headers={"X-User-Id": str(uid)},
    )
    assert resp.status_code == 202, resp.text
    progress = await _poll_upload(client, resp.json()["upload_id"])
    assert progress.get("status") == "done", f"ingest did not finish cleanly: {progress}"
    return progress


@pytest.mark.integration
async def test_upload_dedup_features_baselines(client):
    from sqlalchemy import func, select

    from app.db import SessionLocal
    from app.models import Baseline, DailyFeature, MetricSample

    # Fresh user so the test never depends on seed order.
    r = await client.post("/users", json={"name": "Ingest Test", "tz": "Europe/London"})
    assert r.status_code == 201, r.text
    uid = r.json()["user_id"]

    progress = await _upload_and_wait(client, uid)
    counts = progress.get("counts") or {}
    assert counts.get("steps"), f"parser kept no step records: {counts}"
    assert counts.get("sleep_stage"), f"parser kept no sleep records: {counts}"

    async with SessionLocal() as session:
        # --- dedup: one row per (ts_start, ts_end) step window, and Watch won ---
        groups = (await session.execute(
            select(
                MetricSample.ts_start,
                MetricSample.ts_end,
                func.count().label("n"),
                func.min(MetricSample.source),
                func.min(MetricSample.quality),
            )
            .where(MetricSample.user_id == uid, MetricSample.metric == "steps")
            .group_by(MetricSample.ts_start, MetricSample.ts_end)
        )).all()
        assert len(groups) == _FIXTURE_DAYS * _STEP_WINDOWS_PER_DAY, (
            f"expected {_FIXTURE_DAYS * _STEP_WINDOWS_PER_DAY} distinct step windows, "
            f"got {len(groups)}"
        )
        for ts_start, _ts_end, n, source, quality in groups:
            assert n == 1, f"duplicate step rows for window starting {ts_start}"
            assert source and "Watch" in source, (
                f"Watch should win dedup for window {ts_start}, kept source={source!r}"
            )
            assert quality == 3, f"Watch sample should carry priority 3, got {quality}"

        # --- daily_features built, with dedup-sane daily step totals ---
        feature_rows = (await session.execute(
            select(DailyFeature.date, DailyFeature.feature)
            .where(DailyFeature.user_id == uid)
        )).all()
        assert len(feature_rows) >= _FIXTURE_DAYS, (
            f"expected >= {_FIXTURE_DAYS} daily_features rows, got {len(feature_rows)}"
        )
        daily_steps = [f.get("steps") for _, f in feature_rows if f.get("steps") is not None]
        assert daily_steps, "no daily step totals in daily_features"
        assert max(daily_steps) <= _MAX_SANE_DAILY_STEPS, (
            f"max daily steps {max(daily_steps)} exceeds the Watch-only ceiling "
            f"{_MAX_SANE_DAILY_STEPS} — iPhone duplicates leaked past dedup"
        )
        sleep_hours = [
            f.get("sleep_duration") for _, f in feature_rows
            if f.get("sleep_duration") is not None
        ]
        assert sleep_hours, "no sleep_duration in daily_features"
        # fixture stages sum to 7.3h asleep each night
        assert 5.0 <= max(sleep_hours) <= 9.0, f"sleep duration insane: {max(sleep_hours)}"

        # --- baselines exist ---
        n_baselines = (await session.execute(
            select(func.count()).select_from(Baseline).where(Baseline.user_id == uid)
        )).scalar_one()
        assert n_baselines > 0, "no baselines were built for the fresh user"

    # --- and the app's own API sees it: series with a baseline band ---
    r = await client.get(f"/metrics/{uid}/series", params={"metric": "resting_hr", "days": 365})
    assert r.status_code == 200, r.text
    series = r.json()
    assert series["metric"] == "resting_hr"
    with_values = [p for p in series["points"] if p["value"] is not None]
    assert with_values, "series has no resting_hr values after ingest"
    last = with_values[-1]
    assert last["baseline_low"] is not None and last["baseline_high"] is not None, (
        f"no baseline band on the latest point: {last}"
    )


# ---------------------------------------------------------------------------
# Tier B: integration — Oura/Whoop JSON through /uploads/wearable
# ---------------------------------------------------------------------------


def _make_wearable_json(provider: str) -> bytes:
    """Provider-shaped JSON via the synthetic writers (same shape /demo/seed uses)."""
    from synthetic.personas import Persona
    from synthetic.writers import write_oura, write_whoop

    p = Persona(f"wear_{provider}", "Wear Test", 30, "M", provider, provider,
                "+15550109997", 555, story="healthy")
    path = {"oura": write_oura, "whoop": write_whoop}[provider](p, days=45)
    return path.read_bytes()


@pytest.mark.integration
@pytest.mark.parametrize("provider", ["oura", "whoop"])
async def test_upload_wearable_json(client, provider):
    r = await client.post("/users", json={"name": f"Wearable {provider}", "tz": "Europe/London"})
    assert r.status_code == 201, r.text
    uid = r.json()["user_id"]

    resp = await client.post(
        f"/uploads/wearable?provider={provider}",
        files={"file": (f"{provider}.json", _make_wearable_json(provider), "application/json")},
        headers={"X-User-Id": str(uid)},
    )
    assert resp.status_code == 202, resp.text
    progress = await _poll_upload(client, resp.json()["upload_id"])
    assert progress.get("status") == "done", f"wearable ingest did not finish: {progress}"

    counts = progress.get("counts") or {}
    assert counts.get("resting_hr"), f"no resting_hr ingested from {provider}: {counts}"
    assert counts.get("sleep_duration"), f"no sleep_duration ingested from {provider}: {counts}"
    assert progress.get("days"), "no daily features were built"

    # predictions render from the freshly ingested data
    r = await client.get(f"/predictions/{uid}")
    assert r.status_code == 200, r.text
    assert r.json()["cards"], "no prediction cards after wearable upload"


@pytest.mark.integration
async def test_upload_wearable_rejects_bad_files(client):
    # corrupt JSON -> friendly 400, never a 500
    resp = await client.post(
        "/uploads/wearable?provider=oura",
        files={"file": ("oura.json", b"{not json at all", "application/json")},
        headers={"X-User-Id": "1"},
    )
    assert resp.status_code == 400, resp.text
    assert ".json" in resp.json()["detail"]

    # unknown provider -> friendly 400
    resp = await client.post(
        "/uploads/wearable?provider=fitbit",
        files={"file": ("f.json", b"{}", "application/json")},
        headers={"X-User-Id": "1"},
    )
    assert resp.status_code == 400, resp.text

    # valid JSON but wrong shape -> background ingest reports a friendly error
    resp = await client.post(
        "/uploads/wearable?provider=whoop",
        files={"file": ("w.json", b'{"provider": "whoop", "collections": {}}', "application/json")},
        headers={"X-User-Id": "1"},
    )
    assert resp.status_code == 202, resp.text
    progress = await _poll_upload(client, resp.json()["upload_id"])
    assert progress.get("status") == "error", f"expected a clean error: {progress}"
    assert "Whoop" in progress.get("message", "")
