from __future__ import annotations
import os
import requests
import pandas as pd

COMPAS_URL = "https://raw.githubusercontent.com/propublica/compas-analysis/master/compas-scores-two-years.csv"

REQUIRED = [
    "race", "sex", "age", "priors_count",
    "juv_fel_count", "juv_misd_count", "juv_other_count",
    "c_charge_degree", "two_year_recid"
]

def _download(url: str, path: str) -> None:
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    with open(path, "wb") as f:
        f.write(r.content)

def load_compas_server_side(data_dir: str) -> pd.DataFrame:
    os.makedirs(data_dir, exist_ok=True)
    path = os.path.join(data_dir, "compas-scores-two-years.csv")
    if not os.path.exists(path):
        _download(COMPAS_URL, path)

    df = pd.read_csv(path)
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Dataset missing columns: {missing}")

    df = df[REQUIRED].dropna().copy()
    df = df[df["two_year_recid"].isin([0, 1])].copy()

    df["race"] = df["race"].astype(str).str.strip()
    df["sex"] = df["sex"].astype(str).str.strip()
    df["c_charge_degree"] = df["c_charge_degree"].astype(str).str.strip()

    df["two_year_recid"] = df["two_year_recid"].astype(int)
    for c in ["age", "priors_count", "juv_fel_count", "juv_misd_count", "juv_other_count"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    df = df.dropna().reset_index(drop=True)
    df["race_x_sex"] = df["race"].astype(str) + " × " + df["sex"].astype(str)
    return df
