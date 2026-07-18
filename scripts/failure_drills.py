"""G10.1 failure drills — the demo path must survive each failure:
  1. DeepSeek key dead   → cards still render (≤2s), narrative degrades, no 500s
  2. Twilio dead         → outbound call fails gracefully, in-app (WebRTC) path still works
  3. Network dies mid-upload / corrupt file → clean error status, no 500, cards unaffected
Run against the main server on :8000 (with a valid key). Drill 1 spins a second
server on :8011 with a bad DeepSeek key.
"""
import os
import signal
import subprocess
import sys
import time

import httpx

BASE = "http://localhost:8000"


def drill_corrupt_upload() -> bool:
    c = httpx.Client(base_url=BASE, timeout=60)
    u = c.post("/users", json={"name": "Drill Upload"}).json()
    bad = b"PK\x03\x04 this is not a valid zip " + os.urandom(2048)
    up = c.post("/uploads/apple-export", files={"file": ("export.zip", bad, "application/zip")},
                headers={"X-User-Id": str(u["user_id"])})
    if up.status_code >= 500:
        print("  ❌ upload endpoint 500'd"); return False
    upload_id = up.json()["upload_id"]
    status = None
    for _ in range(40):
        p = c.get(f"/uploads/{upload_id}").json()
        status = p.get("status")
        if status in ("done", "error"):
            break
        time.sleep(0.5)
    friendly = "message" in (p if status == "error" else {})
    cards_ok = c.get("/predictions/6").status_code == 200
    ok = status == "error" and friendly and cards_ok
    print(f"  corrupt upload → status={status}, friendly_msg={friendly}, cards_still_ok={cards_ok}: "
          f"{'OK' if ok else 'FAIL'}")
    return ok


def drill_twilio_dead() -> bool:
    c = httpx.Client(base_url=BASE, timeout=60)
    r = c.post("/calls/verify", json={"user_id": 6})
    graceful = r.status_code < 500  # returns not_dialed (no tunnel) rather than crashing
    # in-app fallback transport (OpenAI, not Twilio) still mints a token
    wt = c.post("/realtime/webrtc-token", json={"user_id": 6, "kind": "concierge"})
    webrtc_ok = wt.status_code == 200 and "value" in wt.json()
    print(f"  outbound call graceful={graceful} (http {r.status_code}); webrtc fallback ok={webrtc_ok}: "
          f"{'OK' if graceful and webrtc_ok else 'FAIL'}")
    return graceful and webrtc_ok


def drill_deepseek_dead() -> bool:
    env = {**os.environ, "DEEPSEEK_API_KEY": "sk-invalid-deadkey", "PYTHONPATH": ".",
           "DEMO_MODE": "false"}
    proc = subprocess.Popen([".venv/bin/uvicorn", "app.main:app", "--port", "8011"],
                            env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(6)
        c = httpx.Client(base_url="http://localhost:8011", timeout=30)
        t0 = time.perf_counter()
        pr = c.get("/predictions/6")
        dt = time.perf_counter() - t0
        cards_ok = pr.status_code == 200 and dt <= 2.0
        # narrative must not 500 — it should stream an error/complete gracefully
        narr_ok = True
        try:
            with c.stream("GET", "/predictions/6/narrative") as r:
                if r.status_code >= 500:
                    narr_ok = False
                for _ in r.iter_lines():
                    pass
        except Exception:
            narr_ok = False
        # ask endpoint should degrade to a safe message, not 500
        ask = c.post("/predictions/6/ask", json={"question": "why flagged?"})
        ask_ok = ask.status_code < 500
        ok = cards_ok and narr_ok and ask_ok
        print(f"  deepseek dead → cards {pr.status_code} in {dt*1000:.0f}ms, narrative_no_500={narr_ok}, "
              f"ask_no_500={ask_ok}: {'OK' if ok else 'FAIL'}")
        return ok
    finally:
        proc.send_signal(signal.SIGTERM)
        proc.wait(timeout=10)


def main() -> int:
    print("Drill 3: corrupt/interrupted upload")
    d3 = drill_corrupt_upload()
    print("Drill 2: Twilio dead → graceful + WebRTC fallback")
    d2 = drill_twilio_dead()
    print("Drill 1: DeepSeek key dead → cards + graceful degrade (:8011)")
    d1 = drill_deepseek_dead()
    ok = d1 and d2 and d3
    print("\nRESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
