export type RunConfig = {
  model_name: "logreg" | "rf";
  threshold: number;
  calibration: "none" | "sigmoid" | "isotonic";
  include_protected: boolean;
  seed: number;
};

export type RunSummary = {
  run_id: string;
  model_name: string;
  threshold: number;
  calibration: string;
  include_protected: boolean;
  auc: number;
  accuracy: number;
  n_test: number;
};

export type GroupMetricRow = {
  group: string; n: number;
  TP: number; TN: number; FP: number; FN: number;
  FPR: number | null; FNR: number | null; TPR: number | null; TNR: number | null; PosRate: number | null;
};

export type FairnessResponse = {
  by_race: GroupMetricRow[];
  by_sex: GroupMetricRow[];
  by_intersection: GroupMetricRow[];
  disparities: { metric: string; min: number | null; max: number | null; gap: number | null }[];
};

export type CalibrationResponse = {
  overall_brier: number;
  by_group_brier: { group: string; n: number; brier: number }[];
  bins: { p_mean: number; y_rate: number; n: number }[];
};

export type RoutingResponse = {
  tau: number;
  auto_rate: number;
  route_rate: number;
  routing_by_group: { group: string; n: number; routed_rate: number }[];
  routing_parity_gap: number;
};

export type CaseOut = {
  case_id: number;
  p_hat: number;
  y_hat: number;
  y_true: number;
  race: string;
  sex: string;
  race_x_sex: string;
  sensitivity: number;
  worst_flip: string;
};

export type ReviewOut = { case_id: number; decision: string; notes: string };
