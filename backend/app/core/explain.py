from __future__ import annotations
from typing import Dict, Any, List
import numpy as np
import pandas as pd

def explain_logreg(model, pipeline, X_row: pd.DataFrame, top_k: int = 8) -> Dict[str, Any]:
    """
    Uses preprocessor transformed features + LR coefficients to compute local contributions.
    Works only when pipeline is Pipeline(prep, LogisticRegression).
    If model is calibrated, we still use the underlying pipeline for explanations.
    """
    # pipeline contains prep + clf
    prep = pipeline.named_steps["prep"]
    clf = pipeline.named_steps["clf"]

    Xt = prep.transform(X_row)
    try:
        feature_names = prep.get_feature_names_out()
    except Exception:
        feature_names = np.array([f"f{i}" for i in range(Xt.shape[1])])

    coefs = clf.coef_.reshape(-1)
    x_vec = Xt.toarray().reshape(-1) if hasattr(Xt, "toarray") else np.array(Xt).reshape(-1)
    contrib = x_vec * coefs

    dfc = pd.DataFrame({"feature": feature_names, "contribution": contrib})
    dfc["abs"] = dfc["contribution"].abs()
    dfc = dfc.sort_values("abs", ascending=False).head(top_k)

    return {
        "method": "logreg_coef_contrib",
        "top_features": dfc[["feature", "contribution"]].to_dict(orient="records")
    }
