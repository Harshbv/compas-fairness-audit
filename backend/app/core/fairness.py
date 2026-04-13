from __future__ import annotations
from typing import Dict, Any, List, Tuple
import numpy as np
import pandas as pd

def _counts(y_true: np.ndarray, y_hat: np.ndarray) -> Dict[str, int]:
    tp = int(((y_true == 1) & (y_hat == 1)).sum())
    tn = int(((y_true == 0) & (y_hat == 0)).sum())
    fp = int(((y_true == 0) & (y_hat == 1)).sum())
    fn = int(((y_true == 1) & (y_hat == 0)).sum())
    return {"TP": tp, "TN": tn, "FP": fp, "FN": fn}

def _rates(c: Dict[str, int]) -> Dict[str, float | None]:
    tp, tn, fp, fn = c["TP"], c["TN"], c["FP"], c["FN"]
    fpr = fp / (fp + tn) if (fp + tn) else None
    fnr = fn / (fn + tp) if (fn + tp) else None
    tpr = tp / (tp + fn) if (tp + fn) else None
    tnr = tn / (tn + fp) if (tn + fp) else None
    pos = (tp + fp) / (tp + fp + tn + fn) if (tp + fp + tn + fn) else None
    return {"FPR": fpr, "FNR": fnr, "TPR": tpr, "TNR": tnr, "PosRate": pos}

def group_table(preds: pd.DataFrame, group_col: str) -> pd.DataFrame:
    rows = []
    for g, sub in preds.groupby(group_col):
        c = _counts(sub["y_true"].to_numpy(), sub["y_hat"].to_numpy())
        r = _rates(c)
        rows.append({"group": str(g), "n": int(len(sub)), **c, **r})
    return pd.DataFrame(rows).sort_values("n", ascending=False).reset_index(drop=True)

def disparity(tbl: pd.DataFrame, metric: str) -> Dict[str, float | None]:
    vals = tbl[metric].dropna().to_numpy()
    if len(vals) == 0:
        return {"metric": metric, "min": None, "max": None, "gap": None}
    return {"metric": metric, "min": float(vals.min()), "max": float(vals.max()), "gap": float(vals.max() - vals.min())}
