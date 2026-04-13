from __future__ import annotations
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal, Optional, List, Dict, Any

ModelName = Literal["logreg", "rf"]
CalibMethod = Literal["none", "sigmoid", "isotonic"]

class RunConfig(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    model_name: ModelName = "logreg"
    threshold: float = Field(default=0.5, ge=0.01, le=0.99)
    calibration: CalibMethod = "none"
    include_protected: bool = False
    seed: int = 42

class RunSummary(BaseModel):
    run_id: str
    model_name: str
    threshold: float
    calibration: str
    include_protected: bool
    auc: float
    accuracy: float
    n_test: int

class GroupMetricRow(BaseModel):
    group: str
    n: int
    TP: int
    TN: int
    FP: int
    FN: int
    FPR: float | None
    FNR: float | None
    TPR: float | None
    TNR: float | None
    PosRate: float | None

class Disparity(BaseModel):
    metric: str
    min: float | None
    max: float | None
    gap: float | None

class FairnessResponse(BaseModel):
    by_race: List[GroupMetricRow]
    by_sex: List[GroupMetricRow]
    by_intersection: List[GroupMetricRow]
    disparities: List[Disparity]

class CalibrationBin(BaseModel):
    p_mean: float
    y_rate: float
    n: int

class CalibrationResponse(BaseModel):
    overall_brier: float
    by_group_brier: List[Dict[str, Any]]
    bins: List[CalibrationBin]

class RoutingResponse(BaseModel):
    tau: float
    auto_rate: float
    route_rate: float
    routing_by_group: List[Dict[str, Any]]
    routing_parity_gap: float

class CaseOut(BaseModel):
    case_id: int
    p_hat: float
    y_hat: int
    y_true: int
    race: str
    sex: str
    race_x_sex: str
    sensitivity: float
    worst_flip: str

class ReviewIn(BaseModel):
    case_id: int
    decision: Literal["confirm", "override"]
    notes: Optional[str] = ""

class ReviewOut(BaseModel):
    case_id: int
    decision: str
    notes: str
