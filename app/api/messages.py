"""GET /messages/{user_id} — SMS bubbles for the app (newest first)."""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models import Message

router = APIRouter(tags=["messages"])


@router.get("/messages/{user_id}")
async def list_messages(user_id: int, session: AsyncSession = Depends(get_session)):
    rows = (await session.execute(
        select(Message).where(Message.user_id == user_id).order_by(Message.id.desc()))).scalars().all()
    return {"user_id": user_id, "messages": [{
        "id": m.id, "kind": m.kind, "body": m.body, "link": m.link,
        "status": m.status, "call_sid": m.call_sid,
        "created_at": m.created_at.isoformat() if m.created_at else None} for m in rows]}
