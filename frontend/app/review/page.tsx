"use client";
import { useEffect, useState } from "react";
import { apiGet, apiPost } from "../../lib/api";
import type { CaseOut, ReviewOut } from "../../lib/types";
import DataTable from "../../components/DataTable";

export default function ReviewPage() {
  const [cases, setCases] = useState<CaseOut[]>([]);
  const [selected, setSelected] = useState<CaseOut | null>(null);
  const [explain, setExplain] = useState<any>(null);
  const [decision, setDecision] = useState<"confirm"|"override">("confirm");
  const [notes, setNotes] = useState("");
  const [reviews, setReviews] = useState<ReviewOut[]>([]);
  const [err, setErr] = useState("");

  async function load() {
    setErr("");
    const runId = localStorage.getItem("run_id");
    if (!runId) { setErr("No run_id found. Go to Pipeline & Settings."); return; }
    try {
      const list = await apiGet<CaseOut[]>(`/run/${runId}/cases?only_routed=true&limit=200`);
      setCases(list);
      const rv = await apiGet<ReviewOut[]>(`/run/${runId}/review`);
      setReviews(rv);
    } catch (e: any) {
      setErr(String(e.message ?? e));
    }
  }

  async function openCase(c: CaseOut) {
    setSelected(c);
    setExplain(null);
    const runId = localStorage.getItem("run_id")!;
    const exp = await apiGet<any>(`/run/${runId}/explain/${c.case_id}`);
    setExplain(exp);
  }

  async function submit() {
    const runId = localStorage.getItem("run_id");
    if (!runId || !selected) return;
    await apiPost(`/run/${runId}/review`, { case_id: selected.case_id, decision, notes });
    setNotes("");
    await load();
  }

  useEffect(() => { load(); }, []);

  return (
    <div>
      <h1>Human Review Queue</h1>
      {err && <p style={{ color: "crimson" }}>{err}</p>}

      <p>
        These are cases routed to human review (based on sensitivity).
        Click a case to see details + explanation.
      </p>

      <div style={{ display: "grid", gridTemplateColumns: "1.3fr 1fr", gap: 14 }}>
        <div>
          <div style={{ marginBottom: 8 }}>
            <b>Routed cases:</b> {cases.length}
          </div>

          <div style={{ border: "1px solid #eee", borderRadius: 14, padding: 8, maxHeight: 520, overflow: "auto" }}>
            {cases.map(c => (
              <div key={c.case_id}
                   onClick={() => openCase(c)}
                   style={{
                     padding: 10, borderBottom: "1px solid #f2f2f2",
                     cursor: "pointer",
                     background: selected?.case_id === c.case_id ? "#fafafa" : "white"
                   }}>
                <div style={{ fontWeight: 700 }}>Case #{c.case_id} — p={c.p_hat.toFixed(3)} — sens={c.sensitivity.toFixed(3)}</div>
                <div style={{ fontSize: 12, opacity: 0.8 }}>{c.race} • {c.sex} • y_hat={c.y_hat} • y_true={c.y_true}</div>
              </div>
            ))}
          </div>
        </div>

        <div style={{ border: "1px solid #eee", borderRadius: 14, padding: 12 }}>
          {!selected && <p>Select a case.</p>}

          {selected && (
            <>
              <h3>Case #{selected.case_id}</h3>
              <p><b>Risk:</b> {selected.p_hat.toFixed(3)} | <b>Label:</b> {selected.y_hat} | <b>True:</b> {selected.y_true}</p>
              <p><b>Group:</b> {selected.race} • {selected.sex}</p>
              <p><b>Sensitivity:</b> {selected.sensitivity.toFixed(3)}</p>
              <p style={{ fontSize: 12, opacity: 0.8 }}><b>Worst flip:</b> {selected.worst_flip}</p>

              <h4>Explanation</h4>
              {!explain && <p>Loading explanation…</p>}
              {explain && explain.top_features && (
                <ul>
                  {explain.top_features.map((t: any, i: number) => (
                    <li key={i} style={{ fontSize: 13 }}>
                      {t.feature}: {Number(t.contribution).toFixed(4)}
                    </li>
                  ))}
                </ul>
              )}
              {explain && explain.message && <p style={{ fontSize: 13 }}>{explain.message}</p>}

              <h4>Reviewer decision</h4>
              <label>
                Decision:
                <select value={decision} onChange={e => setDecision(e.target.value as any)} style={{ marginLeft: 8 }}>
                  <option value="confirm">confirm</option>
                  <option value="override">override</option>
                </select>
              </label>

              <div style={{ marginTop: 8 }}>
                <textarea value={notes} onChange={e => setNotes(e.target.value)} placeholder="Notes (optional)"
                          style={{ width: "100%", height: 90 }} />
              </div>

              <button onClick={submit} style={{ padding: "8px 12px", borderRadius: 12 }}>
                Submit review
              </button>

              <h4 style={{ marginTop: 14 }}>Review log</h4>
              <DataTable columns={["case_id","decision","notes"]} rows={reviews} />
            </>
          )}
        </div>
      </div>
    </div>
  );
}
