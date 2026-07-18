import math
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.features.compute import CUMULATIVE, ROLLING_METRICS
from app.models import DailyFeature, Prediction

router = APIRouter(tags=["metrics"])

MAX_POINTS = 400

KNOWN_METRICS = set(ROLLING_METRICS) | CUMULATIVE
# Apple exports store HRV as hrv_sdnn; Whoop/Oura store hrv_rmssd. For charting they
# are the same signal — serve whichever one the user's device actually recorded.
HRV_GROUP = ["hrv_sdnn", "hrv_rmssd"]

# prediction area → the metric its flags belong on (for timeline markers)
AREA_METRICS = {
    "illness": ["resp_rate", "resting_hr"],
    "cardio": ["resting_hr", "hrv_sdnn"],
    "mobility": ["walking_speed", "walking_steadiness"],
    "recovery": ["hrv_sdnn", "recovery_score"],
    "sleep": ["sleep_duration", "sleep_onset_hour"],
    "cycle": ["temp_deviation"],
    "fall_risk": ["walking_double_support", "walking_steadiness"],
    "engagement": ["steps"],
    # ---- expanded areas R10-R17 (docs/05b) ----
    "metabolic": ["resting_hr", "weight"],
    "hypertension": ["resting_hr", "hrv_sdnn"],
    "afib": ["resting_hr"],
    "sleep_apnea": ["spo2", "sleep_efficiency"],
    "respiratory": ["resp_rate", "spo2"],
    "fitness": ["vo2max", "steps"],
    "weight": ["weight", "steps"],
    "mood": ["steps", "sleep_duration"],
}


@router.get("/metrics/{user_id}/series")
async def metric_series(
    user_id: int,
    metric: str = Query(..., description="canonical metric name, e.g. resting_hr"),
    days: int = Query(365, ge=7, le=730),
    session: AsyncSession = Depends(get_session),
):
    if metric == "hrv":
        candidates = list(HRV_GROUP)
    elif metric in HRV_GROUP:
        candidates = [metric] + [m for m in HRV_GROUP if m != metric]
    else:
        candidates = [metric]
    if candidates[0] not in KNOWN_METRICS:
        raise HTTPException(404, f"We don't have a measurement called '{metric}'. Check the metric name and try again.")

    # Anchor the window to the user's latest data so personas whose data ends
    # in the past (e.g. Greg's engagement gap) still chart their history.
    latest = (await session.execute(
        select(func.max(DailyFeature.date)).where(DailyFeature.user_id == user_id))).scalar()
    if latest is None:
        raise HTTPException(404, "No data for this person yet. Upload a health export first.")
    since = min(date.today(), latest) - timedelta(days=days)
    rows = (await session.execute(
        select(DailyFeature.date, DailyFeature.feature)
        .where(DailyFeature.user_id == user_id, DailyFeature.date >= since)
        .order_by(DailyFeature.date))).all()
    if not rows:
        raise HTTPException(404, "No data for this person yet. Upload a health export first.")

    served = next((m for m in candidates
                   if any(f.get(m) is not None for _, f in rows)), candidates[0])

    points = []
    for d, feature in rows:
        v = feature.get(served)
        mean = feature.get(f"{served}_28d")
        std = feature.get(f"{served}_std28")
        low = high = None
        if mean is not None and std is not None:
            low, high = round(mean - std, 3), round(mean + std, 3)
        points.append({"date": d.isoformat(), "value": v,
                       "baseline": mean, "baseline_low": low, "baseline_high": high})

    stride = max(1, math.ceil(len(points) / MAX_POINTS))
    if stride > 1:
        keep = points[::stride]
        if keep[-1]["date"] != points[-1]["date"]:
            keep.append(points[-1])
        points = keep

    preds = (await session.execute(
        select(Prediction).where(
            Prediction.user_id == user_id,
            Prediction.risk_level.in_(("amber", "red")))
        .order_by(Prediction.run_at))).scalars().all()
    flags = [
        {"date": p.run_at.date().isoformat(), "area": p.area,
         "risk_level": p.risk_level, "headline": p.headline}
        for p in preds if set(candidates) & set(AREA_METRICS.get(p.area, []))
    ]
    return {"metric": metric, "metric_served": served, "days": days, "points": points, "flags": flags}
