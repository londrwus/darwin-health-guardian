"""Pure unit tests for the synthetic persona generator (synthetic/personas.py)
and the provider-shaped file writers (synthetic/writers.py).

No DB, no network, no marks: generate() is a pure function and every persona
carries a fixed RNG seed, so each series is fully deterministic. Storyline
assertions compare early-window vs late-window means and assert DIRECTION with
lenient margins — enough to prove the storyline fires, robust to noise/tweaks.
"""
import json
import zipfile
from datetime import date, timedelta

import numpy as np

import synthetic.writers as writers
from synthetic.personas import DEFAULT_DAYS, PERSONAS, TODAY, generate
from synthetic.writers import write_persona_file

P = {p.key: p for p in PERSONAS}
DAYS = DEFAULT_DAYS  # 300

WEARABLE_CHANNELS = ("resting_hr", "hrv", "resp_rate", "temp_deviation",
                     "sleep_dur_h", "sleep_eff", "bed_onset_h")

# generate() is pure and cheap — build each persona's canonical series once.
_SERIES: dict[str, list[dict]] = {}


def series(key: str) -> list[dict]:
    if key not in _SERIES:
        _SERIES[key] = generate(P[key], days=DAYS)
    return _SERIES[key]


def mean_of(rows, key: str) -> float:
    """Mean over rows where the channel is present (missingness drops ~4% of days)."""
    vals = [r[key] for r in rows if key in r]
    assert vals, f"no '{key}' values in the given slice"
    return float(np.mean(vals))


# ---------------------------------------------------------------- roster

def test_roster_has_unique_keys_and_seeds():
    # 6 original demo personas + 8 expanded top-Western-condition personas (docs/05b)
    assert len(PERSONAS) == 14
    assert len({p.key for p in PERSONAS}) == len(PERSONAS), "persona keys must be unique"
    assert len({p.seed for p in PERSONAS}) == len(PERSONAS), "persona seeds must be unique"
    stories = {p.story for p in PERSONAS}
    assert {"cycle", "cardio_drift", "overtraining", "illness", "perimenopause", "fall_risk"} <= stories
    assert {"metabolic_drift", "hypertension_drift", "afib", "copd_flare", "sleep_apnea",
            "weight_gain", "fitness_decline", "low_mood"} <= stories


# ---------------------------------------------------------------- 1. determinism

def test_generate_is_deterministic():
    for key in ("david", "james", "maya"):
        a = generate(P[key], days=120)
        b = generate(P[key], days=120)
        assert a == b, f"{key}: same seed must yield an identical series"


# ---------------------------------------------------------------- 2. length + dates

def test_length_and_date_monotonicity():
    for p in PERSONAS:
        s = series(p.key)
        assert len(s) == DAYS
        expected_end = TODAY - timedelta(days=p.end_offset)
        assert s[-1]["date"] == expected_end
        assert s[0]["date"] == expected_end - timedelta(days=DAYS - 1)
        # strictly increasing, consecutive days
        assert all(b["date"] - a["date"] == timedelta(days=1)
                   for a, b in zip(s, s[1:]))


def test_days_and_end_params_respected():
    s = generate(P["maya"], days=45)
    assert len(s) == 45 and s[-1]["date"] == TODAY

    custom_end = date(2026, 3, 1)
    s = generate(P["maya"], days=30, end=custom_end)
    assert len(s) == 30 and s[-1]["date"] == custom_end


# ---------------------------------------------------------------- 3. channel presence

def test_iphone_only_persona_has_no_wearable_channels():
    s = series("james")  # iphone-only
    for rec in s:
        assert "steps" in rec
        for ch in ("walking_speed", "walking_asymmetry",
                   "walking_double_support", "walking_steadiness"):
            assert ch in rec
        for ch in WEARABLE_CHANNELS:
            assert ch not in rec, f"iphone-only persona must not emit {ch}"


def test_wearable_personas_have_heart_sleep_channels():
    for key in ("david", "sarah", "maya", "tom"):  # watch, watch, oura, whoop
        s = series(key)
        for ch in ("resting_hr", "hrv", "resp_rate", "sleep_dur_h", "sleep_eff"):
            assert any(ch in r for r in s), f"{key}: expected wearable channel {ch}"

    # gait is an Apple-device thing: watch has it, oura/whoop don't
    assert all("walking_speed" in r for r in series("david"))
    assert not any("walking_speed" in r for r in series("maya"))
    assert not any("walking_speed" in r for r in series("tom"))

    # provider scores
    assert all("readiness" in r for r in series("maya"))     # oura
    assert all("recovery" in r and "strain" in r for r in series("tom"))  # whoop


# ---------------------------------------------------------------- 4. storylines

def test_david_cardio_drift():
    """Resting HR drifts up and walking speed down over the trailing ~120d window."""
    s = series("david")
    early, late = s[:120], s[-30:]
    assert mean_of(late, "resting_hr") > mean_of(early, "resting_hr") + 3.0
    assert mean_of(late, "hrv") < mean_of(early, "hrv")
    assert mean_of(late, "walking_speed") < mean_of(early, "walking_speed") - 0.08


def test_sarah_illness_flags_before_and_through_today():
    """Resp rate rises in the final days vs her own baseline; illness still active
    at the end of the series (sick-day step drop)."""
    s = series("sarah")
    baseline = s[:250]  # well clear of the illness window
    assert mean_of(s[-3:], "resp_rate") > mean_of(baseline, "resp_rate") + 1.0
    # symptom days are the last 2 rows: steps cut hard vs her normal days
    assert mean_of(s[-2:], "steps") < 0.7 * mean_of(baseline, "steps")


def test_tom_overtraining_block():
    """HRV suppressed and recovery/strain worse across the final ~11 days."""
    s = series("tom")
    early, late = s[:250], s[-11:]
    assert mean_of(late, "hrv") < 0.9 * mean_of(early, "hrv")
    assert mean_of(late, "resting_hr") > mean_of(early, "resting_hr") + 2.0
    assert mean_of(late, "recovery") < mean_of(early, "recovery") - 10.0
    assert mean_of(late, "strain") > mean_of(early, "strain") + 1.5


def test_james_fall_risk_gait_deterioration():
    """All four gait channels deteriorate across the trailing ~120d window."""
    s = series("james")
    early, late = s[:120], s[-30:]
    assert mean_of(late, "walking_speed") < mean_of(early, "walking_speed") - 0.10
    assert mean_of(late, "walking_asymmetry") > mean_of(early, "walking_asymmetry") + 3.0
    assert mean_of(late, "walking_double_support") > mean_of(early, "walking_double_support") + 4.0
    assert mean_of(late, "walking_steadiness") < mean_of(early, "walking_steadiness") - 6.0


def test_maya_cycle_temp_is_cyclic():
    """Temp deviation swings with the 28-day cycle: luteal phase clearly warmer
    than follicular, and the series shows both positive and negative deviation."""
    s = series("maya")
    temps = [(i, r["temp_deviation"]) for i, r in enumerate(s) if "temp_deviation" in r]
    vals = [t for _, t in temps]
    assert float(np.std(vals)) > 0.08          # clearly not a flat line
    assert min(vals) < 0 < max(vals)
    luteal = [t for i, t in temps if 15 <= (i % 28) <= 22]
    follicular = [t for i, t in temps if (i % 28) <= 5]
    assert float(np.mean(luteal)) > float(np.mean(follicular)) + 0.08


def test_priya_perimenopause_temp_variance_and_sleep():
    """Temp variance well above a healthy wearer's, sleep efficiency degraded."""
    s = series("priya")
    temps = [r["temp_deviation"] for r in s if "temp_deviation" in r]
    assert float(np.std(temps)) > 0.15         # healthy noise is ~0.08
    # noisier and hotter than Maya's cycle-driven signal too
    maya_temps = [r["temp_deviation"] for r in series("maya") if "temp_deviation" in r]
    assert float(np.std(temps)) > float(np.std(maya_temps))
    assert mean_of(s, "sleep_eff") < 85.0      # healthy baseline sits ~90


# ---------------------------------------------------------------- 5. missingness

def test_wearable_missingness_is_small_and_grouped():
    """A few charging-gap days drop heart/sleep channels together; activity never drops."""
    s = series("maya")
    missing = [r for r in s if "resting_hr" not in r]
    assert 0 < len(missing) < 0.15 * DAYS      # ~4% expected
    for r in missing:  # channels drop as a group on gap days
        for ch in ("hrv", "resp_rate", "sleep_dur_h", "sleep_eff", "temp_deviation"):
            assert ch not in r
    # steps present every single day, for everyone
    for p in PERSONAS:
        assert all("steps" in r for r in series(p.key))


# ---------------------------------------------------------------- 6. writers

def test_write_persona_file_apple_zip(tmp_path, monkeypatch):
    monkeypatch.setattr(writers, "OUT_DIR", tmp_path)
    path = write_persona_file(P["david"], days=15)  # apple/watch persona
    assert path.exists() and path.suffix == ".zip"
    assert zipfile.is_zipfile(path)
    with zipfile.ZipFile(path) as zf:
        assert "apple_health_export/export.xml" in zf.namelist()


def test_write_persona_file_oura_whoop_json(tmp_path, monkeypatch):
    monkeypatch.setattr(writers, "OUT_DIR", tmp_path)
    expected = {
        "maya": ("oura", {"daily_sleep", "daily_readiness", "daily_activity", "sleep", "daily_spo2"}),
        "tom": ("whoop", {"cycle", "recovery", "sleep"}),
    }
    for key, (provider, collections) in expected.items():
        path = write_persona_file(P[key], days=15)
        assert path.exists() and path.suffix == ".json"
        data = json.loads(path.read_text())
        assert data["provider"] == provider
        assert set(data["collections"]) == collections
