"""G5.2+G5.3 verify: nightly flags David drift + greg lapse; David call queued with
context pack; a quiet-hours job is deferred."""
import sys

import httpx

BASE = "http://localhost:8000"


def main() -> int:
    c = httpx.Client(base_url=BASE, timeout=60)
    c.post("/demo/reset-events")  # order-independent: start from a clean drift/call slate
    # Tom: quiet hours covering 18:00 → his call should defer
    c.patch("/plan/5", json={"plan": {"call_prefs": {"quiet_hours": {"start": "17:00", "end": "19:00"}}}})
    d = c.post("/demo/run-nightly", params={"now": "18:00"}).json()

    drift_by_persona = {}
    for e in d["drift_events"]:
        drift_by_persona.setdefault(e["persona"], set()).add(e["area"])
    print("drift events:")
    for persona, areas in sorted(drift_by_persona.items(), key=lambda x: str(x[0])):
        print(f"  {persona}: {sorted(areas)}")

    calls = {(c2["persona"], c2["area"]): c2 for c2 in d["scheduled_calls"]}
    print("scheduled calls:")
    for (persona, area), c2 in sorted(calls.items(), key=lambda x: str(x[0])):
        print(f"  {persona:9} {area:11} status={c2['status']} deferred={c2['deferred']}")

    ok = True
    david_cardio = calls.get(("david", "cardio"))
    if not david_cardio or david_cardio["status"] != "queued":
        ok = False; print("❌ David cardio call not queued")
    else:
        pack = david_cardio["context_pack"]
        print("\nDavid cardio context pack:")
        for k, v in pack.items():
            print(f"  {k}: {v}")
        if not pack.get("opening_line") or not pack.get("questions"):
            ok = False; print("❌ context pack incomplete")

    greg_flagged = "engagement" in drift_by_persona.get("greg", set())
    if not greg_flagged:
        ok = False; print("❌ greg engagement lapse not flagged")
    deferred_any = any(c2["deferred"] for c2 in d["scheduled_calls"])
    if not deferred_any:
        ok = False; print("❌ no quiet-hours job deferred")

    print("\nRESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
