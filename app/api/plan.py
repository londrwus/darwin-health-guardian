from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.predictions import _snapshot
from app.db import get_session
from app.models import Plan
from app.plan.build import build_plan, build_plan_from_data
from app.predict.model_runtime import apply_model
from app.predict.rules import evaluate
from app.predict.runtime import compute_cards, load_ctx

router = APIRouter(tags=["plan"])


class BuildIn(BaseModel):
    transcript: str
    review_days: int = 7


class PatchIn(BaseModel):
    plan: dict


async def _save(session: AsyncSession, user_id: int, plan: dict) -> None:
    stmt = pg_insert(Plan).values(user_id=user_id, plan=plan)
    stmt = stmt.on_conflict_do_update(index_elements=["user_id"], set_={"plan": stmt.excluded.plan})
    await session.execute(stmt)
    await session.commit()


@router.post("/plan/{user_id}/build")
async def build(user_id: int, body: BuildIn, session: AsyncSession = Depends(get_session)):
    ctx, user = await load_ctx(session, user_id)
    if user is None:
        raise HTTPException(404, "We couldn't find that person.")
    cards = evaluate(ctx) if ctx else []
    if ctx:
        apply_model(ctx, cards)
    plan = await build_plan(body.transcript, cards, body.review_days)
    await _save(session, user_id, plan)
    return {"user_id": user_id, "plan": plan}


@router.post("/plan/{user_id}/build-auto")
async def build_auto(user_id: int, session: AsyncSession = Depends(get_session)):
    """Darwin drafts a first plan straight from the person's data — for people who
    never had an onboarding call."""
    result = await compute_cards(session, user_id)
    if result.get("error") == "user_not_found":
        raise HTTPException(404, "We couldn't find that person.")
    if not result.get("cards"):
        raise HTTPException(404, "No health data yet. Upload an export first.")
    ctx, _user = await load_ctx(session, user_id)
    plan = await build_plan_from_data(result["cards"], _snapshot(ctx.f) if ctx else {})
    plan["auto_drafted"] = True
    await _save(session, user_id, plan)
    return {"user_id": user_id, "plan": plan}


@router.get("/plan/{user_id}")
async def get_plan(user_id: int, session: AsyncSession = Depends(get_session)):
    row = (await session.execute(select(Plan).where(Plan.user_id == user_id))).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "No plan yet. Do an onboarding call to create one.")
    return {"user_id": user_id, "plan": row.plan, "updated_at": row.updated_at.isoformat()}


@router.patch("/plan/{user_id}")
async def patch_plan(user_id: int, body: PatchIn, session: AsyncSession = Depends(get_session)):
    row = (await session.execute(select(Plan).where(Plan.user_id == user_id))).scalar_one_or_none()
    merged = {**(row.plan if row else {}), **body.plan}
    await _save(session, user_id, merged)
    return {"user_id": user_id, "plan": merged}
