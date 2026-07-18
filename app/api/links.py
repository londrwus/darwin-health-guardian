"""GET /l/{token} — resolve a short link made by app.services.links.shorten."""
import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.services.links import get_redis

router = APIRouter(tags=["links"])


@router.get("/l/{token}")
async def resolve_link(token: str, session: AsyncSession = Depends(get_session)):
    raw = await get_redis().get(f"link:{token}")
    if not raw:
        raise HTTPException(404, "Sorry, this link has expired or does not exist.")
    data = json.loads(raw)
    kind = data.get("kind")

    if kind == "redirect" and data.get("target_url"):
        return RedirectResponse(data["target_url"], status_code=307)

    if kind == "gp_letter" and data.get("user_id"):
        from app.services.gp_letter import build_pdf
        pdf = await build_pdf(session, int(data["user_id"]))
        return Response(pdf, media_type="application/pdf",
                        headers={"Content-Disposition": 'inline; filename="gp-letter.pdf"'})

    if kind == "ics":
        ics = (data.get("payload") or {}).get("ics", "")
        if not ics:
            raise HTTPException(404, "Sorry, this invite is missing its details.")
        return Response(ics, media_type="text/calendar; charset=utf-8",
                        headers={"Content-Disposition": 'attachment; filename="darwin-invite.ics"'})

    raise HTTPException(404, "Sorry, this link cannot be opened.")
