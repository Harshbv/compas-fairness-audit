"use client";
import { useEffect, useState } from "react";
import { apiPost } from "../../lib/api";
import type { RoutingResponse } from "../../lib/types";
import ChartBar from "../../components/ChartBar";
import StatCard from "../../components/StatCard";
import DataTable from "../../components/DataTable";

export default function RoutingPage() {
  const [tau, setTau] = useState(0.15);
  const [groupCol, setGroupCol] = useState<"race"|"sex"|"race_x_sex">("race");
  const [data, setData] = useState<RoutingResponse | null>(null);
  const [err, setErr] = useState("");

  async function runRouting() {
    setErr("");
    const runId = localStorage.getItem("run_id");
    if (!runId) { setErr("No run_id found. Go to Pipeline & Settings."); return; }
    try {
      const out = await apiPost<RoutingResponse>(`/run/${runId}/routing?tau=${tau}&group_col=${groupCol}`);
      setData(out);
    } catch (e: any) {
      setErr(String(e.message ?? e));
    }
  }

  useEffect(() => { runRouting(); /* initial */ }, []);

  return (
    <div>
      <h1>Sensitivity & Routing Policy</h1>

      <div style={{ display: "flex", gap: 12, alignItems: "center", flexWrap: "wrap" }}>
        <label>
          τ (route if sensitivity ≥ τ):
          <input type="number" step={0.01} value={tau} onChange={e => setTau(Number(e.target.value))} style={{ marginLeft: 8 }} />
        </label>

        <label>
          Routing fairness by:
          <select value={groupCol} onChange={e => setGroupCol(e.target.value as any)} style={{ marginLeft: 8 }}>
            <option value="race">race</option>
            <option value="sex">sex</option>
            <option value="race_x_sex">race×sex</option>
          </select>
        </label>

        <button onClick={runRouting} style={{ padding: "8px 12px", borderRadius: 12 }}>Apply policy</button>
      </div>

      {err && <p style={{ color: "crimson" }}>{err}</p>}
      {!data && !err && <p>Loading…</p>}

      {data && (
        <>
          <div style={{ display: "flex", gap: 12, flexWrap: "wrap", marginTop: 12 }}>
            <StatCard title="Auto rate" value={(data.auto_rate * 100).toFixed(1) + "%"} />
            <StatCard title="Routed rate" value={(data.route_rate * 100).toFixed(1) + "%"} />
            <StatCard title="Routing parity gap" value={data.routing_parity_gap.toFixed(3)} />
          </div>

          <h3 style={{ marginTop: 12 }}>Routing fairness by group</h3>
          <ChartBar data={data.routing_by_group} xKey="group" yKey="routed_rate" />
          <DataTable columns={["group","n","routed_rate"]} rows={data.routing_by_group} />
        </>
      )}
    </div>
  );
}
