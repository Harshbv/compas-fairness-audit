"use client";
import { useEffect, useState } from "react";
import { apiGet } from "../../lib/api";
import type { FairnessResponse } from "../../lib/types";
import DataTable from "../../components/DataTable";

export default function FairnessPage() {
  const [data, setData] = useState<FairnessResponse | null>(null);
  const [err, setErr] = useState("");

  useEffect(() => {
    const runId = localStorage.getItem("run_id");
    if (!runId) { setErr("No run_id found. Go to Pipeline & Settings."); return; }
    apiGet<FairnessResponse>(`/run/${runId}/fairness`).then(setData).catch(e => setErr(String(e.message ?? e)));
  }, []);

  return (
    <div>
      <h1>Fairness Audit</h1>
      {err && <p style={{ color: "crimson" }}>{err}</p>}
      {!data && !err && <p>Loading…</p>}

      {data && (
        <>
          <h3>Key disparities (examples)</h3>
          <ul>
            {data.disparities.map((d, i) => (
              <li key={i}>
                {d.metric}: gap = <b>{(d.gap ?? 0).toFixed(3)}</b>
              </li>
            ))}
          </ul>

          <h3>By race</h3>
          <DataTable
            columns={["group","n","FPR","FNR","TPR","TNR","PosRate","FP","FN","TP","TN"]}
            rows={data.by_race}
          />

          <h3>By sex</h3>
          <DataTable
            columns={["group","n","FPR","FNR","TPR","TNR","PosRate","FP","FN","TP","TN"]}
            rows={data.by_sex}
          />

          <h3>By race × sex</h3>
          <DataTable
            columns={["group","n","FPR","FNR","TPR","TNR","PosRate","FP","FN","TP","TN"]}
            rows={data.by_intersection}
          />
        </>
      )}
    </div>
  );
}
