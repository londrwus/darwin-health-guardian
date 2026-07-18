import time
from contextlib import asynccontextmanager

import redis.asyncio as aioredis
from fastapi import FastAPI, Request

from app.config import settings
from app.logging_setup import log, setup_logging

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    from apscheduler.schedulers.asyncio import AsyncIOScheduler
    from apscheduler.triggers.cron import CronTrigger

    from app.db import create_all
    from app.predict.model_runtime import load_models
    from app.scheduler.jobs import run_nightly

    await create_all()
    load_models()
    app.state.redis = aioredis.from_url(settings.redis_url, decode_responses=True)

    try:  # shop catalogue upsert (adds Stripe products/links when a key is configured)
        from app.db import SessionLocal
        from app.services.shop import ensure_products
        async with SessionLocal() as s:
            await ensure_products(s)
    except Exception as e:  # never block startup on this
        log.warning("ensure_products_failed", error=str(e))

    scheduler = AsyncIOScheduler(timezone="Europe/London")
    scheduler.add_job(lambda: run_nightly(app.state.redis, now_hhmm="02:00"),
                      CronTrigger(hour=2, minute=0), id="nightly_score", replace_existing=True)
    scheduler.start()
    app.state.scheduler = scheduler

    # DEMO_MODE + a live tunnel → auto-point the Twilio voice webhook at us (G7.2)
    if settings.demo_mode and settings.public_base_url:
        try:
            import asyncio as _asyncio

            from scripts.update_twilio_webhook import update
            await _asyncio.to_thread(update)
        except Exception as e:  # never block startup on this
            log.warning("twilio_webhook_update_failed", error=str(e))

    log.info("startup", demo_mode=settings.demo_mode, jobs=[j.id for j in scheduler.get_jobs()])
    yield
    scheduler.shutdown(wait=False)
    await app.state.redis.aclose()


app = FastAPI(title="Darwin", version="0.1.0", lifespan=lifespan)

from fastapi.middleware.cors import CORSMiddleware  # noqa: E402

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # hackathon: frontend built separately on another origin (docs/08)
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Process-Time-Ms"],
)


@app.middleware("http")
async def timing_middleware(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = (time.perf_counter() - start) * 1000
    response.headers["X-Process-Time-Ms"] = f"{elapsed_ms:.1f}"
    log.info("request", method=request.method, path=request.url.path,
             status=response.status_code, ms=round(elapsed_ms, 1))
    return response


@app.get("/healthz")
async def healthz(request: Request):
    redis_ok = False
    try:
        redis_ok = bool(await request.app.state.redis.ping())
    except Exception:
        pass
    return {"status": "ok", "redis": redis_ok}


from app.agent.twilio_bridge import router as voice_router  # noqa: E402
from app.api.calls import router as calls_router  # noqa: E402
from app.api.demo import router as demo_router  # noqa: E402
from app.api.letters import router as letters_router  # noqa: E402
from app.api.links import router as links_router  # noqa: E402
from app.api.messages import router as messages_router  # noqa: E402
from app.api.metrics import router as metrics_router  # noqa: E402
from app.api.plan import router as plan_router  # noqa: E402
from app.api.predictions import router as predictions_router  # noqa: E402
from app.api.stripe_webhook import router as stripe_router  # noqa: E402
from app.api.uploads import router as uploads_router  # noqa: E402
from app.api.users import router as users_router  # noqa: E402

app.include_router(users_router)
app.include_router(uploads_router)
app.include_router(metrics_router)
app.include_router(demo_router)
app.include_router(predictions_router)
app.include_router(plan_router)
app.include_router(calls_router)
app.include_router(links_router)
app.include_router(letters_router)
app.include_router(messages_router)
app.include_router(voice_router)

from app.api.pay import router as pay_router  # noqa: E402

app.include_router(pay_router)
app.include_router(stripe_router)
