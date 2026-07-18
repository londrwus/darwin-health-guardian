"""GET /gp-letter/{user_id} — the GP letter PDF, viewed straight in the browser."""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models import User
from app.services.gp_letter import build_pdf

router = APIRouter(tags=["letters"])


@router.get("/gp-letter/{user_id}")
async def gp_letter(user_id: int, session: AsyncSession = Depends(get_session)):
    user = (await session.execute(select(User).where(User.id == user_id))).scalar_one_or_none()
    if user is None:
        raise HTTPException(404, "We couldn't find that person.")
    pdf = await build_pdf(session, user_id)
    return Response(content=pdf, media_type="application/pdf",
                    headers={"Content-Disposition": f'inline; filename="gp-letter-{user_id}.pdf"'})
