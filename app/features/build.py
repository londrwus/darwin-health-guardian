"""Daily feature builder + rolling personal baselines (sync — worker threads).

Assembles a per-day metric frame from metric_samples (with special nightly-sleep
handling), then delegates the rolling-feature + baseline math to the pure
features.compute module (shared with Modal training).
"""
import pandas as pd
from sqlalchemy import text
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.features.compute import CUMULATIVE, compute_features
from app.ingest.normalize import ASLEEP_CODES
from app.logging_setup import log
from app.models import Baseline, DailyFeature

SKIP_DAILY = {"hr"}  # too dense to average meaningfully; sleep_stage handled separately


def _nightly_sleep(session: Session, user_id: int) -> pd.DataFrame:
    rows = session.execute(text(
        "SELECT ts_start, ts_end, value FROM metric_samples "
        "WHERE user_id=:u AND metric='sleep_stage' ORDER BY ts_start"), {"u": user_id}).all()
    if not rows:
        return pd.DataFrame()
    recs = []
    for start, end, code in rows:
        dur_h = (end - start).total_seconds() / 3600.0
        recs.append({"date": end.date(), "code": int(code), "dur": dur_h, "onset": start, "end": end})
    df = pd.DataFrame(recs)
    out = []
    for night, g in df.groupby("date"):
        asleep = g[g.code.isin(ASLEEP_CODES)]
        if asleep.empty:
            continue
        asleep_h = asleep.dur.sum()
        span_h = (g.end.max() - g.onset.min()).total_seconds() / 3600.0
        eff = min(1.0, asleep_h / span_h) if span_h > 0 else None
        first = asleep.onset.min()
        h = first.hour + first.minute / 60.0
        onset_hour = h - 24.0 if h >= 12 else h
        out.append({"date": night, "sleep_duration": asleep_h,
                    "sleep_efficiency": round(eff * 100, 1) if eff is not None else None,
                    "sleep_onset_hour": round(onset_hour, 2)})
    return pd.DataFrame(out).set_index("date") if out else pd.DataFrame()


def rebuild_user_features(session: Session, user_id: int) -> int:
    daily = session.execute(text(
        "SELECT metric, (ts_start AT TIME ZONE 'utc')::date AS d, "
        "SUM(value) AS s, AVG(value) AS a FROM metric_samples "
        "WHERE user_id=:u AND metric != 'sleep_stage' GROUP BY 1, 2"), {"u": user_id}).all()
    sleep = _nightly_sleep(session, user_id)
    if not daily and sleep.empty:
        return 0
    recs: dict = {}
    for metric, d, s, a in daily:
        if metric in SKIP_DAILY:
            continue
        recs.setdefault(d, {})[metric] = s if metric in CUMULATIVE else a
    df = pd.DataFrame.from_dict(recs, orient="index").sort_index() if recs else pd.DataFrame()
    if not sleep.empty:
        df = df.join(sleep, how="outer") if not df.empty else sleep
    df.index = pd.to_datetime(df.index)

    feature_rows, brows = compute_features(df)

    frows = [{"user_id": user_id, "date": d, "feature": f} for d, f in feature_rows]
    for i in range(0, len(frows), 500):
        stmt = pg_insert(DailyFeature).values(frows[i:i + 500])
        stmt = stmt.on_conflict_do_update(index_elements=["user_id", "date"],
                                          set_={"feature": stmt.excluded.feature})
        session.execute(stmt)
    if brows:
        vals = [{"user_id": user_id, **b} for b in brows]
        stmt = pg_insert(Baseline).values(vals)
        stmt = stmt.on_conflict_do_update(index_elements=["user_id", "metric", "window"],
                                          set_={"mean": stmt.excluded.mean, "std": stmt.excluded.std})
        session.execute(stmt)
    session.commit()
    log.info("features_rebuilt", user_id=user_id, days=len(frows), baselines=len(brows))
    return len(frows)
