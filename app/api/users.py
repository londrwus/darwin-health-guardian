from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models import User

router = APIRouter(tags=["users"])


class UserIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    phone_e164: str | None = None
    tz: str = "Europe/London"


class UserOut(BaseModel):
    user_id: int
    name: str
    phone_e164: str | None
    tz: str
    persona: str | None = None


def normalize_phone(phone: str | None) -> str | None:
    """Forgiving UK-first E.164: '07387 916378' -> +447700900123, '+44 07...' -> +447..."""
    if not phone:
        return phone
    digits = "".join(ch for ch in phone if ch.isdigit())
    if digits.startswith("00"):
        digits = digits[2:]
    elif digits.startswith("440"):  # +44 typed with the leading 0 kept
        digits = "44" + digits[3:]
    elif digits.startswith("0"):    # bare UK national format
        digits = "44" + digits[1:]
    return "+" + digits


def to_out(u: User) -> UserOut:
    return UserOut(user_id=u.id, name=u.name, phone_e164=u.phone_e164, tz=u.tz, persona=u.persona)


@router.post("/users", response_model=UserOut, status_code=201)
async def create_user(body: UserIn, session: AsyncSession = Depends(get_session)):
    user = User(name=body.name, phone_e164=normalize_phone(body.phone_e164), tz=body.tz)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return to_out(user)


@router.get("/users/lookup", response_model=UserOut)
async def lookup_user(phone: str, session: AsyncSession = Depends(get_session)):
    """Sign in on another device: find the existing account by phone number."""
    normalized = normalize_phone(phone)
    user = (await session.execute(
        select(User).where(User.phone_e164 == normalized).order_by(User.id))).scalars().first()
    if user is None:
        raise HTTPException(404, "We couldn't find an account with that number. Check the number or sign up.")
    return to_out(user)


@router.get("/users/{user_id}", response_model=UserOut)
async def get_user(user_id: int, session: AsyncSession = Depends(get_session)):
    user = (await session.execute(select(User).where(User.id == user_id))).scalar_one_or_none()
    if user is None:
        raise HTTPException(404, "We couldn't find that person.")
    return to_out(user)


@router.get("/users", response_model=list[UserOut])
async def list_users(session: AsyncSession = Depends(get_session)):
    users = (await session.execute(select(User).order_by(User.id))).scalars().all()
    return [to_out(u) for u in users]
