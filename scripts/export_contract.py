"""G9.1: export contract/openapi.json + contract/examples/ with REAL captured
responses for every docs/08 Screen 1-5 endpoint (incl. locked-card / fired /
empty / in-progress states). Run against a seeded server."""
import json
import pathlib
import sys
import time

import httpx

BASE = "http://localhost:8000"
OUT = pathlib.Path("contract")
EX = OUT / "examples"


def save(name: str, obj) -> None:
    EX.mkdir(parents=True, exist_ok=True)
    (EX / f"{name}.json").write_text(json.dumps(obj, indent=2))
    print(f"  wrote examples/{name}.json")


def capture_narrative(c: httpx.Client, uid: int) -> dict:
    with c.stream("GET", f"/predictions/{uid}/narrative") as r:
        complete = None
        cur_event = None
        for line in r.iter_lines():
            if line.startswith("event:"):
                cur_event = line.split(":", 1)[1].strip()
            elif line.startswith("data:") and cur_event == "complete":
                complete = json.loads(line.split(":", 1)[1].strip())
        return complete or {}


def main() -> int:
    c = httpx.Client(base_url=BASE, timeout=120)
    OUT.mkdir(exist_ok=True)

    # openapi
    spec = c.get("/openapi.json").json()
    (OUT / "openapi.json").write_text(json.dumps(spec, indent=2))
    print(f"wrote openapi.json ({len(spec['paths'])} paths)")

    # ensure seeded
    seed = c.post("/demo/seed", params={"days": 300}).json()
    save("screen1_demo_seed", seed)  # Screen 1: persona list

    # Screen 1: upload progress (in-progress + done). Do a tiny synthetic upload.
    import scripts.g2_verify as g2  # reuse the fixture builder
    z = g2.make_fixture_zip()
    u = c.post("/users", json={"name": "Contract Upload", "tz": "Europe/London"}).json()
    up = c.post("/uploads/apple-export", files={"file": ("export.zip", z, "application/zip")},
                headers={"X-User-Id": str(u["user_id"])}).json()
    save("screen1_upload_accepted", up)
    inprog = None
    for _ in range(60):
        p = c.get(f"/uploads/{up['upload_id']}").json()
        if inprog is None and p.get("status") == "running":
            inprog = p
        if p.get("status") in ("done", "error"):
            break
        time.sleep(0.5)
    save("screen1_upload_progress", inprog or p)
    save("screen1_upload_done", p)

    # Screen 2: Today — fired (Sarah), multi (David), locked (presenter), lapse (greg)
    save("screen2_predictions_sarah_illness", c.get("/predictions/6").json())
    save("screen2_predictions_david_cardio_mobility", c.get("/predictions/4").json())
    save("screen2_predictions_presenter_locked", c.get("/predictions/9").json())
    save("screen2_predictions_greg_lapse", c.get("/predictions/10").json())
    save("screen2_narrative_sarah", capture_narrative(c, 6))
    save("screen2_about_model", c.get("/about/model").json())
    save("screen2_ask_why_david", c.post("/predictions/4/ask", json={"question": "Why did you flag my heart?"}).json())

    # Screen 3: Timeline series (Sarah resp with flag; David resting_hr)
    save("screen3_series_sarah_resp_rate", c.get("/metrics/6/series", params={"metric": "resp_rate", "days": 120}).json())
    save("screen3_series_david_resting_hr", c.get("/metrics/4/series", params={"metric": "resting_hr", "days": 365}).json())

    # Screen 4: Plan (build one for David, then fetch)
    c.post("/plan/4/build", json={"transcript": "David: I want to protect my heart and keep walking. Evenings for calls."})
    save("screen4_plan_david", c.get("/plan/4").json())

    # Screen 5: Calls + Orders. Simulate a verifier call, place an order via tool.
    c.post("/calls/verify/simulate", json={"user_id": 6,
           "transcript": "Assistant: Breathing rose a little, unwell?\nUser: Yes, I had a cold.\nAssistant: Rest up."})
    save("screen5_calls_sarah", c.get("/calls/6").json())
    import asyncio

    from app.agent.tools import dispatch
    from app.db import SessionLocal

    async def order():
        async with SessionLocal() as s:
            await dispatch("place_order", {"item": "repeat prescription"}, 4, s)
    asyncio.run(order())
    save("screen5_orders_david", c.get("/orders/4").json())

    print(f"\nDONE — contract/openapi.json + {len(list(EX.glob('*.json')))} example files")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, ".")
    sys.exit(main())
