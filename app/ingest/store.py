"""Batch upserts with source-priority dedup (sync path — runs in worker threads)."""
from datetime import datetime

from sqlalchemy import create_engine
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session, sessionmaker

from app.config import settings
from app.models import MetricSample

sync_engine = create_engine(
    settings.database_url.replace("+asyncpg", "+psycopg"), pool_size=5, max_overflow=10
)
SyncSession = sessionmaker(sync_engine)

BATCH = 5000


class BatchWriter:
    """Buffers rows; on flush, upserts keeping the highest source-priority (quality) row.

    Same (user, metric, start, end) from two sources counts ONCE — Watch beats
    iPhone beats third-party (docs/03 dedup rule).
    """

    def __init__(self, session: Session):
        self.session = session
        self.buf: dict[tuple, dict] = {}
        self.written = 0

    def add(self, user_id: int, metric: str, ts_start: datetime, ts_end: datetime,
            value: float, unit: str, source: str, provider: str, quality: int) -> None:
        key = (user_id, metric, ts_start, ts_end)
        row = {"user_id": user_id, "metric": metric, "ts_start": ts_start, "ts_end": ts_end,
               "value": value, "unit": unit, "source": source, "provider": provider, "quality": quality}
        existing = self.buf.get(key)
        if existing is None or quality > existing["quality"]:
            self.buf[key] = row
        if len(self.buf) >= BATCH:
            self.flush()

    def flush(self) -> None:
        if not self.buf:
            return
        rows = list(self.buf.values())
        stmt = pg_insert(MetricSample).values(rows)
        stmt = stmt.on_conflict_do_update(
            constraint="uq_sample_identity",
            set_={"value": stmt.excluded.value, "unit": stmt.excluded.unit,
                  "source": stmt.excluded.source, "provider": stmt.excluded.provider,
                  "quality": stmt.excluded.quality},
            where=stmt.excluded.quality > MetricSample.quality,
        )
        self.session.execute(stmt)
        self.session.commit()
        self.written += len(rows)
        self.buf.clear()
