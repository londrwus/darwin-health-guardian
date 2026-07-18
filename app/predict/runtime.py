"""Prediction runtime: fetch pre-built features → rules (+ model in G4.3) → cards.

Everything on this path is in-process and single-query — no network hop — so the
cards render well within the ≤2s budget (docs/02). DeepSeek narrative streams
separately and is never awaited here.
"""
import time
from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.logging_setup import log
from app.models import Baseline, DailyFeature, User
from app.predict.rules import Ctx, evaluate
from synthetic.personas import PERSONAS

_PERSONA_DEMO = {p.key: (p.age, p.sex) for p in PERSONAS}
_PERSONA_DEMO["presenter"] = (40, "M")
_PERSONA_DEMO["greg"] = (55, "M")
TODAY = date(2026, 7, 18)  # evaluation "today" = day after the personas' last data


async def load_ctx(session: AsyncSession, user_id: int, as_of: date | None = None) -> tuple[Ctx | None, User | None]:
    user = (await session.execute(select(User).where(User.id == user_id))).scalar_one_or_none()
    if user is None:
        return None, None
    q = select(DailyFeature.date, DailyFeature.feature).where(DailyFeature.user_id == user_id)
    if as_of is not None:
        q = q.where(DailyFeature.date <= as_of)
    row = (await session.execute(q.order_by(DailyFeature.date.desc()).limit(1))).first()
    if row is None:
        return None, user
    last_date, feature = row
    brows = (await session.execute(
        select(Baseline.metric, Baseline.window, Baseline.mean, Baseline.std)
        .where(Baseline.user_id == user_id))).all()
    baselines: dict = {}
    for metric, window, mean, std in brows:
        baselines.setdefault(metric, {})[window] = (mean, std)
    age, sex = _PERSONA_DEMO.get(user.persona or "", (45, "F"))
    if user.dob:  # demographics parsed from an uploaded Apple export win over persona defaults
        age = max(0, (TODAY - user.dob).days // 365)
    if user.sex:
        sex = user.sex
    # A rewound as_of (demo timeline) IS "today" for that view — otherwise R8
    # measures the data gap against wall-clock today and misfires on rewind.
    ctx = Ctx(f=feature, b=baselines, age=age, sex=sex, last_date=last_date,
              today=as_of if as_of is not None else TODAY)
    return ctx, user


async def compute_cards(session: AsyncSession, user_id: int, as_of: date | None = None) -> dict:
    t0 = time.perf_counter()
    ctx, user = await load_ctx(session, user_id, as_of=as_of)
    t_fetch = time.perf_counter()
    if user is None:
        return {"error": "user_not_found"}
    if ctx is None:
        return {"user_id": user_id, "cards": [], "message": "No health data yet. Upload an export to begin."}

    cards = evaluate(ctx)
    t_rules = time.perf_counter()

    # G4.3 will merge model scores here (rules raise, never lower).
    from app.predict.model_runtime import apply_model
    apply_model(ctx, cards)
    t_model = time.perf_counter()

    timing = {
        "fetch_ms": round((t_fetch - t0) * 1000, 1),
        "rules_ms": round((t_rules - t_fetch) * 1000, 1),
        "model_ms": round((t_model - t_rules) * 1000, 1),
        "total_ms": round((t_model - t0) * 1000, 1),
    }
    log.info("predictions_computed", user_id=user_id, persona=user.persona, **timing,
             fired=[c["area"] for c in cards if c["risk_level"] != "green" and not c["locked"]])
    return {"user_id": user_id, "as_of": ctx.last_date.isoformat(), "cards": cards, "timing": timing}
