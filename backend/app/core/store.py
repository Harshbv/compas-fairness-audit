from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Any
import time
import uuid
import os
import json
import pickle

RUNS_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "runs")
os.makedirs(RUNS_DIR, exist_ok=True)


@dataclass
class RunState:
    created_at: float
    config: Dict[str, Any]
    artifacts: Dict[str, Any]  # df, model, preds, X_test, etc.
    reviews: Dict[int, Dict[str, Any]]  # case_id -> review


RUNS: Dict[str, RunState] = {}


def new_run_id() -> str:
    return uuid.uuid4().hex[:10]


def _run_dir(run_id: str) -> str:
    path = os.path.join(RUNS_DIR, run_id)
    os.makedirs(path, exist_ok=True)
    return path


def _reviews_path(run_id: str) -> str:
    return os.path.join(_run_dir(run_id), "reviews.json")


def _meta_path(run_id: str) -> str:
    return os.path.join(_run_dir(run_id), "meta.json")


def _artifacts_path(run_id: str) -> str:
    return os.path.join(_run_dir(run_id), "artifacts.pkl")


def save_run(run_id: str, config: Dict[str, Any], artifacts: Dict[str, Any]) -> None:
    state = RunState(
        created_at=time.time(),
        config=config,
        artifacts=artifacts,
        reviews={}
    )
    RUNS[run_id] = state
    _save_run_to_disk(run_id, state)


def _save_run_to_disk(run_id: str, state: RunState) -> None:
    meta = {
        "created_at": state.created_at,
        "config": state.config,
    }

    with open(_meta_path(run_id), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    with open(_reviews_path(run_id), "w", encoding="utf-8") as f:
        json.dump(state.reviews, f, indent=2)

    with open(_artifacts_path(run_id), "wb") as f:
        pickle.dump(state.artifacts, f)


def persist_run(run_id: str) -> None:
    if run_id not in RUNS:
        raise KeyError("run_id not found")
    _save_run_to_disk(run_id, RUNS[run_id])


def get_run(run_id: str) -> RunState:
    if run_id in RUNS:
        return RUNS[run_id]

    meta_file = _meta_path(run_id)
    reviews_file = _reviews_path(run_id)
    artifacts_file = _artifacts_path(run_id)

    if not (
        os.path.exists(meta_file)
        and os.path.exists(reviews_file)
        and os.path.exists(artifacts_file)
    ):
        raise KeyError("run_id not found")

    with open(meta_file, "r", encoding="utf-8") as f:
        meta = json.load(f)

    with open(reviews_file, "r", encoding="utf-8") as f:
        raw_reviews = json.load(f)

    with open(artifacts_file, "rb") as f:
        artifacts = pickle.load(f)

    reviews = {int(k): v for k, v in raw_reviews.items()}

    state = RunState(
        created_at=float(meta["created_at"]),
        config=meta["config"],
        artifacts=artifacts,
        reviews=reviews,
    )
    RUNS[run_id] = state
    return state