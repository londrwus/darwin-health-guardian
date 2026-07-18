import asyncio

from fastapi import APIRouter, Query, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.logging_setup import log
from app.models import User
from synthetic.personas import PERSONAS, Persona

router = APIRouter(tags=["demo"])


def _presenter() -> Persona:
    # iPhone-only real-user stand-in: activity + gait only, no wearable channels.
    return Persona("presenter", "You (Presenter)", 40, "M", "apple", "iphone",
                   settings.presenter_phone or "+15550109999", 200,
                   steps=9500, walk_speed=1.42, story="healthy")


def _lapse() -> Persona:
    # engagement-lapse demo (R8): healthy watch user whose data stopped 9 days ago.
    return Persona("greg", "Greg", 55, "M", "apple", "watch", "+15550100007", 207,
                   rhr=61, hrv=38, story="healthy", end_offset=9)


def _seed_one(session: Session, p: Persona, days: int) -> dict:
    from sqlalchemy import delete

    from app.features.build import rebuild_user_features
    from app.ingest.apple_export import parse_apple_export
    from app.ingest.store import BatchWriter
    from app.ingest.wearable import ingest_wearable_json
    from app.models import MetricSample
    from synthetic.writers import write_persona_file

    user = session.execute(select(User).where(User.persona == p.key)).scalar_one_or_none()
    if user is None:
        user = User(name=p.name, phone_e164=p.phone, tz="Europe/London", persona=p.key)
        session.add(user)
        session.commit()
        session.refresh(user)
    else:
        user.phone_e164 = p.phone
        # clean re-ingest so regenerated data replaces stale samples (dedup upsert
        # only overwrites on higher priority, never equal) — keeps seed idempotent
        session.execute(delete(MetricSample).where(MetricSample.user_id == user.id))
        session.commit()

    path = write_persona_file(p, days=days)
    writer = BatchWriter(session)
    if p.provider == "apple":
        counts = parse_apple_export(str(path), user.id, writer, provider="apple")
    else:
        counts = ingest_wearable_json(str(path), user.id, writer)
    ndays = rebuild_user_features(session, user.id)
    return {"user_id": user.id, "persona": p.key, "name": p.name, "phone": p.phone,
            "provider": p.provider, "days": ndays, "metrics": counts}


def _seed_all(days: int) -> list[dict]:
    from app.ingest.store import SyncSession

    results = []
    with SyncSession() as session:
        for p in [*PERSONAS, _presenter(), _lapse()]:
            results.append(_seed_one(session, p, days))
            log.info("seeded_persona", persona=p.key, days=results[-1]["days"])
    return results


_seed_lock = asyncio.Lock()


@router.post("/demo/seed")
async def demo_seed(request: Request, days: int = Query(300, ge=60, le=400)):
    # serialise concurrent seeds (Connect auto-seed + Backstage can overlap) —
    # two writers on the same persona rows 500 otherwise
    async with _seed_lock:
        results = await asyncio.to_thread(_seed_all, days)
    # invalidate any cached predictions/narratives
    try:
        r = request.app.state.redis
        async for k in r.scan_iter("pred:*"):
            await r.delete(k)
    except Exception:
        pass
    return {"seeded": len(results), "users": results}


@router.post("/demo/run-nightly")
async def demo_run_nightly(request: Request, schedule: bool = True, now: str = "18:00"):
    """Force-run the nightly scorer (+ call scheduler). `now` (HH:MM) drives quiet-hours."""
    from app.scheduler.jobs import run_nightly

    return await run_nightly(request.app.state.redis, now_hhmm=now, do_schedule=schedule)


@router.post("/demo/advance")
async def demo_advance(request: Request, user_id: int, days: int = 2, to_start: bool = False):
    """Walk a persona's 'today' forward on the timeline (Sarah amber→red live).
    to_start rewinds to a few days before their latest data so there's room to advance."""
    from datetime import date, timedelta

    from sqlalchemy import select

    from app.db import SessionLocal
    from app.models import DailyFeature
    from app.predict.runtime import compute_cards

    redis = request.app.state.redis
    async with SessionLocal() as session:
        last = (await session.execute(
            select(DailyFeature.date).where(DailyFeature.user_id == user_id)
            .order_by(DailyFeature.date.desc()).limit(1))).scalar_one_or_none()
        if last is None:
            return {"error": "no data"}
        key = f"demo:asof:{user_id}"
        if to_start:
            cur = last - timedelta(days=4)
        else:
            raw = await redis.get(key)
            base = date.fromisoformat(raw) if raw else last - timedelta(days=4)
            cur = min(last, base + timedelta(days=days))
        await redis.set(key, cur.isoformat(), ex=86400)
        await redis.delete(f"pred:narrative:*")  # narratives recompute for the new view
        cards = await compute_cards(session, user_id, as_of=cur)
    fired = [{"area": c["area"], "risk_level": c["risk_level"]} for c in cards["cards"]
             if not c["locked"] and c["risk_level"] != "green"]
    return {"user_id": user_id, "as_of": cur.isoformat(), "latest": last.isoformat(), "fired": fired}


@router.post("/demo/advance/reset")
async def demo_advance_reset(request: Request, user_id: int):
    await request.app.state.redis.delete(f"demo:asof:{user_id}")
    return {"user_id": user_id, "reset": True}


@router.post("/demo/reset-events")
async def demo_reset_events(request: Request):
    """Clear drift events, calls, predictions + demo as-of state (rehearsal reset)."""
    from sqlalchemy import text

    from app.ingest.store import SyncSession

    def _clear():
        with SyncSession() as s:
            s.execute(text("TRUNCATE drift_events, calls, predictions RESTART IDENTITY"))
            s.commit()

    await asyncio.to_thread(_clear)
    r = request.app.state.redis
    async for k in r.scan_iter("demo:asof:*"):
        await r.delete(k)
    async for k in r.scan_iter("call:context:*"):
        await r.delete(k)
    return {"reset": True}
