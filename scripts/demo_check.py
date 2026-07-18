"""G7.1: end-to-end demo self-check (make check). Exits 0 when the whole demo path
is healthy on a fresh boot:
  seed → upload an export → assert ≤2s cards → force David drift → assert call queued
  → warm narrative caches.
"""
import pathlib
import sys
import time

import httpx

BASE = "http://localhost:8000"
PERSONAS = {"maya": 3, "david": 4, "tom": 5, "sarah": 6, "priya": 7, "james": 8, "presenter": 9, "greg": 10}
BUDGET = 2.0


def step(msg):
    print(f"• {msg}")


def main() -> int:
    c = httpx.Client(base_url=BASE, timeout=180)

    step("seeding personas + presenter")
    seed = c.post("/demo/seed", params={"days": 300}).json()
    assert seed["seeded"] >= 7, seed

    step("uploading an Apple export (real if present, else synthetic fixture)")
    real = pathlib.Path("data/real/export.zip")
    if real.exists():
        payload = real.read_bytes()
    else:
        sys.path.insert(0, ".")
        import scripts.g2_verify as g2
        payload = g2.make_fixture_zip()
    u = c.post("/users", json={"name": "Demo Check", "tz": "Europe/London"}).json()
    up = c.post("/uploads/apple-export", files={"file": ("export.zip", payload, "application/zip")},
                headers={"X-User-Id": str(u["user_id"])}).json()
    for _ in range(120):
        p = c.get(f"/uploads/{up['upload_id']}").json()
        if p.get("status") in ("done", "error"):
            break
        time.sleep(0.5)
    assert p.get("status") == "done", f"upload failed: {p}"

    step("asserting warm cards ≤2s for all personas + presenter")
    for uid in PERSONAS.values():  # warm
        c.get(f"/predictions/{uid}")
    worst = 0.0
    for name, uid in PERSONAS.items():
        t0 = time.perf_counter()
        c.get(f"/predictions/{uid}")
        dt = time.perf_counter() - t0
        worst = max(worst, dt)
        assert dt <= BUDGET, f"{name} took {dt:.2f}s > {BUDGET}s"
    print(f"  worst warm latency: {worst*1000:.0f}ms")

    step("forcing nightly scorer → drift events + call jobs")
    c.post("/demo/reset-events")
    night = c.post("/demo/run-nightly", params={"now": "18:00"}).json()
    david_calls = [x for x in night["scheduled_calls"] if x["persona"] == "david"]
    assert david_calls, "no call queued for David"
    assert any(x["status"] in ("queued", "deferred") for x in david_calls), david_calls
    print(f"  David call: {david_calls[0]['area']} → {david_calls[0]['status']}")
    greg = [e for e in night["drift_events"] if e["persona"] == "greg" and e["area"] == "engagement"]
    assert greg, "greg engagement lapse not flagged"

    step("warming narrative caches (Sarah, David)")
    for uid in (6, 4):
        with c.stream("GET", f"/predictions/{uid}/narrative") as r:
            for _ in r.iter_lines():
                pass

    print("\n✅ demo_check PASSED — demo path is healthy")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AssertionError as e:
        print(f"\n❌ demo_check FAILED: {e}")
        sys.exit(1)
