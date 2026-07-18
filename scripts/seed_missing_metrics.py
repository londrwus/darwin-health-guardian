"""Fill the wearable-shaped gaps in a real (iPhone-only) user's data.

The real Apple Health export (user 11) has phone metrics only — steps, distance,
gait — so every wearable card on the dashboard shows "Connect a wearable to
unlock this." This script generates the MISSING nightly metrics (sleep, resting
HR, HRV, breathing rate, blood oxygen, readiness) for every day the
user has real activity data, using healthy averages for a 20-year-old UK male.
Real phone rows are never touched; all generated rows are tagged
source='synthetic-fill' so they can be wiped cleanly (--wipe) and re-seeded.

Rows follow the Oura-writer conventions (point samples ts_start==ts_end,
06:00Z wake / 12:00Z noon anchors, provider='oura') at quality=2 — one rank
below real wearables, so if the user ever connects a real ring/watch those
rows win the upsert automatically. After inserting, the same
recompute path the upload uses runs: rebuild_user_features -> compute_cards.

Run it (from the repo root, backend containers up):

    docker cp scripts/seed_missing_metrics.py ai_exchange_healthcare-app-1:/app/scripts/
    docker exec ai_exchange_healthcare-app-1 python scripts/seed_missing_metrics.py --user-id 11

or just:  make seed-me
"""
import argparse
import asyncio
import logging
import random
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import text

from app.config import settings
from app.features.build import rebuild_user_features
from app.ingest.store import BatchWriter, SyncSession

log = logging.getLogger("seed_missing_metrics")

SOURCE = "synthetic-fill"   # every row we own carries this; --wipe deletes ONLY these
PROVIDER = "oura"           # ring-style point samples -> hrv_rmssd + direct sleep metrics
QUALITY = 2                 # one below real wearables (3): a real ring/watch overwrites us
WAKE_H, NOON_H = 6, 12      # UTC anchors used by the Oura writer (wearable.py)

# Healthy 20-year-old UK male — baseline mean + day-to-day SD per metric.
# Values chosen so every series stays flat and in-band: no rule fires, all green.
AVG_UK_MALE_20: dict[str, dict] = {
    "resting_hr":       {"mean": 57.0,  "sd": 2.6,  "unit": "bpm"},
    "hrv_rmssd":        {"mean": 65.0,  "sd": 6.5,  "unit": "ms"},
    "resp_rate":        {"mean": 15.0,  "sd": 0.45, "unit": "/min"},
    "spo2":             {"mean": 97.8,  "sd": 0.8,  "unit": "%"},      # clip >=95
    "sleep_duration":   {"mean": 7.4,   "sd": 0.8,  "unit": "h"},      # +0.6h weekend
    "sleep_efficiency": {"mean": 92.0,  "sd": 3.0,  "unit": "%"},      # clip >=85
    "sleep_onset_hour": {"mean": 23.25, "sd": 0.5,  "unit": "h"},      # +0.75h Fri/Sat night
    "readiness":        {"mean": 82.0,  "sd": 7.0,  "unit": "score"},
}
# temp_deviation deliberately NOT seeded: it only feeds R6 (cycle & temperature),
# and non-persona users default to sex 'F' in load_ctx — a 20yo male would get
# a cycle card. Leave that card honestly locked.

WEEKEND_LIE_IN_H = 0.6
WEEKEND_ONSET_SHIFT_H = 0.75


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def real_activity_days(session, user_id: int) -> dict[date, float]:
    """day -> real daily steps (falling back to 0 for active_energy-only days)."""
    rows = session.execute(text(
        "SELECT (ts_start AT TIME ZONE 'utc')::date AS d, "
        "       SUM(CASE WHEN metric='steps' THEN value ELSE 0 END) AS steps "
        "FROM metric_samples WHERE user_id=:u AND metric IN ('steps','active_energy') "
        "AND source != :src GROUP BY 1 ORDER BY 1"), {"u": user_id, "src": SOURCE})
    return {r.d: float(r.steps or 0) for r in rows}


def generate_day(rng: random.Random, day: date, act: float, drift: float) -> dict[str, float]:
    """One night/day of plausible values. act = prev-day activity vs median (-1..1)."""
    p = AVG_UK_MALE_20
    weekend_wake = day.weekday() in (5, 6)          # woke up Sat/Sun -> lie-in
    onset = p["sleep_onset_hour"]["mean"] + (WEEKEND_ONSET_SHIFT_H if weekend_wake else 0.0) \
        + rng.gauss(0, p["sleep_onset_hour"]["sd"])
    onset %= 24
    vals = {
        "resting_hr": _clamp(p["resting_hr"]["mean"] + drift + 1.0 * act
                             + rng.gauss(0, p["resting_hr"]["sd"]), 48, 72),
        "hrv_rmssd": _clamp(p["hrv_rmssd"]["mean"] - 1.5 * drift - 5.0 * act
                            + rng.gauss(0, p["hrv_rmssd"]["sd"]), 40, 95),
        "resp_rate": _clamp(rng.gauss(p["resp_rate"]["mean"], p["resp_rate"]["sd"]), 12, 18),
        "spo2": _clamp(rng.gauss(p["spo2"]["mean"], p["spo2"]["sd"]), 95, 100),
        "sleep_duration": _clamp(p["sleep_duration"]["mean"] + (WEEKEND_LIE_IN_H if weekend_wake else 0.0)
                                 + 0.3 * act + rng.gauss(0, p["sleep_duration"]["sd"]), 5.5, 9.8),
        "sleep_efficiency": _clamp(rng.gauss(p["sleep_efficiency"]["mean"],
                                             p["sleep_efficiency"]["sd"]), 85, 99),
        "sleep_onset_hour": onset - 24 if onset >= 12 else onset,   # wearable.py sign convention
        "readiness": float(int(_clamp(rng.gauss(p["readiness"]["mean"], p["readiness"]["sd"])
                                      - 5.0 * act, 40, 99))),
    }
    return {k: round(v, 2) for k, v in vals.items()}


SEEDED_METRICS = tuple(AVG_UK_MALE_20) + ("temp_deviation",)  # incl. previously-seeded


def wipe(session, user_id: int) -> int:
    n = session.execute(
        text("DELETE FROM metric_samples WHERE user_id=:u AND source=:src"),
        {"u": user_id, "src": SOURCE}).rowcount
    # rebuild_user_features only upserts baselines for metrics still present,
    # so drop ghost baselines for the metrics we seeded (recreated on re-seed).
    metrics_sql = ",".join(f"'{m}'" for m in SEEDED_METRICS)
    session.execute(text(
        f"DELETE FROM baselines WHERE user_id=:u AND metric IN ({metrics_sql})"),
        {"u": user_id})
    session.commit()
    return n


def seed(session, user_id: int, seed_val: int, days_back: int | None) -> tuple[int, int]:
    days = real_activity_days(session, user_id)
    if not days:
        raise SystemExit(f"User {user_id} has no real activity data — nothing to anchor on.")
    if days_back:
        cutoff = max(days) - timedelta(days=days_back - 1)
        days = {d: s for d, s in days.items() if d >= cutoff}
    steps_sorted = sorted(days.values())
    median_steps = steps_sorted[len(steps_sorted) // 2] or 1.0

    rng = random.Random(seed_val)
    writer = BatchWriter(session)
    drift, prev_steps = 0.0, median_steps
    for day in sorted(days):
        drift = 0.85 * drift + rng.gauss(0, 0.3)                      # slow AR(1) wobble, bpm
        act = _clamp((prev_steps - median_steps) / median_steps, -1, 1)  # busy yesterday?
        vals = generate_day(rng, day, act, drift)
        for metric, value in vals.items():
            hour = WAKE_H if metric not in ("spo2", "readiness") else NOON_H
            ts = datetime(day.year, day.month, day.day, hour, tzinfo=timezone.utc)
            writer.add(user_id, metric, ts, ts, value,
                       AVG_UK_MALE_20[metric]["unit"], SOURCE, PROVIDER, QUALITY)
        prev_steps = days[day]
    writer.flush()
    return len(days), writer.written


async def recompute_predictions(user_id: int) -> int:
    from app.db import SessionLocal
    from app.predict.model_runtime import load_models
    from app.predict.runtime import compute_cards
    load_models()
    async with SessionLocal() as s:
        result = await compute_cards(s, user_id)
    return len([c for c in result.get("cards", []) if not c.get("locked")])


def clear_prediction_cache() -> None:
    import redis as sync_redis
    r = sync_redis.Redis.from_url(settings.redis_url)
    for key in r.scan_iter("pred:*"):
        r.delete(key)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--user-id", type=int, required=True)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--days-back", type=int, default=None,
                    help="only fill the last N days (default: full real-data range)")
    ap.add_argument("--wipe", action="store_true", help="only delete synthetic-fill rows")
    ap.add_argument("--force", action="store_true",
                    help="allow seeding a demo persona user (normally refused)")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")

    with SyncSession() as session:
        persona = session.execute(
            text("SELECT persona FROM users WHERE id=:u"), {"u": args.user_id}).scalar()
        if persona and not args.force:
            raise SystemExit(
                f"User {args.user_id} is demo persona '{persona}' — refusing to touch "
                "rehearsed demo data. Re-run with --force if you really mean it.")
        removed = wipe(session, args.user_id)
        log.info("removed %d old synthetic-fill rows for user %d", removed, args.user_id)
        if args.wipe:
            days = rebuild_user_features(session, args.user_id)
            print(f"Wiped {removed} filled-in rows for user {args.user_id}; "
                  f"features rebuilt over {days} days.")
            return
        n_days, n_rows = seed(session, args.user_id, args.seed, args.days_back)
        log.info("inserted %d samples across %d days", n_rows, n_days)
        feat_days = rebuild_user_features(session, args.user_id)
        log.info("rebuilt daily features + baselines over %d days", feat_days)

    try:
        clear_prediction_cache()
        unlocked = asyncio.run(recompute_predictions(args.user_id))
        log.info("predictions recomputed: %d unlocked cards", unlocked)
    except Exception as exc:  # dashboard still recomputes lazily on next GET
        unlocked = None
        log.warning("prediction warm-up skipped (%s) — cards will compute on next visit", exc)

    print(f"Done. Filled in {n_rows} health readings across {n_days} days for user "
          f"{args.user_id} (sleep, heart, breathing, oxygen, readiness). "
          + (f"{unlocked} dashboard cards are now unlocked." if unlocked is not None
             else "Open the dashboard to see the new cards."))


if __name__ == "__main__":
    main()
