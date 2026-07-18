from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sse_starlette.sse import EventSourceResponse

from pydantic import BaseModel

from app.db import SessionLocal, get_session
from app.models import Plan, Prediction
from app.predict.ask import ask_question
from app.predict.model_runtime import apply_model, model_metadata
from app.predict.narrate import narrate_stream
from app.predict.rules import evaluate
from app.predict.runtime import compute_cards, load_ctx

router = APIRouter(tags=["predictions"])


class AskIn(BaseModel):
    question: str

SNAPSHOT_CHANNELS = ["resting_hr", "hrv_sdnn", "hrv_rmssd", "resp_rate", "walking_speed",
                     "sleep_duration", "temp_deviation", "recovery_score", "readiness"]


def _snapshot(feature: dict) -> dict:
    out = {}
    for ch in SNAPSHOT_CHANNELS:
        cur = feature.get(f"{ch}_7d", feature.get(ch))
        base = feature.get(f"{ch}_28d")
        if cur is not None:
            out[ch] = {"now": cur, "baseline": base}
    return out


async def _persist(session: AsyncSession, user_id: int, cards: list[dict]) -> None:
    """Store fired (amber/red) cards so the timeline + nightly scorer can join them."""
    await session.execute(delete(Prediction).where(Prediction.user_id == user_id))
    for c in cards:
        if c["locked"] or c["risk_level"] == "green":
            continue
        session.add(Prediction(
            user_id=user_id, area=c["area"], risk_level=c["risk_level"],
            score=c.get("model_score"), trend=c.get("trend"), headline=c.get("headline"),
            action=c.get("action"), citation=c.get("citation"),
            technical_detail=c.get("technical_detail"), model_version=model_metadata().get("version", "rules-only")))
    await session.commit()


@router.get("/predictions/{user_id}")
async def get_predictions(user_id: int, request: Request, session: AsyncSession = Depends(get_session)):
    from datetime import date as _date
    as_of = None
    raw = await request.app.state.redis.get(f"demo:asof:{user_id}")
    if raw:
        as_of = _date.fromisoformat(raw)
    result = await compute_cards(session, user_id, as_of=as_of)
    if result.get("error") == "user_not_found":
        raise HTTPException(404, "We couldn't find that person.")
    if result.get("cards"):
        await _persist(session, user_id, result["cards"])
    return result


@router.get("/predictions/{user_id}/narrative")
async def predictions_narrative(user_id: int, request: Request, force: bool = False):
    """SSE: DeepSeek narrative streamed field-by-field. Separate from /predictions so
    the ≤2s cards path is never blocked by the LLM."""
    redis = request.app.state.redis
    async with SessionLocal() as session:
        ctx, user = await load_ctx(session, user_id)
        if user is None:
            raise HTTPException(404, "We couldn't find that person.")
        if ctx is None:
            raise HTTPException(400, "No health data yet.")
        cards = evaluate(ctx)
        apply_model(ctx, cards)
        plan_row = (await session.execute(select(Plan).where(Plan.user_id == user_id))).scalar_one_or_none()
        plan = plan_row.plan if plan_row else None
        snapshot = _snapshot(ctx.f)

    async def event_gen():
        async for ev in narrate_stream(cards, snapshot, plan, redis, force=force):
            yield ev

    return EventSourceResponse(event_gen())


@router.post("/predictions/{user_id}/ask")
async def ask(user_id: int, body: AskIn, session: AsyncSession = Depends(get_session)):
    """Grounded Q&A over the user's own cards + data; declines beyond-data questions."""
    ctx, user = await load_ctx(session, user_id)
    if user is None:
        raise HTTPException(404, "We couldn't find that person.")
    if ctx is None:
        raise HTTPException(400, "No health data yet.")
    cards = evaluate(ctx)
    apply_model(ctx, cards)
    plan_row = (await session.execute(select(Plan).where(Plan.user_id == user_id))).scalar_one_or_none()
    result = await ask_question(body.question, cards, _snapshot(ctx.f),
                                plan_row.plan if plan_row else None)
    return result


@router.get("/about/model")
async def about_model():
    md = model_metadata()
    if not md:
        return {"status": "rules-only", "message": "Model artifacts not trained yet; predictions run on research rules.",
                "targets": [], "training_sources": []}
    return md
