"""Pure unit tests for app.features.compute.compute_features — pandas in, rows out.

No DB, no fixtures, no `integration` marker. compute_features only ROLLS (means,
stds, z, deltas, slopes); the SUM-vs-AVG split for CUMULATIVE metrics happens in
build.py, so that split is deliberately NOT tested here — only rolling math.
"""
import math
from datetime import date, timedelta

import pandas as pd
import pytest

from app.features.compute import compute_features
from synthetic.personas import PERSONAS, generate

START = date(2026, 1, 1)


def make_df(columns: dict, days: int, start: date = START) -> pd.DataFrame:
    idx = pd.date_range(start=start, periods=days, freq="D")
    return pd.DataFrame({k: pd.Series(v, index=idx) for k, v in columns.items()}, index=idx)


def last_feats(rows: list[tuple]) -> dict:
    return rows[-1][1]


# ---------------------------------------------------------------- rolling means / z

def test_constant_series_rolling_means_equal_constant():
    df = make_df({"resting_hr": [58.0] * 120}, days=120)
    rows, _ = compute_features(df)
    f = last_feats(rows)
    assert f["resting_hr_7d"] == pytest.approx(58.0)
    assert f["resting_hr_14d"] == pytest.approx(58.0)
    assert f["resting_hr_28d"] == pytest.approx(58.0)
    assert f["resting_hr_std28"] == pytest.approx(0.0)
    assert f["resting_hr_7v28"] == pytest.approx(0.0)
    # 120 days > 90, so the 28v90 delta exists and is zero for a flat series
    assert f["resting_hr_28v90"] == pytest.approx(0.0)
    # std == 0 trips the s28 > 1e-9 guard: z becomes NaN and is DROPPED, not 0/inf
    assert "resting_hr_z" not in f


def test_z_score_near_zero_when_last_value_sits_at_mean():
    # alternating 57/59 (std ~1) with the final day forced onto the mean → z ≈ 0
    vals = [57.0 if i % 2 == 0 else 59.0 for i in range(59)] + [58.0]
    df = make_df({"resting_hr": vals}, days=60)
    rows, _ = compute_features(df)
    f = last_feats(rows)
    assert f["resting_hr_28d"] == pytest.approx(58.0, abs=0.1)
    assert abs(f["resting_hr_z"]) < 0.1


def test_dow_and_row_dates():
    df = make_df({"resting_hr": [58.0] * 10}, days=10)
    rows, _ = compute_features(df)
    assert len(rows) == 10
    last_date, f = rows[-1]
    assert last_date == START + timedelta(days=9)
    assert f["dow"] == last_date.weekday()


# ---------------------------------------------------------------- step-change deltas

def test_step_change_gives_signed_28v90():
    # 150 flat days then a 50-day plateau: last 28d window is fully post-step,
    # the window 90 days earlier is fully pre-step → delta is exactly the step.
    rhr = [60.0] * 150 + [70.0] * 50
    ws = [1.40] * 150 + [1.20] * 50
    df = make_df({"resting_hr": rhr, "walking_speed": ws}, days=200)
    rows, _ = compute_features(df)
    f = last_feats(rows)
    assert f["resting_hr_28v90"] == pytest.approx(10.0)   # up-step → positive
    assert f["walking_speed_28v90"] == pytest.approx(-0.2)  # down-step → negative
    # both trailing windows sit inside the plateau, so 7v28 is back to zero
    assert f["resting_hr_7v28"] == pytest.approx(0.0)


# ---------------------------------------------------------------- temp_deviation derivation

def test_temp_deviation_derived_from_wrist_temp():
    wt = [34.0] * 59 + [34.5]  # flat, then a warm last night
    df = make_df({"wrist_temp": wt}, days=60)
    rows, _ = compute_features(df)
    f = last_feats(rows)
    # derived deviation = wrist_temp - rolling-28 mean; last day ≈ +0.5 * 27/28
    assert "temp_deviation" in f
    assert f["temp_deviation"] == pytest.approx(0.5 * 27 / 28, abs=0.01)
    # and the derived column gets full rolling treatment like any ROLLING metric
    assert "temp_deviation_28d" in f
    # flat days sit at exactly 0 deviation
    flat_day = rows[40][1]
    assert flat_day["temp_deviation"] == pytest.approx(0.0)


def test_temp_deviation_not_overwritten_when_already_present():
    df = make_df({"wrist_temp": [34.0] * 60, "temp_deviation": [0.2] * 60}, days=60)
    rows, _ = compute_features(df)
    f = last_feats(rows)
    # provided column wins; wrist_temp derivation (which would give 0.0) must not run
    assert f["temp_deviation"] == pytest.approx(0.2)


# ---------------------------------------------------------------- has_* completeness flags

def test_has_flags_reflect_channel_presence():
    df = make_df({"resting_hr": [58.0] * 40}, days=40)
    rows, _ = compute_features(df)
    f = last_feats(rows)
    assert f["has_resting_hr"] is True
    # channels never supplied are flagged False, not missing
    assert f["has_steps"] is False
    assert f["has_hrv_sdnn"] is False
    assert f["has_sleep_duration"] is False


def test_has_flag_false_on_a_gap_day():
    # drop one calendar day; asfreq("D") reinserts it as NaN → that row's raw value
    # is dropped and its has_* flag goes False, while neighbours stay True
    idx = pd.date_range(start=START, periods=40, freq="D")
    s = pd.Series(58.0, index=idx)
    gap = idx[20]
    df = pd.DataFrame({"resting_hr": s.drop(gap)})
    rows, _ = compute_features(df)
    by_date = {d: f for d, f in rows}
    assert by_date[gap.date()]["has_resting_hr"] is False
    assert "resting_hr" not in by_date[gap.date()]
    assert by_date[idx[19].date()]["has_resting_hr"] is True


# ---------------------------------------------------------------- baselines

def test_baselines_have_28d_and_90d_with_mean_std():
    df = make_df({"resting_hr": [58.0] * 120}, days=120)
    _, brows = compute_features(df)
    windows = {(b["metric"], b["window"]) for b in brows}
    assert ("resting_hr", "28d") in windows
    assert ("resting_hr", "90d") in windows
    for b in brows:
        assert set(b) == {"metric", "window", "mean", "std"}
        assert b["mean"] == pytest.approx(58.0)
        assert b["std"] == pytest.approx(0.0)


def test_baseline_min_count_guard():
    # 10 days: 28d window needs >= max(3, 28//6)=4 points → present;
    # 90d window needs >= max(3, 90//6)=15 → absent.
    _, brows = compute_features(make_df({"resting_hr": [58.0] * 10}, days=10))
    windows = [b["window"] for b in brows if b["metric"] == "resting_hr"]
    assert windows == ["28d"]

    # 3 days clears neither guard → no baselines at all
    _, brows_short = compute_features(make_df({"resting_hr": [58.0] * 3}, days=3))
    assert brows_short == []


def test_baselines_only_for_present_rolling_metrics():
    _, brows = compute_features(make_df({"resting_hr": [58.0] * 120}, days=120))
    assert {b["metric"] for b in brows} == {"resting_hr"}


# ---------------------------------------------------------------- NaN / inf hygiene

def test_no_nan_or_inf_leaks_into_feature_dicts():
    vals = [58.0] * 60
    vals[30] = float("inf")  # a corrupt raw value must be swallowed, not emitted
    df = make_df({"resting_hr": vals}, days=60)
    rows, _ = compute_features(df)
    for d, f in rows:
        for k, v in f.items():
            if isinstance(v, bool):
                continue
            assert math.isfinite(v), f"{k}={v!r} on {d} is not finite"
    # the inf day itself: raw key dropped, completeness flag False
    inf_day = rows[30][1]
    assert "resting_hr" not in inf_day
    assert inf_day["has_resting_hr"] is False


def test_warmup_rows_omit_unripe_windows():
    df = make_df({"resting_hr": [58.0] * 120}, days=120)
    rows, _ = compute_features(df)
    first = rows[0][1]
    # day 0: no rolling window has enough points (7d needs 3, 28d needs 7, slopes 14/45)
    for suffix in ("_7d", "_14d", "_28d", "_std28", "_std7", "_z", "_7v28",
                   "_28v90", "_slope90", "_slope28"):
        assert f"resting_hr{suffix}" not in first
    # but the raw value, dow and flags are there
    assert first["resting_hr"] == pytest.approx(58.0)
    assert "dow" in first and first["has_resting_hr"] is True


# ---------------------------------------------------------------- persona drift end-to-end

def test_david_cardio_drift_yields_positive_slope_and_delta():
    david = next(p for p in PERSONAS if p.key == "david")  # seed 102 → deterministic
    recs = generate(david, days=300, end=date(2026, 7, 17))
    df = pd.DataFrame(recs)
    df.index = pd.to_datetime(df.pop("date"))
    rows, brows = compute_features(df)
    f = last_feats(rows)
    # ~+9 bpm ramp over the final ~120 days → clearly positive per-day slope
    assert f["resting_hr_slope90"] > 0.03
    assert f["resting_hr_slope28"] > 0.0
    # 28d mean now vs 90 days ago captures most of the drift (docs/05 R2 is +4/90d)
    assert f["resting_hr_28v90"] > 2.0
    # David's gait slows in the same window (watch device → gait channels present)
    assert f["walking_speed_28v90"] < -0.05
    assert f["has_resting_hr"] is True
    # long series easily clears both baseline guards
    windows = {(b["metric"], b["window"]) for b in brows}
    assert ("resting_hr", "28d") in windows and ("resting_hr", "90d") in windows
