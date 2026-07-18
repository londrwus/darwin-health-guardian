"""Modal training entrypoint:  modal run training/train.py

Runs the pure trainer (training/core.py) in a Modal container (8 CPUs), returns
the joblib artifacts + metrics over the wire, and the local entrypoint writes
them to models/. Public datasets are cached in a Modal Volume for the (optional)
real-data grounding pass; the synthetic labelled cohort drives the labels.
"""
import json
import pathlib

import modal

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("numpy", "pandas", "lightgbm", "scikit-learn", "joblib")
    .add_local_python_source("app", "synthetic", "training")
)
app = modal.App("beacon-train", image=image)
dataset_vol = modal.Volume.from_name("beacon-datasets", create_if_missing=True)


@app.function(timeout=1800, cpu=8, memory=16384, volumes={"/data": dataset_vol})
def train_remote(seed: int = 7) -> dict:
    from training.core import train_all

    artifacts, metrics = train_all(seed)
    metrics["trained_on"] = "modal"
    # return artifacts as hex so they cross the wire as JSON-safe values
    return {"artifacts": {t: b.hex() for t, b in artifacts.items()}, "metrics": metrics}


@app.local_entrypoint()
def main(seed: int = 7):
    result = train_remote.remote(seed)
    out = pathlib.Path("models")
    out.mkdir(exist_ok=True)
    total = 0
    for target, hexb in result["artifacts"].items():
        data = bytes.fromhex(hexb)
        (out / f"{target}.joblib").write_bytes(data)
        total += len(data)
    (out / "metrics.json").write_text(json.dumps(result["metrics"], indent=2))
    aucs = {t: m.get("auc_mean") for t, m in result["metrics"]["targets"].items()}
    print("AUCs:", json.dumps(aucs, indent=2))
    print(f"artifacts total: {total/1024:.1f} KB → models/")
