from __future__ import annotations
from typing import Dict, Any, List
import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss

def calibration_report(preds: pd.DataFrame, group_col: str, n_bins: int = 10) -> Dict[str, Any]:
    y_true = preds["y_true"].to_numpy()
    p_hat = preds["p_hat"].to_numpy()

    overall_brier = float(brier_score_loss(y_true, p_hat))

    by_group = []
    for g, sub in preds.groupby(group_col):
        if sub["y_true"].nunique() < 2:
            continue
        by_group.append({
            "group": str(g),
            "n": int(len(sub)),
            "brier": float(brier_score_loss(sub["y_true"], sub["p_hat"]))
        })
    by_group = sorted(by_group, key=lambda x: x["n"], reverse=True)

    bins = np.linspace(0, 1, n_bins + 1)
    idx = np.digitize(p_hat, bins, right=True) - 1
    idx = np.clip(idx, 0, n_bins - 1)

    rows = []
    for b in range(n_bins):
        mask = idx == b
        if mask.sum() == 0:
            continue
        rows.append({
            "p_mean": float(p_hat[mask].mean()),
            "y_rate": float(y_true[mask].mean()),
            "n": int(mask.sum())
        })

    return {"overall_brier": overall_brier, "by_group_brier": by_group, "bins": rows}
