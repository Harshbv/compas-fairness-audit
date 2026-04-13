import StatCard from "../components/StatCard";
import { apiGet } from "../lib/api";

export default async function Home() {
  const summary = await apiGet<any>("/dataset/summary");
  return (
    <div>
      <h1>COMPAS Fairness Audit + Sensitivity Routing</h1>
      <p>
        This demo loads COMPAS server-side and shows how a model can be statistically “good” but still unfair
        (e.g., different false positive rates across groups). Then it applies a policy that routes
        high-sensitivity cases to human review.
      </p>

      <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
        <StatCard title="Rows (server-side)" value={String(summary.rows)} />
        <StatCard title="Unique races" value={String(summary.races.length)} />
        <StatCard title="Unique sexes" value={String(summary.sexes.length)} />
      </div>

      <p style={{ marginTop: 16 }}>
        Start at <b>Pipeline & Settings</b> to create a run.
      </p>
    </div>
  );
}
