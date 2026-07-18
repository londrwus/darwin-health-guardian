"""G3.1 verify: plot David's RHR creep & Sarah's resp bump — should look organic."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from synthetic.personas import PERSONAS, generate

by_key = {p.key: p for p in PERSONAS}
fig, axes = plt.subplots(2, 2, figsize=(13, 8))

david = generate(by_key["david"])
dd = [r["date"] for r in david]
axes[0, 0].plot(dd, [r.get("resting_hr") for r in david], lw=0.8)
axes[0, 0].set_title("David — resting HR (expect +6bpm creep over last 6mo)")

axes[0, 1].plot(dd, [r.get("walking_speed") for r in david], lw=0.8, color="tab:green")
axes[0, 1].set_title("David — walking speed (expect -12%)")

sarah = generate(by_key["sarah"])
sd = [r["date"] for r in sarah]
axes[1, 0].plot(sd[-30:], [r.get("resp_rate") for r in sarah[-30:]], marker=".", lw=0.8, color="tab:red")
axes[1, 0].set_title("Sarah — resp rate last 30d (expect +2 bump ~4d ago)")

maya = generate(by_key["maya"])
md = [r["date"] for r in maya]
axes[1, 1].plot(md[-84:], [r.get("temp_deviation") for r in maya[-84:]], lw=0.8, color="tab:purple")
axes[1, 1].set_title("Maya — temp deviation last 3 cycles (expect biphasic)")

for ax in axes.flat:
    ax.tick_params(labelsize=7)
plt.tight_layout()
plt.savefig("/tmp/g3_personas.png", dpi=90)
print("wrote /tmp/g3_personas.png")

# quick numeric sanity
def mean(rows, key):
    vals = [r[key] for r in rows if r.get(key) is not None]
    return round(sum(vals) / len(vals), 3) if vals else None

print("David RHR first30 mean:", mean(david[:30], "resting_hr"),
      "last30 mean:", mean(david[-30:], "resting_hr"))
print("David speed first30:", mean(david[:30], "walking_speed"),
      "last30:", mean(david[-30:], "walking_speed"))
sarah_resp = [r["resp_rate"] for r in sarah if r.get("resp_rate") is not None]
print("Sarah resp baseline:", round(sum(sarah_resp[:200]) / 200, 2),
      "peak last week:", round(max(sarah_resp[-8:]), 2))
