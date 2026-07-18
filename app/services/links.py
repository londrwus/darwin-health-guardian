"""Short links for SMS — tiny Redis-backed token store.

`shorten()` stores what the link should do; GET /l/{token} (app/api/links.py)
resolves it: redirect, GP-letter PDF, or calendar .ics download.
"""
import json
import secrets

import redis.asyncio as aioredis

from app.config import settings

_redis: aioredis.Redis | None = None


def get_redis() -> aioredis.Redis:
    """Lazy module-level client (created on first use, reused after)."""
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    return _redis


async def shorten(kind: str, *, target_url: str | None = None, user_id: int | None = None,
                  payload: dict | None = None, ttl_s: int = 604800) -> str:
    """Create a short link. kind: 'redirect' | 'gp_letter' | 'ics'. Returns the full URL."""
    token = secrets.token_urlsafe(6)  # 8 url-safe chars
    data = {"kind": kind, "target_url": target_url, "user_id": user_id, "payload": payload}
    await get_redis().set(f"link:{token}", json.dumps(data), ex=ttl_s)
    base = (settings.public_base_url or "http://localhost:8000").rstrip("/")
    return f"{base}/l/{token}"
