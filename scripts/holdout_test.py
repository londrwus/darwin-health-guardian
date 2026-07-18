"""Out-of-sample backtest: score the committed models on a FRESH synthetic cohort
generated from an independent seed — brand-new users, independent parameter draws,
randomised event magnitudes and timings, none seen in training. If hold-out AUC
tracks CV AUC, the model generalises across draws rather than memorising.

  PYTHONPATH=. .venv/bin/python scripts/holdout_test.py

Caveat: still the same synthetic distribution — this measures generalisation across
DRAWS, not distribution-shift to real patients (we have no labelled real data for
these targets). Treat the numbers as an upper bound.
"""
import json
import warnings

import joblib
import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score

from training.core import TARGETS, build_dataset

warnings.filterwarnings("ignore")

HOLDOUT_SEED = 20260718


def main() -> int:
    cv = json.load(open("models/metrics.json"))["targets"]
    print(f"building fresh hold-out cohort (seed={HOLDOUT_SEED}, independent draws)...")
    X, Y, groups = build_dataset(seed=HOLDOUT_SEED)
    print(f"hold-out: {X.shape[0]} user-days across {len(set(groups))} unseen users\n")
    print(f"{'target':20} {'CV AUC':>8} {'HOLDOUT AUC':>12} {'HOLDOUT PR':>11} {'pos':>6}  verdict")
    worst = 0.0
    for t in TARGETS:
        m = cv.get(t, {})
        if m.get("status") != "trained":
            print(f"{t:20} {'—':>8} (skipped at train time)")
            continue
        model = joblib.load(f"models/{t}.joblib")
        y = Y[t]
        pos = int(y.sum())
        if pos == 0:
            print(f"{t:20} {m['auc_mean']:>8} {'no pos':>12}")
            continue
        p = model.predict_proba(X)[:, 1]
        auc = roc_auc_score(y, p)
        pr = average_precision_score(y, p)
        drop = m["auc_mean"] - auc
        worst = max(worst, drop)
        verdict = "holds" if drop < 0.05 else ("slight drop" if drop < 0.12 else "OVERFIT?")
        print(f"{t:20} {m['auc_mean']:>8.3f} {auc:>12.3f} {pr:>11.3f} {pos:>6}  {verdict} (Δ{drop:+.3f})")
    print(f"\nworst CV→holdout drop: {worst:+.3f}  →  {'PASS' if worst < 0.12 else 'REVIEW'}")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
