export default function StatCard({ title, value }: { title: string; value: string }) {
  return (
    <div
      style={{
        border: "1px solid #1e293b",
        borderRadius: 14,
        padding: 12,
        minWidth: 160,
        background: "radial-gradient(circle at top left, rgba(56,189,248,0.24), transparent 55%)",
      }}
    >
      <div style={{ fontSize: 12, opacity: 0.75, color: "#93c5fd" }}>{title}</div>
      <div style={{ fontSize: 22, fontWeight: 700, color: "#f9fafb" }}>{value}</div>
    </div>
  );
}
