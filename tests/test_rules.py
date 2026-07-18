"""Unit tests for the research rules R1-R8 (app/predict/rules.py).

These are the highest-value new coverage: they pin every rule's threshold at the
boundary (just-below = no fire, at/above = fire; amber vs red), which the end-to-end
persona checks (g4_check) can't do — g4_check only asserts set membership, so a
threshold regression that still fires *some* rule would pass it.

Pure: no DB, no HTTP. `make_ctx` fabricates the exact Ctx shape evaluate() consumes.
"""
from datetime import date

import pytest

from app.predict.rules import RULES, evaluate
from tests.factories import HEALTHY, make_ctx


def _fire(ctx, area):
    """Run one area's rule directly; return (level, evidence, tech) or None."""
    _id, fn = RULES[area]
    return fn(ctx)


# ---------------- R1 illness onset ----------------

def test_r1_no_fire_when_breathing_normal():
    assert _fire(make_ctx(), "illness") is None


def test_r1_amber_breathing_only_presymptom():
    # resp +1.5 vs 28d baseline, no heart/HRV second signal → amber (pre-symptom)
    ctx = make_ctx({"resp_rate": 15.5, "resp_rate_28d": 14.0})
    res = _fire(ctx, "illness")
    assert res is not None and res[0] == "amber"


def test_r1_red_when_breathing_plus_heart_signal():
    ctx = make_ctx({"resp_rate": 15.5, "resp_rate_28d": 14.0,
                    "resting_hr": 64.0, "resting_hr_28d": 58.0})  # RHR +6 ≥ +5
    res = _fire(ctx, "illness")
    assert res is not None and res[0] == "red"


def test_r1_below_threshold_does_not_fire():
    ctx = make_ctx({"resp_rate": 15.39, "resp_rate_28d": 14.0})  # +1.39 < 1.5
    assert _fire(ctx, "illness") is None


# ---------------- R2 cardio drift ----------------

@pytest.mark.parametrize("delta,expect", [(3.9, None), (4.0, "amber"), (6.0, "red")])
def test_r2_cardio_thresholds(delta, expect):
    ctx = make_ctx({"resting_hr_28v90": delta})
    res = _fire(ctx, "cardio")
    assert (res[0] if res else None) == expect


# ---------------- R3 mobility ----------------

def test_r3_walking_speed_amber_at_minus_10pct():
    # prior = mean28 - d90 = 1.26 - (-0.14) = 1.40 → rel = -0.10
    ctx = make_ctx({"walking_speed_28d": 1.26, "walking_speed_28v90": -0.14})
    res = _fire(ctx, "mobility")
    assert res is not None and res[0] == "amber"


def test_r3_walking_speed_red_at_minus_15pct():
    ctx = make_ctx({"walking_speed_28d": 1.19, "walking_speed_28v90": -0.21})  # rel -0.15
    res = _fire(ctx, "mobility")
    assert res is not None and res[0] == "red"


def test_r3_below_threshold_no_fire():
    ctx = make_ctx({"walking_speed_28d": 1.27, "walking_speed_28v90": -0.13})  # rel ≈ -0.093
    assert _fire(ctx, "mobility") is None


def test_r3_steadiness_low_fires():
    ctx = make_ctx({"walking_steadiness_28d": 79.0})
    res = _fire(ctx, "mobility")
    assert res is not None and res[0] == "amber"


# ---------------- R4 recovery / burnout ----------------

def test_r4_no_fire_when_recovered():
    assert _fire(make_ctx(), "recovery") is None


def test_r4_amber_hrv_suppressed_plus_sleep_deficit():
    # z90 = (36 - 45)/6 = -1.5 ; sleep deficit = 7.3 - 6.0 = 1.3h ≥ 1
    ctx = make_ctx({"hrv_sdnn_7d": 36.0, "sleep_duration_7d": 6.0})
    res = _fire(ctx, "recovery")
    assert res is not None and res[0] == "amber"


def test_r4_red_when_hrv_deeply_suppressed_and_high_load():
    ctx = make_ctx({"hrv_sdnn_7d": 33.0, "sleep_duration_7d": 6.0,  # z90 = -2.0
                    "recovery_score_28d": 40.0})                     # load flag
    res = _fire(ctx, "recovery")
    assert res is not None and res[0] == "red"


def test_r4_hrv_suppressed_but_no_deficit_or_load_no_fire():
    ctx = make_ctx({"hrv_sdnn_7d": 36.0})  # z90 -1.5 but sleep normal, no load
    assert _fire(ctx, "recovery") is None


# ---------------- R5 sleep regularity ----------------

@pytest.mark.parametrize("sd_hours,expect", [(1.4, None), (1.5, "amber"), (2.0, "amber")])
def test_r5_sleep_onset_sd(sd_hours, expect):
    ctx = make_ctx(baselines={"sleep_onset_hour": {"28d": (23.0, sd_hours), "90d": (23.0, sd_hours)}})
    res = _fire(ctx, "sleep")
    assert (res[0] if res else None) == expect


# ---------------- R6 cycle / perimenopause ----------------

def test_r6_fires_for_older_with_unstable_temp():
    ctx = make_ctx(age=51, baselines={"temp_deviation": {"28d": (0.0, 0.20), "90d": (0.0, 0.20)}})
    res = _fire(ctx, "cycle")
    assert res is not None and res[0] == "amber"


def test_r6_does_not_fire_under_45():
    ctx = make_ctx(age=34, baselines={"temp_deviation": {"28d": (0.0, 0.20), "90d": (0.0, 0.20)}})
    assert _fire(ctx, "cycle") is None


# ---------------- R7 fall risk ----------------

def test_r7_amber_double_support_up_and_steadiness_low():
    # prior = 31.2 - 5.2 = 26 → rel = +0.20 ; steadiness 80 < 82
    ctx = make_ctx({"walking_double_support_28d": 31.2, "walking_double_support_28v90": 5.2,
                    "walking_steadiness_28d": 80.0})
    res = _fire(ctx, "fall_risk")
    assert res is not None and res[0] == "amber"


def test_r7_red_when_double_support_up_25pct():
    ctx = make_ctx({"walking_double_support_28d": 32.5, "walking_double_support_28v90": 6.5,
                    "walking_steadiness_28d": 80.0})  # rel +0.25
    res = _fire(ctx, "fall_risk")
    assert res is not None and res[0] == "red"


def test_r7_no_fire_if_steadiness_ok():
    ctx = make_ctx({"walking_double_support_28d": 32.5, "walking_double_support_28v90": 6.5,
                    "walking_steadiness_28d": 90.0})  # steadiness fine
    assert _fire(ctx, "fall_risk") is None


# ---------------- R8 engagement lapse ----------------

@pytest.mark.parametrize("gap_days,expect", [(4, None), (5, "amber"), (12, "amber")])
def test_r8_engagement_gap(gap_days, expect):
    from datetime import timedelta
    today = date(2026, 7, 18)
    ctx = make_ctx(last=today - timedelta(days=gap_days), today=today)
    res = _fire(ctx, "engagement")
    assert (res[0] if res else None) == expect


# ---------------- evaluate() structure + invariants ----------------

def test_evaluate_one_card_per_area_and_sorted():
    cards = evaluate(make_ctx())
    areas = [c["area"] for c in cards]
    assert len(areas) == len(set(areas)), "exactly one card per area"
    # worst risk first among unlocked; locked pushed to the end
    order = {"red": 0, "amber": 1, "green": 2}
    unlocked = [c for c in cards if not c["locked"]]
    ranks = [order[c["risk_level"]] for c in unlocked]
    assert ranks == sorted(ranks)


def test_iphone_only_locks_wearable_areas():
    # only activity + gait channels present → wearable areas lock, gait areas still evaluate
    f = {k: v for k, v in HEALTHY.items()
         if k.startswith(("steps", "walking", "dow"))}
    ctx = make_ctx()
    ctx.f = f
    cards = {c["area"]: c for c in evaluate(ctx)}
    for area in ("illness", "cardio", "recovery", "sleep", "cycle"):
        assert cards[area]["locked"] is True, f"{area} should be locked without wearable data"
    assert cards["mobility"]["locked"] is False


def test_fired_cards_carry_citation_and_green_do_not():
    ctx = make_ctx({"resting_hr_28v90": 6.0})  # cardio red
    cards = {c["area"]: c for c in evaluate(ctx)}
    assert cards["cardio"]["risk_level"] == "red"
    assert cards["cardio"]["citation"] and cards["cardio"]["citation"]["short"]
    assert cards["cardio"]["source_rule"] == "R2"
    # a green area carries no citation
    green = next(c for c in cards.values() if c["risk_level"] == "green" and not c["locked"])
    assert green["citation"] is None


# ============================================================================
# Expanded top-Western-condition rules R10-R17 (docs/05b)
# ============================================================================

# ---- R10 metabolic (prediabetes/T2D + dyslipidaemia cluster) ----

def test_r10_no_fire_below_rhr_gate():
    ctx = make_ctx({"resting_hr_28v90": 6.0,          # < +7 gate
                    "weight_28d": 80.0, "weight_28v90": 2.0})
    assert _fire(ctx, "metabolic") is None


def test_r10_amber_gate_plus_one_escalator():
    ctx = make_ctx({"resting_hr_28v90": 8.0,
                    "weight_28d": 80.0, "weight_28v90": 2.0})  # weight rel ≈ +2.6%
    res = _fire(ctx, "metabolic")
    assert res is not None and res[0] == "amber"


def test_r10_red_full_cluster():
    ctx = make_ctx({"resting_hr_28v90": 8.0,
                    "hrv_sdnn_28d": 35.0, "hrv_sdnn_28v90": -8.0,   # rel ≈ -18.6%
                    "weight_28d": 80.0, "weight_28v90": 2.0,        # rel ≈ +2.6%
                    "sleep_duration_28d": 5.5})                     # intensifier
    res = _fire(ctx, "metabolic")
    assert res is not None and res[0] == "red"


def test_r10_gate_without_escalator_no_fire():
    ctx = make_ctx({"resting_hr_28v90": 8.0})  # RHR up but no HRV/VO2/weight escalator
    assert _fire(ctx, "metabolic") is None


# ---- R11 hypertension ----

def test_r11_amber_rhr_plus_hrv():
    ctx = make_ctx({"resting_hr_28v90": 8.0,
                    "hrv_sdnn_28d": 35.0, "hrv_sdnn_28v90": -8.0})
    res = _fire(ctx, "hypertension")
    assert res is not None and res[0] == "amber"


def test_r11_red_adds_weight():
    ctx = make_ctx({"resting_hr_28v90": 8.0,
                    "hrv_sdnn_28d": 35.0, "hrv_sdnn_28v90": -8.0,
                    "weight_28d": 80.0, "weight_28v90": 3.0})  # rel ≈ +3.9%
    res = _fire(ctx, "hypertension")
    assert res is not None and res[0] == "red"


def test_r11_no_fire_without_hrv_drop():
    ctx = make_ctx({"resting_hr_28v90": 8.0})  # HRV steady
    assert _fire(ctx, "hypertension") is None


# ---- R12 afib ----

def test_r12_red_on_device_burden():
    ctx = make_ctx({"afib_burden_7d": 1.5})
    res = _fire(ctx, "afib")
    assert res is not None and res[0] == "red"


def test_r12_no_fire_when_rhythm_regular():
    assert _fire(make_ctx(), "afib") is None


# ---- R13 sleep apnea ----

def test_r13_requires_fragmentation():
    # low oxygen but sleep not fragmented → no fire (fragmentation is the anchor)
    ctx = make_ctx({"spo2_28d": 92.0, "sleep_efficiency_28d": 90.0})
    assert _fire(ctx, "sleep_apnea") is None


def test_r13_amber_frag_plus_one_oxygen_signal():
    ctx = make_ctx({"sleep_efficiency_28d": 80.0, "spo2_28d": 92.0})  # frag + low_ox
    res = _fire(ctx, "sleep_apnea")
    assert res is not None and res[0] == "amber"


def test_r13_red_frag_low_ox_and_variability():
    ctx = make_ctx({"sleep_efficiency_28d": 78.0, "spo2_28d": 92.0, "spo2_std28": 2.0})
    res = _fire(ctx, "sleep_apnea")
    assert res is not None and res[0] == "red"


# ---- R14 respiratory ----

def test_r14_amber_prodrome():
    ctx = make_ctx({"resp_rate_7v28": 2.0, "spo2_28d": 93.0, "spo2_7d": 93.0,
                    "steps_28d": 4000.0, "steps_28v90": -1500.0})  # steps rel < -15%
    res = _fire(ctx, "respiratory")
    assert res is not None and res[0] == "amber"


def test_r14_red_when_oxygen_drops_low():
    ctx = make_ctx({"resp_rate_7v28": 2.0, "spo2_28d": 91.0, "spo2_7d": 90.0,
                    "steps_28d": 4000.0, "steps_28v90": -1500.0})
    res = _fire(ctx, "respiratory")
    assert res is not None and res[0] == "red"


def test_r14_no_fire_without_oxygen_or_activity_signal():
    ctx = make_ctx({"resp_rate_7v28": 2.0})  # breathing up but oxygen fine, activity steady
    assert _fire(ctx, "respiratory") is None


# ---- R15 fitness ----

def test_r15_amber_vo2_arm():
    ctx = make_ctx({"vo2max_28d": 30.0, "vo2max_28v90": -4.0})  # rel ≈ -11.8%
    res = _fire(ctx, "fitness")
    assert res is not None and res[0] == "amber"


def test_r15_red_both_arms():
    ctx = make_ctx({"vo2max_28d": 30.0, "vo2max_28v90": -4.0,
                    "steps_28d": 4200.0, "steps_28v90": -2000.0})
    res = _fire(ctx, "fitness")
    assert res is not None and res[0] == "red"


def test_r15_no_fire_when_fit():
    assert _fire(make_ctx(), "fitness") is None


# ---- R16 weight ----

def test_r16_amber_weight_up_with_corroborator():
    ctx = make_ctx({"weight_28d": 84.0, "weight_28v90": 5.0,        # rel ≈ +6.3%
                    "resting_hr_28v90": 6.0})                        # RHR corroborator
    res = _fire(ctx, "weight")
    assert res is not None and res[0] == "amber"


def test_r16_red_when_sleep_fragments():
    ctx = make_ctx({"weight_28d": 84.0, "weight_28v90": 5.0,
                    "resting_hr_28v90": 6.0, "sleep_efficiency_28d": 82.0})
    res = _fire(ctx, "weight")
    assert res is not None and res[0] == "red"


def test_r16_no_fire_without_corroborator():
    ctx = make_ctx({"weight_28d": 84.0, "weight_28v90": 5.0})  # weight up but nothing else
    assert _fire(ctx, "weight") is None


# ---- R17 mood ----

def test_r17_no_fire_below_three_signals():
    ctx = make_ctx({"steps_28d": 5000.0, "steps_28v90": -2500.0})  # only activity signal
    assert _fire(ctx, "mood") is None


def test_r17_amber_three_signals():
    ctx = make_ctx({"steps_28d": 5000.0, "steps_28v90": -2500.0,      # activity −33%
                    "hrv_sdnn_28d": 40.0, "hrv_sdnn_28v90": -6.0,     # recovery −13%
                    "resting_hr_28v90": 6.0})                          # rhr +6
    res = _fire(ctx, "mood")
    assert res is not None and res[0] == "amber"


def test_r17_red_four_signals():
    ctx = make_ctx({"steps_28d": 5000.0, "steps_28v90": -2500.0,
                    "hrv_sdnn_28d": 40.0, "hrv_sdnn_28v90": -6.0,
                    "resting_hr_28v90": 6.0, "sleep_efficiency_28d": 82.0,
                    "sleep_efficiency_28v90": -7.0},
                   baselines={"sleep_onset_hour": {"28d": (23.0, 1.2), "90d": (23.0, 1.2)}})
    res = _fire(ctx, "mood")
    assert res is not None and res[0] == "red"
