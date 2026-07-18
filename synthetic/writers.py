"""Provider-shaped file writers. Emit files indistinguishable enough from real
exports that they flow through the SAME ingest pipeline (docs/03).

- Apple: export.zip containing apple_health_export/export.xml (well-formed DTD,
  correct HK identifiers, Watch+iPhone overlapping duplicates for dedup exercise).
- Oura: v2 JSON collections (daily_sleep, daily_readiness, daily_activity, sleep).
- Whoop: v2 JSON collections (cycle, recovery, sleep).
"""
import io
import json
import zipfile
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

from synthetic.personas import Persona, generate

OUT_DIR = Path("/tmp/beacon_synthetic")
_TZ = timezone(timedelta(hours=1))  # Europe/London summer offset (+0100 in exports)

DTD = """<!DOCTYPE HealthData [
<!-- HealthKit Export Version: 11 -->
<!ELEMENT HealthData (ExportDate,Me,(Record|Correlation|Workout|ActivitySummary)*)>
<!ATTLIST HealthData locale CDATA #REQUIRED>
<!ELEMENT ExportDate EMPTY>
<!ATTLIST ExportDate value CDATA #REQUIRED>
<!ELEMENT Me EMPTY>
<!ATTLIST Me HKCharacteristicTypeIdentifierDateOfBirth CDATA #REQUIRED
   HKCharacteristicTypeIdentifierBiologicalSex CDATA #REQUIRED
   HKCharacteristicTypeIdentifierBloodType CDATA #REQUIRED
   HKCharacteristicTypeIdentifierFitzpatrickSkinType CDATA #REQUIRED>
<!ELEMENT Record (MetadataEntry*)>
<!ATTLIST Record type CDATA #REQUIRED unit CDATA #IMPLIED value CDATA #IMPLIED
   sourceName CDATA #REQUIRED sourceVersion CDATA #IMPLIED device CDATA #IMPLIED
   creationDate CDATA #IMPLIED startDate CDATA #REQUIRED endDate CDATA #REQUIRED>
<!ELEMENT MetadataEntry EMPTY>
<!ATTLIST MetadataEntry key CDATA #REQUIRED value CDATA #REQUIRED>
]>"""


def _dt(d: date, hour: float) -> datetime:
    h = int(hour) % 24
    m = int((hour - int(hour)) * 60)
    day = d + timedelta(days=1) if hour >= 24 else d
    return datetime.combine(day, time(h, m), tzinfo=_TZ)


def _fmt(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S %z")


def _rec(rtype, start, end, value, unit=None, source="Apple Watch", version="10.2") -> str:
    u = f' unit="{unit}"' if unit else ""
    return (f'<Record type="{rtype}" sourceName="{source}" sourceVersion="{version}"'
            f'{u} value="{value}" creationDate="{_fmt(end)}" '
            f'startDate="{_fmt(start)}" endDate="{_fmt(end)}"/>')


# canonical percent metrics stored by Apple as fraction 0-1
_FRAC = {"walking_asymmetry", "walking_double_support", "walking_steadiness", "spo2"}
_SLEEP_STAGES = [("AsleepCore", 0.52), ("AsleepDeep", 0.19), ("AsleepREM", 0.22), ("Awake", 0.07)]


def write_apple(p: Persona, days: int = 300) -> Path:
    series = generate(p, days=days)
    sex = "HKBiologicalSexMale" if p.sex == "M" else "HKBiologicalSexFemale"
    dob = date(2026 - p.age, 7, 17).isoformat()
    watch = f"{p.name}’s Apple Watch"
    phone = f"{p.name}’s iPhone"
    is_watch = p.device == "watch"
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', DTD, '<HealthData locale="en_GB">',
             f' <ExportDate value="{_fmt(_dt(series[-1]["date"], 8))}"/>',
             f' <Me HKCharacteristicTypeIdentifierDateOfBirth="{dob}" '
             f'HKCharacteristicTypeIdentifierBiologicalSex="{sex}" '
             f'HKCharacteristicTypeIdentifierBloodType="HKBloodTypeNotSet" '
             f'HKCharacteristicTypeIdentifierFitzpatrickSkinType="HKFitzpatrickSkinTypeNotSet"/>']
    add = lines.append

    for rec in series:
        d = rec["date"]
        # steps split into 4 windows; iPhone writes an overlapping near-duplicate (dedup exercise)
        per = rec["steps"] / 4
        for hour in (9, 12, 15, 18):
            s, e = _dt(d, hour), _dt(d, hour + 0.9)
            v = int(per)
            add(_rec("HKQuantityTypeIdentifierStepCount", s, e, v, "count", phone))
            if is_watch:  # Watch duplicate of the same window → dedup keeps Watch
                add(_rec("HKQuantityTypeIdentifierStepCount", s, e, v - 5, "count", watch))
        src = watch if is_watch else phone
        add(_rec("HKQuantityTypeIdentifierDistanceWalkingRunning", _dt(d, 12), _dt(d, 12.5),
                 rec["distance_km"], "km", phone))
        add(_rec("HKQuantityTypeIdentifierFlightsClimbed", _dt(d, 12), _dt(d, 12.1),
                 rec["flights"], "count", phone))
        add(_rec("HKQuantityTypeIdentifierActiveEnergyBurned", _dt(d, 12), _dt(d, 12.1),
                 rec["active_energy"], "kcal", phone))
        for m, hk, unit in (("walking_speed", "WalkingSpeed", "km/hr"),
                            ("walking_asymmetry", "WalkingAsymmetryPercentage", "%"),
                            ("walking_double_support", "WalkingDoubleSupportPercentage", "%"),
                            ("walking_steadiness", "AppleWalkingSteadiness", "%")):
            if m in rec:
                val = rec[m]
                if m == "walking_speed":
                    val = round(val * 3.6, 3)  # emit km/hr (en_GB)
                elif m in _FRAC:
                    val = round(val / 100.0, 4)  # emit fraction 0-1
                add(_rec(f"HKQuantityTypeIdentifier{hk}", _dt(d, 13), _dt(d, 13), val, unit, phone))

        # weight is logged from any device (scale / manual Health entry), not Watch-gated
        if "weight" in rec:
            add(_rec("HKQuantityTypeIdentifierBodyMass", _dt(d, 7), _dt(d, 7),
                     round(rec["weight"], 2), "kg", phone))
        if is_watch:
            if "vo2max" in rec:
                add(_rec("HKQuantityTypeIdentifierVO2Max", _dt(d, 17), _dt(d, 17),
                         round(rec["vo2max"], 1), "mL/kg·min", watch))
            if rec.get("afib_burden") is not None:  # Apple AFib History: % time in irregular rhythm
                add(_rec("HKQuantityTypeIdentifierAtrialFibrillationBurden", _dt(d, 6), _dt(d, 6),
                         round(rec["afib_burden"] / 100.0, 4), "%", watch))
            if "resting_hr" in rec:
                add(_rec("HKQuantityTypeIdentifierRestingHeartRate", _dt(d, 8), _dt(d, 8),
                         rec["resting_hr"], "count/min", watch))
            if "hrv" in rec:
                add(_rec("HKQuantityTypeIdentifierHeartRateVariabilitySDNN", _dt(d, 7), _dt(d, 7),
                         rec["hrv"], "ms", watch))
            if "resp_rate" in rec:
                add(_rec("HKQuantityTypeIdentifierRespiratoryRate", _dt(d, 3), _dt(d, 3),
                         rec["resp_rate"], "count/min", watch))
            if "spo2" in rec:
                add(_rec("HKQuantityTypeIdentifierOxygenSaturation", _dt(d, 3), _dt(d, 3),
                         round(rec["spo2"] / 100.0, 4), "%", watch))
            if "temp_deviation" in rec:  # emit absolute wrist temp; builder derives deviation
                add(_rec("HKQuantityTypeIdentifierAppleSleepingWristTemperature", _dt(d, 4), _dt(d, 4),
                         round(36.0 + rec["temp_deviation"], 2), "degC", watch))
            if "sleep_dur_h" in rec:
                _write_sleep_xml(add, d, rec, watch)
    add("</HealthData>")
    xml = "\n".join(lines).encode()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / f"{p.key}_apple_export.zip"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("apple_health_export/export.xml", xml)
    return path


def _write_sleep_xml(add, d, rec, source) -> None:
    onset = rec["bed_onset_h"]
    dur = rec["sleep_dur_h"]
    tib = dur / (rec["sleep_eff"] / 100.0)
    prev = d - timedelta(days=1)
    bed_start = _dt(prev, onset)
    add(_rec("HKCategoryTypeIdentifierSleepAnalysis", bed_start, bed_start + timedelta(hours=tib),
             "HKCategoryValueSleepAnalysisInBed", None, source))
    cursor = bed_start + timedelta(minutes=8)
    for stage, frac in _SLEEP_STAGES:
        end = cursor + timedelta(hours=dur * frac)
        add(_rec("HKCategoryTypeIdentifierSleepAnalysis", cursor, end,
                 f"HKCategoryValueSleepAnalysis{stage}", None, source))
        cursor = end


# ---------------- Oura v2 ----------------

def _iso(dt: datetime) -> str:
    return dt.isoformat()


def write_oura(p: Persona, days: int = 300) -> Path:
    series = generate(p, days=days)
    daily_sleep, daily_readiness, daily_activity, sleep_periods, daily_spo2 = [], [], [], [], []
    for idx, rec in enumerate(series):
        d = rec["date"]
        iso_day = d.isoformat()
        mid = datetime.combine(d, time(0), tzinfo=timezone.utc)
        if "spo2" in rec:
            daily_spo2.append({"id": f"spo2-{p.key}-{idx}", "day": iso_day,
                               "spo2_percentage": {"average": round(rec["spo2"], 1)}})
        if "sleep_dur_h" in rec:
            eff = int(rec["sleep_eff"])
            daily_sleep.append({"id": f"ds-{p.key}-{idx}", "day": iso_day,
                                "score": int(min(95, max(45, eff))), "timestamp": _iso(mid),
                                "contributors": {"efficiency": eff, "total_sleep": int(rec["sleep_dur_h"] / 8 * 100)}})
            onset = rec["bed_onset_h"]
            bs = _dt(d - timedelta(days=1), onset)
            tib_s = int(rec["sleep_dur_h"] / (rec["sleep_eff"] / 100.0) * 3600)
            tst_s = int(rec["sleep_dur_h"] * 3600)
            sleep_periods.append({
                "id": f"sp-{p.key}-{idx}", "day": iso_day, "type": "long_sleep", "period": 0,
                "bedtime_start": _iso(bs), "bedtime_end": _iso(bs + timedelta(seconds=tib_s)),
                "time_in_bed": tib_s, "total_sleep_duration": tst_s, "awake_time": tib_s - tst_s,
                "deep_sleep_duration": int(tst_s * 0.19), "light_sleep_duration": int(tst_s * 0.52),
                "rem_sleep_duration": int(tst_s * 0.22), "latency": 480, "efficiency": eff,
                "average_heart_rate": round(rec.get("resting_hr", 55) + 4, 1),
                "lowest_heart_rate": int(rec.get("resting_hr", 52)),
                "average_hrv": int(rec.get("hrv", 50)),
                "average_breath": round(rec.get("resp_rate", 15), 1)})
        daily_readiness.append({"id": f"dr-{p.key}-{idx}", "day": iso_day,
                                "score": int(rec.get("readiness", 80)), "timestamp": _iso(mid),
                                "temperature_deviation": rec.get("temp_deviation"),
                                "temperature_trend_deviation": round(rec.get("temp_deviation", 0) * 0.6, 3),
                                "contributors": {"resting_heart_rate": 90, "hrv_balance": 75}})
        daily_activity.append({"id": f"da-{p.key}-{idx}", "day": iso_day, "timestamp": _iso(mid),
                               "score": 78, "steps": rec["steps"],
                               "active_calories": int(rec["active_energy"]),
                               "total_calories": int(1700 + rec["active_energy"]),
                               "equivalent_walking_distance": int(rec["distance_km"] * 1000)})
    return _dump_json(p, "oura", {"daily_sleep": daily_sleep, "daily_readiness": daily_readiness,
                                  "daily_activity": daily_activity, "sleep": sleep_periods,
                                  "daily_spo2": daily_spo2})


# ---------------- Whoop v2 ----------------

def write_whoop(p: Persona, days: int = 300) -> Path:
    series = generate(p, days=days)
    cycles, recoveries, sleeps = [], [], []
    for idx, rec in enumerate(series):
        d = rec["date"]
        cid = 90000 + idx
        sid = f"{p.key}-sleep-{idx:04d}"
        start = _dt(d, 2)
        cycles.append({"id": cid, "user_id": 10100, "start": _iso(start),
                       "end": _iso(start + timedelta(hours=22)), "timezone_offset": "+01:00",
                       "score_state": "SCORED",
                       "score": {"strain": rec.get("strain", 12.0),
                                 "kilojoule": round(rec["active_energy"] * 4.184 * 4, 1),
                                 "average_heart_rate": int(rec.get("resting_hr", 55) + 10),
                                 "max_heart_rate": 150}})
        recoveries.append({"cycle_id": cid, "sleep_id": sid, "user_id": 10100,
                           "score_state": "SCORED",
                           "score": {"user_calibrating": False,
                                     "recovery_score": int(rec.get("recovery", 65)),
                                     "resting_heart_rate": int(rec.get("resting_hr", 52)),
                                     "hrv_rmssd_milli": round(rec.get("hrv", 60), 3),
                                     "spo2_percentage": rec.get("spo2", 97.0),
                                     "skin_temp_celsius": round(33.5 + rec.get("temp_deviation", 0), 2)}})
        if "sleep_dur_h" in rec:
            onset = rec["bed_onset_h"]
            bs = _dt(d - timedelta(days=1), onset)
            tst_s = int(rec["sleep_dur_h"] * 3600)
            tib_s = int(tst_s / (rec["sleep_eff"] / 100.0))
            sleeps.append({"id": sid, "cycle_id": cid, "user_id": 10100, "nap": False,
                           "start": _iso(bs), "end": _iso(bs + timedelta(seconds=tib_s)),
                           "timezone_offset": "+01:00", "score_state": "SCORED",
                           "score": {"stage_summary": {
                               "total_in_bed_time_milli": tib_s * 1000,
                               "total_awake_time_milli": (tib_s - tst_s) * 1000,
                               "total_slow_wave_sleep_time_milli": int(tst_s * 0.19) * 1000,
                               "total_rem_sleep_time_milli": int(tst_s * 0.22) * 1000},
                               "sleep_efficiency_percentage": rec["sleep_eff"],
                               "respiratory_rate": round(rec.get("resp_rate", 15), 2)}})
    return _dump_json(p, "whoop", {"cycle": cycles, "recovery": recoveries, "sleep": sleeps})


def _dump_json(p: Persona, provider: str, collections: dict) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / f"{p.key}_{provider}.json"
    wrapped = {k: {"records" if provider == "whoop" else "data": v} for k, v in collections.items()}
    path.write_text(json.dumps({"provider": provider, "collections": wrapped}))
    return path


def write_persona_file(p: Persona, days: int = 300) -> Path:
    return {"apple": write_apple, "oura": write_oura, "whoop": write_whoop}[p.provider](p, days)
