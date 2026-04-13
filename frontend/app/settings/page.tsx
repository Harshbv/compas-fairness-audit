"use client";
import { useState } from "react";
import { apiPost } from "../../lib/api";
import type { RunConfig, RunSummary } from "../../lib/types";
import StatCard from "../../components/StatCard";

export default function SettingsPage() {
  const [cfg, setCfg] = useState<RunConfig>({
    model_name: "logreg",
    threshold: 0.5,
    calibration: "none",
    include_protected: false,
    seed: 42,
  });
  const [run, setRun] = useState<RunSummary | null>(null);
  const [err, setErr] = useState<string>("");

  async function runPipeline() {
    setErr("");
    try {
      const out = await apiPost<RunSummary>("/run", cfg);
      setRun(out);
      localStorage.setItem("run_id", out.run_id);
    } catch (e: any) {
      setErr(String(e.message ?? e));
    }
  }

  return (
    <div>
      <h1>Pipeline & Settings</h1>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, maxWidth: 800 }}>
        <label>
          Model
          <select value={cfg.model_name} onChange={e => setCfg({ ...cfg, model_name: e.target.value as any })}>
            <option value="logreg">Logistic Regression</option>
            <option value="rf">Random Forest</option>
          </select>
        </label>

        <label>
          Threshold (0.01–0.99)
          <input
            type="number"
            value={cfg.threshold}
            min={0.01}
            max={0.99}
            step={0.01}
            onChange={e => setCfg({ ...cfg, threshold: Number(e.target.value) })}
          />
        </label>

        <label>
          Calibration
          <select value={cfg.calibration} onChange={e => setCfg({ ...cfg, calibration: e.target.value as any })}>
            <option value="none">none</option>
            <option value="sigmoid">sigmoid</option>
            <option value="isotonic">isotonic</option>
          </select>
        </label>

        <label style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <input
            type="checkbox"
            checked={cfg.include_protected}
            onChange={e => setCfg({ ...cfg, include_protected: e.target.checked })}
          />
          Include protected attributes (race, sex) as model inputs (enables sensitivity scoring)
        </label>

        <label>
          Seed
          <input type="number" value={cfg.seed} onChange={e => setCfg({ ...cfg, seed: Number(e.target.value) })} />
        </label>
      </div>

      <button onClick={runPipeline} style={{ marginTop: 14, padding: "10px 14px", borderRadius: 12 }}>
        Run pipeline
      </button>

      {err && <p style={{ color: "crimson" }}>{err}</p>}

      {run && (
        <div style={{ marginTop: 16 }}>
          <h3>Run created</h3>
          <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
            <StatCard title="Run ID" value={run.run_id} />
            <StatCard title="AUC" value={run.auc.toFixed(3)} />
            <StatCard title="Accuracy" value={run.accuracy.toFixed(3)} />
            <StatCard title="Test N" value={String(run.n_test)} />
          </div>
          <p style={{ marginTop: 10 }}>
            This run_id is saved to your browser storage. Go to Fairness / Calibration / Routing / Review.
          </p>
        </div>
      )}
    </div>
  );
}
