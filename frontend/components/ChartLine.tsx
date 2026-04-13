"use client";
import { ResponsiveContainer, ScatterChart, Scatter, XAxis, YAxis, Tooltip } from "recharts";

export default function ChartLine({ data }: { data: any[] }) {
  return (
    <div
      style={{
        width: "100%",
        height: 320,
        border: "1px solid #1e293b",
        borderRadius: 14,
        padding: 8,
        backgroundColor: "#020617",
      }}
    >
      <ResponsiveContainer width="100%" height="100%">
        <ScatterChart>
          <XAxis
            dataKey="p_mean"
            type="number"
            tick={{ fontSize: 12, fill: "#e5e7eb" }}
            domain={[0, 1]}
            axisLine={{ stroke: "#1f2937" }}
            tickLine={{ stroke: "#1f2937" }}
          />
          <YAxis
            dataKey="y_rate"
            type="number"
            tick={{ fontSize: 12, fill: "#e5e7eb" }}
            domain={[0, 1]}
            axisLine={{ stroke: "#1f2937" }}
            tickLine={{ stroke: "#1f2937" }}
          />
          <Tooltip
            contentStyle={{ backgroundColor: "#020617", border: "1px solid #1e293b", color: "#e5e7eb" }}
            cursor={{ fill: "rgba(56,189,248,0.15)" }}
          />
          <Scatter data={data} fill="#38bdf8" />
        </ScatterChart>
      </ResponsiveContainer>
    </div>
  );
}
