"""G6 offline-verifiable checks: TwiML shape, prompts+safety, tool handlers,
post-call pipeline (verifier 'I had a cold' → illness_confirmed label + SBAR),
onboarding end-to-end (transcript → plan). Live-answer paths are parked."""
import sys

import httpx

BASE = "http://localhost:8000"


def main() -> int:
    c = httpx.Client(base_url=BASE, timeout=90)
    ok = True

    # G6.1 TwiML
    tw = c.post("/twilio/voice", params={"kind": "verify", "user_id": "6"}).text
    twiml_ok = "<Connect>" in tw and "<Stream" in tw and 'name="kind"' in tw and 'value="verify"' in tw
    print("G6.1 TwiML <Connect><Stream> + params:", "OK" if twiml_ok else "FAIL")
    ok &= twiml_ok

    # G6.4 prompts + verbatim safety + R9 script
    from app.agent.prompts import concierge_prompt, verifier_prompt
    p = verifier_prompt("Sarah", {"opening_line": "x"})
    safety_ok = "999" in p and "111" in p and "escalate" in p and "AI" in p
    print("G6.4 safety block + 999/111 R9 in prompt:", "OK" if safety_ok else "FAIL")
    ok &= safety_ok

    # G6.3 tool handlers via simulate-free direct dispatch (place_order + snapshot)
    import asyncio

    from app.agent.tools import dispatch
    from app.db import SessionLocal

    async def tool_probe():
        async with SessionLocal() as s:
            snap = await dispatch("get_health_snapshot", {}, 4, s)  # David
            order = await dispatch("place_order", {"item": "blood pressure test kit"}, 4, s)
            return snap, order
    snap, order = asyncio.run(tool_probe())
    snap_ok = any(f["area"] == "cardio" for f in snap.get("flagged", []))
    order_ok = order.get("confirmation_number", "").startswith("BX-")
    print(f"G6.3 get_health_snapshot(cardio flagged={snap_ok}) place_order(conf={order.get('confirmation_number')})",
          "OK" if snap_ok and order_ok else "FAIL")
    ok &= snap_ok and order_ok

    # G6.5 verifier post-call pipeline: "I had a cold"
    r = c.post("/calls/verify/simulate", json={
        "user_id": 6,
        "transcript": ("Assistant: Hi Sarah, it's Darwin. I noticed your breathing rate rose a little "
                       "over the last couple of nights. Have you been unwell?\n"
                       "User: Yes, I had a cold this week, feeling stuffy.\n"
                       "Assistant: Thanks for telling me. Rest and fluids; I'll keep watching. Take care.")}).json()
    labels = c.get("/calls/6").json()["calls"]
    illness_label = any(
        lb for call in labels for lb in []  # placeholder
    )
    # check via labels table through the simulate return
    got_labels = r.get("labels", [])
    label_ok = any("illness" in (l.get("outcome", "") + l.get("area", "")) for l in got_labels)
    clinician_ok = bool(r.get("clinician_summary"))
    print(f"G6.5 verifier labels={got_labels} clinician_summary={'yes' if clinician_ok else 'no'}",
          "OK" if label_ok and clinician_ok else "FAIL")
    ok &= label_ok and clinician_ok

    # G6.6 onboarding end-to-end: transcript → plan created
    fresh = c.post("/users", json={"name": "Onboard Test", "phone_e164": "+447000000009"}).json()
    uid = fresh["user_id"]
    c.post("/calls/onboarding/simulate", json={
        "user_id": uid,
        "transcript": ("Assistant: What's your main health goal?\nUser: I want more energy and better sleep. "
                       "I walk sometimes. I take no medications. Evenings are best for calls.\n"
                       "Assistant: Great, I'll build your plan.")})
    plan_resp = c.get(f"/plan/{uid}")
    plan_ok = plan_resp.status_code == 200 and len(plan_resp.json()["plan"].get("weekly_actions", [])) >= 3
    print("G6.6 onboarding → plan auto-created (>=3 actions):", "OK" if plan_ok else "FAIL")
    ok &= plan_ok

    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
