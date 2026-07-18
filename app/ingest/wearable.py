"""Ingest Oura v2 / Whoop v2 JSON collections into canonical metric_samples.

Serves both the synthetic writers (G3) and the real-client path (G2.6/G2.7):
a real Oura/Whoop client only needs to hand the same collection dicts to
`ingest_oura` / `ingest_whoop`.
"""
import json
from datetime import date, datetime, time, timezone

from app.ingest.store import BatchWriter
from app.logging_setup import log

_UTC = timezone.utc


def _noon(day: date) -> datetime:
    return datetime.combine(day, time(12), tzinfo=_UTC)


def _wake(day: date) -> datetime:
    return datetime.combine(day, time(6), tzinfo=_UTC)


def _onset_hour(bedtime_start: str) -> float:
    dt = datetime.fromisoformat(bedtime_start)
    h = dt.hour + dt.minute / 60.0
    return round(h - 24.0 if h >= 12 else h, 2)


def _records(collections: dict, name: str) -> list:
    coll = collections.get(name, {})
    return coll.get("data") or coll.get("records") or []


def ingest_oura(collections: dict, user_id: int, writer: BatchWriter) -> dict:
    counts: dict[str, int] = {}

    def emit(metric, ts, value, unit):
        if value is None:
            return
        writer.add(user_id, metric, ts, ts, float(value), unit, "Oura", "oura", 3)
        counts[metric] = counts.get(metric, 0) + 1

    for r in _records(collections, "daily_activity"):
        d = date.fromisoformat(r["day"])
        emit("steps", _noon(d), r.get("steps"), "count")
        emit("active_energy", _noon(d), r.get("active_calories"), "kcal")
        if r.get("equivalent_walking_distance") is not None:
            emit("distance", _noon(d), r["equivalent_walking_distance"] / 1000.0, "km")
    for r in _records(collections, "daily_readiness"):
        d = date.fromisoformat(r["day"])
        emit("temp_deviation", _noon(d), r.get("temperature_deviation"), "C")
        emit("readiness", _noon(d), r.get("score"), "score")
    for r in _records(collections, "daily_spo2"):
        d = date.fromisoformat(r["day"])
        avg = (r.get("spo2_percentage") or {}).get("average")
        emit("spo2", _noon(d), avg, "%")
    for r in _records(collections, "sleep"):
        d = date.fromisoformat(r["day"])
        ts = _wake(d)
        if r.get("total_sleep_duration"):
            emit("sleep_duration", ts, r["total_sleep_duration"] / 3600.0, "h")
        emit("sleep_efficiency", ts, r.get("efficiency"), "%")
        emit("resting_hr", ts, r.get("lowest_heart_rate"), "bpm")
        emit("hrv_rmssd", ts, r.get("average_hrv"), "ms")
        emit("resp_rate", ts, r.get("average_breath"), "/min")
        if r.get("bedtime_start"):
            emit("sleep_onset_hour", ts, _onset_hour(r["bedtime_start"]), "h")
    writer.flush()
    log.info("oura_ingested", user_id=user_id, counts=counts)
    return counts


def ingest_whoop(collections: dict, user_id: int, writer: BatchWriter) -> dict:
    counts: dict[str, int] = {}

    def emit(metric, ts, value, unit):
        if value is None:
            return
        writer.add(user_id, metric, ts, ts, float(value), unit, "WHOOP", "whoop", 3)
        counts[metric] = counts.get(metric, 0) + 1

    for r in _records(collections, "cycle"):
        d = datetime.fromisoformat(r["start"]).date()
        sc = r.get("score") or {}
        emit("strain", _noon(d), sc.get("strain"), "strain")
    for r in _records(collections, "recovery"):
        # recovery has no date of its own; key via matching cycle would be exact,
        # but start-date-of-cycle == the sample day, so derive from sleep linkage below.
        pass
    # build cycle_id -> day for recovery attribution
    cycle_day = {r["id"]: datetime.fromisoformat(r["start"]).date() for r in _records(collections, "cycle")}
    for r in _records(collections, "recovery"):
        d = cycle_day.get(r.get("cycle_id"))
        if d is None:
            continue
        sc = r.get("score") or {}
        emit("recovery_score", _wake(d), sc.get("recovery_score"), "score")
        emit("resting_hr", _wake(d), sc.get("resting_heart_rate"), "bpm")
        emit("hrv_rmssd", _wake(d), sc.get("hrv_rmssd_milli"), "ms")
        emit("spo2", _wake(d), sc.get("spo2_percentage"), "%")
    for r in _records(collections, "sleep"):
        d = datetime.fromisoformat(r["end"]).date()
        ts = _wake(d)
        sc = r.get("score") or {}
        summ = sc.get("stage_summary") or {}
        tib = summ.get("total_in_bed_time_milli")
        awake = summ.get("total_awake_time_milli")
        if tib and awake is not None:
            emit("sleep_duration", ts, (tib - awake) / 3_600_000.0, "h")
        emit("sleep_efficiency", ts, sc.get("sleep_efficiency_percentage"), "%")
        emit("resp_rate", ts, sc.get("respiratory_rate"), "/min")
        if r.get("start"):
            emit("sleep_onset_hour", ts, _onset_hour(r["start"]), "h")
    writer.flush()
    log.info("whoop_ingested", user_id=user_id, counts=counts)
    return counts


def ingest_wearable_json(path: str, user_id: int, writer: BatchWriter) -> dict:
    doc = json.loads(open(path).read())
    provider = doc["provider"]
    collections = doc["collections"]
    if provider == "oura":
        return ingest_oura(collections, user_id, writer)
    if provider == "whoop":
        return ingest_whoop(collections, user_id, writer)
    raise ValueError(f"unknown provider {provider}")
