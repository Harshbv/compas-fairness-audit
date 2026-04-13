"use client";
import { useEffect, useState } from "react";
import { apiGet } from "../../lib/api";
import type { CalibrationResponse } from "../../lib/types";
import DataTable from "../../components/DataTable";
import ChartLine from "../../components/ChartLine";

export default function CalibrationPage() {
  const [groupCol, setGroupCol] = useState<"race"|"sex"|"race_x_sex">("race");
  const [data, setData] = useState<CalibrationResponse | null>(null);
  const [err, setErr] = useState("");

  useEffect(() => {
    const runId = localStorage.getItem("run_id");
    if (!runId) { setErr("No run_id found. Go to Pipeline & Settings."); return; }
    apiGet<CalibrationResponse>(`/run/${runId}/calibration?group_col=${groupCol}&n_bins=10`)
      .then(setData).catch(e => setErr(String(e.message ?? e)));
  }, [groupCol]);

  return (
    <div>
      <h1>Calibration</h1>

      <label>
        Group:
        <select value={groupCol} onChange={e => setGroupCol(e.target.value as any)} style={{ marginLeft: 8 }}>
          <option value="race">race</option>
          <option value="sex">sex</option>
          <option value="race_x_sex">race×sex</option>
        </select>
      </label>

      {err && <p style={{ color: "crimson" }}>{err}</p>}
      {!data && !err && <p>Loading…</p>}

      {data && (
        <>
          <p>Overall Brier: <b>{data.overall_brier.toFixed(4)}</b> (lower is better)</p>

          <h3>Brier by group</h3>
          <DataTable columns={["group","n","brier"]} rows={data.by_group_brier} />

          <h3>Reliability curve (bin averages)</h3>
          <ChartLine data={data.bins} />
        </>
      )}
    </div>
  );
}
