import asyncio
import json
import uuid
from pathlib import Path

import aiofiles
import redis as sync_redis
from fastapi import APIRouter, BackgroundTasks, Header, HTTPException, Query, Request, UploadFile

from app.config import settings
from app.logging_setup import log

router = APIRouter(tags=["uploads"])
UPLOAD_DIR = Path("/tmp/beacon_uploads")

_progress_redis = sync_redis.Redis.from_url(settings.redis_url, decode_responses=True)


def set_progress(upload_id: str, **fields) -> None:
    key = f"upload:{upload_id}"
    current = json.loads(_progress_redis.get(key) or "{}")
    current.update(fields)
    _progress_redis.set(key, json.dumps(current), ex=86400)


def run_ingest_file(path: str, user_id: int, upload_id: str) -> None:
    """Full sync ingest: parse → features. Runs in a worker thread."""
    from app.features.build import rebuild_user_features
    from app.ingest.apple_export import parse_apple_export
    from app.ingest.store import BatchWriter, SyncSession

    set_progress(upload_id, status="running", stage="parse", pct=10)
    me: dict = {}
    with SyncSession() as session:
        writer = BatchWriter(session)
        counts = parse_apple_export(
            path, user_id, writer,
            progress=lambda p: set_progress(
                upload_id,
                pct=min(80, 10 + p["records_seen"] // 20000), **p),
            me_out=me,
        )
        if me:  # demographics from the export's <Me> element (age/sex gate some rules)
            from app.models import User
            u = session.get(User, user_id)
            if u is not None:
                u.sex = me.get("sex") or u.sex
                u.dob = me.get("dob") or u.dob
                session.commit()
        set_progress(upload_id, stage="features", pct=85, counts=counts)
        days = rebuild_user_features(session, user_id)
    set_progress(upload_id, status="done", stage="done", pct=100, counts=counts, days=days)


async def _process(upload_id: str, path: str, user_id: int) -> None:
    try:
        await asyncio.to_thread(run_ingest_file, path, user_id, upload_id)
    except Exception as e:
        log.error("upload_failed", upload_id=upload_id, error=str(e))
        set_progress(upload_id, status="error", stage="error", pct=100,
                     message="We couldn't read that file. Please export again from the Health app and retry.")


@router.post("/uploads/apple-export", status_code=202)
async def upload_apple_export(
    file: UploadFile,
    background: BackgroundTasks,
    x_user_id: int = Header(..., description="demo auth"),
):
    upload_id = uuid.uuid4().hex[:12]
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    dest = UPLOAD_DIR / f"{upload_id}_{Path(file.filename or 'export.zip').name}"
    async with aiofiles.open(dest, "wb") as out:
        while chunk := await file.read(1024 * 1024):
            await out.write(chunk)
    set_progress(upload_id, status="queued", stage="unzip", pct=5, user_id=x_user_id)
    background.add_task(_process, upload_id, str(dest), x_user_id)
    log.info("upload_received", upload_id=upload_id, user_id=x_user_id, filename=file.filename)
    return {"upload_id": upload_id, "message": "Reading your health data. This can take a minute."}


_WEARABLE_LABEL = {"oura": "Oura", "whoop": "Whoop"}


def run_ingest_wearable(path: str, user_id: int, provider: str, upload_id: str) -> None:
    """Sync Oura/Whoop JSON ingest: parse → features. Runs in a worker thread."""
    from app.features.build import rebuild_user_features
    from app.ingest.store import BatchWriter, SyncSession
    from app.ingest.wearable import ingest_oura, ingest_whoop

    set_progress(upload_id, status="running", stage="parse", pct=15)
    doc = json.loads(Path(path).read_text())
    # Accept both the wrapped export ({"provider":..., "collections": {...}})
    # and a bare collections object.
    collections = doc.get("collections", doc) if isinstance(doc, dict) else None
    if not isinstance(collections, dict):
        raise ValueError("wearable JSON is not an object of collections")
    with SyncSession() as session:
        writer = BatchWriter(session)
        ingest = ingest_oura if provider == "oura" else ingest_whoop
        counts = ingest(collections, user_id, writer)
        if not counts:
            raise ValueError(f"no {provider}-shaped records found in file")
        set_progress(upload_id, stage="features", pct=85, counts=counts)
        days = rebuild_user_features(session, user_id)
    set_progress(upload_id, status="done", stage="done", pct=100, counts=counts, days=days)


async def _process_wearable(upload_id: str, path: str, user_id: int, provider: str) -> None:
    try:
        await asyncio.to_thread(run_ingest_wearable, path, user_id, provider, upload_id)
    except Exception as e:
        log.error("upload_failed", upload_id=upload_id, provider=provider, error=str(e))
        label = _WEARABLE_LABEL.get(provider, "wearable")
        set_progress(upload_id, status="error", stage="error", pct=100,
                     message=f"We couldn't read that file as {label} data. "
                             f"Please download your {label} export (.json) again and retry.")


@router.post("/uploads/wearable", status_code=202)
async def upload_wearable(
    file: UploadFile,
    background: BackgroundTasks,
    provider: str = Query(..., description="oura or whoop"),
    x_user_id: int = Header(..., description="demo auth"),
):
    provider = provider.strip().lower()
    if provider not in _WEARABLE_LABEL:
        raise HTTPException(400, "We can only read Oura or Whoop files here.")
    raw = await file.read()
    try:
        doc = json.loads(raw)
        if not isinstance(doc, dict):
            raise ValueError("not a JSON object")
    except (ValueError, UnicodeDecodeError):
        raise HTTPException(
            400,
            "That file doesn't look right. Please choose the .json export "
            "you downloaded and try again.",
        )
    upload_id = uuid.uuid4().hex[:12]
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    dest = UPLOAD_DIR / f"{upload_id}_{Path(file.filename or f'{provider}.json').name}"
    async with aiofiles.open(dest, "wb") as out:
        await out.write(raw)
    set_progress(upload_id, status="queued", stage="parse", pct=5,
                 user_id=x_user_id, provider=provider)
    background.add_task(_process_wearable, upload_id, str(dest), x_user_id, provider)
    log.info("upload_received", upload_id=upload_id, user_id=x_user_id,
             provider=provider, filename=file.filename)
    return {"upload_id": upload_id, "message": "Reading your health data. This can take a minute."}


@router.get("/uploads/{upload_id}")
async def upload_progress(upload_id: str, request: Request):
    raw = await request.app.state.redis.get(f"upload:{upload_id}")
    if raw is None:
        raise HTTPException(404, "We couldn't find that upload.")
    return json.loads(raw)
