"""G2 verify: fixture export.zip → upload API → progress → dedup + features checks."""
import io
import random
import sys
import time
import zipfile
from datetime import datetime, timedelta, timezone

import httpx

BASE = "http://localhost:8000"
random.seed(42)


def make_fixture_zip() -> bytes:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<!DOCTYPE HealthData [',
        '<!ELEMENT HealthData (Record*)>',
        '<!ATTLIST BROKEN dtd junk " unbalanced >',  # deliberately malformed preamble
        ']>',
        '<HealthData locale="en_GB">',
    ]
    t0 = datetime(2026, 6, 1, tzinfo=timezone.utc)

    def rec(rtype, start, end, value, unit, source):
        return (f'<Record type="{rtype}" sourceName="{source}" unit="{unit}" '
                f'value="{value}" startDate="{start:%Y-%m-%d %H:%M:%S +0000}" '
                f'endDate="{end:%Y-%m-%d %H:%M:%S +0000}"/>')

    for day in range(30):
        d = t0 + timedelta(days=day)
        for hour in (9, 12, 15, 18):  # SAME window from both sources → must count once
            s, e = d + timedelta(hours=hour), d + timedelta(hours=hour, minutes=59)
            steps = random.randint(800, 1500)
            lines.append(rec("HKQuantityTypeIdentifierStepCount", s, e, steps, "count", "Bernar’s Apple Watch"))
            lines.append(rec("HKQuantityTypeIdentifierStepCount", s, e, steps - 40, "count", "iPhone"))
        lines.append(rec("HKQuantityTypeIdentifierRestingHeartRate",
                         d + timedelta(hours=8), d + timedelta(hours=8), 58 + random.gauss(0, 1.5), "count/min", "Bernar’s Apple Watch"))
        lines.append(rec("HKQuantityTypeIdentifierHeartRateVariabilitySDNN",
                         d + timedelta(hours=7), d + timedelta(hours=7), 48 + random.gauss(0, 6), "ms", "Bernar’s Apple Watch"))
        lines.append(rec("HKQuantityTypeIdentifierRespiratoryRate",
                         d + timedelta(hours=3), d + timedelta(hours=3), 14 + random.gauss(0, 0.5), "count/min", "Bernar’s Apple Watch"))
        lines.append(rec("HKQuantityTypeIdentifierWalkingSpeed",
                         d + timedelta(hours=13), d + timedelta(hours=13), 4.7 + random.gauss(0, 0.3), "km/hr", "iPhone"))
        # sleep: inBed 23:00-07:00, stages inside
        bed_start = d + timedelta(hours=23)
        lines.append(f'<Record type="HKCategoryTypeIdentifierSleepAnalysis" sourceName="Bernar’s Apple Watch" '
                     f'value="HKCategoryValueSleepAnalysisInBed" startDate="{bed_start:%Y-%m-%d %H:%M:%S +0000}" '
                     f'endDate="{bed_start + timedelta(hours=8):%Y-%m-%d %H:%M:%S +0000}"/>')
        cursor = bed_start + timedelta(minutes=15)
        for stage, hours in (("AsleepCore", 4.0), ("AsleepDeep", 1.5), ("AsleepREM", 1.8), ("Awake", 0.3)):
            end = cursor + timedelta(hours=hours)
            lines.append(f'<Record type="HKCategoryTypeIdentifierSleepAnalysis" sourceName="Bernar’s Apple Watch" '
                         f'value="HKCategoryValueSleepAnalysis{stage}" startDate="{cursor:%Y-%m-%d %H:%M:%S +0000}" '
                         f'endDate="{end:%Y-%m-%d %H:%M:%S +0000}"/>')
            cursor = end
    lines.append("</HealthData>")
    xml = "\n".join(lines).encode()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("apple_health_export/export.xml", xml)
    return buf.getvalue()


def main() -> int:
    c = httpx.Client(base_url=BASE, timeout=30)
    user = c.post("/users", json={"name": "G2 Fixture", "tz": "Europe/London"}).json()
    uid = user["user_id"]
    z = make_fixture_zip()
    r = c.post("/uploads/apple-export", files={"file": ("export.zip", z, "application/zip")},
               headers={"X-User-Id": str(uid)})
    r.raise_for_status()
    upload_id = r.json()["upload_id"]
    for _ in range(60):
        p = c.get(f"/uploads/{upload_id}").json()
        if p.get("status") in ("done", "error"):
            break
        time.sleep(1)
    print("progress:", p)
    assert p.get("status") == "done", f"ingest failed: {p}"

    import psycopg
    conn = psycopg.connect("postgresql://beacon:beacon@localhost:5433/beacon")
    dup = conn.execute(
        "SELECT COUNT(*), MIN(source) FROM metric_samples WHERE user_id=%s AND metric='steps' "
        "GROUP BY ts_start, ts_end ORDER BY 1 DESC LIMIT 1", (uid,)).fetchone()
    assert dup[0] == 1 and "Watch" in dup[1], f"dedup failed: {dup}"
    daily = conn.execute(
        "SELECT MAX((feature->>'steps')::float) FROM daily_features WHERE user_id=%s", (uid,)).fetchone()[0]
    assert daily and daily < 40000, f"daily steps insane: {daily}"
    ndays = conn.execute("SELECT COUNT(*) FROM daily_features WHERE user_id=%s", (uid,)).fetchone()[0]
    nbase = conn.execute("SELECT COUNT(*) FROM baselines WHERE user_id=%s", (uid,)).fetchone()[0]
    sleepok = conn.execute(
        "SELECT (feature->>'sleep_duration')::float, (feature->>'resting_hr_z') FROM daily_features "
        "WHERE user_id=%s AND feature ? 'sleep_duration' ORDER BY date DESC LIMIT 1", (uid,)).fetchone()
    series = c.get(f"/metrics/{uid}/series", params={"metric": "resting_hr", "days": 365}).json()
    pt = [x for x in series["points"] if x["value"] is not None][-1]
    assert pt["baseline_low"] is not None, f"no baseline band: {pt}"
    print(f"OK: days={ndays} baselines={nbase} max_daily_steps={daily:.0f} "
          f"sleep_h={sleepok[0]:.1f} z_present={sleepok[1] is not None} "
          f"series_points={len(series['points'])} band_ok=True")
    return 0


if __name__ == "__main__":
    sys.exit(main())
