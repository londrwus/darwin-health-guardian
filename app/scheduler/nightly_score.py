"""Nightly scorer (G5.2). Rescores every user, compares vs personal baselines and
their plan, and writes drift_events for anything that warrants a check-in call.

Drift = a newly fired amber/red card (illness/cardio/recovery/... ) OR an R8
engagement lapse (no data for 5+ days). Idempotent per (user, area, day-ish):
we don't stack duplicate 'new' events for the same area.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.logging_setup import log
from app.models import DriftEvent, Plan, User
from app.predict.model_runtime import apply_model
from app.predict.rules import Ctx, evaluate
from synthetic.personas import PERSONAS

_PERSONA_DEMO = {p.key: (p.age, p.sex) for p in PERSONAS}
_PERSONA_DEMO["presenter"] = (40, "M")
_PERSONA_DEMO["greg"] = (55, "M")


def _load_ctx_sync(session: Session, user: User) -> Ctx | None:
    from datetime import date

    from app.models import Baseline, DailyFeature

    row = session.execute(
        select(DailyFeature.date, DailyFeature.feature)
        .where(DailyFeature.user_id == user.id)
        .order_by(DailyFeature.date.desc()).limit(1)).first()
    if row is None:
        return None
    last_date, feature = row
    brows = session.execute(
        select(Baseline.metric, Baseline.window, Baseline.mean, Baseline.std)
        .where(Baseline.user_id == user.id)).all()
    baselines: dict = {}
    for metric, window, mean, std in brows:
        baselines.setdefault(metric, {})[window] = (mean, std)
    age, sex = _PERSONA_DEMO.get(user.persona or "", (45, "F"))
    return Ctx(f=feature, b=baselines, age=age, sex=sex, last_date=last_date, today=date(2026, 7, 18))


def score_all(session: Session) -> list[dict]:
    """Rescore all users; create drift_events for new fired cards / lapses. Returns created events."""
    users = session.execute(select(User)).scalars().all()
    created = []
    for user in users:
        ctx = _load_ctx_sync(session, user)
        if ctx is None:
            continue
        cards = evaluate(ctx)
        apply_model(ctx, cards)
        for c in cards:
            if c["locked"] or c["risk_level"] == "green":
                continue
            existing = session.execute(
                select(DriftEvent).where(
                    DriftEvent.user_id == user.id, DriftEvent.area == c["area"],
                    DriftEvent.status.in_(("new", "call_queued")))).scalar_one_or_none()
            if existing is not None:
                continue
            evt = DriftEvent(user_id=user.id, area=c["area"], status="new",
                             detail={"risk_level": c["risk_level"], "rule": c.get("source_rule"),
                                     "evidence": c.get("evidence"), "headline": c.get("headline"),
                                     "action": c.get("action"),
                                     "citation": c.get("citation"), "model_score": c.get("model_score")})
            session.add(evt)
            created.append({"user_id": user.id, "persona": user.persona, "area": c["area"],
                            "risk_level": c["risk_level"], "rule": c.get("source_rule")})
    session.commit()
    log.info("nightly_scored", users=len(users), drift_events=len(created))
    return created
