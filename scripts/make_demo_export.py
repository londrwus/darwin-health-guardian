"""Build the presenter's demo Apple Health export.zip (docs/07 step 1).

A fit 20-year-old UK male on Apple Watch + iPhone, 300 days of data, with two
deliberately planted warning storylines (story="demo" in synthetic/personas.py):
  - a ~4-month resting-heart-rate creep + HRV decline  -> cardio drift card fires
  - a respiratory-rate rise starting 4 days ago with RHR/temp following 2 days
    ago (still active today)                            -> illness card fires
Everything else (activity, gait, sleep, SpO2, weight, VO2max) stays healthy so
the remaining cards are green. The export carries a real <Me> element (DOB 2006,
male) which the parser now reads onto the user, so age/sex-gated rules behave.

Usage: PYTHONPATH=. .venv/bin/python scripts/make_demo_export.py
Writes: data/demo/export.zip  (+ web/public/demo-export.zip for browser download)
"""
import shutil
from pathlib import Path

from synthetic.personas import Persona
from synthetic.writers import write_apple

DEMO_PERSONA = Persona(
    "demo_me", "Bernard", 20, "M", "apple", "watch", "+447700900123", 777,
    rhr=52, hrv=68, resp=14.0, steps=11000, walk_speed=1.52, asymmetry=3.0,
    double_support=22.0, steadiness=96.0, sleep_h=7.6, sleep_eff=92.0,
    onset_sd_min=30.0, weight=74.0, vo2max=48.0, spo2=97.8, story="demo",
)

REPO = Path(__file__).resolve().parent.parent


def main() -> None:
    src = write_apple(DEMO_PERSONA, days=300)
    dest = REPO / "data" / "demo" / "export.zip"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dest)
    public = REPO / "web" / "public" / "demo-export.zip"
    shutil.copyfile(src, public)
    print(f"wrote {dest} ({dest.stat().st_size / 1e6:.1f} MB) and {public}")


if __name__ == "__main__":
    main()
