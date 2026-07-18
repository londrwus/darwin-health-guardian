"""G4.1 verify: each persona fires the expected rule(s); presenter locks wearable cards."""
import sys

import httpx

BASE = "http://localhost:8000"
# persona → user_id (from seed order) and expected fired rules
EXPECT = {
    "maya": (3, set()),               # regular cycle → no fire (green cycle card)
    "david": (4, {"R2", "R3"}),
    "tom": (5, {"R4"}),
    "sarah": (6, {"R1"}),
    "priya": (7, {"R5", "R6"}),
    "james": (8, {"R3", "R7"}),
    "presenter": (9, set()),          # iphone-only healthy: gait/activity green, wearable locked
}
LOCK_EXPECT = {"presenter": {"illness", "cardio", "recovery", "sleep"}}  # cycle omitted (male)


def main() -> int:
    c = httpx.Client(base_url=BASE, timeout=30)
    ok = True
    for persona, (uid, expect) in EXPECT.items():
        d = c.get(f"/predictions/{uid}").json()
        fired = {card["source_rule"] for card in d["cards"]
                 if card.get("source_rule") and card["risk_level"] != "green"}
        locked = {card["area"] for card in d["cards"] if card.get("locked")}
        missing = expect - fired
        line = f"{persona:10} uid={uid} fired={sorted(fired)} locked={sorted(locked)}"
        if missing:
            ok = False
            line += f"  ❌ MISSING {sorted(missing)}"
        if persona in LOCK_EXPECT and not LOCK_EXPECT[persona] <= locked:
            ok = False
            line += f"  ❌ LOCK MISSING {sorted(LOCK_EXPECT[persona] - locked)}"
        print(line)
        print(f"           timing={d.get('timing')}")
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
