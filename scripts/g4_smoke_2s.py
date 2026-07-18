"""G4.3 verify: warm wall-time ≤2.0s for all 6 personas AND presenter; model merged."""
import sys
import time

import httpx

BASE = "http://localhost:8000"
USERS = {"maya": 3, "david": 4, "tom": 5, "sarah": 6, "priya": 7, "james": 8, "presenter": 9}
BUDGET = 2.0


def main() -> int:
    c = httpx.Client(base_url=BASE, timeout=30)
    # warm caches (model load already at startup; this warms PG plans / connections)
    for uid in USERS.values():
        c.get(f"/predictions/{uid}")

    ok = True
    model_seen = False
    for persona, uid in USERS.items():
        t0 = time.perf_counter()
        d = c.get(f"/predictions/{uid}").json()
        wall = time.perf_counter() - t0
        server = d.get("timing", {}).get("total_ms")
        scored = [f"{card['area']}={card['model_score']}" for card in d["cards"] if card.get("model_score") is not None]
        if scored:
            model_seen = True
        status = "OK" if wall <= BUDGET else "SLOW"
        if wall > BUDGET:
            ok = False
        print(f"{persona:10} uid={uid} wall={wall*1000:6.1f}ms server={server}ms [{status}] model_scores={len(scored)}")
    if not model_seen:
        print("❌ no model_score on any card — model not merged")
        ok = False
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
