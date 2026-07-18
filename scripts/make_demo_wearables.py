"""Build downloadable Oura + Whoop demo exports for the Connect screen.

Healthy variants of the presenter's demo persona (scripts/make_demo_export.py),
provider-appropriate so the files flow through the real /uploads/wearable path:
synthetic/writers.py write_oura / write_whoop emit the same JSON shape the
ingest expects ({"provider": ..., "collections": {...}}).

Usage: PYTHONPATH=. .venv/bin/python scripts/make_demo_wearables.py
Writes: data/demo/oura.json + data/demo/whoop.json
        (+ web/public/demo-oura.json + web/public/demo-whoop.json for download)
"""
import shutil
from pathlib import Path

from synthetic.personas import Persona
from synthetic.writers import write_oura, write_whoop

# Healthy demo people — same vitals ballpark as DEMO_PERSONA, no planted storylines.
OURA_PERSONA = Persona(
    "demo_oura", "Bernard", 20, "M", "oura", "oura", "+447700900123", 778,
    rhr=52, hrv=68, resp=14.0, steps=11000, sleep_h=7.6, sleep_eff=92.0,
    onset_sd_min=30.0, readiness=85.0, spo2=97.8, story="healthy",
)
WHOOP_PERSONA = Persona(
    "demo_whoop", "Bernard", 20, "M", "whoop", "whoop", "+447700900123", 779,
    rhr=52, hrv=68, resp=14.0, steps=11000, sleep_h=7.6, sleep_eff=92.0,
    onset_sd_min=30.0, recovery=72.0, strain=13.0, spo2=97.8, story="healthy",
)

REPO = Path(__file__).resolve().parent.parent


def main() -> None:
    for persona, writer in ((OURA_PERSONA, write_oura), (WHOOP_PERSONA, write_whoop)):
        provider = persona.provider
        src = writer(persona, days=300)
        dest = REPO / "data" / "demo" / f"{provider}.json"
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
        public = REPO / "web" / "public" / f"demo-{provider}.json"
        shutil.copyfile(src, public)
        print(f"wrote {dest} ({dest.stat().st_size / 1e3:.0f} kB) and {public}")


if __name__ == "__main__":
    main()
