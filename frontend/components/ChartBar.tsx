"use client";
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip } from "recharts";

export default function ChartBar({ data, xKey, yKey }: { data: any[]; xKey: string; yKey: string }) {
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
        <BarChart data={data}>
          <XAxis
            dataKey={xKey}
            tick={{ fontSize: 12, fill: "#e5e7eb" }}
            interval={0}
            axisLine={{ stroke: "#1f2937" }}
            tickLine={{ stroke: "#1f2937" }}
          />
          <YAxis
            tick={{ fontSize: 12, fill: "#e5e7eb" }}
            axisLine={{ stroke: "#1f2937" }}
            tickLine={{ stroke: "#1f2937" }}
          />
          <Tooltip
            contentStyle={{ backgroundColor: "#020617", border: "1px solid #1e293b", color: "#e5e7eb" }}
            cursor={{ fill: "rgba(56,189,248,0.15)" }}
          />
          <Bar dataKey={yKey} fill="#38bdf8" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
