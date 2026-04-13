from __future__ import annotations
from typing import Dict, Any, List, Tuple
import numpy as np
import pandas as pd

def sensitivity_scores(model, X_test: pd.DataFrame, races: List[str], sexes: List[str], include_protected: bool) -> pd.DataFrame:
    if not include_protected:
        return pd.DataFrame({
            "sensitivity": np.zeros(len(X_test)),
            "worst_flip": ["N/A (protected not in model)"] * len(X_test),
        })

    sens = []
    worst = []

    for _, row in X_test.iterrows():
        base = row.copy()
        ps = []
        labels = []
        for r in races:
            for s in sexes:
                cf = base.copy()
                cf["race"] = r
                cf["sex"] = s
                p = float(model.predict_proba(pd.DataFrame([cf]))[:, 1][0])
                ps.append(p)
                labels.append(f"race={r}, sex={s}")

        ps_arr = np.array(ps)
        mx_i = int(ps_arr.argmax())
        mn_i = int(ps_arr.argmin())
        sens.append(float(ps_arr[mx_i] - ps_arr[mn_i]))
        worst.append(f"{labels[mx_i]} (max) vs {labels[mn_i]} (min)")

    return pd.DataFrame({"sensitivity": sens, "worst_flip": worst})

def apply_routing(preds: pd.DataFrame, tau: float) -> pd.DataFrame:
    out = preds.copy()
    out["routed"] = (out["sensitivity"] >= tau).astype(int)
    return out
