from __future__ import annotations
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.core.data import load_compas_server_side
from app.core.pipeline import run_pipeline
from app.core.fairness import group_table, disparity
from app.core.calibration import calibration_report
from app.core.sensitivity import sensitivity_scores, apply_routing
from app.core.explain import explain_logreg
from app.core.store import new_run_id, save_run, get_run, persist_run
from app.core.schemas import (
    RunConfig, RunSummary, FairnessResponse, CalibrationResponse, RoutingResponse,
    CaseOut, ReviewIn, ReviewOut
)

import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

app = FastAPI(title="COMPAS Fairness API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load dataset once at startup (server-side only)
DF = load_compas_server_side(DATA_DIR)


@app.get("/health")
def health():
    return {"ok": True, "rows": int(len(DF))}


@app.get("/dataset/summary")
def dataset_summary():
    return {
        "rows": int(len(DF)),
        "races": sorted(DF["race"].unique().tolist()),
        "sexes": sorted(DF["sex"].unique().tolist()),
        "columns": DF.columns.tolist(),
    }


@app.post("/run", response_model=RunSummary)
def create_run(cfg: RunConfig):
    artifacts = run_pipeline(
        df=DF,
        model_name=cfg.model_name,
        threshold=cfg.threshold,
        calibration=cfg.calibration,
        include_protected=cfg.include_protected,
        seed=cfg.seed
    )
    run_id = new_run_id()
    save_run(run_id, cfg.model_dump(), artifacts)

    return RunSummary(
        run_id=run_id,
        model_name=cfg.model_name,
        threshold=cfg.threshold,
        calibration=cfg.calibration,
        include_protected=cfg.include_protected,
        auc=artifacts["auc"],
        accuracy=artifacts["accuracy"],
        n_test=int(len(artifacts["preds"]))
    )


@app.get("/run/{run_id}/fairness", response_model=FairnessResponse)
def fairness(run_id: str):
    try:
        st = get_run(run_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="run_id not found")

    preds: pd.DataFrame = st.artifacts["preds"]
    by_race = group_table(preds, "race")
    by_sex = group_table(preds, "sex")
    by_ix = group_table(preds, "race_x_sex")

    disparities = [
        disparity(by_race, "FPR"),
        disparity(by_race, "FNR"),
        disparity(by_sex, "FPR"),
        disparity(by_ix, "FPR"),
    ]

    return {
        "by_race": by_race.to_dict(orient="records"),
        "by_sex": by_sex.to_dict(orient="records"),
        "by_intersection": by_ix.to_dict(orient="records"),
        "disparities": disparities
    }


@app.get("/run/{run_id}/calibration", response_model=CalibrationResponse)
def calib(run_id: str, group_col: str = "race", n_bins: int = 10):
    try:
        st = get_run(run_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="run_id not found")

    preds: pd.DataFrame = st.artifacts["preds"]
    if group_col not in ["race", "sex", "race_x_sex"]:
        raise HTTPException(status_code=400, detail="group_col must be race|sex|race_x_sex")

    rep = calibration_report(preds, group_col=group_col, n_bins=n_bins)
    return rep


@app.post("/run/{run_id}/routing", response_model=RoutingResponse)
def routing(run_id: str, tau: float = 0.15, group_col: str = "race"):
    try:
        st = get_run(run_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="run_id not found")

    artifacts = st.artifacts
    preds: pd.DataFrame = artifacts["preds"]
    X_test = artifacts["X_test"]
    model = artifacts["model"]
    include_protected = artifacts["include_protected"]

    races = sorted(DF["race"].unique().tolist())
    sexes = sorted(DF["sex"].unique().tolist())

    sens = sensitivity_scores(model, X_test, races, sexes, include_protected)
    preds2 = preds.copy()
    preds2["sensitivity"] = sens["sensitivity"].values
    preds2["worst_flip"] = sens["worst_flip"].values

    routed = apply_routing(preds2, tau=tau)

    auto_rate = float((routed["routed"] == 0).mean())
    route_rate = float((routed["routed"] == 1).mean())

    if group_col not in ["race", "sex", "race_x_sex"]:
        raise HTTPException(status_code=400, detail="group_col must be race|sex|race_x_sex")

    tbl = (
        routed.groupby(group_col)
        .agg(n=("routed", "size"), routed_rate=("routed", "mean"))
        .reset_index()
    )
    tbl = tbl.rename(columns={group_col: "group"}).sort_values("n", ascending=False)
    gap = float(tbl["routed_rate"].max() - tbl["routed_rate"].min()) if len(tbl) else 0.0

    # store routed preds in run artifacts for review page
    st.artifacts["routed_preds"] = routed.reset_index(drop=True)
    persist_run(run_id)

    return {
        "tau": float(tau),
        "auto_rate": auto_rate,
        "route_rate": route_rate,
        "routing_by_group": tbl.to_dict(orient="records"),
        "routing_parity_gap": gap
    }


@app.get("/run/{run_id}/cases", response_model=list[CaseOut])
def get_cases(run_id: str, only_routed: bool = True, limit: int = 200):
    try:
        st = get_run(run_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="run_id not found")

    routed = st.artifacts.get("routed_preds")
    if routed is None:
        raise HTTPException(status_code=400, detail="Run routing first to compute sensitivity + routing.")

    df = routed.copy()
    if only_routed:
        df = df[df["routed"] == 1].copy()

    df = df.head(limit).reset_index(drop=True)
    df["case_id"] = df.index.astype(int)

    out = df[[
        "case_id", "p_hat", "y_hat", "y_true",
        "race", "sex", "race_x_sex", "sensitivity", "worst_flip"
    ]]
    return out.to_dict(orient="records")


@app.get("/run/{run_id}/explain/{case_id}")
def explain_case(run_id: str, case_id: int):
    try:
        st = get_run(run_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="run_id not found")

    artifacts = st.artifacts
    cfg = st.config
    if cfg.get("model_name") != "logreg":
        return {
            "method": "not_available",
            "message": "Explanation demo implemented for Logistic Regression in this MVP."
        }

    routed = artifacts.get("routed_preds")
    if routed is None:
        raise HTTPException(status_code=400, detail="Run routing first.")

    if case_id < 0 or case_id >= len(routed):
        raise HTTPException(status_code=404, detail="case_id out of range")

    # approximate: use the same index as routed df row
    # build X_row by taking X_test row with closest p_hat (stable enough for demo)
    X_test = artifacts["X_test"]
    model = artifacts["model"]
    pipe = artifacts["pipeline"]

    p_all = model.predict_proba(X_test)[:, 1]
    target_p = float(routed.iloc[case_id]["p_hat"])
    closest_i = int((abs(p_all - target_p)).argmin())
    X_row = X_test.iloc[[closest_i]]

    return explain_logreg(model, pipe, X_row, top_k=10)


@app.post("/run/{run_id}/review", response_model=ReviewOut)
def submit_review(run_id: str, review: ReviewIn):
    try:
        st = get_run(run_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="run_id not found")

    st.reviews[int(review.case_id)] = {
        "decision": review.decision,
        "notes": review.notes or ""
    }
    persist_run(run_id)

    return {
        "case_id": int(review.case_id),
        "decision": review.decision,
        "notes": review.notes or ""
    }


@app.get("/run/{run_id}/review", response_model=list[ReviewOut])
def list_reviews(run_id: str):
    try:
        st = get_run(run_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="run_id not found")

    out = []
    for cid, v in sorted(st.reviews.items()):
        out.append({
            "case_id": int(cid),
            "decision": v["decision"],
            "notes": v.get("notes", "")
        })
    return out