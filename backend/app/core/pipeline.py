from __future__ import annotations
from typing import Dict, Any, Tuple, List
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import roc_auc_score, accuracy_score

TARGET = "two_year_recid"
PROTECTED = ["race", "sex"]
NUMERIC = ["age", "priors_count", "juv_fel_count", "juv_misd_count", "juv_other_count"]
CATEGORICAL = ["c_charge_degree"]

def _build_preprocessor(include_protected: bool) -> ColumnTransformer:
    cat_cols = CATEGORICAL + (PROTECTED if include_protected else [])
    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERIC),
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
        ],
        remainder="drop",
        verbose_feature_names_out=True,
    )

def _build_model(model_name: str, seed: int):
    if model_name == "logreg":
        return LogisticRegression(max_iter=3000, solver="lbfgs")
    if model_name == "rf":
        return RandomForestClassifier(
            n_estimators=300,
            random_state=seed,
            n_jobs=-1,
            min_samples_leaf=5
        )
    raise ValueError("unknown model_name")

def run_pipeline(df: pd.DataFrame, model_name: str, threshold: float, calibration: str, include_protected: bool, seed: int) -> Dict[str, Any]:
    base_features = NUMERIC + CATEGORICAL + (PROTECTED if include_protected else [])
    X = df[base_features].copy()
    y = df[TARGET].values.astype(int)

    X_train, X_temp, y_train, y_temp = train_test_split(X, y, test_size=0.30, random_state=seed, stratify=y)
    X_val, X_test, y_val, y_test = train_test_split(X_temp, y_temp, test_size=0.50, random_state=seed, stratify=y_temp)

    prep = _build_preprocessor(include_protected)
    clf = _build_model(model_name, seed)

    pipe = Pipeline([("prep", prep), ("clf", clf)])
    pipe.fit(X_train, y_train)

    final_model = pipe
    if calibration in ["sigmoid", "isotonic"]:
        calib = CalibratedClassifierCV(pipe, cv="prefit", method=calibration)
        calib.fit(X_val, y_val)
        final_model = calib

    p_hat = final_model.predict_proba(X_test)[:, 1]
    y_hat = (p_hat >= threshold).astype(int)

    auc = float(roc_auc_score(y_test, p_hat))
    acc = float(accuracy_score(y_test, y_hat))

    preds = pd.DataFrame({
        "p_hat": p_hat,
        "y_hat": y_hat,
        "y_true": y_test,
    }, index=X_test.index)

    # audit cols from original df
    preds["race"] = df.loc[X_test.index, "race"].values
    preds["sex"] = df.loc[X_test.index, "sex"].values
    preds["race_x_sex"] = df.loc[X_test.index, "race_x_sex"].values

    return {
        "df": df,
        "X_test": X_test,
        "model": final_model,
        "pipeline": pipe,
        "preds": preds.reset_index(drop=True),
        "include_protected": include_protected,
        "auc": auc,
        "accuracy": acc,
    }
