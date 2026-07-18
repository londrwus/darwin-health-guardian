"""Orchestration shared by the APScheduler nightly job and the demo force-run."""
import asyncio

from app.logging_setup import log


def _score_sync() -> list[dict]:
    from app.ingest.store import SyncSession
    from app.scheduler.nightly_score import score_all

    with SyncSession() as session:
        return score_all(session)


async def run_nightly(redis, now_hhmm: str = "02:00", do_schedule: bool = True) -> dict:
    from app.db import SessionLocal
    from app.scheduler.call_scheduler import schedule_calls

    drift = await asyncio.to_thread(_score_sync)
    scheduled = []
    if do_schedule:
        async with SessionLocal() as session:
            scheduled = await schedule_calls(session, redis, now_hhmm=now_hhmm)
    log.info("run_nightly_done", drift=len(drift), scheduled=len(scheduled))
    return {"drift_events": drift, "scheduled_calls": scheduled}
